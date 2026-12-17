"""The driver of the machine: how a run's ending is told, and what a boot is given."""

import pathlib
import re
import socket
import tempfile
import threading
import time
import unittest
from unittest import mock

from tm import machine

BOOT = machine.Boot((pathlib.Path("/w/candidate.raw"), pathlib.Path("/w/witness.raw")), pathlib.Path("/w/vars.fd"),
                    pathlib.Path("/w/tpm"), 60)
OPTIONS = {"-machine", "-accel", "-cpu", "-smp", "-m", "-global", "-drive", "-device", "-object", "-chardev",
           "-tpmdev", "-nic", "-display", "-serial", "-qmp", "-no-reboot"}


def given(command, option):
    return [command[at + 1] for at, word in enumerate(command) if word == option]


class Running:
    """In place of a helper program that is still running."""
    returncode = None

    def poll(self):
        return None


def watched(boot, console, later=""):
    """Runs the driver's watch on a control socket served here, in place of a machine. The console
    holds `console`, and `later` is added to it a moment after the driver began to listen. The
    machine powers itself off when its power button is pressed, and does nothing else. Returns
    what the watch returned and every line the machine was sent."""
    with tempfile.TemporaryDirectory() as folder:
        folder = pathlib.Path(folder)
        (folder / "console").write_text(console)
        server = socket.socket(socket.AF_UNIX)
        server.bind(str(folder / "qmp.sock"))
        server.listen(1)
        sent = []

        def serve():
            control, _ = server.accept()
            with control:
                control.sendall(b'{"QMP": {"version": {}, "capabilities": []}}\n')
                pending = b""
                while data := control.recv(4096):
                    pending += data
                    *whole, pending = pending.split(b"\n")
                    for line in whole:
                        sent.append(line + b"\n")
                        if line + b"\n" == machine.LISTEN:
                            control.sendall(b'{"return": {}}\n')
                            if later:
                                time.sleep(0.2)
                                with open(folder / "console", "a") as more:
                                    more.write(later)
                        elif line + b"\n" == machine.PRESS:
                            control.sendall(b'{"return": {}}\n{"event": "SHUTDOWN", "data": {"guest": true, "reason": "guest-shutdown"}}\n')

        thread = threading.Thread(target=serve, daemon=True)
        thread.start()
        try:
            return machine._watch(boot, folder, Running(), Running(), time.monotonic()), sent
        finally:
            server.close()
            thread.join(5)


