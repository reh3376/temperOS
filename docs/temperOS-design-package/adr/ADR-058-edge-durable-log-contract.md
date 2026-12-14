# ADR-058: The edge store meets a durable-log contract, not the full storage contract

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Amends | [ADR-012](ADR-012-storage-contract.md), [ADR-016](ADR-016-edge-ride-through.md) |
| Related | [ADR-056](ADR-056-confirmed-commit-durability-level.md), [ADR-065](ADR-065-update-rollback-and-data-formats.md) |

## Decision

The edge gateway's store meets its own contract, the durable-log contract:

1. Append each value.
2. Sync it to disk before acknowledging the producer.
3. Hold seven days at rated load.
4. At capacity, downsample by data class as the specs direct, and record that it happened.
5. Replay in log order.
6. Release a value only on a confirmed commit ([ADR-056](ADR-056-confirmed-commit-durability-level.md)).

The edge store does not answer history questions. Those go to the line and plant stores, which meet the full storage contract.

## Context

v0.1 requires every storage engine to pass the full storage contract, including bitemporal as-of queries, and at the same time sizes the edge store as an fsync'd append-only log. Held to the full contract, the edge store is a custom database on every gateway.

## Consequences

- The edge store can be built on an existing engine where one fits.
- Nobody can ask an edge gateway for a tag's value as it was known yesterday. Local consumers at the edge receive live values.
- The full contract is a superset of this one, so the edge can be extended later without breaking it.

## Choices made on mechanics

Settled while taking this decision through the ten design cases.

- Every record carries a checksum.
- A torn record at the end of the log is discarded only if it was never acknowledged. Damage below the acknowledged mark raises an alarm and is never truncated silently.
- A sync error is fatal for the writer. It is not retried.
- The log carries a format version, and the format rule of [ADR-065](ADR-065-update-rollback-and-data-formats.md) applies.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| The full storage contract at the edge | It budgets a custom database on every gateway for queries that the line store already answers. |

[Back to the ADR index](README.md)
