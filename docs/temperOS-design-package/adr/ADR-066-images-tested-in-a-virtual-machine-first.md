# ADR-066: Images are tested in a virtual machine first, and the bench decides

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-13 |
| Decider | Roger Henley |
| Area | Delivery |
| Related | [ADR-041](ADR-041-mkosi-build-and-sbom.md), [ADR-049](ADR-049-phase-0-in-two-parts.md), [ADR-053](ADR-053-secure-boot-own-keys.md), [ADR-063](ADR-063-lab-bench-first.md), [ADR-064](ADR-064-baseline-versions-merges-and-rules.md), [ADR-065](ADR-065-update-rollback-and-data-formats.md) |

## Decision

1. Every image is tested first in a virtual machine: QEMU with OVMF's Secure Boot firmware and a software TPM. One script starts it, `tests/machine/run`. It runs in a container on a developer's machine, emulated where there is no hardware virtualisation, and in CI with hardware virtualisation, where its absence is an error.
2. The host judges. The image under test only prints facts on its serial console. A program outside the machine reads the console and what the run leaves behind (the firmware's key store, the boot partition, the disk header) and decides.
3. A pass in the virtual machine is preparation. Only a recorded run on the bench meets an exit criterion. The same checks run on the bench, and only the way the machine is driven changes.
4. A check has a control, which is a run that must make it report a problem. There are two results, ok and problems. Nothing skips, and nothing is expected to fail.
5. Until the signed unlock policy exists (step S7 of the [Phase 0 plan](../94-phase-0-plan.md)), the test machine checks the first half of exit criterion 4 in full, and for the second half it checks what is true today: a disk bound to a literal measurement stays locked after a signing-key rotation. S7 turns that check around.
6. The test machine has its own threat model, with a test that holds the model to the code ([the template](../../security/threat-model-template.md), rules 1 and 9).

## Context

Action A15 of the [risk register](../91-risks-and-actions.md) found that images are booted and tested in a QEMU virtual machine, as systemd, Ubuntu Core, Flatcar and Fedora CoreOS do, and showed exit criteria 1 to 4 of [Phase 0, Part B](../90-roadmap.md#phase-0-part-b-prove-then-write-contracts) as checks on a stand-in. Step S3 of the plan makes that a kept script, a decision record and a CI step. The plan's rules already say that every proof is a script that can fail, that only the bench counts, and that test keys are throwaway.

The design pass of 2026-12-13 built two prototypes and gave the design to three adversaries. They proved fifteen faults, which come to nine root causes, and a second run reproduced every one. Five of them shaped this record:

- **Three hashes do not show "only our key".** With `PK`, `KEK` and `db` each holding only our certificate, one more firmware variable, `MokListRT`, made Ubuntu's kernel load a module signed by a third key, untainted, under Secure Boot and with no shim in the boot path. The hashes did not change. The kernel's platform key ring showed it: one key with our store, two with the extra variable.
- **A reset looks like a power-off.** With QEMU's `-no-reboot`, a guest that resets or whose kernel crashes ends the process with exit code 0, as a power-off does. Two checks passed on a crashed guest. QEMU's own shutdown event tells the two apart.
- **A refusal has a different shape at each stage.** The firmware refuses a wrongly signed loader with "failed to load". A wrongly signed kernel image behind our signed loader is refused by the loader, and the firmware then prints "failed to start". An image signed with our key and altered afterwards is refused like one signed with another key, so the host must say who signed a candidate before the run.
- **A failed download did not fail the image build.** mkosi runs its own `apt-get update` without the setting that makes a failed fetch an error. With two of three package sources unreachable, the build passed with kernel 7.0.0-14 in place of 7.0.0-48, and a check then passed on that image.
- **After a signing-key rotation the disk stays locked.** With the disk bound to the Secure Boot measurement, systemd reports "TPM policy does not match current system state". Re-signing with the same key, and rebuilding the key store with the same certificate, both leave the disk unlocking. So the lock comes from the key change, and the second half of criterion 4 cannot pass before S7.

The tools of GitHub's Ubuntu 24.04 runner are too old for this work (mkosi 20.2, QEMU 8.2.2, swtpm 0.7.3, systemd 255.4). CI therefore runs the same Ubuntu 26.04 container a developer runs.

## What the virtual machine shows, and what only the bench shows

| Criterion | Shown in the virtual machine | Stays with the bench |
|---|---|---|
| 1 | An image signed with a throwaway key boots in both kernel variants with Secure Boot enforcing, the firmware out of Setup Mode and the kernel trusting no key but ours and those built into it. A wrongly signed loader, and a wrongly signed kernel image behind our loader, are refused | A vendor's firmware and its key store, enrolment through the firmware's own menus, leaving Setup Mode on a real machine, option ROMs |
| 2 | Ubuntu's kernel enables lockdown, loads a module signed with the enrolled key without taint, and refuses an unsigned one and one signed with another key | A real out-of-tree driver on real hardware |
| 3 | An update applies and stays. A boot that never completes reverts through boot counting. A health check that fails after the boot was marked good reverts through a stand-in agent | A hang (it needs a watchdog), power cuts, the update tool and the second slot of S8 |
| 4 | The disk unlocks unattended across updates from a software TPM, and its header shows what it is bound to. After a rotation it stays locked until S7 | A hardware TPM |

Real-time latency is never shown in a virtual machine.

The stand-ins have limits. The module is Ubuntu's own `dummy` module signed again, not an out-of-tree driver. The update is a new unified kernel image on the boot partition, with no second root, no dm-verity and no update tool. "Never completes" is a kernel crash. Keys reach the firmware through a tool that writes its variable file, and the rotation rewrites that file offline. The full stand-in has the generic kernel only, and both variants are shown on small images.

## Consequences

- CI gets a second job, `machine`, beside `agents`, with the same trigger. It also runs for pull requests from forks, on GitHub's throwaway runner with a token that can only read. The job uses no cache, no artefact, no secret and no action but the checkout, because the reader's test of the workflow forbids them. Each run downloads about 375 MB and builds from nothing.
- The full run joins the checks before every push. Emulated on an arm64 laptop it takes about 21 minutes from nothing.
- The plan's row for S3 changes its "done when" to match point 5 of the decision. The risk register's A15 row is corrected: A15's second rollback case was reverted by the boot counter, not by an agent, because its health check ran before the boot was marked good.
- The core image of S5 must print the report lines. It carries no test code that judges.
- Ubuntu's kernel trusts five keys built into it (Canonical's module-signing and live-patch keys and a build-time key) whatever the firmware holds. The module as shipped loads untainted under our key store. Criterion 2 and the bench test of ADR-053 are still met as written.
- This record is the first of baseline version 0.3 ([ADR-064](ADR-064-baseline-versions-merges-and-rules.md)).

## Choices made on mechanics

Settled while taking this decision through the ten design cases and the adversarial review. Versions are those of Ubuntu's archive snapshot of 2026-12-12: QEMU 10.2.1, OVMF 2025.11, swtpm 0.10.1, systemd 259.9, mkosi 26, kernels 7.0.0-48-generic and 7.0.0-44-realtime.

**Where it runs**

- Two containers from one pinned image. The build stage has one capability (`SYS_ADMIN`) and Docker's system-call filter off, because mkosi needs `pivot_root`, and it has the network. The boot stage has no privilege, no network and no private key. It gets `/dev/kvm` where the host has it.
- The two stages share a Docker volume. The work folder is never inside the repository: the script refuses a path inside a git work tree, including a path that does not exist yet.
- The driver and the judge are Python with the standard library only, run inside the container. Nothing is installed from a package index, and nothing is installed on the developer's machine but Docker.

**The pins**

- One file holds the container image's digest and the archive snapshot's date. They move together, in a change of their own, with the whole suite as its check.
- A failed fetch is an error everywhere, including in mkosi's own apt. A date that is not in the past is refused. No build cache is kept between runs.
- After each build, the sources apt read and every installed package's version are checked against the snapshot and printed. A package from anywhere else is a problem.
- The test machine reads Ubuntu's snapshot service directly. When the project's own mirror exists ([ADR-065](ADR-065-update-rollback-and-data-formats.md)), the pin file names it. The stand-in is built with the archive's mkosi. The mkosi of the core image is S5's to pin.

**Keys**

- Test keys are made for each run in the build stage and deleted before it ends. One function signs boot files and one signs modules, so the keys of the key ceremony can replace them later without another change.
- The boot files of the rotation run are signed ahead, in the build stage.
- One function builds the firmware's key store from certificates: `PK`, `KEK` and `db` each hold our one certificate, and Microsoft's are left out. Every boot gets its own copy.

**The machine**

- One function starts it. It takes disks in order, a key store, a TPM's state and a time limit, and nothing else reaches the image under test. The settings an image needs are in its signed command line, and a scenario is chosen by a file the host writes to the boot partition before the boot. Nothing is passed through SMBIOS strings, because the bench has no such channel.
- A run ends in one of four ways, taken from the machine's own event: power-off, reset, time limit, or a failure of the driver. Only a power-off can lead to a pass.
- The software TPM and every other helper is a child process whose death ends the run. Nothing waits for a person: a prompt ends at the limit, and a limit is a problem.
- Each scenario owns its folder, its TPM state and its disk copy, so scenarios run side by side and a second run meets no old state.

**The report**

- A fact line is `REPORT v=1` followed by `key=value` pairs, anywhere in a console line. The format carries its version, and the check ids follow the exit criteria's numbers, because both will be stored by others.

**The checks**

- *Only our key.* The guest's hashes of `PK`, `KEK` and `db` equal the hashes the host computes. The kernel's platform key ring holds exactly one key, and it is ours. Its machine key ring is empty. No `Mok` variable exists. The host reads the whole variable store after the run.
- *Refusal.* A signed witness disk sits behind the candidate, so a refusal is shown without waiting for a time limit: the firmware names the candidate and prints "Access Denied", the candidate prints no fact line, and the witness boots and reports. The host states each candidate's signer before the run. Three cases are refused by the firmware (another key, no signature, altered after signing) and one by the loader (the kernel image). The controls are the same disks against an empty key store, where they boot, and an empty disk, which gives "Not Found".
- *Modules.* A refusal counts only with the kernel's reason, "Key was rejected by service". The control shows that the same files load in Setup Mode.
- *Rollback.* Three runs (the update stays, the boot counter reverts, the agent reverts) are told apart by the console and by the boot partition read offline. The rule is written in terms of the tries the install step gave. An agent revert counts only for an entry that was marked good first.
- *Disk.* The header is read offline. The binding must be exactly the one the image declares, and every key slot must belong to the TPM's token. The controls are systemd's default binding, which is empty, and a new TPM, which stays locked.

**The laws**

| # | Law | Proved by |
|---|---|---|
| L1 | A run leads to a pass only if the machine itself reported a power-off | The type a verdict receives, and a recorded run of each other kind as a test of the judge |
| L2 | Every check has a control, and a control that passes fails the suite | A check cannot be registered without one, and each control names the one problem it must produce |
| L3 | There are two results. Nothing skips | The result type. A missing tool, image or, in CI, `/dev/kvm` is a problem |
| L4 | A private test key never outlives the build stage, never enters the boot stage and never enters the repository | The build stage's own check, the boot stage's volume, the work-folder guard, the secret scan before a push |
| L5 | Exactly one function signs boot files and one signs modules | A test that no other code calls a signing tool |
| L6 | The host states what it gives the machine and reads back what the machine leaves | Each candidate's signer before a run; the key store, the boot partition and the disk header after it |
| L7 | A pass always has Secure Boot enforcing, the firmware out of Setup Mode and the kernel trusting exactly the expected keys | Every fact line of every scenario that is not a control |
| L8 | Every outside input is pinned, checked after use and printed | The pin file, the checks after a build, the versions in the log |
| L9 | A refusal counts only with its reason | The firmware's or the loader's line naming the candidate, and the kernel's reason for a module |
| L10 | The image under test gets nothing from the host but disks, a key store, a TPM and power | The start function has no other input |

The judge is tested without a machine, on recorded consoles, sound and broken. The same tests hold the line of the CI workflow that calls the script, so `--require-kvm` cannot be dropped and the step cannot be made to pass. No formal model is planned. The one state machine involved, the boot counter, is systemd's.

**What this pins**

Ubuntu 26.04 as the workshop, the snapshot date, QEMU's machine type and firmware file, the report format, the check ids, the path `tests/machine/` and the CI job's name. Ubuntu's own names sit in one file ([ADR-052](ADR-052-ubuntu-now-debian-fallback.md)).

## Still open

- Three things about CI cannot be shown before the first push: `/dev/kvm` inside a container on GitHub's runner, whether the build stage's flags are enough under the runner's AppArmor, and the time a run takes.
- Under Secure Boot, systemd's boot stub still adds kernel arguments from a machine's SMBIOS strings. Whether the core image allows that is S5's to decide.
- What the loader does after it refuses a kernel image is S8's to settle. In the run of 2026-12-13 it returned to the firmware.
- The signed-policy form of the disk binding is S7's. Two traps are recorded for it: the key named in the disk's token must be shown to be ours, and systemd writes the field as `tpm2_pubkey_pcrs`.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Checks as units inside the image that print pass or fail | A refused image cannot judge its own refusal. The judge would sit inside what it judges, and the core image would carry test code. |
| A time limit as the proof of a refusal | A limit cannot tell a refusal from a hang, and every refusal would cost the whole limit. |
| The ending of a run taken from QEMU's exit code | A reset and a crash exit with 0, as a power-off does. |
| One container with the build's privilege | The code that boots the image under test would hold that privilege and the keys. |
| The tools of the CI runner's own Ubuntu 24.04 | They are too old, and a developer and CI would run different tools. |
| Wait for the bench | No proof could fail before the hardware arrives, and every later change to an image would need the bench. |
| Build the signed unlock policy in S3 | It is S7's design. S3 would need a second design pass on keys and policy. |
| Leave the rotation out of S3 | Nothing in the repository would run a rotation until S7. |
| No threat model for test equipment | The judge reads a console written by the machine it judges, and its verdicts become the evidence for the exit criteria. |

[Back to the ADR index](README.md)
