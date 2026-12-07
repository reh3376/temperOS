# ADR-063: Lab: a bench first, the full rig after the Phase 0 proofs

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Delivery |
| Amends | [ADR-047](ADR-047-pilot-lab-then-batch-line.md) |
| Related | [ADR-040](ADR-040-hardware-profiles.md), [ADR-049](ADR-049-phase-0-in-two-parts.md), [ADR-059](ADR-059-scope-of-the-zero-loss-claim.md) |

## Decision

The first lab is a bench: two or three x86-64 machines with TPM 2.0, Intel i226 network cards and candidate drives with power-loss protection, plus a power-cut controller. The grandmaster, the TSN switch and the PLCs are ordered only after the Phase 0 proofs pass, and the bill of materials is reviewed then.

## Context

ADR-047 says lab rig hardware "is purchased in Phase 1", while the v0.1 roadmap orders the full rig in Phase 0. The Phase 0 proofs need far less than the full rig. Booting with temperOS keys, the stateful layer, rollback after boot and drive power-cut tests all run on two or three machines.

The plan review of 2026-12-07 also found that hardware choices decide what can be tested later. The Intel i210 has no hardware offload for scheduled traffic in Linux 7.0, while the i225 and i226 do. Whether a drive honours a flush is a property of its model and firmware.

## Consequences

- The bench results set the first reference hardware.
- The bench is x86-64 only. ARM64 stays in Phase 4.
- ADR-047's order stands: lab first, then a batch process line.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Start with hardware already on hand | It may lack a TPM, the right network cards or drives with power-loss protection, and the proofs would then prove little. |
| Order the full rig now | It spends on a grandmaster, a TSN switch and PLCs before the first proofs have passed. |

[Back to the ADR index](README.md)