class Machine(unittest.TestCase):
    def test_only_the_guest_powering_itself_off_is_a_power_off(self):
        self.assertEqual(machine.shutdown("guest-shutdown")[0], machine.Ending.POWER_OFF)
        for reason in ("guest-reset", "guest-panic"):
            self.assertEqual(machine.shutdown(reason)[0], machine.Ending.RESET, reason)
        for reason in ("host-qmp-quit", "host-qmp-system-reset", "host-signal", "host-ui", "host-error",
                       "shutdown-request", "subsystem-reset", "unknown", ""):
            self.assertEqual(machine.shutdown(reason)[0], machine.Ending.DRIVER, reason)

    def test_a_boot_is_given_disks_a_key_store_a_tpm_and_nothing_else(self):
        command = machine.command(BOOT, pathlib.Path("/w/run"))
        self.assertEqual({word for word in command if word.startswith("-")} - OPTIONS, set())
        # Two firmware flash parts and the disks: no other drive, and no file from the host.
        drives = given(command, "-drive")
        self.assertEqual(len(drives), 4)
        self.assertIn(f"file={machine.FIRMWARE_CODE}", drives[0])
        self.assertIn("readonly=on", drives[0])
        self.assertTrue(drives[1].endswith("file=/w/vars.fd"))
        self.assertTrue(drives[2].endswith("file=/w/candidate.raw") and drives[3].endswith("file=/w/witness.raw"))
        self.assertEqual([device.split(",")[0] for device in given(command, "-device")],
                         ["virtio-blk-pci", "virtio-blk-pci", "virtio-rng-pci", "tpm-tis"])
        self.assertEqual(given(command, "-nic"), ["none"])
        self.assertEqual(given(command, "-serial"), ["file:/w/run/console"])
        for word in command:
            for channel in ("smbios", "fw_cfg", "kernel", "append", "initrd", "virtfs", "hostfwd", "guestfwd"):
                self.assertNotIn(channel, word)

    def test_the_candidate_is_first_in_the_boot_order_and_at_the_slot_the_checks_name(self):
        devices = given(machine.command(BOOT, pathlib.Path("/w/run")), "-device")
        self.assertEqual(devices[0], "virtio-blk-pci,drive=d0,bootindex=1,addr=0x10")
        self.assertEqual(devices[1], "virtio-blk-pci,drive=d1,bootindex=2,addr=0x11")
        self.assertEqual((machine.CANDIDATE_SLOT, machine.SECOND_SLOT), ("Pci(0x10,0x0)", "Pci(0x11,0x0)"))

    def test_secure_boot_firmware_is_what_is_started(self):
        command = machine.command(BOOT, pathlib.Path("/w/run"))
        self.assertIn("secboot", machine.FIRMWARE_CODE)
        self.assertEqual(given(command, "-machine"), ["q35,smm=on"])
        self.assertEqual(given(command, "-global"), ["driver=cfi.pflash01,property=secure,value=on"])

    def test_an_emulated_machine_runs_its_processors_on_one_thread(self):
        for kvm, accel, cpu in ((False, "tcg,thread=single", "max"), (True, "kvm", "host")):
            with mock.patch.object(machine, "has_kvm", return_value=kvm):
                command = machine.command(BOOT, pathlib.Path("/w/run"))
            self.assertEqual((given(command, "-accel"), given(command, "-cpu")), ([accel], [cpu]))
            # The image sees the same number of processors either way.
            self.assertEqual(given(command, "-smp"), [str(machine.processors())])

    def test_a_reset_ends_the_run_unless_the_scenario_allows_it(self):
        self.assertIn("-no-reboot", machine.command(BOOT, pathlib.Path("/w/run")))
        again = machine.Boot(BOOT.disks[:1], BOOT.keystore, BOOT.tpm, 60, may_reset=True)
        self.assertNotIn("-no-reboot", machine.command(again, pathlib.Path("/w/run")))

    def test_the_power_button_is_pressed_once_when_the_console_first_holds_the_text(self):
        pressing = machine.Boot(BOOT.disks[:1], BOOT.keystore, BOOT.tpm, 30, button="phase=keys")
        # The text comes after the driver began to listen: the button is pressed then, and once,
        # though the console holds the text on every later look. The machine's own power-off ends the run.
        (ending, resets, detail, pressed), sent = watched(pressing, "the firmware starts\n", later="REPORT v=1 role=core phase=keys ids=none\n")
        self.assertEqual((ending, resets, detail), (machine.Ending.POWER_OFF, 0, "guest-shutdown"))
        self.assertEqual(sent, [machine.LISTEN, machine.PRESS])
        self.assertGreater(pressed, 0)
        # A console that never holds the text: no press, and the run ends at its limit.
        waiting = machine.Boot(BOOT.disks[:1], BOOT.keystore, BOOT.tpm, 1.5, button="phase=keys")
        (ending, _, _, pressed), sent = watched(waiting, "REPORT v=1 role=core phase=facts\n")
        self.assertEqual((ending, pressed, sent), (machine.Ending.LIMIT, None, [machine.LISTEN]))
        # A boot that is given no press gets none, whatever its console says.
        plain = machine.Boot(BOOT.disks[:1], BOOT.keystore, BOOT.tpm, 1.5)
        (ending, _, _, pressed), sent = watched(plain, "REPORT v=1 role=core phase=keys\n")
        self.assertEqual((ending, pressed, sent), (machine.Ending.LIMIT, None, [machine.LISTEN]))

    def test_the_host_asks_two_things_of_the_machine_and_no_other(self):
        # To hear its events, and one press of its power button, which a person at a bench has too.
        # The machine is never told to quit, reset, stop or change anything.
        self.assertEqual((machine.LISTEN, machine.PRESS), (b'{"execute":"qmp_capabilities"}\n', b'{"execute":"system_powerdown"}\n'))
        source = pathlib.Path(machine.__file__).read_text()
        self.assertEqual(re.findall(r"\.sendall\((\w+)\)", source), ["LISTEN", "PRESS"])
        self.assertEqual(source.count("sendall"), 2)
        self.assertEqual(source.count('"execute"'), 2)
        with tempfile.TemporaryDirectory() as folder:
            console = pathlib.Path(folder) / "console"
            boot = machine.Boot(BOOT.disks[:1], BOOT.keystore, BOOT.tpm, 60, button="phase=keys")
            self.assertFalse(machine.button_is_due(boot, console, None))
            console.write_text("REPORT v=1 role=core phase=facts\n")
            self.assertFalse(machine.button_is_due(boot, console, None))
            console.write_text("REPORT v=1 role=core phase=facts\nREPORT v=1 role=core phase=keys\n")
            self.assertTrue(machine.button_is_due(boot, console, None))
            self.assertFalse(machine.button_is_due(boot, console, 12.5))
            self.assertFalse(machine.button_is_due(BOOT, console, None))

    def test_a_boot_with_no_disk_or_three_is_refused(self):
        for disks in ((), BOOT.disks + BOOT.disks[:1]):
            with self.assertRaises(ValueError):
                machine.start(machine.Boot(disks, BOOT.keystore, BOOT.tpm, 60), pathlib.Path("/nonexistent/run"))
