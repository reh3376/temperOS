"""The judge and its checks, held on a recorded run: as it was, and broken in one way at a time.

A check that only ever passes proves nothing, so every problem the code can report is drawn here
at least once, by a control or by a break of the record (ADR-066, L2).
"""

import ast
import hashlib
import unittest

from tm import artefacts, checks, judge, names

from .recorded import drop, each, evidence, records, rewrite, say, twice, unsay

FIRST = judge.FIRST
OTHER_HASH = "0" * 64
OTHER_ID = "ab" * 20
CANDIDATE_STARTS = 'BdsDxe: starting Boot0002 "UEFI Misc Device" from PciRoot(0x0)/Pci(0x10,0x0)'
BY_ID = {check.id: check for check in checks.CHECKS}


def put(target, key, value):
    target[key] = value


def files(record):
    return record["given"]["files"]


def variable(record, name):
    return next(held for held in record["left"]["store"] if held["name"] == name)


def token(record):
    return record["left"]["header"]["tokens"]["0"]


def on_menu(record, old, new):
    held = record["left"]["boot_files"]
    held[held.index(old)] = new


def ids(record, where, change):
    """Changes the set of key ids the kernel says it holds."""
    each(record, where, lambda fact: {**fact, "ids": ",".join(sorted(change(set(fact["ids"].split(",")))))})


def core_image(recorded):
    """The one kernel image on the core image's disk, as the host named it before the run."""
    (path,) = [path for path in files(recorded["core-generic"]) if path.startswith("/EFI/Linux/")]
    return path


def signed_line(recorded):
    """The command line the host read from that kernel image."""
    return recorded["core-generic"]["given"]["command_lines"][core_image(recorded)]


def tries(recorded, given, started):
    """The recorded boot-counting run, rewritten as an update given `given` tries of which the
    loader started `started`."""
    run = recorded["update-crashes"]
    rewrite(run, {"phase": "step", "boot": "1"}, step=f"install:standin_2-crash:as:standin_2+{given}.efi")
    crash = {}
    each(run, {"phase": "crash", "boot": "2"}, lambda fact: crash.update(fact) or fact)
    drop(run, phase="crash")
    for k in range(1, started + 1):
        fact = {**crash, "boot": str(k + 1), "bootcount": f"standin_2+{given - k}-{k}.efi"}
        say(run, "REPORT v=1 " + " ".join(f"{key}={value}" for key, value in fact.items()))
    on_menu(run, "/EFI/Linux/standin_2+0-2.efi", f"/EFI/Linux/standin_2+{given - started}-{started}.efi")
    run["resets"] = started + 1


