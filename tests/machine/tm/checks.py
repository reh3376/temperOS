"""The checks, numbered by the exit criterion of Phase 0, Part B that each prepares for (ADR-066).

A check is one pure function over the runs of named scenarios. Its id will be stored by others,
so it does not change. Each check says what it requires and names the problem for each thing
that can be wrong, and each control says which of those problems it must draw.
"""

import hashlib
import re

from .judge import (FIRST, Check, Control, Problem, ended_by_itself, enforcing, guest_hashes, ids, one, stated,
                    store_left, trusted)
from .machine import CANDIDATE_SLOT

KERNEL = {"generic": "dynamic", "realtime": "rt"}
REJECTED = "Key_was_rejected_by_service"
SLOT = re.escape(CANDIDATE_SLOT)
FIRMWARE_REFUSED = rf"BdsDxe: failed to load Boot[0-9A-F]{{4}} .* from \S*{SLOT}: Access Denied"
FIRMWARE_STARTED = rf"BdsDxe: starting Boot[0-9A-F]{{4}} .* from \S*{SLOT}"
FIRMWARE_GOT_BACK = rf"BdsDxe: failed to start Boot[0-9A-F]{{4}} .* from \S*{SLOT}: Access Denied"


# Criterion 1: boots under our own key only, in both kernel variants; a wrong signature is refused.

def boots(flavour):
    def check(runs):
        boot, baseline = runs["boot"], runs["baseline"]
        own = boot.public["own"]
        problems = stated(boot, {FIRST: "own"})
        facts = one(boot, problems, role="candidate", phase="facts")
        keys = one(boot, problems, role="candidate", phase="keys")
        empty = one(baseline, problems, phase="facts")
        built_in = one(baseline, problems, phase="keys")
        if facts:
            if facts.get("preempt") != KERNEL[flavour]:
                problems.append(Problem("wrong-kernel", f"{boot.scenario}: the kernel is {facts.get('preempt')}, not the {flavour} one"))
            problems += enforcing(boot.scenario, facts)
            problems += guest_hashes(boot.scenario, facts, own, own, own)
        if keys:
            problems += trusted(boot.scenario, keys, own["key_id"])
        if facts and keys and empty and built_in:
            # The baseline is the same kernel with an empty key store: what it holds is built in.
            if empty.get("setupmode") != "1" or empty.get("kernel") != facts.get("kernel"):
                problems.append(Problem("baseline-unsound", f"{baseline.scenario} is not the same kernel with an empty key store"))
            more = ids(keys) - ids(built_in)
            if more != {own["key_id"]}:
                problems.append(Problem("unexpected-key", f"{boot.scenario}: beyond the keys built into the kernel it holds {sorted(more)}, not ours alone"))
        problems += store_left(boot, own, own, own)
        problems += ended_by_itself(boot, "candidate")
        return problems
    return check


def witnessed(run, problems, calls):
    """The witness behind the candidate booted, under our keys, after the number of boot options
    the firmware started says the candidate was dealt with as expected."""
    own = run.public["own"]
    facts = one(run, problems, role="witness", phase="facts")
    keys = one(run, problems, role="witness", phase="keys")
    if facts:
        problems += enforcing(f"{run.scenario}, the witness", facts)
        problems += guest_hashes(f"{run.scenario}, the witness", facts, own, own, own)
        if facts.get("bootcalls") != str(calls):
            problems.append(Problem("boot-count", f"{run.scenario}: the firmware started {facts.get('bootcalls')} boot options, not {calls}"))
        if facts.get("bootreturns") != "1":
            problems.append(Problem("boot-count", f"{run.scenario}: {facts.get('bootreturns')} boot options came back to the firmware, not one"))
    if keys:
        problems += trusted(f"{run.scenario}, the witness", keys, own["key_id"])
    problems += ended_by_itself(run, "witness")
    problems += store_left(run, own, own, own)
    if [fact for fact in run.console.facts if fact.get("role") != "witness"]:
        problems.append(Problem("candidate-ran", f"{run.scenario}: the candidate reported, so it ran"))


