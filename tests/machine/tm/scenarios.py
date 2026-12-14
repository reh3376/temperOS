"""The scenarios: each is one run of the machine, and owns its disk copy, its key store copy and
its TPM (ADR-066). What a scenario is given is all here; what is required of it is in `checks.py`.
"""

import dataclasses


@dataclasses.dataclass(frozen=True)
class Scenario:
    """`disk` is a small disk's name, or `standin:pcr7` or `standin:default`. `store` is the key
    store the machine starts with. `word` is what the host writes to the stand-in's scenario file
    on the boot partition before the boot. A scenario with `after` carries on from another one's
    disk, on that one's TPM (`tpm="kept"`) or on a new one; with `rotate` the boot files are
    replaced by the ones signed ahead with the second key."""
    name: str
    disk: str
    store: str
    witness: bool = False
    word: str = ""
    after: str = ""
    tpm: str = "new"
    rotate: bool = False
    may_reset: bool = False
    limit: float = 180


def full(name, word, **more):
    return Scenario(name, more.pop("disk", "standin:pcr7"), more.pop("store", "own"), word=word, limit=900, **more)


SCENARIOS = (
    # The small images: criteria 1 and 2.
    Scenario("own-generic", "generic-own", "own"),
    Scenario("own-realtime", "realtime-own", "own"),
    Scenario("reset", "generic-reset", "own"),
    Scenario("setup-generic", "generic-own", "setup"),
    Scenario("setup-realtime", "realtime-own", "setup"),
    Scenario("extra-key", "generic-own", "mok"),
    Scenario("other-key", "generic-other", "own", witness=True),
    Scenario("unsigned", "generic-unsigned", "own", witness=True),
    Scenario("altered", "generic-altered", "own", witness=True),
    Scenario("kernel-image", "chain-other", "own", witness=True),
    Scenario("setup-other-key", "generic-other", "setup", witness=True),
    Scenario("setup-unsigned", "generic-unsigned", "setup", witness=True),
    Scenario("setup-altered", "generic-altered", "setup", witness=True),
    Scenario("setup-kernel-image", "chain-other", "setup", witness=True),
    Scenario("empty-disk", "empty", "own", witness=True),
    # The full stand-in: criteria 3 and 4.
    full("update-stays", "good", may_reset=True),
    full("update-crashes", "counter", may_reset=True),
    full("update-unhealthy", "agent", may_reset=True),
    full("default-binding", "none", disk="standin:default"),
    full("boot-again", "none", after="update-stays", tpm="kept"),
    full("new-tpm", "none", after="update-stays"),
    full("rotated", "none", after="update-stays", tpm="kept", store="rotated", rotate=True),
)
