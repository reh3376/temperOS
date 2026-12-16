# temperOS Risks, Actions and Open Items

| | |
|---|---|
| Version | 0.2 |
| Date | 2026-12-07 |
| Owner | Roger Henley |

## Summary

The biggest technical risk is durability under correlated power loss, and the design already keeps it out of the broker's hands. The biggest delivery risks are the scope against one person plus coding agents, and FxTS features that the first contracts need and that are not built. The biggest business risks are the name (a pending "TEMPER" trademark application and the Portuguese meaning of "temperos") and Canonical's terms for a rebranded image. Eight decisions are open and are listed in section 3. Everything else in this file is an action or a detail to set during Phases 0 and 1.

## 1. Risk register

Likelihood and impact: H high, M medium, L low.

| ID | Risk | L | I | Mitigation | Check point |
|---|---|---|---|---|---|
| R1 | NATS JetStream loses acknowledged writes under correlated power failure or file corruption (Jepsen, NATS 2.12.1) | M | H | Durability owned by the data plane agent; release only on an upstream commit at the required level; idempotent stores with recorded conflicts; destructive tests. The four issues Jepsen left open were still open on 2026-12-07 | Phase 1 exit |
| R2 | "TEMPER" trademark conflict: Unnbound Inc's pending Class 42 application (filed 2025-12-10); Tempered Networks registrations in network security | M | H | Attorney clearance in Classes 9 and 42; consider an intent-to-use filing; Metallurgy as the fallback | Before public launch |
| R3 | "temperos" means "seasonings" in Portuguese; spice brands share the word; search results dominated by food | H | M | Consistent "temperOS" styling and context; decide market strategy for Brazil and Portugal | Phase 0 |
| R4 | Canonical objects to a rebranded image built from its binaries, or its terms for Ubuntu Pro do not fit a plant. No public precedent covers a free download of such an image, and Canonical has not been asked ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)) | M | H | Accepted by the owner on 2026-12-15 without asking. Development builds do not leave the owner's machines; how a release ships is decided when one is scoped; the image definition stays portable; Debian is the recorded fallback ([ADR-052](adr/ADR-052-ubuntu-now-debian-fallback.md)) | When a release is scoped |
| R5 | Scope is large for one person plus coding agents | H | H | No release promised; bench proofs first; contracts first; vertical slice first; defaults behind conformance suites so work can be shared or bought ([ADR-048](adr/ADR-048-delivery-solo-no-release-promised.md)) | Every phase gate |
| R6 | Rust skills for the core agents | M | M | Keep the core small; language-neutral contracts; external review of core code | Phase 0 |
| R7 | Velocitty is weeks old, has no security policy file yet, and is outside Ubuntu Pro coverage | M | L | Pin a tested version; track as a third-party component; keep the stock terminal as fallback | Each point release |
| R8 | Velocitty dependencies (`python3-xapp`, `xapp-symbolic-icons`) missing from the Ubuntu 26.04 archive | M | L | Confirm; package in the engineering layer if missing | Phase 4 |
| R9 | TSN hardware availability and configuration complexity | M | M | Hardware profile with a conformance suite; Qbv scheduling deferred to Phase 4; network cards with hardware offload (Intel i226) on the bench | Phase 1 and 4 |
| R10 | Correlated power loss takes out all three plant nodes | M | M | Separate power feeds; agent logs remain the guarantee; lines and kiosks keep running | Phase 2 outage drill |
| R11 | Strict spec enforcement blocks production during an incident | M | H | Signed, time-limited break-glass; drills; specs reviewed before release | Phase 1 and 2 |
| R12 | Remote-access relay or broker down during an emergency | L | H | Emergency fallback still to be decided (see section 3) | Phase 2 |
| R13 | NATS project governance changes again (2025 licensing dispute, since settled under CNCF and Apache 2.0) | L | M | Transport behind an FxTS contract; alternatives can pass the same suite | Annual review |
| R14 | EU CRA obligations apply as soon as temperOS is sold in the EU. An operating system is an important product in Class I, no harmonised standard is cited for it yet, and IEC 62443 gives no presumption of conformity | H | H | The conformity route is decided with counsel before any EU offer; IEC 62443-4-1 evidence is recorded from the first commit of code; SBOMs and a reporting process are ready before any EU sale ([ADR-062](adr/ADR-062-commercial-decisions-held-open.md)) | Before any EU offer |
| R15 | Customers expect temperOS itself to be "CMMC certified" | M | M | Clear positioning: CMMC certifies organizations; temperOS provides the controls and the mapping | Phase 3 |
| R16 | TimescaleDB licensing. The archive's Apache-only build has no compression, continuous aggregates or retention policies. The Community edition's licence permits embedding only where the customer may not define or modify the database schema | H | M | The lab slice runs the Apache-only build; the storage contract stays engine-neutral; counsel reads the licence when a release is scoped ([ADR-061](adr/ADR-061-store-edition-for-the-lab-slice.md)) | When a release is scoped |
| R17 | One GNSS-locked grandmaster per site is a single point of failure, and GNSS can be jammed or spoofed | M | H | A stated holdover figure for the grandmaster; degraded clock quality recorded on every value; NTP fallback from the plant tier; whether a second reference is needed is decided from Phase 1 measurements | Phase 1 |
| R18 | Forge and FxTS maturity. Signed approvals, the registry, a conformance driver for separate processes, the frameworks for the first contracts, FSMTS, forge-mes in Go and forge-display are designed and not built | H | H | The FxTS work is pulled forward in Forge as Phase 0 work; FSMTS and forge-display are entry conditions for Phase 2; temperOS pins a Forge version ([ADR-050](adr/ADR-050-fxts-work-pulled-forward.md), [ADR-051](adr/ADR-051-fsmts-and-forge-as-it-stands.md)) | Phase 0, Part B; Phase 2 entry |
| R19 | Platform health data travels the pipeline it reports on, so a stalled pipeline can hide its own alarm | M | M | An alarm path that does not depend on the data pipeline, defined with the first health data | Phase 1 |
| R20 | Drives that do not honour a flush lose acknowledged writes on power loss. In the reference study 13 of 15 SSDs misbehaved under power faults | M | H | The power-cut rig qualifies drive models; the hardware profile lists the qualified drives; the zero-loss claim holds only on those ([ADR-059](adr/ADR-059-scope-of-the-zero-loss-claim.md)) | Phase 0, Part B; Phase 1 |
| R21 | Shipping services as sysext layers goes against the systemd manual's advice and may not hold for a stateful service | M | H | One stateful service is proven as a layer on the bench before anything is built on it; the recorded fallback is portable services or containers ([ADR-054](adr/ADR-054-role-layers-on-proof.md)) | Phase 0, Part B |
| R22 | Validated FIPS modules for Ubuntu 26.04 do not exist yet, and Canonical marks the real-time kernel as incompatible with its FIPS services | H | H | CUI only on generic-kernel nodes; no FIPS claim until modules are validated; validated modules in temperOS's own code; the question is with Canonical ([ADR-060](adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md)) | Phase 3 |