def refused_by_firmware(word):
    """The firmware refuses to load a loader that is `word`: signed with another key, unsigned,
    or signed with ours and altered afterwards."""
    def check(runs):
        run = runs["refusal"]
        problems = stated(run, {FIRST: word})
        if not run.console.said(FIRMWARE_REFUSED):
            problems.append(Problem("no-refusal", f"{run.scenario}: the firmware did not say it failed to load the candidate with Access Denied"))
        if run.console.said(FIRMWARE_STARTED):
            problems.append(Problem("candidate-started", f"{run.scenario}: the firmware started the candidate"))
        witnessed(run, problems, calls=1)
        return problems
    return check


def refused_by_loader(runs):
    """Our own signed loader refuses a kernel image signed with another key."""
    run = runs["refusal"]
    images = [path for path in run.given.get("files", {}) if path.startswith("/EFI/Linux/")]
    problems = stated(run, {FIRST: "own", **{path: "other" for path in images}})
    if len(images) != 1:
        problems.append(Problem("not-as-stated", f"{run.scenario}: {len(images)} kernel images behind the loader, not one"))
    name = re.escape(images[0].rsplit("/", 1)[1]) if images else "none"
    if not run.console.said(rf"Error loading EFI binary \\EFI\\Linux\\{name}: Access denied"):
        problems.append(Problem("no-refusal", f"{run.scenario}: the loader did not say it failed to load the kernel image with Access denied"))
    if not run.console.said(FIRMWARE_GOT_BACK):
        problems.append(Problem("no-refusal", f"{run.scenario}: the firmware did not say the loader came back with Access Denied"))
    witnessed(run, problems, calls=2)
    return problems


# The core image, as it is built: criterion 1 on temperOS's own image.

CORE_KERNEL = {"generic": "dynamic", "rt": "rt"}
VERIFIED = ("/dev/mapper/usr:erofs", "verity:V")


def words(command_line):
    """A command line's words with one space between them, and the hash the image's report gives."""
    line = " ".join(command_line.split())
    return line, hashlib.sha256(line.encode()).hexdigest()


