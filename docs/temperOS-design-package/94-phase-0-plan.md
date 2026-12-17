# temperOS Phase 0 Work Plan

| | |
|---|---|
| Date | 2026-12-10 |
| Owner | Roger Henley |
| Serves | [Phase 0 of the roadmap](90-roadmap.md#phase-0-part-a-decide-correct-and-ask), Part A and Part B |
| Decisions | [ADR-049](adr/ADR-049-phase-0-in-two-parts.md), [ADR-050](adr/ADR-050-fxts-work-pulled-forward.md), [ADR-053](adr/ADR-053-secure-boot-own-keys.md), [ADR-054](adr/ADR-054-role-layers-on-proof.md), [ADR-063](adr/ADR-063-lab-bench-first.md), [ADR-065](adr/ADR-065-update-rollback-and-data-formats.md), [ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md) |

## Summary

This page is the order of work that finishes Phase 0. It adds no decision and no exit criterion. Those are in the [roadmap](90-roadmap.md) and the [decision records](adr/README.md), and where this page and they disagree, they are right.

Part A is done ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)). Part B has seven exit criteria, and none is met yet. The work runs on three tracks: what only the owner can do, the FxTS work in Forge, and the work in this repository. The repository steps are taken one at a time, each through its own two gates.

## 1. Rules for every step

1. **Every proof is a script that can fail.** It is kept in this repository. It runs first in a virtual machine and later, unchanged, on the bench ([ADR-049](adr/ADR-049-phase-0-in-two-parts.md)).
2. **Only the bench counts.** The exit criteria of Part B say "on the bench machines". A pass in the virtual machine is preparation.
3. **Test keys are throwaway.** They are made for each run and never committed. Signing goes through one step of the build, so the hardware-protected keys of the key ceremony replace them without a change to the build.
4. **Settings that are specific to Ubuntu sit in one place**, so the image definition can move to Debian if it has to ([ADR-052](adr/ADR-052-ubuntu-now-debian-fallback.md)).
5. **Each step has its own Gate 1 and Gate 2.** A step that touches the image, a layer, the update path or keys gets a design pass, and its exact settings are fixed there against the versions installed.
6. **A step's status changes on this page in the same change that finishes it.**

## 2. The three tracks

### 2.1 The owner, outside the repository

| ID | Step | Serves | Status |
|---|---|---|---|
| O1 | Send the written questions to Canonical, and give the date | A2; Part A, exit criterion 2 | Withdrawn 2026-12-15: not sent ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)) |
| O2 | Order the bench, from the bill of materials of step S1 | A12 | Open |
| O3 | Choose the hardware that protects the signing keys, and hold the key ceremony from the procedure of step S10 | A6 | Open |
| O4 | Engage the trademark attorney | A1 | Open |

The action IDs are those of the [risk register](91-risks-and-actions.md#2-actions). Its smaller open actions are not repeated here.

### 2.2 Forge

The FxTS capabilities that the first contracts need are built in Forge, under Forge's own rules, in the order of [ADR-050](adr/ADR-050-fxts-work-pulled-forward.md). This repository follows by moving [contracts/forge.pin](../../contracts/forge.pin) (step S12). Nothing here writes into Forge.

| ID | Step | Status |
|---|---|---|
| F0 | A spec hash that Rust and Go can reproduce | Done 2026-12-09 |
| F1 | Signed approvals | Part 1 is in Forge at the pinned commit `d647775` |
| F2 | A working register of approved specs | Open |
| F3 | A conformance driver that can test a separate process written in any language | Open |
| F4 | The frameworks for the first contracts | Open |

One gap is Forge's to close: no test holds Forge's Go reader to every stored spec hash. Until one does, the Go reader is run over them by hand at each pin move.

### 2.3 This repository

Steps S1 to S4 started before Part A closed. S1, S3 and S4 are reading and bench preparation, which [ADR-049](adr/ADR-049-phase-0-in-two-parts.md) allows. S2 is there because the same record has IEC 62443-4-1 evidence recorded from the first commit of code, and code is merged. Part A closed on 2026-12-15 ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)), so S5 and the steps after it may start.