## 2. Actions

### Done

| Action | Date |
|---|---|
| Registered temperos.dev and temper-os.com | 2026-12-07 |
| Preliminary knockout search on the name temperOS | 2026-12-07 |
| Plan review of the design baseline, and the interview that followed it | 2026-12-07 |
| Team size and funding set: one person plus coding agents, no outside funding assumed. This was A5, closed by [ADR-048](adr/ADR-048-delivery-solo-no-release-promised.md) | 2026-12-07 |
| Repository set to merge commits only ([ADR-064](adr/ADR-064-baseline-versions-merges-and-rules.md)) | 2026-12-07 |
| A Rust program and a Go program each reproduce, byte for byte, the spec hash of every document in Forge that records one: Go in Forge's `c14n` package, Rust in temperOS's `fxts-c14n` crate ([agents/c14n](../../agents/c14n/)), both held to Forge's vectors at the commit in [contracts/forge.pin](../../contracts/forge.pin). This was A11 ([ADR-050](adr/ADR-050-fxts-work-pulled-forward.md)) | 2026-12-09 |
| What the certificates of Go's cryptographic module and of AWS-LC cover is on record: [module certificates](../security/module-certificates.md). Ubuntu 26.04 is vendor-affirmed for Go's module and is listed for no AWS-LC module. No claim is made from it. This was A14 ([ADR-060](adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md)) | 2026-12-15 |
| Research on Docker's sandbox and microVM tooling, with prototypes. It is not a way to boot temperOS images: a sandbox runs Docker's own kernel under a container image and has no setting for a kernel, firmware, a disk image, Secure Boot or a TPM. Images are booted and tested in a QEMU virtual machine with OVMF's Secure Boot firmware and a software TPM (swtpm), as systemd, Ubuntu Core, Flatcar and Fedora CoreOS do; on a machine that is not Linux, a container holds the tools and the guest is emulated. On a stand-in built from Ubuntu's two kernel variants and signed with a throwaway key, that machine expressed exit criteria 1 to 4 of [Phase 0, Part B](90-roadmap.md#phase-0-part-b-prove-then-write-contracts) as checks. The stand-in passed criteria 1 and 2, including the kernel's half of the bench test in [ADR-053](adr/ADR-053-secure-boot-own-keys.md), and both rollback cases of criterion 3 with a new kernel image as the update and no second root partition. Corrected on 2026-12-13 ([ADR-066](adr/ADR-066-images-tested-in-a-virtual-machine-first.md)): the second of those cases was reverted by the boot counter and not by an agent, because its health check ran before the boot was marked good. The test machine of step S3 checks the agent's revert on a boot that was marked good first. Its encrypted partition unlocked from the software TPM unattended across those updates. A key bound to the literal Secure Boot measurement stayed locked after a signing-key rotation; the signed measurement policy that ADR-053 chooses was not built. These runs are not the bench proofs: real firmware and key enrolment, a hardware TPM, real-time latency, the watchdog and power cuts stay with the bench (A12). The same machine on a CI runner with hardware virtualisation is not yet tried. This was A15 | 2026-12-10 |

### Open

| ID | Action | Phase |
|---|---|---|
| A1 | Engage a trademark attorney for clearance of temperOS in Classes 9 and 42 (US, EU, and Brazil if targeted); ask about Unnbound's pending TEMPER application and an intent-to-use filing | 0 |
| A2 | When a release that uses Ubuntu Pro is planned, ask Canonical the five questions on it: Pro content inside images, devices that never attach, hardware Canonical has not certified, a dated FIPS roadmap for 26.04 including the real-time kernel, and what the device fee covers. The two questions on redistributing a rebranded image are dropped ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)) | When a release is scoped |
| A3 | Check temperos.io availability at a registrar (the registry lookup was inconclusive) and decide whether to register it | 0 |
| A4 | Reserve the temperOS organization name on GitHub (or the chosen code host) | 0 |
| A6 | Choose the SBOM format. Hold the key ceremony and set custody for the signing keys, which are also the keys enrolled in firmware ([ADR-053](adr/ADR-053-secure-boot-own-keys.md)) | 0, Part B |
| A7 | Re-check the status of Jepsen's NATS findings against the current NATS release line. Checked on 2026-12-07: the four issues Jepsen left open were all still open. Repeat before Phase 1 exit | 1 |
| A8 | Confirm Velocitty's dependencies in the Ubuntu 26.04 archive | 1 |
| A9 | Watch the status of Unnbound's TEMPER application | Ongoing |
| A10 | Watch Velocitty for a security policy and release cadence | Ongoing |
| A12 | Order the bench: two or three x86-64 machines with TPM 2.0, Intel i226 cards and candidate drives with power-loss protection, plus a power-cut controller ([ADR-063](adr/ADR-063-lab-bench-first.md)) | 0, Part B |
| A13 | Ask counsel about the licence line and the CRA conformity route, the schema condition in the TimescaleDB licence, and whether a remote-access relay transmits CUI ([ADR-062](adr/ADR-062-commercial-decisions-held-open.md), [ADR-061](adr/ADR-061-store-edition-for-the-lab-slice.md)) | When a release is scoped; the relay question before the Phase 2 pilot |