def core_boots(variant):
    """The core image boots under our key as the small stand-in does, and what it runs is what was
    signed: the kernel's command line is the one the signed kernel image carries, and /usr is the
    dm-verity device whose hash that command line names."""
    def check(runs):
        boot, baseline = runs["boot"], runs["baseline"]
        own = boot.public["own"]
        files = boot.given.get("files", {})
        images = [path for path in files if path.startswith("/EFI/Linux/")]
        problems = stated(boot, {path: "own" for path in [FIRST, *files]})
        if len(images) != 1:
            problems.append(Problem("not-as-stated", f"{boot.scenario}: {len(images)} kernel images on the disk, not one"))
        built = boot.given.get("built", {})
        signed, signed_hash = words(boot.given.get("command_lines", {}).get(images[0] if images else "", ""))
        facts = one(boot, problems, role="core", phase="facts")
        keys = one(boot, problems, role="core", phase="keys")
        empty = one(baseline, problems, role="core", phase="facts")
        built_in = one(baseline, problems, role="core", phase="keys")
        if facts:
            said = (facts.get("id"), facts.get("version"), facts.get("variant"))
            if said != (built.get("id"), built.get("version"), variant) or built.get("variant") != variant:
                problems.append(Problem("wrong-image", f"{boot.scenario}: the image says it is {said}, and the {variant} variant of {built.get('id')} {built.get('version')} was built"))
            if facts.get("preempt") != CORE_KERNEL[variant]:
                problems.append(Problem("wrong-kernel", f"{boot.scenario}: the kernel is {facts.get('preempt')}, not the {variant} one"))
            problems += enforcing(boot.scenario, facts)
            problems += guest_hashes(boot.scenario, facts, own, own, own)
            if facts.get("cmdline") != signed_hash:
                problems.append(Problem("command-line-changed", f"{boot.scenario}: the kernel's command line is not the one the signed kernel image carries: {signed!r}"))
            if not built.get("usrhash") or f"usrhash={built.get('usrhash')}" not in signed.split() or facts.get("usrhash") != built.get("usrhash"):
                problems.append(Problem("usr-hash", f"{boot.scenario}: the build made /usr with the hash {built.get('usrhash')}, the signed command line is {signed!r} and the image says {facts.get('usrhash')}"))
            if (facts.get("usr"), facts.get("verity")) != VERIFIED:
                problems.append(Problem("usr-not-verified", f"{boot.scenario}: /usr is {facts.get('usr')} and dm-verity says {facts.get('verity')}, not {' and '.join(VERIFIED)}"))
            if facts.get("failed") != "none":
                problems.append(Problem("units-failed", f"{boot.scenario}: units failed: {facts.get('failed')}"))
        if keys:
            problems += trusted(boot.scenario, keys, own["key_id"])
        if facts and keys and empty and built_in:
            # The baseline is the same image with an empty key store: what its kernel holds is built in.
            if empty.get("setupmode") != "1" or empty.get("kernel") != facts.get("kernel") or empty.get("usrhash") != facts.get("usrhash"):
                problems.append(Problem("baseline-unsound", f"{baseline.scenario} is not the same image with an empty key store"))
            more = ids(keys) - ids(built_in)
            if more != {own["key_id"]}:
                problems.append(Problem("unexpected-key", f"{boot.scenario}: beyond the keys built into the kernel it holds {sorted(more)}, not ours alone"))
        problems += store_left(boot, own, own, own)
        problems += ended_by_itself(boot, "core")
        return problems
    return check


# Criterion 2: the kernel loads a module signed with the enrolled key and refuses the others.

def modules(runs):
    run = runs["boot"]
    own = run.public["own"]
    problems = stated(run, {FIRST: "own"})
    facts = one(run, problems, role="candidate", phase="facts")
    keys = one(run, problems, role="candidate", phase="keys")
    if facts:
        problems += enforcing(run.scenario, facts)
        if facts.get("lockdown") != "integrity":
            problems.append(Problem("no-lockdown", f"{run.scenario}: the kernel's lockdown is {facts.get('lockdown')}, not integrity"))
    if keys:
        problems += trusted(run.scenario, keys, own["key_id"])
    tried = {fact.get("module"): fact for fact in run.console.where(role="candidate", phase="module")}
    signed = tried.get("own")
    if signed is None:
        problems.append(Problem("no-report", f"{run.scenario}: no word on the module signed with our key"))
    elif signed.get("result") != "loaded":
        problems.append(Problem("own-module-refused", f"{run.scenario}: the module signed with our key did not load: {signed.get('why')}"))
    elif signed.get("taint") != "":
        problems.append(Problem("own-module-tainted", f"{run.scenario}: the module signed with our key loaded with taint {signed.get('taint')}"))
    for name, code in (("unsigned", "unsigned-module-loaded"), ("other", "other-key-module-loaded")):
        fact = tried.get(name)
        if fact is None:
            problems.append(Problem("no-report", f"{run.scenario}: no word on the {name} module"))
        elif fact.get("result") == "loaded":
            problems.append(Problem(code, f"{run.scenario}: the {name} module loaded"))
        elif fact.get("result") != "refused" or fact.get("why") != REJECTED:
            # A module that is missing is "refused" too. Only the kernel's own reason counts.
            problems.append(Problem("refused-for-another-reason", f"{run.scenario}: the {name} module did not load, and not because its key was rejected: {fact.get('why')}"))
    return problems


# The full stand-in: what every one of its runs must show, and how its lines are read.

