"""The build stage: makes everything a boot needs, then deletes the private keys.

It runs in a container that has the network and the one capability mkosi needs. The boot stage
runs in another, with neither, and with no key: what a rotation boots was signed here, ahead
(ADR-066, "Where it runs" and "Keys").

Two stand-ins are built, and neither is temperOS. The third image is.

- The small images are Ubuntu's two kernels with busybox and `small/init`. They carry criteria 1
  and 2: booting under our own key, refusals, and module signatures.
- The full stand-in is built with mkosi from `standin/`: systemd, systemd-boot, a unified kernel
  image and a data partition bound to the TPM. It carries criteria 3 and 4.
- The core image is built from the repository's `os/core/` with upstream's mkosi at the commit
  of `workshop.pin`, as that folder's README says, and signed here with the run's key.
"""

import base64
import datetime
import hashlib
import json
import pathlib
import shutil
import struct
import subprocess
import sys
import time
import uuid

from . import artefacts, names, pins, sign
from .work import Work

GUEST = pathlib.Path("/opt/guest/x")
SMALL_COMMAND_LINE = "console=ttyS0,115200 panic=5 quiet"
MODULE_MAGIC = b"~Module signature appended~\n"
OS_NAME = b"Test machine stand-in"


def noted(problem, output):
    """A problem, with one more line when apt's output shows that the archive did not answer."""
    note = pins.unanswered(output)
    return f"{problem}\n{note}" if note else problem


def run(*command, cwd=None, log=None):
    """Runs a tool and stops the build when it fails. With `log`, its output is kept there."""
    done = subprocess.run([str(word) for word in command], cwd=cwd, stdout=subprocess.PIPE,
                          stderr=subprocess.STDOUT, text=True, errors="replace")
    if log is not None:
        pathlib.Path(log).write_text(done.stdout)
    if done.returncode != 0:
        tail = "\n".join(done.stdout.splitlines()[-30:])
        raise RuntimeError(noted(f"{command[0]} ended with {done.returncode}:\n{tail}", done.stdout))
    return done.stdout


def say(text):
    print(text, flush=True)


# Keys.

def make_key(work, name):
    """A throwaway signing key, good for two days. The private half stays in the keys folder."""
    run("openssl", "req", "-new", "-x509", "-newkey", "rsa:2048", "-sha256", "-nodes", "-days", "2",
        "-subj", f"/CN=test machine {name} key (throwaway)/",
        "-keyout", work.keys / f"{name}.key", "-out", work.public / f"{name}.crt")
    (work.public / f"{name}.der").write_bytes(artefacts.der(work.public / f"{name}.crt"))


