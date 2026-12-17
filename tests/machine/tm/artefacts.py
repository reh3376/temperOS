"""What the host makes for a run and reads back from one, without the machine's help: the
firmware's key store, the boot partition, the disk's header and who signed a boot file
(ADR-066, L6). Nothing here needs a privilege, a mount or a loop device.
"""

import hashlib
import json
import os
import pathlib
import shutil
import struct
import subprocess
import tempfile
import uuid

from . import names

X509_LIST = uuid.UUID("a5c059a1-94e4-4aa7-87b5-ab155c2bf072")
GLOBAL = "8be4df61-93ca-11d2-aa0d-00e098032b8c"
IMAGE_SECURITY = "d719b2cb-3d3a-4596-a3bc-dad00e67656f"
SHIM = "605dab50-e046-4300-abb6-3dd810dd8b23"
ESP_TYPE = "C12A7328-F81F-11D2-BA4B-00A0C93EC93B"
MTOOLS = dict(os.environ, MTOOLS_SKIP_CHECK="1")


def _run(*command, **options):
    done = subprocess.run([str(word) for word in command], capture_output=True, **options)
    if done.returncode != 0:
        raise RuntimeError(f"{command[0]} failed: {done.stderr.decode(errors='replace').strip()[:400]}")
    return done.stdout


# The firmware's key store.

def der(certificate):
    return _run("openssl", "x509", "-in", certificate, "-outform", "DER")


def key_id(certificate):
    """The certificate's subject key identifier, as the kernel names the key on its rings."""
    text = _run("openssl", "x509", "-in", certificate, "-noout", "-ext", "subjectKeyIdentifier").decode()
    return text.splitlines()[-1].strip().replace(":", "").lower()


def list_hash(certificate_der, owner):
    """SHA-256 of the signature list a variable holds when it holds this one certificate: what
    the guest must report for PK, KEK and db."""
    entry = uuid.UUID(owner).bytes_le + certificate_der
    whole = X509_LIST.bytes_le + struct.pack("<III", 28 + len(entry), 0, len(entry)) + entry
    return hashlib.sha256(whole).hexdigest()


def empty_store(target):
    """A store with no key in it: the firmware is in Setup Mode and enforces nothing."""
    shutil.copyfile(names.UBUNTU["FIRMWARE_VARS"], target)


def build_store(target, owner, pk, kek, db, mok=None):
    """The one function that builds a key store: PK, KEK and db each hold one certificate, and
    Microsoft's are left out. With `mok`, one more variable, MokListRT, holds that certificate:
    Ubuntu's kernel puts it on its platform key ring with no shim in the boot path."""
    _run("virt-fw-vars", "-i", names.UBUNTU["FIRMWARE_VARS"], "-o", target, "--set-pk", owner, pk,
         "--add-kek", owner, kek, "--add-db", owner, db, "--no-microsoft", "--secure-boot")
    if mok is None:
        return
    with tempfile.TemporaryDirectory() as scratch:
        scratch = pathlib.Path(scratch)
        _run("virt-fw-vars", "-i", target, "-o", scratch / "mok.fd", "--add-mok", owner, mok)
        _run("virt-fw-vars", "-i", scratch / "mok.fd", "--output-json", scratch / "mok.json")
        variables = json.loads((scratch / "mok.json").read_text())["variables"]
        listed = next(variable for variable in variables if variable["name"] == "MokList")
        (scratch / "rt.json").write_text(json.dumps({"variables": [dict(listed, name="MokListRT", attr=7)]}))
        _run("virt-fw-vars", "-i", target, "-o", scratch / "out.fd", "--set-json", scratch / "rt.json")
        shutil.copyfile(scratch / "out.fd", target)


def read_store(path):
    """Every variable of a store: its name, its vendor GUID and the SHA-256 of its data."""
    with tempfile.TemporaryDirectory() as scratch:
        listing = pathlib.Path(scratch) / "vars.json"
        _run("virt-fw-vars", "-i", path, "--output-json", listing)
        variables = json.loads(listing.read_text())["variables"]
    return [{"name": variable["name"], "guid": variable["guid"].lower(),
             "sha256": hashlib.sha256(bytes.fromhex(variable["data"])).hexdigest()} for variable in variables]


