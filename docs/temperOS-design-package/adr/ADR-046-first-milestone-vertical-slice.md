# ADR-046: First milestone: a vertical slice on one line

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-048](ADR-048-delivery-solo-no-release-promised.md), [ADR-049](ADR-049-phase-0-in-two-parts.md), [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Delivery |
| Related | [ADR-017](ADR-017-nats-transport-agent-durability.md), [ADR-022](ADR-022-enforcement-break-glass.md), [ADR-047](ADR-047-pilot-lab-then-batch-line.md) |

## Decision

The first working milestone is a vertical slice on one real line: the core plus edge, line and plant roles; OPC UA and EtherNet/IP drivers; NATS; the bitemporal store; the governance agent; and power-cut tests.

## Context

The milestone should test the riskiest decisions (durability under power loss, temporal correctness, governance enforcement) on real equipment early.

## Consequences

- Stations, TSN scheduling, the enterprise role and AI services follow later.
- The phased plan is in 90-roadmap.md.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Edge appliance first | Does not prove end-to-end durability or governance. |
| Plant hub first | Does not control where timestamps are created. |
| All tiers at minimal depth | Proves topology but not the hard properties. |

[Back to the ADR index](README.md)
