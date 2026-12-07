# temperOS Risks, Actions and Open Items

| | |
|---|---|
| Version | 0.1 (design baseline) |
| Date | 2026-12-07 |
| Owner | Roger Henley |

## Summary

The biggest technical risk is durability under correlated power loss, and the design already keeps it out of the broker's hands. The biggest business risks are the name (a pending "TEMPER" trademark application and the Portuguese meaning of "temperos") and the terms of the Canonical agreement. One design decision is still open: the emergency fallback for remote access when the relay or broker is down. Everything else in this file is an action or a detail to set during Phases 0 and 1.

## 1. Risk register

Likelihood and impact: H high, M medium, L low.

| ID | Risk | L | I | Mitigation | Check point |
|---|---|---|---|---|---|
| R1 | NATS JetStream loses acknowledged writes under correlated power failure or file corruption (Jepsen, NATS 2.12.1) | M | H | Durability owned by the data plane agent; release only on upstream commit; idempotent stores; destructive tests | Phase 1 exit |
| R2 | "TEMPER" trademark conflict: Unnbound Inc's pending Class 42 application (filed 2025-12-10); Tempered Networks registrations in network security | M | H | Attorney clearance in Classes 9 and 42; consider an intent-to-use filing; Metallurgy as the fallback | Before public launch |
| R3 | "temperos" means "seasonings" in Portuguese; spice brands share the word; search results dominated by food | H | M | Consistent "temperOS" styling and context; decide market strategy for Brazil and Portugal | Phase 0 |
| R4 | Canonical agreement terms or cost unworkable | M | H | Engage in Phase 0; fallback where customers supply their own Ubuntu Pro | Phase 0 |
| R5 | Scope is large relative to a small team | H | H | Contracts first; vertical slice first; defaults behind conformance suites so work can be shared or bought | Every phase gate |
| R6 | Rust skills for the core agents | M | M | Keep the core small; language-neutral contracts; external review of core code | Phase 0 |
| R7 | Velocitty is weeks old, has no security policy file yet, and is outside Ubuntu Pro coverage | M | L | Pin a tested version; track as a third-party component; keep the stock terminal as fallback | Each point release |
| R8 | Velocitty dependencies (`python3-xapp`, `xapp-symbolic-icons`) missing from the Ubuntu 26.04 archive | M | L | Confirm; package in the engineering layer if missing | Phase 4 |
| R9 | TSN hardware availability and configuration complexity | M | M | Hardware profile with a conformance suite; Qbv scheduling deferred to Phase 4 | Phase 1 and 4 |
| R10 | Correlated power loss takes out all three plant nodes | M | M | Separate power feeds; agent logs remain the guarantee; lines and kiosks keep running | Phase 2 outage drill |
| R11 | Strict spec enforcement blocks production during an incident | M | H | Signed, time-limited break-glass; drills; specs reviewed before release | Phase 1 and 2 |
| R12 | Remote-access relay or broker down during an emergency | L | H | Emergency fallback still to be decided (see section 3) | Phase 2 |
| R13 | NATS project governance changes again (2025 licensing dispute, since settled under CNCF and Apache 2.0) | L | M | Transport behind an FxTS contract; alternatives can pass the same suite | Annual review |
| R14 | EU CRA obligations apply as soon as temperOS is sold in the EU | H | M | IEC 62443-4-1 process, SBOMs and a reporting process ready before any EU sale | Phase 3 |
| R15 | Customers expect temperOS itself to be "CMMC certified" | M | M | Clear positioning: CMMC certifies organizations; temperOS provides the controls and the mapping | Phase 3 |

## 2. Actions

### Done

| Action | Date |
|---|---|
| Registered temperos.dev and temper-os.com | 2026-12-07 |
| Preliminary knockout search on the name temperOS | 2026-12-07 |

### Open

| ID | Action | Phase |
|---|---|---|
| A1 | Engage a trademark attorney for clearance of temperOS in Classes 9 and 42 (US, EU, and Brazil if targeted); ask about Unnbound's pending TEMPER application and an intent-to-use filing | 0 |
| A2 | Contact Canonical about an embedding or partner agreement and Ubuntu Pro for Devices pricing | 0 |
| A3 | Check temperos.io availability at a registrar (the registry lookup was inconclusive) and decide whether to register it | 0 |
| A4 | Reserve the temperOS organization name on GitHub (or the chosen code host) | 0 |
| A5 | Set team size and funding so roadmap phases can get durations | 0 |
| A6 | Choose the SBOM format and the signing-key custody approach | 0 |
| A7 | Re-check the status of Jepsen's NATS findings against the current NATS release line | 1 |
| A8 | Confirm Velocitty's dependencies in the Ubuntu 26.04 archive | 1 |
| A9 | Watch the status of Unnbound's TEMPER application | Ongoing |
| A10 | Watch Velocitty for a security policy and release cadence | Ongoing |

## 3. Open design decision

**Emergency remote access fallback.** When the remote relay or the broker is down during an emergency, the choices are:

1. On-site access only, with no remote path.
2. A pre-staged out-of-band path (for example cellular) that stays disabled until someone on site enables it physically, for example with a key switch, and that is recorded like any other session.

Decide before the Phase 2 pilot.

## 4. Details deferred to the specs

These are not open decisions; they are values and schemas to set during Phases 0 and 1.

| Item | Where |
|---|---|
| `value_id` hash construction; clock quality thresholds; default retention periods | [Spec 10](specs/10-time-and-data.md#9-details-to-specify-in-phase-0-and-phase-1) |
| NATS topology details; commit-ack batching; subject rules; MQTT 5 payload schema; controller acknowledgement patterns | [Spec 20](specs/20-transport-and-integration.md#6-details-to-specify-in-phase-0-and-phase-1) |
| Spec signing roles; layer manifest; container admission; break-glass caps | [Spec 30](specs/30-governance-and-fxts-contracts.md#8-details-to-specify-in-phase-0) |
| PKI design; confinement profiles; triage timelines; SL3 gap analysis | [Spec 40](specs/40-security.md#11-details-to-specify) |
| Archive snapshot process; health checks; hardware profile values; kiosk compositor | [Spec 50](specs/50-lifecycle-build-release.md#8-details-to-specify-in-phase-0-and-phase-1) |
| Model promotion evidence; inference API; TimescaleDB failover tooling | [Spec 60](specs/60-platform-services.md#8-details-to-specify) |
