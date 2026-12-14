# ADR-016: Seven-day edge ride-through

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-058](ADR-058-edge-durable-log-contract.md), [ADR-059](ADR-059-scope-of-the-zero-loss-claim.md), [ADR-066](ADR-066-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Related | [ADR-012](ADR-012-storage-contract.md), [ADR-017](ADR-017-nats-transport-agent-durability.md), [ADR-040](ADR-040-hardware-profiles.md) |

## Decision

Edge nodes must ride through a 7-day uplink loss at rated load without losing data. Near capacity, specs decide which data classes downsample first. Nothing is silently dropped.

## Context

Edge nodes keep collecting into the data plane agent's log until the line tier confirms commits again. Sites lose uplinks for long weekends and longer.

## Consequences

- Sets edge storage sizing in the hardware profile (ADR-040).
- Rated load must be defined per hardware profile.
- Downsampling is recorded as a quality and lineage event.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| 72 hours | Too short for extended outages. |
| 30 days | Larger edge storage than most sites need. |
| Site-configured | No platform guarantee. |

[Back to the ADR index](README.md)
