"""The driver of the machine: how a run's ending is told, and what a boot is given."""

import pathlib
import unittest
from unittest import mock

from tm import machine

BOOT = machine.Boot((pathlib.Path("/w/candidate.raw"), pathlib.Path("/w/witness.raw")), pathlib.Path("/w/vars.fd"),
                    pathlib.Path("/w/tpm"), 60)
OPTIONS = {"-machine", "-accel", "-cpu", "-smp", "-m", "-global", "-drive", "-device", "-object", "-chardev",
           "-tpmdev", "-nic", "-display", "-serial", "-qmp", "-no-reboot"}


def given(command, option):
    return [command[at + 1] for at, word in enumerate(command) if word == option]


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

    def test_a_boot_with_no_disk_or_three_is_refused(self):
        for disks in ((), BOOT.disks + BOOT.disks[:1]):
            with self.assertRaises(ValueError):
                machine.start(machine.Boot(disks, BOOT.keystore, BOOT.tpm, 60), pathlib.Path("/nonexistent/run"))