## 3. Open decisions

Eight decisions are open. Each has a point by which it must be taken.

| # | Decision | Decide by | Record |
|---|---|---|---|
| 1 | The emergency fallback for remote access | Before the Phase 2 pilot | [ADR-029](adr/ADR-029-brokered-jit-remote-access.md) |
| 2 | Who operates the remote-access relay, and where session recordings are stored | Before the Phase 2 pilot | [ADR-062](adr/ADR-062-commercial-decisions-held-open.md) |
| 3 | The licence line, and the conformity route under the EU Cyber Resilience Act | Before any offer in the EU | [ADR-062](adr/ADR-062-commercial-decisions-held-open.md) |
| 4 | The long-life support promise | When a release is scoped | [ADR-062](adr/ADR-062-commercial-decisions-held-open.md) |
| 5 | Who owns the platform key at a site, and how a recovery key is obtained when the plant is cut off | Phase 1, with the identity work | [ADR-053](adr/ADR-053-secure-boot-own-keys.md) |
| 6 | The remedy for a dead disk on an edge gateway or an area server | Phase 1 exit | [ADR-059](adr/ADR-059-scope-of-the-zero-loss-claim.md) |
| 7 | The scope of a first release | After the lab slice passes its power-cut tests | [ADR-048](adr/ADR-048-delivery-solo-no-release-promised.md) |
| 8 | On what terms a release built from Ubuntu's packages is redistributed, and whether Canonical is asked | When a release is scoped | [ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md) |