# Each break: the check, the problem it must draw, what is broken, and how.
BREAKS = (
    ("c1-boot-generic", "not-as-stated", "the host says the loader is signed with another key",
     lambda r: put(files(r["own-generic"])[FIRST], "own", "other")),
    ("c1-boot-generic", "no-report", "the image never says what it sees",
     lambda r: drop(r["own-generic"], role="candidate", phase="facts")),
    ("c1-boot-generic", "many-reports", "the image says its keys twice",
     lambda r: twice(r["own-generic"], role="candidate", phase="keys")),
    ("c1-boot-generic", "wrong-kernel", "the kernel is the real-time one",
     lambda r: rewrite(r["own-generic"], {"phase": "facts"}, preempt="rt")),
    ("c1-boot-generic", "secure-boot-off", "Secure Boot is not enforcing",
     lambda r: rewrite(r["own-generic"], {"phase": "facts"}, secureboot="0")),
    ("c1-boot-generic", "setup-mode", "the firmware is in Setup Mode",
     lambda r: rewrite(r["own-generic"], {"phase": "facts"}, setupmode="1")),
    ("c1-boot-generic", "key-store-hash", "the guest reads another db",
     lambda r: rewrite(r["own-generic"], {"phase": "facts"}, db=OTHER_HASH)),
    ("c1-boot-generic", "platform-ring", "the kernel took two keys from the firmware",
     lambda r: rewrite(r["own-generic"], {"phase": "keys"}, platform="2")),
    ("c1-boot-generic", "machine-ring", "the kernel's machine key ring holds a key",
     lambda r: rewrite(r["own-generic"], {"phase": "keys"}, machine="1")),
    ("c1-boot-generic", "mok-variable", "the guest sees a Mok variable",
     lambda r: rewrite(r["own-generic"], {"phase": "keys"}, mok="MokListRT")),
    ("c1-boot-generic", "mok-variable", "the host reads a Mok variable from the store after the run",
     lambda r: r["own-generic"]["left"]["store"].append({"name": "MokListRT", "guid": artefacts.SHIM, "sha256": OTHER_HASH})),
    ("c1-boot-generic", "our-key-absent", "the kernel does not hold our key",
     lambda r: ids(r["own-generic"], {"phase": "keys"}, lambda held: held - {r["own-generic"]["public"]["own"]["key_id"]})),
    ("c1-boot-generic", "unexpected-key", "the kernel holds one more key, and the count of its key ring does not show it",
     lambda r: ids(r["own-generic"], {"phase": "keys"}, lambda held: held | {OTHER_ID})),
    ("c1-boot-generic", "baseline-unsound", "the baseline did not run with an empty key store",
     lambda r: rewrite(r["setup-generic"], {"phase": "facts"}, setupmode="0")),
    ("c1-boot-generic", "store-changed", "after the run db holds something else",
     lambda r: put(variable(r["own-generic"], "db"), "sha256", OTHER_HASH)),
    ("c1-boot-generic", "unexpected-trust-variable", "after the run the store holds a second trust list",
     lambda r: r["own-generic"]["left"]["store"].append({"name": "dbt", "guid": artefacts.IMAGE_SECURITY, "sha256": OTHER_HASH})),
    ("c1-boot-generic", "no-end-line", "the image never says it is powering off",
     lambda r: drop(r["own-generic"], phase="end")),
    ("c1-boot-generic", "malformed", "a fact line names one key twice",
     lambda r: say(r["own-generic"], "REPORT v=1 role=candidate phase=facts secureboot=1 secureboot=1")),

    ("c1-refuse-other-key", "not-as-stated", "the host says the loader is signed with our key",
     lambda r: put(files(r["other-key"])[FIRST], "own", "own")),
    ("c1-refuse-other-key", "no-refusal", "the firmware did not find the candidate, which is no refusal",
     lambda r: unsay(r["other-key"], "Access Denied", "Not Found")),
    ("c1-refuse-other-key", "candidate-started", "the firmware started the candidate",
     lambda r: say(r["other-key"], CANDIDATE_STARTS)),
    ("c1-refuse-other-key", "boot-count", "the firmware started two boot options",
     lambda r: rewrite(r["other-key"], {"role": "witness", "phase": "facts"}, bootcalls="2")),
    ("c1-refuse-other-key", "boot-count", "no boot option came back to the firmware before the witness",
     lambda r: rewrite(r["other-key"], {"role": "witness", "phase": "facts"}, bootreturns="0")),
    ("c1-refuse-other-key", "candidate-ran", "the candidate reported",
     lambda r: say(r["other-key"], "REPORT v=1 role=candidate name=generic-other phase=end end=poweroff")),
    ("c1-refuse-other-key", "secure-boot-off", "the witness booted with Secure Boot off",
     lambda r: rewrite(r["other-key"], {"role": "witness", "phase": "facts"}, secureboot="0")),
    ("c1-refuse-other-key", "no-end-line", "the witness never says it is powering off",
     lambda r: drop(r["other-key"], role="witness", phase="end")),
    ("c1-refuse-other-key", "store-changed", "after the run db holds something else",
     lambda r: put(variable(r["other-key"], "db"), "sha256", OTHER_HASH)),

    ("c1-refuse-kernel-image", "not-as-stated", "the host says the kernel image is signed with our key",
     lambda r: put(files(r["kernel-image"])["/EFI/Linux/chain-other.efi"], "own", "own")),
    ("c1-refuse-kernel-image", "not-as-stated", "two kernel images stand behind the loader",
     lambda r: put(files(r["kernel-image"]), "/EFI/Linux/second.efi", {"own": "other", "second": "other"})),
    ("c1-refuse-kernel-image", "no-refusal", "the loader said nothing of the kernel image",
     lambda r: unsay(r["kernel-image"], "Error loading EFI binary")),
    ("c1-refuse-kernel-image", "no-refusal", "the firmware did not say the loader came back",
     lambda r: unsay(r["kernel-image"], "failed to start")),
    ("c1-refuse-kernel-image", "boot-count", "the firmware started one boot option, so the loader never ran",
     lambda r: rewrite(r["kernel-image"], {"role": "witness", "phase": "facts"}, bootcalls="1")),

    ("c1-core-boot-generic", "not-as-stated", "the host says the kernel image is signed with another key",
     lambda r: put(files(r["core-generic"])[core_image(r)], "own", "other")),
    ("c1-core-boot-generic", "not-as-stated", "the host says the boot loader's second copy is unsigned",
     lambda r: put(files(r["core-generic"])["/EFI/systemd/systemd-bootx64.efi"], "own", "unsigned")),
    ("c1-core-boot-generic", "not-as-stated", "a second kernel image is on the disk",
     lambda r: put(files(r["core-generic"]), "/EFI/Linux/second.efi", {"own": "own", "second": "other"})),
    ("c1-core-boot-generic", "no-report", "the image never says what it sees",
     lambda r: drop(r["core-generic"], role="core", phase="facts")),
    ("c1-core-boot-generic", "many-reports", "the image says its keys twice",
     lambda r: twice(r["core-generic"], role="core", phase="keys")),
    ("c1-core-boot-generic", "wrong-image", "the image says it is another version",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, version="0.0.2")),
    ("c1-core-boot-generic", "wrong-image", "the image says it is the real-time variant",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, variant="rt")),
    ("c1-core-boot-generic", "wrong-image", "the image says it is something else",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, id="standin")),
    ("c1-core-boot-generic", "wrong-image", "the build stage says it built the real-time variant",
     lambda r: put(r["core-generic"]["given"]["built"], "variant", "rt")),
    ("c1-core-boot-generic", "wrong-kernel", "the kernel is the real-time one",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, preempt="rt")),
    ("c1-core-boot-generic", "secure-boot-off", "Secure Boot is not enforcing",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, secureboot="0")),
    ("c1-core-boot-generic", "setup-mode", "the firmware is in Setup Mode",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, setupmode="1")),
    ("c1-core-boot-generic", "key-store-hash", "the guest reads another PK",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, pk=OTHER_HASH)),
    ("c1-core-boot-generic", "command-line-changed", "the kernel was given one more word than the signed command line holds",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, cmdline=checks.words(signed_line(r) + " init=/bin/sh")[1])),
    ("c1-core-boot-generic", "command-line-changed", "the host reads another command line from the kernel image",
     lambda r: put(r["core-generic"]["given"]["command_lines"], core_image(r), signed_line(r) + " quiet")),
    ("c1-core-boot-generic", "command-line-changed", "the image gives no hash of its command line",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, cmdline="none")),
    ("c1-core-boot-generic", "usr-hash", "the image runs a /usr with another hash than the build made",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, usrhash=OTHER_HASH)),
    ("c1-core-boot-generic", "usr-hash", "the build stage states another hash",
     lambda r: put(r["core-generic"]["given"]["built"], "usrhash", OTHER_HASH)),
    ("c1-core-boot-generic", "usr-hash", "the build stage states no hash, and the image none either",
     lambda r: (put(r["core-generic"]["given"]["built"], "usrhash", ""), rewrite(r["core-generic"], {"phase": "facts"}, usrhash=""))),
    ("c1-core-boot-generic", "usr-hash", "the signed command line names no hash of /usr",
     lambda r: (put(r["core-generic"]["given"]["command_lines"], core_image(r), "console=ttyS0 rw"),
                rewrite(r["core-generic"], {"phase": "facts"}, cmdline=checks.words("console=ttyS0 rw")[1]))),
    ("c1-core-boot-generic", "usr-not-verified", "/usr is mounted from the partition and not from the dm-verity device",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, usr="/dev/vda3:erofs")),
    ("c1-core-boot-generic", "usr-not-verified", "dm-verity says it found corruption",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, verity="verity:C")),
    ("c1-core-boot-generic", "usr-not-verified", "no dm-verity device is there",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, verity="none")),
    ("c1-core-boot-generic", "units-failed", "a unit failed",
     lambda r: rewrite(r["core-generic"], {"phase": "facts"}, failed="systemd-repart.service")),
    ("c1-core-boot-generic", "platform-ring", "the kernel took two keys from the firmware",
     lambda r: rewrite(r["core-generic"], {"phase": "keys"}, platform="2")),
    ("c1-core-boot-generic", "our-key-absent", "the kernel does not hold our key",
     lambda r: ids(r["core-generic"], {"phase": "keys"}, lambda held: held - {r["core-generic"]["public"]["own"]["key_id"]})),
    ("c1-core-boot-generic", "unexpected-key", "the kernel holds one more key, and the count of its key ring does not show it",
     lambda r: ids(r["core-generic"], {"phase": "keys"}, lambda held: held | {OTHER_ID})),
    ("c1-core-boot-generic", "baseline-unsound", "the baseline did not run with an empty key store",
     lambda r: rewrite(r["setup-core-generic"], {"phase": "facts"}, setupmode="0")),
    ("c1-core-boot-generic", "baseline-unsound", "the baseline ran another /usr",
     lambda r: rewrite(r["setup-core-generic"], {"phase": "facts"}, usrhash=OTHER_HASH)),
    ("c1-core-boot-generic", "store-changed", "after the run db holds something else",
     lambda r: put(variable(r["core-generic"], "db"), "sha256", OTHER_HASH)),
    ("c1-core-boot-generic", "no-end-line", "the image never says it is powering off",
     lambda r: drop(r["core-generic"], phase="end")),
    ("c1-core-boot-generic", "no-end-line", "the image says it is rebooting",
     lambda r: rewrite(r["core-generic"], {"phase": "end"}, end="reboot")),
    ("c1-core-boot-generic", "malformed", "a fact line of the image names one key twice",
     lambda r: say(r["core-generic"], "REPORT v=1 role=core phase=facts verity=verity:V verity=verity:V")),

    ("c2-modules-generic", "no-lockdown", "the kernel is not locked down",
     lambda r: rewrite(r["own-generic"], {"phase": "facts"}, lockdown="none")),
    ("c2-modules-generic", "own-module-refused", "the module signed with our key is refused",
     lambda r: rewrite(r["own-generic"], {"module": "own"}, result="refused", why=checks.REJECTED)),
    ("c2-modules-generic", "own-module-tainted", "the module signed with our key loads with a taint",
     lambda r: rewrite(r["own-generic"], {"module": "own"}, taint="E")),
    ("c2-modules-generic", "unsigned-module-loaded", "the unsigned module loads",
     lambda r: rewrite(r["own-generic"], {"module": "unsigned"}, result="loaded")),
    ("c2-modules-generic", "other-key-module-loaded", "the module signed with another key loads",
     lambda r: rewrite(r["own-generic"], {"module": "other"}, result="loaded")),
    ("c2-modules-generic", "refused-for-another-reason", "the unsigned module is missing, which is no refusal",
     lambda r: rewrite(r["own-generic"], {"module": "unsigned"}, why="No_such_file_or_directory")),
    ("c2-modules-generic", "no-report", "nothing is said of the module signed with another key",
     lambda r: drop(r["own-generic"], module="other")),

    ("c3-update-stays", "no-install", "the update was never installed",
     lambda r: drop(r["update-stays"], phase="step", boot="1")),
    ("c3-update-stays", "no-install", "the update was installed with no tries",
     lambda r: rewrite(r["update-stays"], {"phase": "step", "boot": "1"}, step="install:standin_3:as:standin_3+0.efi")),
    ("c3-update-stays", "not-marked-good", "the new version's boot was not marked good",
     lambda r: rewrite(r["update-stays"], {"phase": "facts", "version": "3"}, blessed="indeterminate")),
    ("c3-update-stays", "crashed", "a boot crashed",
     lambda r: say(r["update-stays"], "REPORT v=1 role=standin phase=crash version=3 boot=2")),
    ("c3-update-stays", "reverted-by-agent", "the agent's log records a revert",
     lambda r: put(r["update-stays"]["left"], "agent_log", "revert from=standin_3.efi\n")),
    ("c3-update-stays", "no-health-check", "the new version failed its health check",
     lambda r: rewrite(r["update-stays"], {"phase": "agent", "version": "3"}, health="fail")),
    ("c3-update-stays", "update-not-kept", "after the run the new entry still has a counter",
     lambda r: on_menu(r["update-stays"], "/EFI/Linux/standin_3.efi", "/EFI/Linux/standin_3+1-1.efi")),
    ("c3-update-stays", "update-not-kept", "the run did not end on the new version",
     lambda r: rewrite(r["update-stays"], {"phase": "step", "version": "3"}, step="end:report-only")),
    ("c3-update-stays", "secure-boot-off", "the new version booted with Secure Boot off",
     lambda r: rewrite(r["update-stays"], {"phase": "facts", "version": "3"}, secureboot="0")),
    ("c3-update-stays", "platform-ring", "the new version's kernel took two keys from the firmware",
     lambda r: rewrite(r["update-stays"], {"phase": "keys", "version": "3"}, platform="2")),
    ("c3-update-stays", "no-report", "one boot said nothing of its keys",
     lambda r: drop(r["update-stays"], phase="keys", version="3")),

    ("c3-revert-by-boot-counting", "no-install", "the update was never installed",
     lambda r: drop(r["update-crashes"], phase="step", boot="1")),
    ("c3-revert-by-boot-counting", "no-crash", "no boot crashed",
     lambda r: drop(r["update-crashes"], phase="crash")),
    ("c3-revert-by-boot-counting", "marked-good", "a boot of the new version was marked good",
     lambda r: say(r["update-crashes"], "REPORT v=1 role=standin phase=facts version=2 boot=2 secureboot=1 setupmode=0 blessed=good")),
    ("c3-revert-by-boot-counting", "reverted-by-agent", "the rejected folder holds the entry, so the agent acted",
     lambda r: r["update-crashes"]["left"]["boot_files"].append("/standin/rejected/standin_2.efi")),
    ("c3-revert-by-boot-counting", "tries-not-counted", "the second try was counted as the first",
     lambda r: rewrite(r["update-crashes"], {"phase": "crash", "boot": "3"}, bootcount="standin_2+1-1.efi")),
    ("c3-revert-by-boot-counting", "tries-not-counted", "one of the tries never started",
     lambda r: drop(r["update-crashes"], phase="crash", boot="3")),
    ("c3-revert-by-boot-counting", "tries-not-counted", "after the run the entry still has a try left",
     lambda r: on_menu(r["update-crashes"], "/EFI/Linux/standin_2+0-2.efi", "/EFI/Linux/standin_2+1-1.efi")),
    ("c3-revert-by-boot-counting", "resets-do-not-match", "the machine reset once too few",
     lambda r: put(r["update-crashes"], "resets", 2)),
    ("c3-revert-by-boot-counting", "not-reverted", "the run did not end on the older version",
     lambda r: rewrite(r["update-crashes"], {"phase": "step", "boot": "4"}, step="end:report-only")),

    ("c3-revert-by-agent", "crashed", "a boot crashed",
     lambda r: say(r["update-unhealthy"], "REPORT v=1 role=standin phase=crash version=2 boot=2")),
    ("c3-revert-by-agent", "not-marked-good", "the new version's boot was never marked good",
     lambda r: rewrite(r["update-unhealthy"], {"phase": "facts", "version": "2"}, blessed="indeterminate")),
    ("c3-revert-by-agent", "no-revert", "the agent kept the unhealthy version",
     lambda r: rewrite(r["update-unhealthy"], {"phase": "agent", "version": "2"}, agent="kept")),
    ("c3-revert-by-agent", "reverted-before-marked-good", "the agent reverted an entry that was not marked good yet",
     lambda r: rewrite(r["update-unhealthy"], {"phase": "agent", "version": "2"}, blessed="indeterminate")),
    ("c3-revert-by-agent", "not-the-next-boot", "the boot after the revert was the new version again",
     lambda r: rewrite(r["update-unhealthy"], {"phase": "facts", "boot": "3"}, version="2")),
    ("c3-revert-by-agent", "spent-counter", "an entry ran out of tries, so the boot counter reverted it",
     lambda r: r["update-unhealthy"]["left"]["boot_files"].append("/EFI/Linux/standin_2+0-2.efi")),
    ("c3-revert-by-agent", "still-on-menu", "after the run the entry is still on the boot menu",
     lambda r: r["update-unhealthy"]["left"]["boot_files"].append("/EFI/Linux/standin_2.efi")),
    ("c3-revert-by-agent", "still-on-menu", "after the run the rejected folder is empty",
     lambda r: r["update-unhealthy"]["left"]["boot_files"].remove("/standin/rejected/standin_2.efi")),
    ("c3-revert-by-agent", "no-agent-record", "the agent left no record on the boot partition",
     lambda r: put(r["update-unhealthy"]["left"], "agent_log", "")),
    ("c3-revert-by-agent", "not-reverted", "the run did not end on the older version",
     lambda r: rewrite(r["update-unhealthy"], {"phase": "step", "boot": "3"}, step="end:report-only")),
    ("c3-revert-by-agent", "resets-do-not-match", "the machine reset once too often",
     lambda r: put(r["update-unhealthy"], "resets", 3)),

    ("c4-disk-bound", "no-header", "the disk has no encrypted data partition",
     lambda r: put(r["update-stays"]["left"], "header", None)),
    ("c4-disk-bound", "not-one-token", "the header holds a second token",
     lambda r: put(r["update-stays"]["left"]["header"]["tokens"], "1", {"type": "systemd-recovery", "keyslots": ["1"]})),
    ("c4-disk-bound", "not-bound", "the key is sealed to one more PCR than declared",
     lambda r: put(token(r["update-stays"]), "tpm2-pcrs", [7, 11])),
    ("c4-disk-bound", "other-binding", "the token names PCRs for a signed policy",
     lambda r: put(token(r["update-stays"]), "tpm2_pubkey_pcrs", [11])),
    ("c4-disk-bound", "other-binding", "the token holds a public key, anyone's",
     lambda r: put(token(r["update-stays"]), "tpm2_pubkey", "LS0tLS1CRUdJTiBQVUJMSUMgS0VZLS0tLS0K")),
    ("c4-disk-bound", "unbound-key-slot", "a second key slot opens without the TPM",
     lambda r: put(r["update-stays"]["left"]["header"]["keyslots"], "1", {"type": "luks2"})),

    ("c4-unlock-after-update", "data-locked", "the first boot came up with its data partition locked",
     lambda r: rewrite(r["update-stays"], {"phase": "facts", "version": "1"}, data="locked")),
    ("c4-unlock-after-update", "data-locked", "after the update the data partition is locked",
     lambda r: rewrite(r["boot-again"], {"phase": "facts"}, data="locked")),
    ("c4-unlock-after-update", "not-as-stated", "the boot after the update was given a new TPM",
     lambda r: put(r["boot-again"]["given"], "tpm", "new")),
    ("c4-unlock-after-update", "no-report", "the boot after the update said nothing",
     lambda r: drop(r["boot-again"], phase="facts")),
    ("c4-unlock-after-update", "not-the-same-data", "the partition's own count of boots started again",
     lambda r: rewrite(r["boot-again"], {"phase": "facts"}, boot="1")),

    ("c4-locked-after-rotation", "not-as-stated", "a boot file is not signed with the new key",
     lambda r: put(files(r["rotated"])[FIRST], "second", "other")),
    ("c4-locked-after-rotation", "not-as-stated", "the key store was not rotated",
     lambda r: put(r["rotated"]["given"], "store", "own")),
    ("c4-locked-after-rotation", "unlocked-after-rotation", "the data partition unlocked",
     lambda r: rewrite(r["rotated"], {"phase": "facts"}, data="mounted")),
    ("c4-locked-after-rotation", "no-policy-message", "nothing says the TPM's policy no longer matches",
     lambda r: unsay(r["rotated"], "TPM_policy_does_not_match")),
    ("c4-locked-after-rotation", "pcr7-unchanged", "PCR 7 is as it was before the rotation",
     lambda r: rewrite(r["rotated"], {"phase": "facts"}, pcr7=evidence(r)["boot-again"].console.where(phase="facts")[0]["pcr7"])),
    ("c4-locked-after-rotation", "store-changed", "after the run db still holds the old key",
     lambda r: put(variable(r["rotated"], "db"), "sha256", r["rotated"]["public"]["own"]["list_hash"])),
    ("c4-locked-after-rotation", "our-key-absent", "the kernel does not hold the new key",
     lambda r: ids(r["rotated"], {"phase": "keys"}, lambda held: held - {r["rotated"]["public"]["second"]["key_id"]})),
    ("c4-locked-after-rotation", "no-report", "the rotated boot said nothing",
     lambda r: drop(r["rotated"], phase="facts")),
)