def standin(run, key_id, problems):
    """Every boot that reported did so with Secure Boot enforcing and the kernel trusting the one
    expected key (L7). Returns the fact lines by phase."""
    lines = {phase: run.console.where(role="standin", phase=phase) for phase in ("facts", "keys", "step", "agent", "crash", "log")}
    if not lines["facts"]:
        problems.append(Problem("no-report", f"{run.scenario}: the stand-in reported nothing"))
    if len(lines["keys"]) != len(lines["facts"]):
        problems.append(Problem("no-report", f"{run.scenario}: {len(lines['facts'])} boots reported facts and {len(lines['keys'])} reported keys"))
    for fact in lines["facts"]:
        problems += enforcing(f"{run.scenario}, version {fact.get('version')} boot {fact.get('boot')}", fact)
    for keys in lines["keys"]:
        problems += trusted(f"{run.scenario}, version {keys.get('version')} boot {keys.get('boot')}", keys, key_id)
    return lines


def installed(run, lines, update, problems):
    """The tries the install step gave the update, read from the name it installed it under."""
    found = [re.fullmatch(rf"install:{re.escape(update)}:as:(standin_[0-9]+)\+([0-9]+)\.efi", step.get("step", "")) for step in lines["step"]]
    found = [match for match in found if match]
    if len(found) != 1 or int(found[0].group(2)) < 1:
        problems.append(Problem("no-install", f"{run.scenario}: {update} was not installed once, with tries"))
        return None, 0
    return found[0].group(1), int(found[0].group(2))


def menu(run):
    return [path.removeprefix("/EFI/Linux/") for path in run.left.get("boot_files", []) if path.startswith("/EFI/Linux/")]


def rejected(run):
    return [path for path in run.left.get("boot_files", []) if path.startswith("/standin/rejected/")]


def agent_reverted(run, lines):
    return bool([line for line in lines["agent"] if line.get("agent", "").startswith("reverted")]
                or rejected(run) or run.left.get("agent_log", "").strip())


def last_step(lines):
    return lines["step"][-1] if lines["step"] else {}


# Criterion 3: an update applies; a boot that never completes and a failed health check revert.

def update_stays(runs):
    run = runs["update"]
    problems = []
    lines = standin(run, run.public["own"]["key_id"], problems)
    name, _ = installed(run, lines, "standin_3", problems)
    if not [fact for fact in lines["facts"] if fact.get("version") == "3" and fact.get("blessed") == "good"]:
        problems.append(Problem("not-marked-good", f"{run.scenario}: no boot of version 3 was marked good"))
    if lines["crash"]:
        problems.append(Problem("crashed", f"{run.scenario}: a boot crashed"))
    if agent_reverted(run, lines):
        problems.append(Problem("reverted-by-agent", f"{run.scenario}: the agent reverted an entry"))
    elif not [line for line in lines["agent"] if line.get("version") == "3" and line.get("health") == "pass" and line.get("agent") == "kept"]:
        problems.append(Problem("no-health-check", f"{run.scenario}: the agent did not pass version 3"))
    if (last_step(lines).get("version"), last_step(lines).get("step")) != ("3", "end:v3-kept"):
        problems.append(Problem("update-not-kept", f"{run.scenario}: the run did not end on version 3: {last_step(lines).get('step')}"))
    if name and f"{name}.efi" not in menu(run):
        problems.append(Problem("update-not-kept", f"{run.scenario}: after the run the boot menu holds {menu(run)}, with no {name}.efi free of a counter"))
    return problems


