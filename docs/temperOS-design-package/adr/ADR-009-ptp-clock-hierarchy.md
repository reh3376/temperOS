# ADR-009: GNSS-locked PTP clock hierarchy

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Related | [ADR-004](ADR-004-core-agent-scope.md), [ADR-008](ADR-008-dual-timestamps.md), [ADR-010](ADR-010-tai-time-scale.md), [ADR-021](ADR-021-tsn-scope.md) |

## Decision

Each site runs a PTP grandmaster locked to GNSS. Line servers act as PTP boundary clocks. NTP is the fallback. Clock quality (source, state, estimated offset, grandmaster identity) is recorded with every timestamp.

## Context

Timestamps are only as good as the clocks behind them, and the time authority is in the core on every tier.

## Consequences

- Hardware timestamping NICs and PTP-aware switches are required in the edge and line hardware profiles (ADR-040).
- A GNSS antenna installation per site, and a specified holdover behaviour when GNSS is lost.
- Sub-microsecond accuracy where the hardware allows it.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Network-provided PTP only | The distro would depend on infrastructure it does not control or verify. |
| Plant server as grandmaster without GNSS | No traceable external reference. |
| NTP only | Millisecond-class accuracy is not enough for sequence-of-events analysis. |

[Back to the ADR index](README.md)