| ID | Step | Starts when | Done when | Serves | Status |
|---|---|---|---|---|---|
| S1 | The bench's bill of materials, with the options for hardware that protects the signing keys. It holds prices and is not published | Now | The owner can order from it | A12, A6 | Done 2026-12-11 |
| S2 | Process documents: a security policy, contribution rules, a threat model template, the first threat model (for the Rust reader in [agents/c14n](../../agents/c14n/)), and how a vulnerability is handled | Now | The template is filled in for the code that exists, and a report has a stated private channel | Part B, "Repository and process"; [Spec 40, section 9](specs/40-security.md#9-secure-development-lifecycle-iec-62443-4-1) | Done 2026-12-13 |
| S3 | The test machine: one script that starts a virtual machine with Secure Boot firmware and a software TPM, a check for each of exit criteria 1 to 4, a decision record for the arrangement, and a CI step that runs it with hardware virtualisation | Now | Every check passes on the stand-in images and every control reports its problem, in a container and in CI. For the rotation half of criterion 4 the check is what is true today: a disk bound to a literal measurement stays locked after the signing key is rotated ([ADR-066](adr/ADR-066-images-tested-in-a-virtual-machine-first.md)) | Exit criteria 1 to 4, as preparation | Done 2026-12-14: it passes in a container and, with hardware virtualisation, on CI |
| S4 | Which operating environments the certificates of Go's cryptographic module and of AWS-LC cover | Now | A dated note in the record. No claim is made from it | A14 | Done 2026-12-15: [module certificates](../security/module-certificates.md) |
| S5 | The core image: one mkosi definition for the `rt` and `generic` variants, with mkosi pinned to an upstream commit, the archive pinned to a dated snapshot, UKIs, dm-verity on `/usr`, two slots, temperOS's own os-release identity, and an SBOM. Its design pass also chooses the SBOM format and the install media | S3 | Two builds give the same hashes. The image boots in the test machine, and the checks for criteria 1 and 2 pass on it | Exit criteria 1, 2 and 6 | Started 2026-12-17: the [definition](../../os/core/README.md) is in the repository, and its generic variant is built, signed and booted by the test machine. The real-time variant, the module check, the two builds with the same hashes, the SBOM and the install media are still to come |
| S6 | The layer proof, steps 1, 2 and 4 of [ADR-054](adr/ADR-054-role-layers-on-proof.md): install, update while the service runs, and refusal of an unsigned layer and of an altered one. The run records what a service layer needs that sysext does not provide | S5 | The three checks pass or fail on a signed layer, and the layer has an SBOM | Exit criteria 5 and 6 | Not started |
| S7 | Disk unlock bound to a signed measurement policy, and not to literal measurements ([ADR-053](adr/ADR-053-secure-boot-own-keys.md)) | S5 | `/var` unlocks unattended after an update and after a signing-key rotation. The test machine's rotation check, which until then requires the disk to stay locked, is turned around | Exit criterion 4 | Not started |
| S8 | The A/B update: systemd-sysupdate writes the inactive slot, boot counting reverts a boot that never completes, and a minimal form of the node's update agent reverts after a failed health check ([ADR-065](adr/ADR-065-update-rollback-and-data-formats.md)) | S5 | Both rollback cases pass with a real second slot | Exit criterion 3 | Not started |
| S9 | The layer proof, step 3: a core rollback that selects the matching layer. Then its conclusion | S6, S8 | All four steps have a recorded result. ADR-002 stands, or a new record narrows it | Exit criterion 5 | Not started |
| S10 | The key ceremony's procedure, drafted for the owner | S5, which fixes the list of keys | The owner has reviewed it | A6 | Not started |
| S11 | The bench runs: install, enrol the keys of O3, leave Setup Mode, and run every check of S3 to S9 on real firmware and a hardware TPM | O2 delivered, O3 held, S5 to S9 passed in the virtual machine | Exit criteria 1 to 5 each have a recorded run on the bench machines | Exit criteria 1 to 5 | Not started |
| S12 | Move the Forge pin | Each time Forge lands one of F1 to F4 | Every check that reads Forge passes at the new commit | [ADR-050](adr/ADR-050-fxts-work-pulled-forward.md) | Last moved 2026-12-10 |
| S13 | The first contracts | F1 to F4 | They are approved and signed by FxTS's own mechanism | Exit criterion 7 | Not started |
| S14 | Rust scaffolds of the four agents, with their gRPC APIs on Unix sockets, on validated cryptographic modules | S4, and the contract for the core local APIs from S13 | Each scaffold builds and serves its API | Part B, "Core agents" | Not started |
| S15 | The Phase 0 exit review | Everything above | Each of the seven exit criteria has a recorded run, or a record says why not | Phase 0 exit | Not started |

## 3. Choices made for this plan

The owner made these on 2026-12-10. Each is carried out, and written into a decision record where it needs one, in the step named.

| # | Choice | Step |
|---|---|---|
| 1 | CI gains a step that runs the test machine with hardware virtualisation | S3 |
| 2 | The test arrangement gets a decision record: what a virtual machine shows, and what only the bench shows | S3 |
| 3 | For Part B the archive mirror is a private copy of exactly the packages each build used, and this repository holds a list of their names, versions and hashes. A public mirror is redistribution and waits until a release is scoped ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)) | S5 |
| 4 | The stateful service of the layer proof is PostgreSQL 18 from Ubuntu's archive, the engine the lab slice stores on ([ADR-061](adr/ADR-061-store-edition-for-the-lab-slice.md)) | S6 |
| 5 | Outside code is not accepted until the licence line is decided ([ADR-062](adr/ADR-062-commercial-decisions-held-open.md)). Issues and security reports are welcome | S2 |
| 6 | This plan is public. Prices, legal advice and who holds which key are not | This page |