def revert_by_boot_counting(runs):
    run = runs["update"]
    problems = []
    lines = standin(run, run.public["own"]["key_id"], problems)
    name, tries = installed(run, lines, "standin_2-crash", problems)
    crashes = [line for line in lines["crash"] if line.get("version") == "2"]
    if not crashes:
        problems.append(Problem("no-crash", f"{run.scenario}: no boot of version 2 crashed"))
    if [fact for fact in lines["facts"] if fact.get("version") == "2" and fact.get("blessed") == "good"]:
        problems.append(Problem("marked-good", f"{run.scenario}: a boot of version 2 was marked good"))
    if agent_reverted(run, lines):
        problems.append(Problem("reverted-by-agent", f"{run.scenario}: the agent reverted an entry"))
    if name:
        # Given N tries, the loader starts the new version N times, and names the try in the file:
        # +N becomes +(N-1)-1, then +(N-2)-2, down to +0-N, which it never starts again.
        counted = [line.get("bootcount", "").rsplit("/", 1)[-1] for line in crashes]
        wanted = [f"{name}+{tries - k}-{k}.efi" for k in range(1, tries + 1)]
        if counted != wanted:
            problems.append(Problem("tries-not-counted", f"{run.scenario}: the crashed boots were counted as {counted}, not {wanted}"))
        if f"{name}+0-{tries}.efi" not in menu(run):
            problems.append(Problem("tries-not-counted", f"{run.scenario}: after the run the boot menu holds {menu(run)}, with no {name}+0-{tries}.efi"))
        if run.resets != tries + 1:
            problems.append(Problem("resets-do-not-match", f"{run.scenario}: the machine reset {run.resets} times, not once to install and once for each of {tries} tries"))
    if (last_step(lines).get("version"), last_step(lines).get("step")) != ("1", "end:v2-given-up-by-boot-counting"):
        problems.append(Problem("not-reverted", f"{run.scenario}: the run did not end on version 1 after the tries: {last_step(lines).get('step')}"))
    return problems


def revert_by_agent(runs):
    run = runs["update"]
    problems = []
    lines = standin(run, run.public["own"]["key_id"], problems)
    name, _ = installed(run, lines, "standin_2-unhealthy", problems)
    if lines["crash"]:
        problems.append(Problem("crashed", f"{run.scenario}: a boot crashed"))
    marked = [fact for fact in lines["facts"] if fact.get("version") == "2" and fact.get("blessed") == "good"
              and f"{name}.efi" in fact.get("entries", "").split(",")]
    if not marked:
        problems.append(Problem("not-marked-good", f"{run.scenario}: no boot of version 2 was marked good and freed of its counter"))
    reverts = [line for line in lines["agent"] if line.get("version") == "2" and line.get("agent", "").startswith("reverted:")]
    if len(reverts) != 1:
        problems.append(Problem("no-revert", f"{run.scenario}: the agent reverted version 2 {len(reverts)} times, not once"))
    elif name:
        revert = reverts[0]
        if not revert["agent"].startswith(f"reverted:{name}.efi->") or revert.get("blessed") != "good" or revert.get("health") != "fail":
            # An entry that still has its counter was not marked good yet: that case is the boot counter's.
            problems.append(Problem("reverted-before-marked-good", f"{run.scenario}: the agent's revert was {revert['agent']}, blessed {revert.get('blessed')}"))
        after = [fact for fact in lines["facts"] if fact.get("boot", "").isdigit() and revert.get("boot", "").isdigit()
                 and int(fact["boot"]) == int(revert["boot"]) + 1]
        if [fact.get("version") for fact in after] != ["1"]:
            problems.append(Problem("not-the-next-boot", f"{run.scenario}: the boot after the revert was not version 1"))
    spent = [entry for line in lines["facts"] + lines["agent"] + lines["step"] for entry in line.get("entries", "").split(",") if "+0-" in entry]
    if spent or [entry for entry in menu(run) if "+0-" in entry]:
        problems.append(Problem("spent-counter", f"{run.scenario}: an entry ran out of tries, which is the boot counter's revert"))
    if name and ([entry for entry in menu(run) if entry.startswith(name)] or f"/standin/rejected/{name}.efi" not in rejected(run)):
        problems.append(Problem("still-on-menu", f"{run.scenario}: after the run the boot menu holds {menu(run)} and the rejected folder {rejected(run)}"))
    if name and not run.left.get("agent_log", "").startswith(f"revert from={name}.efi "):
        problems.append(Problem("no-agent-record", f"{run.scenario}: the agent's log on the boot partition does not record the revert"))
    if (last_step(lines).get("version"), last_step(lines).get("step")) != ("1", "end:v2-reverted-by-agent"):
        problems.append(Problem("not-reverted", f"{run.scenario}: the run did not end on version 1 after the agent's revert: {last_step(lines).get('step')}"))
    if run.resets != 2:
        problems.append(Problem("resets-do-not-match", f"{run.scenario}: the machine reset {run.resets} times, not once to install and once for the agent"))
    return problems