def private_marks(work):
    """Byte strings that would show a private key in a file: the PEM marker, and for each key a
    line of its PEM text and a run of the bytes that text encodes."""
    marks = [b"PRIVATE KEY-----"]
    for key in sorted(work.keys.glob("*.key")):
        body = [line for line in key.read_text().splitlines() if line and not line.startswith("-----")]
        marks.append(body[len(body) // 2].encode())
        raw = base64.b64decode("".join(body))
        marks.append(raw[-96:-32])
    return marks


def files_holding(root, marks):
    """Every file under the folder that holds one of the byte strings."""
    found = []
    longest = max(len(mark) for mark in marks)
    for path in sorted(root.rglob("*")):
        if not path.is_file() or path.is_symlink():
            continue
        with open(path, "rb") as data:
            tail = b""
            while chunk := data.read(32 * 1024 * 1024):
                window = tail + chunk
                if any(mark in window for mark in marks):
                    found.append(path)
                    break
                tail = window[-longest:]
    return found


# Small pieces shared by both stand-ins.

def unified_image(target, kernel, initrd, uname, command_line, os_release):
    """An unsigned unified kernel image. Signing is `sign.boot_file`'s."""
    run("ukify", "build", f"--linux={kernel}", f"--initrd={initrd}", f"--uname={uname}",
        f"--cmdline={command_line}", f"--os-release=@{os_release}",
        f"--stub={GUEST / names.UBUNTU['GUEST_STUB']}", "--efi-arch=x64", f"--output={target}")


def boot_disk(target, tree, megabytes=160):
    """A disk that holds one boot partition with the tree's files."""
    definitions = target.parent / f"{target.stem}.repart"
    definitions.mkdir(exist_ok=True)
    (definitions / "10-esp.conf").write_text(
        f"[Partition]\nType=esp\nFormat=vfat\nCopyFiles={tree}:/\nSizeMinBytes={megabytes}M\n")
    target.unlink(missing_ok=True)
    run("systemd-repart", "--empty=create", "--size=auto", "--offline=yes", "--architecture=x86-64",
        f"--definitions={definitions}", target)


# The small images.

def kernels():
    """The two kernels unpacked in the workshop: {"generic": "7.0.0-48-generic", "realtime": ...}."""
    found = {path.name.rsplit("-", 1)[1]: path.name.removeprefix("vmlinuz-")
             for path in (GUEST / "boot").glob("vmlinuz-*")}
    if set(found) != {"generic", "realtime"}:
        raise RuntimeError(f"the workshop holds these kernels, not one generic and one real-time: {found}")
    return found


def small_modules(work, flavour, version):
    """One module of Ubuntu's own, four ways: as shipped, with its signature cut off, signed with
    our key, and signed with another."""
    folder = work.small / f"modules-{flavour}"
    folder.mkdir(parents=True)
    packed = GUEST / "usr/lib/modules" / version / names.UBUNTU["GUEST_MODULE"]
    run("zstd", "-q", "-d", packed, "-o", folder / "shipped.ko")
    shipped = (folder / "shipped.ko").read_bytes()
    if not shipped.endswith(MODULE_MAGIC):
        raise RuntimeError(f"{packed} carries no signature to cut off")
    (length,) = struct.unpack(">I", shipped[-len(MODULE_MAGIC) - 4:-len(MODULE_MAGIC)])
    (folder / "unsigned.ko").write_bytes(shipped[:-len(MODULE_MAGIC) - 12 - length])
    for name in ("own", "other"):
        sign.module(folder / "unsigned.ko", folder / f"{name}.ko", work.keys / f"{name}.key", work.public / f"{name}.der")
    return folder


def small_initrd(work, flavour, modules):
    tree = work.small / f"initrd-{flavour}"
    for folder in ("bin", "proc", "sys", "dev", "tmp", "mods"):
        (tree / folder).mkdir(parents=True)
    shutil.copy(GUEST / names.UBUNTU["GUEST_SHELL"], tree / "bin/busybox")
    shutil.copy(names.HOME / "small/init", tree / "init")
    (tree / "init").chmod(0o755)
    for module in modules.glob("*.ko"):
        shutil.copy(module, tree / "mods" / module.name)
    target = work.small / f"initrd-{flavour}.cpio.zst"
    subprocess.run("find . | cpio -o -H newc --quiet | zstd -q -3 -o " + str(target), shell=True, cwd=tree, check=True)
    return target


def small_images(work):
    """The small disks, one for each way an image can be signed, and the witness."""
    work.small.mkdir()
    found = kernels()
    os_release = work.small / "os-release"
    os_release.write_text(f'ID=testmachine\nNAME="{OS_NAME.decode()}"\nVERSION_ID=1\n')
    initrds = {flavour: small_initrd(work, flavour, small_modules(work, flavour, version))
               for flavour, version in found.items()}
    own = (work.keys / "own.key", work.public / "own.crt")
    other = (work.keys / "other.key", work.public / "other.crt")

    def image(name, flavour, role, key):
        raw = work.small / f"{name}.unsigned.efi"
        unified_image(raw, GUEST / "boot" / f"vmlinuz-{found[flavour]}", initrds[flavour], found[flavour],
                      f"{SMALL_COMMAND_LINE} tm.name={name} tm.role={role}", os_release)
        target = work.small / f"{name}.efi"
        if key is None:
            shutil.copyfile(raw, target)
        else:
            sign.boot_file(raw, target, *key)
        raw.unlink()
        return target

    def disk(name, files):
        tree = work.small / f"{name}.tree"
        for path, source in files.items():
            (tree / path).parent.mkdir(parents=True, exist_ok=True)
            if isinstance(source, str):
                (tree / path).write_text(source)
            else:
                shutil.copyfile(source, tree / path)
        tree.mkdir(exist_ok=True)
        boot_disk(work.small / f"{name}.raw", tree)
        shutil.rmtree(tree)

    first = "EFI/BOOT/BOOTX64.EFI"
    disk("generic-own", {first: image("generic-own", "generic", "candidate", own)})
    disk("realtime-own", {first: image("realtime-own", "realtime", "candidate", own)})
    disk("witness", {first: image("witness", "generic", "witness", own)})
    disk("generic-reset", {first: image("generic-reset", "generic", "reset", own)})
    disk("generic-other", {first: image("generic-other", "generic", "candidate", other)})
    disk("generic-unsigned", {first: image("generic-unsigned", "generic", "candidate", None)})

    # Signed with our key, then changed: one letter of the name in its os-release section.
    altered = image("generic-altered", "generic", "candidate", own)
    program = bytearray(altered.read_bytes())
    at, length = artefacts.pe_section(program, ".osrel")
    letter = program.index(OS_NAME, at, at + length)
    program[letter] ^= 0x20
    altered.write_bytes(program)
    disk("generic-altered", {first: altered})

    # Our own signed loader, and behind it a kernel image signed with another key.
    loader = work.small / "loader.efi"
    sign.boot_file(GUEST / names.UBUNTU["GUEST_LOADER"], loader, *own)
    disk("chain-other", {first: loader, "EFI/Linux/chain-other.efi": image("chain-other", "generic", "candidate", other),
                         "loader/loader.conf": "timeout 0\n"})
    disk("empty", {})

    wanted = {"generic-own": "own", "realtime-own": "own", "witness": "own", "generic-reset": "own",
              "generic-other": "other", "generic-unsigned": "unsigned", "generic-altered": "altered",
              "chain-other": "other", "loader": "own"}
    for name, word in wanted.items():
        is_signed = artefacts.signer(work.small / f"{name}.efi", work.public / "own.crt")
        if is_signed != word:
            raise RuntimeError(f"{name}.efi reads as {is_signed}, and was built to be {word}")
    say(f"small images: {len(list(work.small.glob('*.raw')))} disks, kernels {found['generic']} and {found['realtime']}")


# The key stores.

def key_stores(work):
    work.stores.mkdir()
    owner = work.owner()
    own, second, third = (work.public / f"{name}.crt" for name in ("own", "second", "third"))
    artefacts.build_store(work.stores / "own.fd", owner, own, own, own)
    artefacts.empty_store(work.stores / "setup.fd")
    artefacts.build_store(work.stores / "mok.fd", owner, own, own, own, mok=third)
    artefacts.build_store(work.stores / "rotated.fd", owner, own, own, second)
    wanted = artefacts.list_hash((work.public / "own.der").read_bytes(), owner)
    held = {variable["name"]: variable["sha256"] for variable in artefacts.read_store(work.stores / "own.fd")}
    if not all(held.get(name) == wanted for name in ("PK", "KEK", "db")):
        raise RuntimeError("the key store built does not hold what the host computes for our certificate")
    say("key stores: own, setup (empty), mok (own and one more key in MokListRT), rotated (a second key in db)")


# The full stand-in.

def mkosi(definition, binding, log):
    """Builds the stand-in's disk with one of the two bindings of its data partition."""
    packages = [f"--package={name}" for name in names.UBUNTU["STANDIN_PACKAGES"].split()]
    began = time.monotonic()
    text = run("mkosi", "--force", f"--distribution={names.UBUNTU['MKOSI_DISTRIBUTION']}",
               f"--release={names.UBUNTU['MKOSI_RELEASE']}", *packages,
               f"--extra-tree=bindings/{binding}", "build", cwd=definition, log=log)
    say(f"mkosi built the stand-in ({binding}) in {time.monotonic() - began:.0f} s")
    return text


def snapshot_sources(definition, snapshot):
    """Gives a definition its apt sources: the snapshot and nothing else."""
    # mkosi reads its apt sources under this one name. Under any other it adds Ubuntu's live archive.
    sources = definition / "mkosi.sandbox/etc/apt/sources.list.d/mkosi.sources"
    sources.parent.mkdir(parents=True, exist_ok=True)
    sources.write_text(f"Types: deb\nURIs: {names.archive_url(snapshot)}\nSuites: {names.UBUNTU['ARCHIVE_SUITES']}\n"
                       f"Components: {names.UBUNTU['ARCHIVE_COMPONENTS']}\nSigned-By: {names.UBUNTU['ARCHIVE_KEYRING']}\n")


def sign_boot_partition(disk, key, certificate, scratch):
    """Signs every EFI program under /EFI on a disk's boot partition, in place. Returns them:
    {path: the signed file}."""
    signed = {}
    for path in artefacts.boot_files(disk):
        if not (path.upper().startswith("/EFI/") and path.lower().endswith(".efi")):
            continue
        plain = scratch / ("plain" + path.replace("/", "_"))
        target = scratch / ("signed" + path.replace("/", "_"))
        artefacts.read_boot_file(disk, path, plain)
        sign.boot_file(plain, target, key, certificate)
        artefacts.write_boot_file(disk, target, path)
        plain.unlink()
        signed[path] = target
    if len(signed) < 3:
        raise RuntimeError(f"{disk}: only {sorted(signed)} to sign on the boot partition")
    return signed


def standin(work):
    snapshot = names.PINS["snapshot"]
    work.standin.mkdir()
    definition = work.standin / "def"
    # The links under multi-user.target.wants are what enables the stand-in's units: keep them links.
    shutil.copytree(names.HOME / "standin", definition, symlinks=True)
    snapshot_sources(definition, snapshot)
    own = (work.keys / "own.key", work.public / "own.crt")
    second = (work.keys / "second.key", work.public / "second.crt")
    scratch = work.standin / "scratch"
    scratch.mkdir()
    out = definition / "out"

    log = mkosi(definition, "pcr7", work.standin / "mkosi-pcr7.log")
    manifest = (out / "standin_1.manifest").read_text()
    lists = {path.name for path in definition.glob("cache/*/lib/apt/lists/*")}
    problems = pins.image_problems(manifest, log, lists, snapshot)
    if problems:
        raise RuntimeError(noted("the stand-in is not held to the snapshot:\n" + "\n".join(problems), log))
    say(f"the stand-in is held to the snapshot of {snapshot}")

    # The updates: the same kernel and initrd under a new version, each with its own command line.
    first = out / "standin_1.efi"
    command_line, uname = artefacts.section_text(first, ".cmdline"), artefacts.section_text(first, ".uname")
    base_release = artefacts.section_text(first, ".osrel")
    updates = {"standin_2-crash": (2, "standin.boot=crash panic=5"),
               "standin_2-unhealthy": (2, "standin.health=fail"),
               "standin_3": (3, "")}
    files = {}
    for name, (version, more) in updates.items():
        release = scratch / f"{name}.os-release"
        lines = [line for line in base_release.splitlines() if not line.startswith("IMAGE_VERSION=")]
        release.write_text("\n".join(lines + [f"IMAGE_VERSION={version}"]) + "\n")
        plain = scratch / f"{name}.unsigned.efi"
        unified_image(plain, out / "standin_1.vmlinuz", out / "standin_1.initrd", uname,
                      f"{command_line} standin.version={version} {more}".strip(), release)
        files[name] = scratch / f"{name}.efi"
        sign.boot_file(plain, files[name], *own)
        plain.unlink()

    disk = work.standin / "pcr7.raw"
    run("cp", "--sparse=always", out / "standin_1.raw", disk)
    signed = sign_boot_partition(disk, *own, scratch)
    for name, path in files.items():
        artefacts.write_boot_file(disk, path, f"/standin/updates/{name}.efi")

    # What a rotation boots: every boot file again, signed with the second key, found by the
    # hash of the file it replaces. The boot stage holds no key.
    rotated = work.standin / "rotated"
    rotated.mkdir()
    for path in list(signed.values()) + list(files.values()):
        digest = hashlib.sha256(path.read_bytes()).hexdigest()
        sign.boot_file(path, rotated / f"{digest}.efi", *second)

    second_log = mkosi(definition, "default", work.standin / "mkosi-default.log")
    if json.loads((out / "standin_1.manifest").read_text())["packages"] != json.loads(manifest)["packages"]:
        raise RuntimeError("the second build of the stand-in holds other packages than the first")
    if "Get:" in second_log:
        raise RuntimeError("the second build of the stand-in fetched something")
    default = work.standin / "default.raw"
    run("cp", "--sparse=always", out / "standin_1.raw", default)
    sign_boot_partition(default, *own, scratch)

    for name in ("mkosi-pcr7.log", "mkosi-default.log"):
        shutil.copyfile(work.standin / name, work.out / name)
    shutil.rmtree(definition)
    shutil.rmtree(scratch)
    say(f"full stand-in: two disks, {len(updates)} updates, {len(list(rotated.iterdir()))} boot files signed ahead for the rotation")


# The core image.

CORE_VARIANTS = ("generic",)


def core_command(release, variant, snapshot, packages):
    """mkosi's command line for one variant of the core image, as os/core/README.md gives it. The
    name and the version are the definition's own, and every file's time is the snapshot's date,
    so the same inputs give the same image."""
    when = datetime.datetime.strptime(snapshot, "%Y%m%dT%H%M%SZ").replace(tzinfo=datetime.timezone.utc)
    return [names.mkosi(), "--force", f"--profile={variant}", f"--image-id={release['ID']}",
            f"--image-version={release['VERSION_ID']}", f"--source-date-epoch={int(when.timestamp())}",
            f"--package-cache-directory={packages}",
            # Not to build faster: every build starts from a new folder. With it mkosi keeps the
            # index files its apt read, and they are held to the snapshot below.
            "--incremental=yes", "--cache-directory=cache", "build"]


# What can be in the definition's folder and is never the definition: the folders a build in
# place leaves there, a developer's own settings, which mkosi reads when it finds them, and a file
# manager's notes. The definition's .dockerignore keeps the same names out of the workshop.
LEFT_BY_HAND = ("out", "pkgcache", "cache", "mkosi.local", "mkosi.local.conf")
LEFT_ANYWHERE = (".DS_Store",)


def not_the_definition(top):
    """For shutil.copytree: the names above. The first five are left out of the definition's own
    folder only, because a folder of that name deeper in it is the image's."""
    def aside(folder, entries):
        here = LEFT_BY_HAND if pathlib.Path(folder) == pathlib.Path(top) else ()
        return {entry for entry in entries if entry in here or entry in LEFT_ANYWHERE}
    return aside


def core(work):
    """Builds each variant of the core image from a copy of its definition, holds what went into
    it to the snapshot, and signs its boot files with the run's key."""
    snapshot = names.PINS["snapshot"]
    if not names.mkosi().exists():
        raise RuntimeError(f"the workshop holds no mkosi at the commit of workshop.pin: {names.mkosi()}")
    work.core.mkdir()
    scratch, packages = work.core / "scratch", work.core / "packages"
    scratch.mkdir()
    packages.mkdir()
    own = (work.keys / "own.key", work.public / "own.crt")
    release = names.assignments(names.core() / "mkosi.extra/usr/lib/os-release")
    name = f"{release['ID']}_{release['VERSION_ID']}"
    for variant in CORE_VARIANTS:
        definition = work.core / f"def-{variant}"
        shutil.copytree(names.core(), definition, symlinks=True, ignore=not_the_definition(names.core()))
        snapshot_sources(definition, snapshot)
        began = time.monotonic()
        log = run(*core_command(release, variant, snapshot, packages), cwd=definition,
                  log=work.core / f"mkosi-{variant}.log")
        say(f"mkosi built the core image ({variant}) in {time.monotonic() - began:.0f} s")
        out = definition / "out"
        lists = {path.name for path in definition.glob("cache/*/lib/apt/lists/*")}
        problems = pins.image_problems((out / f"{name}.manifest").read_text(), log, lists, snapshot,
                                       f"the core image ({variant})")
        if problems:
            raise RuntimeError(noted(f"the core image ({variant}) is not held to the snapshot:\n" + "\n".join(problems), log))
        disk = work.core / f"{variant}.raw"
        run("cp", "--sparse=always", out / f"{name}.raw", disk)
        sign_boot_partition(disk, *own, scratch)
        # What the build says of the image, for the judge: the dm-verity hash of its /usr.
        (work.core / f"{variant}.json").write_text(json.dumps(
            {"usrhash": (out / f"{name}.roothash").read_text().strip(), "id": release["ID"],
             "version": release["VERSION_ID"], "variant": variant}) + "\n")
        shutil.copyfile(work.core / f"mkosi-{variant}.log", work.out / f"mkosi-core-{variant}.log")
        shutil.rmtree(definition)
        say(f"the core image ({variant}) is held to the snapshot of {snapshot}, and its boot files are signed")
    shutil.rmtree(scratch)
    shutil.rmtree(packages)


def main(folder):
    work = Work(pathlib.Path(folder))
    began = time.monotonic()
    if any(work.root.iterdir()):
        say(f"PROBLEM {work.root} is not empty: every run starts from nothing")
        return 1
    for path in (work.keys, work.public, work.out):
        path.mkdir()
    (work.public / "owner").write_text(f"{uuid.uuid4()}\n")
    try:
        for name in ("own", "other", "second", "third"):
            make_key(work, name)
        (work.keys / "third.key").unlink()
        marks = private_marks(work)
        small_images(work)
        key_stores(work)
        standin(work)
        core(work)
    except (RuntimeError, subprocess.CalledProcessError, OSError) as error:
        say(f"PROBLEM the build stage failed: {error}")
        return 1
    finally:
        shutil.rmtree(work.keys, ignore_errors=True)
    # The private keys do not outlive this stage: nothing left in the work folder holds one.
    holding = files_holding(work.root, marks)
    if holding or work.keys.exists():
        say("PROBLEM a private test key outlived the build stage: " + ", ".join(str(path) for path in holding))
        return 1
    say(f"build stage done in {time.monotonic() - began:.0f} s; the private keys are deleted, and nothing left holds one")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1]))
