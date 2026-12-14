# ADR-012: Storage behind an FxTS contract with default engines

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-058](ADR-058-edge-durable-log-contract.md), [ADR-061](ADR-061-store-edition-for-the-lab-slice.md), [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Related | [ADR-011](ADR-011-bitemporal-append-only.md), [ADR-016](ADR-016-edge-ride-through.md), [ADR-017](ADR-017-nats-transport-agent-durability.md) |

## Decision

Storage sits behind an FxTS storage contract with a conformance suite. The defaults are an embedded append-only log at the edge and TimescaleDB (PostgreSQL) at line and plant. Any engine that passes the suite may replace a default.

## Context

Different tiers have different storage needs, and better engines will appear over the platform's lifetime.

## Consequences

- The conformance suite must test bitemporal semantics, idempotent writes, as-of queries and durability under power loss.
- Two default engines to support.
- New engines can be adopted without changing services.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| TimescaleDB everywhere | Heavy for small gateways. |
| Custom Go store | Most to build and prove. |
| Embedded edge, SQL upstream, no contract | No governed path to replace an engine. |

[Back to the ADR index](README.md)