**Emergency remote access fallback.** When the remote relay or the broker is down during an emergency, the choices are:

1. On-site access only, with no remote path.
2. A pre-staged out-of-band path (for example cellular) that stays disabled until someone on site enables it physically, for example with a key switch, and that is recorded like any other session.

Decide before the Phase 2 pilot.

## 4. Details deferred to the specs

These are not open decisions; they are values and schemas to set during Phases 0 and 1.

| Item | Where |
|---|---|
| Construction of `value_id` and the payload digest; clock quality thresholds; default retention periods; the remedy for a dead disk | [Spec 10](specs/10-time-and-data.md#9-details-to-specify-in-phase-0-and-phase-1) |
| NATS topology details; commit-ack batching; subject rules; MQTT 5 payload schema; controller acknowledgement patterns | [Spec 20](specs/20-transport-and-integration.md#6-details-to-specify-in-phase-0-and-phase-1) |
| Spec signing roles; layer manifest; container admission; break-glass caps | [Spec 30](specs/30-governance-and-fxts-contracts.md#8-details-to-specify-in-phase-0) |
| PKI design; platform key ownership and recovery keys; confinement profiles; triage timelines; SL3 gap analysis | [Spec 40](specs/40-security.md#11-details-to-specify) |
| Archive snapshot process; the node's update agent; health checks; hardware profile values; kiosk compositor | [Spec 50](specs/50-lifecycle-build-release.md#8-details-to-specify-in-phase-0-and-phase-1) |
| Model promotion evidence; inference API; store replication and failover tooling | [Spec 60](specs/60-platform-services.md#8-details-to-specify) |

## 5. Changes in version 0.2

- R4 and R5 are restated, and R14 is raised to high impact.
- R16 to R22 are added.
- A5 is closed. A2, A6 and A7 are restated. A11 to A15 are added.
- Section 3 lists seven open decisions. Version 0.1 listed one.

## 6. Changes since version 0.2

- 2026-12-09: A11 is done.
- 2026-12-10: A15 is done. Docker's microVM tooling has no part in booting images. Images are booted and tested in a QEMU virtual machine with a software TPM.
- 2026-12-13: A15's row is corrected. Its second rollback case was reverted by the boot counter, not by an agent ([ADR-066](adr/ADR-066-images-tested-in-a-virtual-machine-first.md)).
- 2026-12-14: the second tier is the area server, and the line store is the area store; the "line or cell server" wording is replaced ([ADR-067](adr/ADR-067-area-server-replaces-line-or-cell-server.md)). No requirement changes.
- 2026-12-15: A14 is done. Ubuntu 26.04 is not among the environments either module was tested on: it is vendor-affirmed for Go's module and listed for no AWS-LC module ([module certificates](../security/module-certificates.md)).
- 2026-12-16: the questions to Canonical are not sent, on the owner's decision of 2026-12-15 ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)). R4 is accepted without asking, and its check point moves to the day a release is scoped. A2 becomes the five questions on Ubuntu Pro, with no date. How a release is redistributed is open decision 8.
