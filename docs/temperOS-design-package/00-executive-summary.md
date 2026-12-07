# temperOS: Executive Summary

| | |
|---|---|
| Document | temperOS design package, executive summary |
| Version | 0.1 (design baseline) |
| Date | 2026-12-07 |
| Owner | Roger Henley |
| Status | Baseline. All design questions from the 2026-12-07 interview are closed except the emergency remote-access fallback. Name pending trademark clearance. |

## Conclusions first

1. **temperOS is a Linux distribution for manufacturing, built around the Forge framework.** Its purpose is to put the collection, governance, storage, curation and service of reliable, temporally correct data at the user's fingertips, on every tier of a plant, and to let new technology in without disturbing the base system.

2. **It is not "Forge installed on Ubuntu."** Four capabilities live inside the operating system on every node, because they cannot be added reliably after the fact: a time authority, a data plane agent that owns durability, an FxTS governance agent, and hardware-rooted identity. Everything else is a signed role layer or a governed container.

3. **Temporal correctness is designed in, not bolted on.** A GNSS-locked PTP hierarchy, TAI as the stored time scale, two timestamps on every value, bitemporal append-only history, and a deterministic identity for every value mean the system can always answer "what happened, when, and when did we know it."

4. **Durability belongs to temperOS, not to the message broker.** NATS JetStream carries data between tiers. The Rust data plane agent writes every value to its own fsync'd log first and releases it only when the upstream store confirms the commit. Independent testing of JetStream showed acknowledged writes can be lost on correlated power failure under default settings, which is exactly what a plant experiences.

5. **Governance is enforced by specifications, not by hand-maintained tables or tribal knowledge.** FxTS contracts define storage, transport, drivers, boundary profiles, hardware, remote access and the local APIs. Any implementation that passes the contract's conformance suite can plug in. That is the mechanism for adopting new technology quickly.

6. **The security baseline is IEC 62443-4-1 and 4-2 at Security Level 2, with a path to SL3, and CMMC-ready controls.** That makes temperOS sellable into aerospace and defense supply chains and positions it for the EU Cyber Resilience Act.

7. **The business model is open core.** The core, contracts, conformance suites and reference implementations are Apache 2.0. One site runs entirely free. Enterprises pay for multi-site scale, certified long-life builds, compliance packs and support. temperOS is built on Ubuntu 26.04 LTS under a Canonical agreement, with Ubuntu Pro for Devices providing long-life security maintenance.

8. **The first milestone proves the riskiest decisions on real equipment.** A lab rig with real PLCs, a PTP grandmaster and a TSN switch runs destructive power-cut and partition tests before temperOS touches a production batch line.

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
| Line / cell server | One line or cell | PREEMPT_RT | PTP boundary clock, line store (TimescaleDB), line-level state engines |
| Plant server (3-node cluster) | The site hub | Generic | Historian, MES, spec registry, update server, identity, access gateway, AI services |
| Operator station | HMI | Generic | Locked Wayland kiosk running forge-display |
| Engineering station | Engineering and design | Generic | GNOME desktop, forge-display designer, Velocitty terminal |
| Enterprise (optional) | Above the plants | Generic | Fleet view, enterprise spec floors, cross-site analytics |

Every node runs the same read-only A/B core image (in a real-time or generic kernel variant) and gets its role from signed systemd-sysext layers.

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

The full set of 47 decisions is indexed in [adr/README.md](adr/README.md).

## What happens next

Phase 0 (foundations) starts now. The immediate actions are:

1. Trademark clearance for "temperOS" in Classes 9 and 42 (US, EU, and Brazil if it is a target market). Domains temperos.dev and temper-os.com are registered.
2. Open the conversation with Canonical about an embedding or partner agreement and Ubuntu Pro for Devices pricing.
3. Write the first FxTS contracts: the four core agents' local APIs, storage, transport, driver and hardware profile.
4. Produce a signed mkosi build of the core image in both kernel variants, with A/B update, rollback and an SBOM.

The phased plan with exit criteria is in [90-roadmap.md](90-roadmap.md).

## Top risks

| Risk | Mitigation |
|---|---|
| Broker durability under correlated power loss | Agent-owned durability; destructive power-cut tests are a Phase 1 exit criterion |
| "TEMPER" trademark conflict and the Portuguese meaning of "temperos" | Attorney clearance before public launch; "Metallurgy" held as a fallback name |
| Canonical agreement terms | Engage in Phase 0; fall back to customers supplying their own Ubuntu Pro if needed |
| Scope is large relative to a small team | Contracts first, vertical slice first, everything else behind conformance suites |
| Default terminal (Velocitty) is weeks old | Pinned, tracked third-party component with a fallback terminal |

The full register is in [91-risks-and-actions.md](91-risks-and-actions.md).
