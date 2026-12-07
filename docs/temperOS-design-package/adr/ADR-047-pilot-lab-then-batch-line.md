# ADR-047: Pilot: lab rig first, then a batch process line

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-063](ADR-063-lab-bench-first.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Delivery |
| Related | [ADR-025](ADR-025-state-gated-activation.md), [ADR-030](ADR-030-cui-enclave.md), [ADR-046](ADR-046-first-milestone-vertical-slice.md) |

## Decision

The vertical slice runs first on a lab rig with real PLCs, a GNSS PTP grandmaster and a TSN switch, for destructive power-cut and partition testing. It then moves to a batch process line.

## Context

A batch process line exercises ISA-88, PackML state gating and EtherNet/IP. An aerospace machining cell adds MTConnect, CUI and CMMC scope, which is harder for a first pilot.

## Consequences

- Lab rig hardware is purchased in Phase 1.
- The production pilot starts in shadow mode (read-only) before any commands are enabled.
- An aerospace machining cell follows in a later phase.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Batch line directly | Destructive tests are not possible on production equipment. |
| Aerospace machining cell first | Adds CUI and CMMC scope to the first pilot. |
| Design-partner site | Can follow once the slice is proven. |

[Back to the ADR index](README.md)
