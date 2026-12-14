# ADR-057: Record time is per tier

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Amends | [ADR-011](ADR-011-bitemporal-append-only.md) |
| Related | [ADR-055](ADR-055-value-identity-and-conflicts.md), [ADR-058](ADR-058-edge-durable-log-contract.md) |

## Decision

Each store stamps its own record time when it commits a value. A question of the form "as known at T" is always asked of a named tier. The time of the first durable commit, at the edge, travels with the value as provenance.

## Context

v0.1 has one `t_record`, "assigned by the store at commit". A value is committed three times: in the edge log, at the line store and at the plant store. v0.1 does not say which commit `t_record` is.

Example: an auditor asks what the plant knew at 14:00 about a value the edge recorded at 13:59 and the plant store committed at 14:03, after a network gap. With one record time taken from the edge, the answer would include a value the plant did not hold until 14:03. With a record time per tier, the answer is that the plant did not know it at 14:00.

## Consequences

- `t_record` is local to a store. It is not part of what travels between tiers.
- The envelope's provenance gains the first durable commit time.
- An audit can state what each tier knew, and when.

## Choices made on mechanics

Settled while taking this decision through the ten design cases.

- Record time never goes backward within a store, also across a failover or a clock step.
- Record time carries the clock quality of the node that stamped it, as valid time already does.
- Record time is kept when a store is migrated or restored from backup. A store that is filled again from another tier stamps new record times and keeps the source's.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| The first commit, at the edge, is the one record time | Simpler, but "as known at T" at the plant would return values the plant did not hold. |
| The plant's commit is the one record time | Lower tiers would hold values with no record time, and their own history could not be bitemporal. |

[Back to the ADR index](README.md)