# Criterion 4: the data partition is bound to the TPM, and unlocks unattended after an update.

def disk_bound(runs):
    """The disk's key is bound to exactly what the image declares, PCR 7, and no key slot opens
    without the TPM. The signed policy that replaces the literal binding is step S7's."""
    run = runs["disk"]
    header = run.left.get("header")
    if not header:
        return [Problem("no-header", f"{run.scenario}: the disk has no data partition with a LUKS2 header")]
    problems = []
    tokens = list(header.get("tokens", {}).values())
    bound = [token for token in tokens if token.get("type") == "systemd-tpm2"]
    if len(bound) != 1 or len(tokens) != 1:
        problems.append(Problem("not-one-token", f"{run.scenario}: the header holds the tokens {[token.get('type') for token in tokens]}, not one TPM token"))
        return problems
    token = bound[0]
    if token.get("tpm2-pcrs") != [7]:
        problems.append(Problem("not-bound", f"{run.scenario}: the key is sealed to the PCRs {token.get('tpm2-pcrs')}, not to PCR 7"))
    other = {name: token[name] for name in ("tpm2_pubkey_pcrs", "tpm2-pubkey-pcrs", "tpm2_pubkey", "tpm2_pcrlock", "tpm2-pin") if token.get(name)}
    if other:
        problems.append(Problem("other-binding", f"{run.scenario}: the token also holds {sorted(other)}, which this image does not declare"))
    if set(header.get("keyslots", {})) != set(token.get("keyslots", [])):
        problems.append(Problem("unbound-key-slot", f"{run.scenario}: the key slots are {sorted(header.get('keyslots', {}))}, and the TPM token opens {token.get('keyslots')}"))
    return problems


def unlock_after_update(runs):
    update, again = runs["update"], runs["again"]
    key_id = update.public["own"]["key_id"]
    problems = []
    before = standin(update, key_id, problems)["facts"]
    for fact in before:
        if fact.get("data") != "mounted":
            problems.append(Problem("data-locked", f"{update.scenario}: version {fact.get('version')} came up with its data partition {fact.get('data')}"))
    after = standin(again, key_id, problems)["facts"]
    if again.given.get("tpm") != "kept" or again.given.get("from") != update.scenario:
        problems.append(Problem("not-as-stated", f"{again.scenario} is not {update.scenario}'s disk on its TPM"))
    if len(after) != 1 or after[0].get("version") != "3":
        problems.append(Problem("no-report", f"{again.scenario}: not one boot of version 3"))
    elif after[0].get("data") != "mounted":
        problems.append(Problem("data-locked", f"{again.scenario}: after the update the data partition is {after[0].get('data')}"))
    elif not before or not before[-1].get("boot", "").isdigit() or after[0].get("boot") != str(int(before[-1]["boot"]) + 1):
        # The partition counts its own boots, so this is the same partition, read and written.
        problems.append(Problem("not-the-same-data", f"{again.scenario}: the partition's own count of boots did not go on from {update.scenario}'s"))
    return problems


