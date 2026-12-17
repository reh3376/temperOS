"""The machine: one function starts it, and says how the run ended.

What reaches the image under test is what a boot is given here and nothing else: disks in their
boot order, a firmware key store, a TPM and power (ADR-066, L10). The bench offers the same.
Power includes the power button: an image that stays up, as the core image does, is ended by one
press of it, and the image powers itself off as it would on a bench.

How a run ended is taken from the machine's own event, never from the exit code of the program
that emulates it: with `-no-reboot` QEMU ends with 0 after a reset or a kernel crash exactly as
after a power-off.
"""

import dataclasses
import enum
import json
import os
import pathlib
import select
import socket
import subprocess
import time
import typing

from . import names

FIRMWARE_CODE = names.UBUNTU["FIRMWARE_CODE"]
CANDIDATE_SLOT = "Pci(0x10,0x0)"
SECOND_SLOT = "Pci(0x11,0x0)"


class Ending(enum.Enum):
    POWER_OFF = "the machine powered off"
    RESET = "the machine reset"
    LIMIT = "the time limit was reached"
    DRIVER = "the driver failed"


@dataclasses.dataclass(frozen=True)
class Boot:
    """What a boot is given. The first disk is the candidate; a second one stands behind it in the
    firmware's boot order. With `may_reset` the machine may restart itself and the run goes on
    until it powers off; without it a reset ends the run. With `button`, the host presses the
    machine's power button once, when the console first holds that text."""
    disks: tuple
    keystore: pathlib.Path
    tpm: pathlib.Path
    limit: float
    may_reset: bool = False
    button: str = ""


@dataclasses.dataclass(frozen=True)
class Run:
    """What a boot gives back. `pressed` is how many seconds into the run the host pressed the
    power button, or nothing when it did not."""
    ending: Ending
    console: bytes
    seconds: float
    resets: int
    detail: str
    pressed: typing.Optional[float] = None


def has_kvm():
    return os.access("/dev/kvm", os.R_OK | os.W_OK)


def processors():
    """Processors given to one machine: four where the host has eight or more, else two."""
    return 4 if (os.cpu_count() or 1) >= 8 else 2


def new_tpm(folder):
    """An empty software TPM. A scenario owns its TPM's state and decides when it is new."""
    folder.mkdir(parents=True, exist_ok=True)
    subprocess.run(["swtpm_setup", "--tpm-state", str(folder), "--tpm2", "--pcr-banks", "sha256",
                    "--config", "/dev/null"], check=True, capture_output=True)


def command(boot, folder):
    # Emulated, one thread runs all of the machine's processors. With a thread for each, QEMU's
    # default, a sound image's kernel now and then crashed or stopped early in its boot while it
    # patched its own code, and the run reported a problem the image did not have (the model, 10).
    accel = ["-accel", "kvm", "-cpu", "host"] if has_kvm() else ["-accel", "tcg,thread=single", "-cpu", "max"]
    line = ["qemu-system-x86_64", "-machine", "q35,smm=on", *accel, "-smp", str(processors()), "-m", "2048",
            "-global", "driver=cfi.pflash01,property=secure,value=on",
            "-drive", f"if=pflash,format=raw,unit=0,readonly=on,file={FIRMWARE_CODE}",
            "-drive", f"if=pflash,format=raw,unit=1,file={boot.keystore}"]
    for index, disk in enumerate(boot.disks):
        line += ["-drive", f"if=none,id=d{index},format=raw,file={disk}",
                 "-device", f"virtio-blk-pci,drive=d{index},bootindex={index + 1},addr={0x10 + index:#x}"]
    line += ["-object", "rng-random,filename=/dev/urandom,id=rng0", "-device", "virtio-rng-pci,rng=rng0",
             "-chardev", f"socket,id=chrtpm,path={folder}/tpm.sock",
             "-tpmdev", "emulator,id=tpm0,chardev=chrtpm", "-device", "tpm-tis,tpmdev=tpm0",
             "-nic", "none", "-display", "none", "-serial", f"file:{folder}/console",
             "-qmp", f"unix:{folder}/qmp.sock,server=on,wait=on"]
    if not boot.may_reset:
        line.append("-no-reboot")
    return line


def shutdown(reason):
    """The ending that the reason in the machine's own shutdown event stands for. Only the guest
    powering itself off is a power-off: a reset, a crash and a shutdown from outside are not."""
    if reason == "guest-shutdown":
        return Ending.POWER_OFF, reason
    if reason.startswith("guest-"):
        return Ending.RESET, reason
    return Ending.DRIVER, f"shut down from outside: {reason}"