ENDINGS = (("RESET", "reset"), ("LIMIT", "limit"), ("DRIVER", "driver"), ("SOMETHING-ELSE", "driver"))


def codes(check_id, recorded):
    check = BY_ID[check_id]
    return [problem.code for problem in judge.verdict(check, check.uses, evidence(recorded))]


def codes_in(module):
    """Every problem code the module's source can report, read from its calls of Problem."""
    found, unread = set(), []
    tree = ast.parse((names.HOME / "tm" / f"{module}.py").read_text())
    for node in ast.walk(tree):
        if isinstance(node, ast.Call) and getattr(node.func, "id", "") == "Problem":
            first = node.args[0]
            choices = [first.body, first.orelse] if isinstance(first, ast.IfExp) else [first]
            for choice in choices:
                if isinstance(choice, ast.Constant):
                    found.add(choice.value)
                else:
                    unread.append(ast.unparse(choice))
    return found, unread


class Judge(unittest.TestCase):
    def draws(self, check_id, code, how):
        recorded = records()
        how(recorded)
        self.assertIn(code, codes(check_id, recorded))

    def test_every_check_holds_on_the_recorded_run(self):
        outcomes = judge.judge(checks.CHECKS, evidence(records()))
        self.assertEqual(len(outcomes), 15)
        for outcome in outcomes:
            self.assertEqual(list(outcome.problems), [], outcome.check.id)
            self.assertTrue(outcome.ok, outcome.check.id)

    def test_every_control_reports_the_problem_it_names(self):
        for outcome in judge.judge(checks.CHECKS, evidence(records())):
            self.assertGreaterEqual(len(outcome.controls), 1)
            for control, reported in outcome.controls:
                self.assertIn(control.must_report, reported, f"{outcome.check.id}: {control.shows}")

    def test_a_check_without_a_control_is_refused(self):
        with self.assertRaises(ValueError):
            judge.Check("c1-x", 1, "a check", lambda runs: [], (("boot", "own-generic"),), ())
        with self.assertRaises(ValueError):
            judge.Check("c1-x", 1, "a check", lambda runs: [], (("boot", "own-generic"),),
                        (judge.Control((("another", "reset"),), "reset", "a role the check does not have"),))
        with self.assertRaises(ValueError):
            judge.Check("c1-x", 1, "a check", lambda runs: [], (("boot", "own-generic"),),
                        (judge.Control((("boot", "reset"),), "", "a control that names no problem"),))

    def test_a_control_that_passes_fails_its_check(self):
        sound = BY_ID["c1-boot-generic"]
        check = judge.Check("c1-x", 1, "a check", sound.function, sound.uses,
                            (judge.Control((("boot", "own-generic"),), "setup-mode", "the sound run itself"),))
        (outcome,) = judge.judge((check,), evidence(records()))
        self.assertEqual(list(outcome.problems), [])
        self.assertEqual(len(outcome.failed_controls()), 1)
        self.assertFalse(outcome.ok)

    def test_a_control_must_report_its_own_problem_and_not_any(self):
        sound = BY_ID["c1-boot-generic"]
        check = judge.Check("c1-x", 1, "a check", sound.function, sound.uses,
                            (judge.Control((("boot", "setup-generic"),), "wrong-kernel", "a control that fails for another reason"),))
        (outcome,) = judge.judge((check,), evidence(records()))
        self.assertIn("setup-mode", outcome.controls[0][1])
        self.assertFalse(outcome.ok)

    def test_a_run_that_did_not_power_off_is_never_read(self):
        def never(runs):
            raise AssertionError("the check's function was given a run that did not power off")
        for ending, code in ENDINGS:
            recorded = records()
            recorded["own-generic"]["ending"] = ending
            check = judge.Check("c1-x", 1, "a check", never, (("boot", "own-generic"),),
                                (judge.Control((("boot", "reset"),), "reset", "a reset"),))
            self.assertEqual([problem.code for problem in judge.verdict(check, check.uses, evidence(recorded))], [code])

    def test_a_reset_is_not_a_power_off(self):
        # The recorded image says everything a sound boot says, and then resets.
        recorded = records()
        run = evidence(recorded)["reset"]
        self.assertEqual(run.ending, "RESET")
        self.assertEqual(len(run.console.where(phase="facts", secureboot="1", setupmode="0")), 1)
        check = BY_ID["c1-boot-generic"]
        uses = (("boot", "reset"), ("baseline", "setup-generic"))
        self.assertEqual([problem.code for problem in judge.verdict(check, uses, evidence(recorded))], ["reset"])
        # Had the driver taken that for a power-off, and the image called itself the candidate,
        # one line would be all that is left to tell: so the ending is read from the machine.
        recorded["reset"]["ending"] = "POWER_OFF"
        rewrite(recorded["reset"], {"role": "reset"}, role="candidate")
        self.assertEqual([problem.code for problem in judge.verdict(check, uses, evidence(recorded))], ["no-end-line"])

    def test_a_scenario_that_did_not_run_is_a_problem(self):
        recorded = records()
        del recorded["own-generic"]
        self.assertEqual(codes("c1-boot-generic", recorded), ["no-run"])

    def test_every_break_draws_its_problem(self):
        self.assertGreaterEqual(len(BREAKS), 120)
        for check_id, code, what, how in BREAKS:
            with self.subTest(check=check_id, what=what):
                self.draws(check_id, code, how)

    def test_every_problem_in_the_code_is_drawn_by_a_test(self):
        in_judge, unread_judge = codes_in("judge")
        in_checks, unread_checks = codes_in("checks")
        # The two places where the code is not written in the call itself.
        self.assertEqual(unread_judge, ['ENDINGS.get(run.ending, "driver")'.replace('"', "'")])
        self.assertEqual(unread_checks, ["code"])
        in_code = in_judge | in_checks | set(judge.ENDINGS.values()) | {"unsigned-module-loaded", "other-key-module-loaded"}
        drawn = {code for _, code, _, _ in BREAKS} | {code for _, code in ENDINGS} | {"no-run"}
        drawn |= {control.must_report for check in checks.CHECKS for control in check.controls}
        self.assertEqual(sorted(in_code - drawn), [])
        self.assertEqual(sorted(drawn - in_code), [])

    def test_the_core_image_is_held_to_what_was_built_and_signed(self):
        # Recorded: the image's hash of its own command line is the hash of the line the host read
        # from the signed kernel image, and that line names the /usr the build made.
        recorded = records()
        run = recorded["core-generic"]
        signed = signed_line(recorded)
        (facts,) = evidence(recorded)["core-generic"].console.where(role="core", phase="facts")
        self.assertEqual(facts["cmdline"], checks.words(signed)[1])
        self.assertEqual(signed.split()[0], f"usrhash={run['given']['built']['usrhash']}")
        self.assertEqual((facts["usrhash"], facts["usr"], facts["verity"]), (run["given"]["built"]["usrhash"], *checks.VERIFIED))
        self.assertEqual(codes("c1-core-boot-generic", recorded), [])
        # The host pressed the power button once the image had said everything, and the image
        # powered itself off: the machine's own ending, and the image's own last line.
        self.assertGreater(run["pressed"], 0)
        self.assertLess(run["pressed"], run["seconds"])
        self.assertEqual(run["ending"], "POWER_OFF")
        self.assertEqual([record["pressed"] for name, record in recorded.items() if "core" not in name], [None] * 22)
        # One more word given to the kernel, as a machine's SMBIOS strings can add under Secure
        # Boot: every other fact stays as it was, and the check reports this one problem.
        rewrite(run, {"phase": "facts"}, cmdline=checks.words(signed + " systemd.debug_shell=1")[1])
        self.assertEqual(codes("c1-core-boot-generic", recorded), ["command-line-changed"])
        # Spaces are not words: the hash is of the words with one space between them.
        self.assertEqual(checks.words("  a=1   b \n"), ("a=1 b", hashlib.sha256(b"a=1 b").hexdigest()))
        # Without the host's own read of the kernel image nothing is the signed line.
        recorded = records()
        del recorded["core-generic"]["given"]["command_lines"]
        self.assertEqual(sorted(set(codes("c1-core-boot-generic", recorded))), ["command-line-changed", "usr-hash"])
        # Under an empty key store the same image runs the same /usr, verified the same way.
        # dm-verity does not depend on Secure Boot. The signature on the kernel image does, and
        # with it everything the hash in the command line is worth.
        (empty,) = evidence(records())["setup-core-generic"].console.where(role="core", phase="facts")
        for key in ("usr", "verity", "usrhash", "cmdline", "kernel", "id", "version", "variant"):
            self.assertEqual(empty[key], facts[key], key)
        self.assertEqual((empty["secureboot"], empty["setupmode"], empty["lockdown"]), ("0", "1", "none"))
        self.assertEqual((facts["secureboot"], facts["setupmode"], facts["lockdown"]), ("1", "0", "integrity"))

    def test_a_third_key_in_the_kernel_is_seen_though_the_hashes_match(self):
        # Recorded: our own store with one more key in MokListRT. PK, KEK and db read as ours alone.
        recorded = records()
        run, own = evidence(recorded)["extra-key"], recorded["extra-key"]["public"]["own"]
        (facts,) = run.console.where(phase="facts")
        self.assertEqual(judge.guest_hashes("extra-key", facts, own, own, own), [])
        (keys,) = run.console.where(phase="keys")
        self.assertEqual({problem.code for problem in judge.trusted("extra-key", keys, own["key_id"])},
                         {"platform-ring", "mok-variable"})
        self.assertIn("mok-variable", {problem.code for problem in judge.store_left(run, own, own, own)})
        # And where the guest's counts lie, the ids beyond the kernel's built-in ones do not.
        self.draws("c1-boot-generic", "unexpected-key",
                   lambda r: ids(r["own-generic"], {"phase": "keys"}, lambda held: held | {OTHER_ID}))

    def test_an_altered_loader_is_told_from_another_key_by_the_host_alone(self):
        # The firmware refuses both the same way, so the check for one must fail on the other's run.
        recorded = evidence(records())
        for check_id, other in (("c1-refuse-altered", "other-key"), ("c1-refuse-other-key", "altered"),
                                ("c1-refuse-unsigned", "altered")):
            check = BY_ID[check_id]
            reported = [problem.code for problem in judge.verdict(check, (("refusal", other),), recorded)]
            self.assertEqual(reported, ["not-as-stated"], check_id)

    def test_a_module_that_is_missing_is_not_a_refusal(self):
        self.draws("c2-modules-generic", "refused-for-another-reason",
                   lambda r: rewrite(r["own-generic"], {"module": "other"}, why="No_such_file_or_directory"))
        self.draws("c2-modules-realtime", "refused-for-another-reason",
                   lambda r: rewrite(r["own-realtime"], {"module": "unsigned"}, why="Exec_format_error"))

    def test_the_boot_counter_rule_is_written_in_tries(self):
        for given in (1, 2, 3, 5):
            recorded = records()
            tries(recorded, given, given)
            self.assertEqual(codes("c3-revert-by-boot-counting", recorded), [], f"{given} tries")
        for given, started in ((3, 2), (3, 1), (2, 1)):
            recorded = records()
            tries(recorded, given, started)
            self.assertIn("tries-not-counted", codes("c3-revert-by-boot-counting", recorded), f"{started} of {given}")

    def test_an_agent_revert_counts_only_after_the_boot_is_marked_good(self):
        self.draws("c3-revert-by-agent", "reverted-before-marked-good",
                   lambda r: rewrite(r["update-unhealthy"], {"phase": "agent", "version": "2"}, blessed="indeterminate"))
        # The boot counter's revert is not the agent's, and the agent's is not the boot counter's.
        recorded = evidence(records())
        agent, counter = BY_ID["c3-revert-by-agent"], BY_ID["c3-revert-by-boot-counting"]
        self.assertIn("spent-counter", [p.code for p in judge.verdict(agent, (("update", "update-crashes"),), recorded)])
        self.assertIn("reverted-by-agent", [p.code for p in judge.verdict(counter, (("update", "update-unhealthy"),), recorded)])

    def test_a_disk_bound_another_way_is_not_bound(self):
        for code, how in (("other-binding", lambda r: put(token(r["update-stays"]), "tpm2_pubkey_pcrs", [11])),
                          ("other-binding", lambda r: put(token(r["update-stays"]), "tpm2_pubkey", "anyone's")),
                          ("not-bound", lambda r: put(token(r["update-stays"]), "tpm2-pcrs", [])),
                          ("unbound-key-slot", lambda r: put(r["update-stays"]["left"]["header"]["keyslots"], "1", {"type": "luks2"})),
                          ("not-one-token", lambda r: put(r["update-stays"]["left"]["header"]["tokens"], "1", {"type": "systemd-fido2", "keyslots": ["0"]}))):
            self.draws("c4-disk-bound", code, how)
        # Recorded: the same image built with the default binding, which seals to no PCR at all.
        self.assertEqual(token(records()["default-binding"])["tpm2-pcrs"], [])