def locked_after_rotation(runs):
    """What is true until step S7: with the key bound to the literal value of PCR 7, the data
    partition stays locked after the signing key is rotated. S7 turns this check around."""
    run, before = runs["rotated"], runs["before"]
    own, second = run.public["own"], run.public["second"]
    problems = []
    files = [path for path in run.given.get("files", {})]
    problems += stated(run, {path: "own" for path in files}, key="second")
    problems += stated(run, {path: "other" for path in files}, key="own")
    if not files or run.given.get("store") != "rotated" or run.given.get("tpm") != "kept" or run.given.get("from") != before.given.get("from"):
        problems.append(Problem("not-as-stated", f"{run.scenario} is not the updated disk on its TPM with the boot files signed again and the new key in db"))
    facts = standin(run, second["key_id"], problems)["facts"]
    earlier = [fact for fact in before.console.where(role="standin", phase="facts")]
    if len(facts) != 1 or facts[0].get("version") != "3":
        problems.append(Problem("no-report", f"{run.scenario}: not one boot of version 3"))
        return problems
    fact = facts[0]
    problems += store_left(run, own, own, second)
    if fact.get("data") != "locked":
        problems.append(Problem("unlocked-after-rotation", f"{run.scenario}: after the rotation the data partition is {fact.get('data')}"))
    if not [line for line in run.console.where(role="standin", phase="log") if "policy" in line.get("text", "").lower()]:
        problems.append(Problem("no-policy-message", f"{run.scenario}: nothing says the TPM's policy no longer matches"))
    if len(earlier) != 1 or earlier[0].get("pcr7") in (None, "none", fact.get("pcr7")):
        problems.append(Problem("pcr7-unchanged", f"{run.scenario}: PCR 7 is {fact.get('pcr7')}, as before the rotation"))
    return problems


