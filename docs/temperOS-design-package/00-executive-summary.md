# temperOS: Executive Summary

| | |
|---|---|
| Document | temperOS design package, executive summary |
| Version | 0.2 |
| Date | 2026-12-07 |
| Owner | Roger Henley |
| Status | Baseline version 0.2. A plan review on 2026-12-07 found the design sound in direction and not ready to execute. Version 0.2 records the 18 decisions that followed. No release is promised yet. Open decisions are listed in [91-risks-and-actions.md](91-risks-and-actions.md#3-open-decisions). Name pending trademark clearance. |

## Conclusions first

1. **temperOS is a Linux distribution for manufacturing, built around the Forge framework.** Its purpose is to put the collection, governance, storage, curation and service of reliable, temporally correct data at the user's fingertips, on every tier of a plant, and to let new technology in without disturbing the base system.

2. **It is not "Forge installed on Ubuntu."** Four capabilities live inside the operating system on every node, because they cannot be added reliably after the fact: a time authority, a data plane agent that owns durability, an FxTS governance agent, and hardware-rooted identity. Everything else is a signed role layer or a governed container.

3. **Temporal correctness is designed in, not bolted on.** A GNSS-locked PTP hierarchy, TAI as the stored time scale, two timestamps on every value, bitemporal append-only history, and a deterministic identity for every value mean the system can always answer "what happened, when, and when did we know it."

4. **Durability belongs to temperOS, not to the message broker.** NATS JetStream carries data between tiers. The Rust data plane agent writes every value to its own fsync'd log first and releases it only when the upstream store confirms the commit at the level its tier requires, which at the plant is two of three nodes. Independent testing of JetStream showed acknowledged writes can be lost on correlated power failure under default settings, which is exactly what a plant experiences. The claim covers power cuts, network partitions and the loss of one plant node. It does not cover a dead disk on an edge gateway or an area server, which can lose values that the tier above has not yet confirmed ([ADR-059](adr/ADR-059-scope-of-the-zero-loss-claim.md)).

5. **Governance is enforced by specifications, not by hand-maintained tables or tribal knowledge.** FxTS contracts define storage, transport, drivers, boundary profiles, hardware, remote access and the local APIs. Any implementation that passes the contract's conformance suite can plug in. That is the mechanism for adopting new technology quickly. Parts of FxTS that these contracts need are not built yet, and that work comes first ([ADR-050](adr/ADR-050-fxts-work-pulled-forward.md)).

6. **The security baseline is IEC 62443-4-1 and 4-2 at Security Level 2, with a path to SL3, and CMMC-ready controls.** That is what aerospace and defense supply chains and the EU Cyber Resilience Act ask for. Two limits are stated. CUI lives only on generic-kernel nodes, and FIPS is promised only once validated modules exist for the base ([ADR-060](adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md)).

7. **The business model is open core, and its terms are not settled.** The intent is that the core, contracts, conformance suites and reference implementations are Apache 2.0, that one site runs entirely free, and that enterprises pay for multi-site scale, certified long-life builds, compliance packs and support. Development builds use Ubuntu 26.04 LTS. Redistribution terms, the long-life support promise and the licence line are open. Canonical is asked about Ubuntu Pro only when a release that uses it is planned ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)). Debian is the recorded fallback ([ADR-052](adr/ADR-052-ubuntu-now-debian-fallback.md), [ADR-062](adr/ADR-062-commercial-decisions-held-open.md)).

8. **The first milestone proves the riskiest decisions on real equipment.** A lab rig with real PLCs, a PTP grandmaster and a TSN switch runs destructive power-cut and partition tests before temperOS touches a production batch line. The work starts smaller, on a bench of two or three machines that proves the boot chain, the update path and the layer approach ([ADR-063](adr/ADR-063-lab-bench-first.md)).

9. **No release is promised yet.** temperOS is built by one person directing coding agents. The lab slice is a research milestone, and the scope of a first release is set after it passes its power-cut tests ([ADR-048](adr/ADR-048-delivery-solo-no-release-promised.md)).

## Why an operating system and not an application

Manufacturing data fails in ways that applications cannot fix from above:

- **Time.** If the clock that stamps a value is wrong, every later analysis inherits the error. Clock discipline, PTP hardware timestamping and TSN scheduling are kernel and NIC concerns.
- **Durability.** A plant loses power to whole racks at once. Data survives only if the first write on the first node is durable and every hop is acknowledged end to end.
- **Governance drift.** Configuration that can be changed by hand will be. A governance agent that validates every layer, spec and configuration at boot and on every change keeps the system in a known, conformant state.
- **Identity.** Every node, layer and person needs a verifiable identity before any of the above can be trusted.

Putting these four into the OS image, identical on every tier, is the design's central bet.

## temperOS at a glance

| Tier | Role | Kernel | Typical workload |
|---|---|---|---|
| Edge gateway | Beside the PLCs, CNCs and instruments | PREEMPT_RT | Protocol drivers, 7-day store-and-forward log, PTP slave, TSN scheduling |
| Area server | One area | PREEMPT_RT | PTP boundary clock, area store (TimescaleDB), area-level state engines |
| Plant server (3-node cluster) | The site hub | Generic | Historian, MES, spec registry, update server, identity, access gateway, AI services |
| Operator station | HMI | Generic | Locked Wayland kiosk running forge-display |
| Engineering station | Engineering and design | Generic | GNOME desktop, forge-display designer, Velocitty terminal |
| Enterprise (optional) | Above the plants | Generic | Fleet view, enterprise spec floors, cross-site analytics |

