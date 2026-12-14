"""The console of the machine under test, read from outside.

An image under test says what it sees in fact lines on its serial console:

    REPORT v=1 key=value key=value ...

The marker may stand anywhere in a line, because systemd writes terminal control sequences before
it. A value holds no space. The format carries its version, because others will store it
(ADR-066). Everything on a console is written by the machine being judged, so nothing here trusts
it: a line that does not read as a fact line is kept as malformed, and the judge counts it as a
problem.
"""

import dataclasses
import re

MARK = "REPORT v=1"
CONTROL = re.compile(r"\x1b\[[0-9;?=<>]*[A-Za-z]|\x1b[()][A-Za-z0-9]|\x1b[=>78]|\r")
PAIR = re.compile(r"([a-z][a-z0-9_.-]*)=(\S*)")


def lines(raw):
    """A console's bytes as lines of text, without terminal control sequences."""
    return CONTROL.sub("", raw.decode("utf-8", errors="replace")).split("\n")


@dataclasses.dataclass(frozen=True)
class Console:
    """What a console said: every line, the fact lines as dictionaries, and the fact lines that
    could not be read."""
    lines: tuple
    facts: tuple
    malformed: tuple

    def where(self, **wanted):
        """The facts that hold every key given, with that value."""
        return [fact for fact in self.facts if all(fact.get(key) == value for key, value in wanted.items())]

    def said(self, pattern):
        """The lines the pattern is found in."""
        return [line for line in self.lines if re.search(pattern, line)]


def read(raw):
    text = lines(raw)
    facts, malformed = [], []
    for line in text:
        at = line.find(MARK)
        if at < 0:
            continue
        words = line[at + len(MARK):].rstrip().split(" ")
        fact = {}
        sound = len(words) > 1 and words[0] == ""
        for word in words[1:]:
            pair = PAIR.fullmatch(word)
            if pair is None or pair.group(1) in fact:
                sound = False
                break
            fact[pair.group(1)] = pair.group(2)
        if sound:
            facts.append(fact)
        else:
            malformed.append(line)
    return Console(tuple(text), tuple(facts), tuple(malformed))