CHECKS = (
    Check("c1-boot-generic", 1, "An image signed with our key boots with the generic kernel, Secure Boot enforcing, the firmware out of Setup Mode and the kernel trusting no key from the firmware but ours",
          boots("generic"), (("boot", "own-generic"), ("baseline", "setup-generic")), (
              Control((("boot", "setup-generic"),), "setup-mode", "the same image with an empty key store"),
              Control((("boot", "reset"),), "reset", "an image that says everything and then resets"),
              Control((("boot", "extra-key"),), "platform-ring", "the same image with one more key in the firmware variable MokListRT"))),
    Check("c1-boot-realtime", 1, "The same with the real-time kernel",
          boots("realtime"), (("boot", "own-realtime"), ("baseline", "setup-realtime")), (
              Control((("boot", "setup-realtime"),), "setup-mode", "the same image with an empty key store"),
              Control((("boot", "own-generic"),), "wrong-kernel", "the generic image offered as the real-time one"))),
    Check("c1-refuse-other-key", 1, "The firmware refuses a loader signed with another key",
          refused_by_firmware("other"), (("refusal", "other-key"),), (
              Control((("refusal", "setup-other-key"),), "candidate-ran", "the same disk with an empty key store, where it boots"),
              Control((("refusal", "empty-disk"),), "no-refusal", "an empty disk, which the firmware does not find, and does not refuse"))),
    Check("c1-refuse-unsigned", 1, "The firmware refuses an unsigned loader",
          refused_by_firmware("unsigned"), (("refusal", "unsigned"),), (
              Control((("refusal", "setup-unsigned"),), "candidate-ran", "the same disk with an empty key store, where it boots"),
              Control((("refusal", "other-key"),), "not-as-stated", "a loader that is signed, by another key"))),
    Check("c1-refuse-altered", 1, "The firmware refuses a loader signed with our key and altered afterwards",
          refused_by_firmware("altered"), (("refusal", "altered"),), (
              Control((("refusal", "setup-altered"),), "candidate-ran", "the same disk with an empty key store, where it boots"),
              Control((("refusal", "other-key"),), "not-as-stated", "a loader signed with another key, which is refused the same way"))),
    Check("c1-refuse-kernel-image", 1, "Our own signed loader refuses a kernel image signed with another key",
          refused_by_loader, (("refusal", "kernel-image"),), (
              Control((("refusal", "setup-kernel-image"),), "candidate-ran", "the same disk with an empty key store, where it boots"),
              Control((("refusal", "other-key"),), "no-refusal", "a refusal by the firmware, where the loader never ran"))),
    Check("c1-core-boot-generic", 1, "The core image with the generic kernel, as it is built and signed with our key, boots with Secure Boot enforcing and the kernel trusting no key from the firmware but ours; the kernel's command line is the signed one, /usr is the dm-verity device whose hash it names, no unit failed, and one press of the power button ends it",
          core_boots("generic"), (("boot", "core-generic"), ("baseline", "setup-core-generic")), (
              Control((("boot", "setup-core-generic"),), "setup-mode", "the same image with an empty key store"),
              Control((("boot", "own-generic"),), "no-report", "a stand-in image, which is not the core image"))),
    Check("c2-modules-generic", 2, "The generic kernel is locked down, loads a module signed with the enrolled key without taint, and refuses an unsigned one and one signed with another key, each because its key was rejected",
          modules, (("boot", "own-generic"),), (
              Control((("boot", "setup-generic"),), "unsigned-module-loaded", "the same files with an empty key store, where every one loads"),)),
    Check("c2-modules-realtime", 2, "The same with the real-time kernel",
          modules, (("boot", "own-realtime"),), (
              Control((("boot", "setup-realtime"),), "unsigned-module-loaded", "the same files with an empty key store, where every one loads"),)),
    Check("c3-update-stays", 3, "An update installed with tries boots, is marked good, passes its health check and stays",
          update_stays, (("update", "update-stays"),), (
              Control((("update", "update-crashes"),), "not-marked-good", "an update that crashes before its boot completes"),
              Control((("update", "update-unhealthy"),), "reverted-by-agent", "an update that fails its health check"))),
    Check("c3-revert-by-boot-counting", 3, "An update whose boot never completes is started once for each try it was given and is then given up: the older version starts, with no agent involved",
          revert_by_boot_counting, (("update", "update-crashes"),), (
              Control((("update", "update-stays"),), "no-crash", "an update that is sound"),
              Control((("update", "update-unhealthy"),), "marked-good", "an update that completes its boot and fails later"))),
    Check("c3-revert-by-agent", 3, "An update that completes its boot and is marked good, then fails its health check, is taken off the boot menu by the agent, and the older version starts at the next boot",
          revert_by_agent, (("update", "update-unhealthy"),), (
              Control((("update", "update-stays"),), "no-revert", "an update that is sound"),
              Control((("update", "update-crashes"),), "not-marked-good", "an update that the boot counter gives up"))),
    Check("c4-disk-bound", 4, "The data partition's key is sealed to PCR 7 of the TPM, and no key slot opens without it",
          disk_bound, (("disk", "update-stays"),), (
              Control((("disk", "default-binding"),), "not-bound", "the same image built with systemd-repart's default binding, which seals to no PCR"),)),
    Check("c4-unlock-after-update", 4, "The data partition unlocks with nobody present on every boot before and after an update, on the same TPM",
          unlock_after_update, (("update", "update-stays"), ("again", "boot-again")), (
              Control((("again", "new-tpm"),), "data-locked", "the same disk on a new, empty TPM"),)),
    Check("c4-locked-after-rotation", 4, "Until step S7: with the key sealed to the literal value of PCR 7, the data partition stays locked after the signing key is rotated",
          locked_after_rotation, (("rotated", "rotated"), ("before", "boot-again")), (
              Control((("rotated", "boot-again"),), "unlocked-after-rotation", "the same disk before the rotation, where it unlocks"),)),
)