def _wait_for(path, child, seconds):
    """Waits for a socket a helper makes. False when the helper died or the time ran out."""
    deadline = time.monotonic() + seconds
    while time.monotonic() < deadline:
        if os.path.exists(path):
            return True
        if child.poll() is not None:
            return False
        time.sleep(0.05)
    return False


def _stop(child):
    if child.poll() is None:
        child.terminate()
        try:
            child.wait(10)
        except subprocess.TimeoutExpired:
            child.kill()
            child.wait()


def start(boot, folder):
    """Boots once and returns the run. Every helper is a child process, and the death of one ends
    the run as a failure of the driver."""
    folder = pathlib.Path(folder)
    if len(boot.disks) not in (1, 2) or len(str(folder)) > 80:
        raise ValueError("a boot has one or two disks, and its folder's path is short enough for a socket")
    folder.mkdir(parents=True, exist_ok=True)
    for stale in ("tpm.sock", "qmp.sock", "console"):
        (folder / stale).unlink(missing_ok=True)
    began = time.monotonic()

    def run(ending, resets, detail, pressed=None):
        console = folder / "console"
        return Run(ending, console.read_bytes() if console.exists() else b"", time.monotonic() - began, resets, detail, pressed)

    with open(folder / "tpm.log", "wb") as tpm_log, open(folder / "qemu.log", "wb") as qemu_log:
        tpm = subprocess.Popen(["swtpm", "socket", "--tpm2", "--tpmstate", f"dir={boot.tpm}",
                                "--ctrl", f"type=unixio,path={folder}/tpm.sock"],
                               stdout=tpm_log, stderr=subprocess.STDOUT)
        try:
            if not _wait_for(folder / "tpm.sock", tpm, 20):
                return run(Ending.DRIVER, 0, "the software TPM did not start")
            qemu = subprocess.Popen(command(boot, folder), stdout=qemu_log, stderr=subprocess.STDOUT)
            try:
                return run(*_watch(boot, folder, qemu, tpm, began))
            finally:
                _stop(qemu)
        finally:
            _stop(tpm)


# The two things the host ever asks of the machine: to hear its events, and one press of its power
# button. The button is what a person at a bench has, and the machine answers it by itself.
LISTEN = b'{"execute":"qmp_capabilities"}\n'
PRESS = b'{"execute":"system_powerdown"}\n'


def button_is_due(boot, console, pressed):
    """True when the boot is given a press of the power button, it was not pressed yet, and the
    console holds the text it waits for."""
    if not boot.button or pressed is not None or not console.exists():
        return False
    return boot.button.encode() in console.read_bytes()


def _watch(boot, folder, qemu, tpm, began):
    """Reads the machine's events until it shuts down, a helper dies or the limit is reached."""
    if not _wait_for(folder / "qmp.sock", qemu, 20):
        return Ending.DRIVER, 0, "the machine did not start", None
    control = socket.socket(socket.AF_UNIX)
    control.connect(str(folder / "qmp.sock"))
    resets, pending, pressed = 0, b"", None
    try:
        control.sendall(LISTEN)
        while True:
            left = began + boot.limit - time.monotonic()
            if left <= 0:
                return Ending.LIMIT, resets, f"no power-off within {boot.limit:.0f} s", pressed
            if tpm.poll() is not None:
                return Ending.DRIVER, resets, "the software TPM died", pressed
            if button_is_due(boot, folder / "console", pressed):
                control.sendall(PRESS)
                pressed = round(time.monotonic() - began, 1)
            readable, _, _ = select.select([control], [], [], min(left, 1.0))
            if not readable:
                if qemu.poll() is not None:
                    return Ending.DRIVER, resets, f"the machine's program ended with {qemu.returncode} and no event", pressed
                continue
            data = control.recv(65536)
            if not data:
                return Ending.DRIVER, resets, "the machine's control socket closed with no shutdown event", pressed
            pending += data
            *whole, pending = pending.split(b"\n")
            for line in whole:
                message = json.loads(line) if line.strip() else {}
                event, said = message.get("event"), message.get("data", {})
                if event == "RESET" and said.get("guest"):
                    resets += 1
                elif event == "SHUTDOWN":
                    ending, detail = shutdown(said.get("reason", "unknown"))
                    return ending, resets, detail, pressed
    except (OSError, ValueError) as error:
        return Ending.DRIVER, resets, f"the machine's control socket failed: {error}", pressed
    finally:
        control.close()