Held until the owner says otherwise:

- Test keys are used until the key ceremony.
- No x86-64 Linux machine is bought or rented before the bench, unless CI proves too slow.
- Whether install media is an ISO is decided in the design pass of S5, because key enrolment runs from the installer ([ADR-053](adr/ADR-053-secure-boot-own-keys.md)).

## 4. What the virtual machine cannot show

Real firmware and its key enrolment, a hardware TPM, real-time latency, the network cards, a watchdog reset, a power cut during an update, and boot and update times. They are the bench's, in step S11. The [risk register](91-risks-and-actions.md#2-actions) records what the virtual machine showed for action A15.

## Changes

- 2026-12-10: first version.
- 2026-12-12: step S1 is done. The bill of materials is with the owner, who orders from it in step O2. It is not published.
- 2026-12-13: step S2 is done. The [security policy](../../SECURITY.md), the [contribution rules](../../CONTRIBUTING.md), the [code of conduct](../../CODE_OF_CONDUCT.md), the [threat model template](../security/threat-model-template.md), the [reader's threat model](../../agents/c14n/THREAT-MODEL.md), [how a vulnerability is handled](../security/vulnerability-handling.md) and the [evidence index](../security/evidence-index.md) are in the repository. The threat model records seven gaps for the owner to place.
- 2026-12-13: step S3 is built. The [test machine](../../tests/machine/README.md) runs 14 checks with 24 controls on stand-in images, and [ADR-066](adr/ADR-066-images-tested-in-a-virtual-machine-first.md) records the arrangement. Its "done when" is reworded, on the owner's word: until S7 the rotation half of criterion 4 is checked as what is true today, and S7's row says that it turns that check around. The step is done when its first CI run passes.
- 2026-12-14: step S3 is done. Its CI job ran on the push of the change and on its merge, and passed both times with hardware virtualisation. What the two runs showed is in the test machine's [threat model](../../tests/machine/THREAT-MODEL.md), section 10.
- 2026-12-15: step S4 is done. [Module certificates](../security/module-certificates.md) records the operating environments each certificate covers. Ubuntu 26.04 is vendor-affirmed for Go's module and listed for no AWS-LC module, and the Rust crate does not bundle the source AWS-LC's certificate names. Step S14 starts from those two facts.
- 2026-12-16: step O1 is withdrawn. The owner decided on 2026-12-15 that the questions to Canonical are not sent ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)). Part A is closed, and step S5 may start. Choice 3 no longer waits on Canonical: a public mirror waits until a release is scoped.
- 2026-12-17: step S5 is started. The core image's definition is in [os/core/](../../os/core/README.md). The test machine builds its generic variant with mkosi at a pinned upstream commit, signs it with the test key and boots it as it is built: one check for exit criterion 1, with two controls, reads the image itself. The owner decided that CI may build the image and keep nothing of it ([ADR-069](adr/ADR-069-ci-builds-the-core-image-and-keeps-nothing.md)). The step is done when the rest of its row is: the real-time variant and the check for criterion 2, two builds with the same hashes, the SBOM and the install media.
