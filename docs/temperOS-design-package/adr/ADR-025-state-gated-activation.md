# ADR-025: Update activation gated by machine and process state

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-051](ADR-051-fsmts-and-forge-as-it-stands.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Lifecycle |
| Related | [ADR-013](ADR-013-isa95-88-canonical-model.md), [ADR-022](ADR-022-enforcement-break-glass.md), [ADR-024](ADR-024-plant-update-server.md), [ADR-029](ADR-029-brokered-jit-remote-access.md) |

## Decision

A node switches to a new image or layer only when the governed machine and process states allow it, for example Idle or Stopped with no batch in progress. The spec defines which states qualify.

## Context

Forge already models PackML and ISA-88 state, so the OS can ask the process whether a reboot is safe.

## Consequences

- Update windows come from production state rather than the calendar.
- Depends on the FmsTS and FpsTS state frameworks.
- Nodes waiting for a window are visible in the fleet view; urgent security fixes can use break-glass (ADR-022).
- The same gating applies to remote write access (ADR-029).

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Scheduled maintenance windows | Ignores actual process state. |
| Operator approval per node | Slow and error-prone at scale. |
| Immediate activation | Can interrupt a batch. |

[Back to the ADR index](README.md)