# Who signed a boot file.

def _certificates(program):
    """The bytes of a PE file's certificate table, or nothing when it has none."""
    try:
        (pe,) = struct.unpack_from("<I", program, 0x3c)
        if program[pe:pe + 4] != b"PE\0\0":
            return b""
        optional = pe + 24
        (magic,) = struct.unpack_from("<H", program, optional)
        directories = optional + (112 if magic == 0x20b else 96)
        at, size = struct.unpack_from("<II", program, directories + 4 * 8)
    except struct.error:
        return b""
    return program[at:at + size] if size else b""


def signer(program, certificate):
    """One of four words for a boot file, held to our certificate:
    `own` its signature is ours and holds; `altered` it names our certificate and does not hold;
    `other` it is signed and not by us; `unsigned` it carries no signature."""
    table = _certificates(pathlib.Path(program).read_bytes())
    if not table:
        return "unsigned"
    if der(certificate) not in table:
        return "other"
    holds = subprocess.run(["sbverify", "--cert", str(certificate), str(program)], capture_output=True)
    return "own" if holds.returncode == 0 else "altered"


# Parts of a PE file.

def pe_section(program, name):
    """Where a named section's data lies in a PE file: (offset, length)."""
    (pe,) = struct.unpack_from("<I", program, 0x3c)
    count, = struct.unpack_from("<H", program, pe + 6)
    optional, = struct.unpack_from("<H", program, pe + 20)
    for index in range(count):
        at = pe + 24 + optional + 40 * index
        if program[at:at + 8].rstrip(b"\0") == name.encode():
            virtual, _, raw, pointer = struct.unpack_from("<IIII", program, at + 8)
            return pointer, min(virtual, raw)
    raise RuntimeError(f"no section {name}")


def section_text(path, name):
    program = pathlib.Path(path).read_bytes()
    at, length = pe_section(program, name)
    return program[at:at + length].rstrip(b"\0").decode()


# The disk.

def partitions(disk):
    table = json.loads(_run("sfdisk", "-J", disk))["partitiontable"]
    size = table.get("sectorsize", 512)
    return [{"type": part["type"].upper(), "name": part.get("name", ""),
             "start": part["start"] * size, "size": part["size"] * size} for part in table["partitions"]]


def _esp(disk):
    for part in partitions(disk):
        if part["type"] == ESP_TYPE:
            return f"{disk}@@{part['start']}"
    raise RuntimeError(f"{disk} has no boot partition")


def boot_files(disk):
    """The paths of every file on the boot partition, as /EFI/Linux/name.efi."""
    listed = subprocess.run(["mdir", "-i", _esp(disk), "-/", "-b", "::/"], capture_output=True, env=MTOOLS)
    if listed.returncode != 0 and listed.stdout.strip() == b"":
        return []
    return sorted(line.removeprefix("::") for line in listed.stdout.decode().splitlines()
                  if line.startswith("::/") and not line.endswith("/"))


def read_boot_file(disk, path, target):
    _run("mcopy", "-n", "-o", "-i", _esp(disk), f"::{path}", target, env=MTOOLS)


def write_boot_file(disk, source, path):
    """Puts a file on the boot partition, making its folders, in place of any file there."""
    where = _esp(disk)
    parts = path.strip("/").split("/")
    for depth in range(1, len(parts)):
        subprocess.run(["mmd", "-D", "s", "-i", where, "::/" + "/".join(parts[:depth])], capture_output=True, env=MTOOLS)
    _run("mcopy", "-o", "-i", where, source, f"::{path}", env=MTOOLS)


def disk_header(disk, label="data"):
    """The LUKS2 header of the partition with this label, as cryptsetup reads it from a copy of
    the partition's first 16 MiB. Nothing when the disk has no such partition yet."""
    part = next((part for part in partitions(disk) if part["name"] == label), None)
    if part is None:
        return None
    with tempfile.TemporaryDirectory() as scratch:
        head = pathlib.Path(scratch) / "head"
        with open(disk, "rb") as whole:
            whole.seek(part["start"])
            head.write_bytes(whole.read(min(part["size"], 16 * 1024 * 1024)))
        return json.loads(_run("cryptsetup", "luksDump", "--dump-json-metadata", head))
