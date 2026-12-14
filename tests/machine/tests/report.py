"""The reader of the console. Everything on a console is written by the machine being judged."""

import unittest

from tm import report


class Report(unittest.TestCase):
    def test_a_fact_line_is_read(self):
        console = report.read(b"[    1.5] boot\r\nREPORT v=1 role=candidate phase=facts secureboot=1 taint=\r\nbye\n")
        self.assertEqual(console.facts, ({"role": "candidate", "phase": "facts", "secureboot": "1", "taint": ""},))
        self.assertEqual(console.malformed, ())
        self.assertEqual(console.where(role="candidate", secureboot="1"), [console.facts[0]])
        self.assertEqual(console.where(role="witness"), [])

    def test_the_marker_may_stand_after_what_systemd_writes_before_it(self):
        raw = b"\x1b[!p\x1b]104\x1b\\\x1b[0m\x1b[?7h\x1b]3008;start=1;type=boot\x1b\\REPORT v=1 role=standin phase=step step=end:v3-kept\r\n"
        self.assertEqual(report.read(raw).facts, ({"role": "standin", "phase": "step", "step": "end:v3-kept"},))

    def test_a_line_that_is_not_a_fact_line_is_kept_as_malformed(self):
        for line in ("REPORT v=1",                               # nothing said
                     "REPORT v=1 ",
                     "REPORT v=1 role=candidate role=witness",   # one key twice
                     "REPORT v=1 role=candidate text=two words",  # a value holds no space
                     "REPORT v=1 role=candidate  phase=facts",   # two spaces
                     "REPORT v=1 Role=candidate",                # a key is written small
                     "REPORT v=1 =candidate",
                     "REPORT v=1role=candidate",
                     "REPORT v=10 role=candidate",               # another version is not version 1
                     "REPORT v=1.1 role=candidate"):
            console = report.read(line.encode() + b"\n")
            self.assertEqual((len(console.facts), len(console.malformed)), (0, 1), line)

    def test_a_line_without_the_marker_is_no_fact(self):
        console = report.read(b"role=candidate phase=facts secureboot=1\nREPORT v=2 role=candidate\nREPORT role=candidate\n")
        self.assertEqual((console.facts, console.malformed), ((), ()))

    def test_bytes_that_are_not_text_do_not_stop_the_reader(self):
        console = report.read(b"\xff\xfe\x00junk\nREPORT v=1 role=witness phase=end end=poweroff\n")
        self.assertEqual(console.facts, ({"role": "witness", "phase": "end", "end": "poweroff"},))

    def test_what_the_firmware_said_is_found_by_pattern(self):
        console = report.read(b'BdsDxe: failed to load Boot0002 "UEFI Misc Device" from PciRoot(0x0)/Pci(0x10,0x0): Access Denied\r\n')
        self.assertEqual(len(console.said(r"failed to load .*Pci\(0x10,0x0\): Access Denied")), 1)
        self.assertEqual(console.said("Not Found"), [])