Every node runs the same read-only A/B core image (in a real-time or generic kernel variant) and gets its role from signed systemd-sysext layers. A node that holds CUI runs the generic kernel, whatever its tier. The layer approach is on proof in Phase 0 ([ADR-054](adr/ADR-054-role-layers-on-proof.md)).

## The decisions that matter most

| Decision | Record |
|---|---|
| Minimal read-only core plus signed role layers on Ubuntu 26.04 LTS | [ADR-002](adr/ADR-002-core-plus-role-layers.md), [ADR-003](adr/ADR-003-image-based-ubuntu-server.md), [ADR-005](adr/ADR-005-ubuntu-2604-and-kernel-variants.md) |
| Four core agents on every node, written in Rust | [ADR-004](adr/ADR-004-core-agent-scope.md), [ADR-006](adr/ADR-006-rust-core-go-above.md) |
| Dual timestamps, TAI storage, bitemporal append-only history | [ADR-008](adr/ADR-008-dual-timestamps.md), [ADR-010](adr/ADR-010-tai-time-scale.md), [ADR-011](adr/ADR-011-bitemporal-append-only.md) |
| NATS JetStream as carrier, durability owned by the data plane agent | [ADR-017](adr/ADR-017-nats-transport-agent-durability.md) |
| Everything pluggable behind FxTS contracts with conformance suites | [ADR-012](adr/ADR-012-storage-contract.md), [ADR-018](adr/ADR-018-boundary-contract-two-profiles.md), [ADR-019](adr/ADR-019-driver-contract.md), [ADR-040](adr/ADR-040-hardware-profiles.md) |
| Specs enforced, with a signed break-glass override | [ADR-022](adr/ADR-022-enforcement-break-glass.md) |
| IEC 62443 SL2 baseline, CMMC-ready, CUI enclave | [ADR-027](adr/ADR-027-security-baseline.md), [ADR-030](adr/ADR-030-cui-enclave.md) |
| Open core, one site free | [ADR-043](adr/ADR-043-open-core-licensing.md), [ADR-044](adr/ADR-044-open-core-line.md) |
| No release promised yet; Phase 0 in two parts | [ADR-048](adr/ADR-048-delivery-solo-no-release-promised.md), [ADR-049](adr/ADR-049-phase-0-in-two-parts.md) |
| Value identity with recorded conflicts; two of three plant nodes for a confirmed commit; the scope of the zero-loss claim | [ADR-055](adr/ADR-055-value-identity-and-conflicts.md), [ADR-056](adr/ADR-056-confirmed-commit-durability-level.md), [ADR-059](adr/ADR-059-scope-of-the-zero-loss-claim.md) |
| temperOS's own Secure Boot keys; Ubuntu now, Debian as the fallback | [ADR-053](adr/ADR-053-secure-boot-own-keys.md), [ADR-052](adr/ADR-052-ubuntu-now-debian-fallback.md) |

The full set of 69 decisions is indexed in [adr/README.md](adr/README.md).

## What happens next

Phase 0 has two parts ([ADR-049](adr/ADR-049-phase-0-in-two-parts.md)). Part A is done ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)):

1. Version 0.2 of this package is merged.
2. A Rust program and a Go program each reproduce the hash of an approved FxTS spec.
3. The written questions to Canonical are not sent. The five on Ubuntu Pro wait for a release that uses it.

Trademark clearance for "temperOS" in Classes 9 and 42 (US, EU, and Brazil if it is a target market) is still open. Domains temperos.dev and temper-os.com are registered.

Part B is the work now. First the bench proofs: boot with temperOS's own keys, one stateful service as a signed layer, rollback after boot, and disk unlock across an update. Then the FxTS work in Forge. Then the first contracts.

The phased plan with exit criteria is in [90-roadmap.md](90-roadmap.md).

## Top risks

| Risk | Mitigation |
|---|---|
| Broker durability under correlated power loss | Agent-owned durability; destructive power-cut tests are a Phase 1 exit criterion |
| "TEMPER" trademark conflict and the Portuguese meaning of "temperos" | Attorney clearance before public launch; "Metallurgy" held as a fallback name |
| Canonical's view of a rebranded image, and its terms for Ubuntu Pro | Not asked, on the owner's decision ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)); nothing is redistributed before a release is scoped; Debian is the recorded fallback |
| Scope is large for one person plus coding agents | No release promised; bench proofs first; contracts first; everything else behind conformance suites |
| FxTS features that the first contracts need are not built | The work is pulled forward in Forge; no contract is called signed before FxTS can sign it |
| Default terminal (Velocitty) is weeks old | Pinned, tracked third-party component with a fallback terminal |

The full register is in [91-risks-and-actions.md](91-risks-and-actions.md).

## Changes since version 0.2

- 2026-12-14: the second tier is the area server, and the line store is the area store; the "line or cell server" wording is replaced ([ADR-067](adr/ADR-067-area-server-replaces-line-or-cell-server.md)). No requirement changes.
- 2026-12-16: the questions to Canonical are not sent, and Part A is done ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)). Part B is the current work.
- 2026-12-17: CI may build the core image, and keeps nothing of it. A build that is made and deleted on a throwaway runner is handed to nobody ([ADR-069](adr/ADR-069-ci-builds-the-core-image-and-keeps-nothing.md)). No requirement changes.
