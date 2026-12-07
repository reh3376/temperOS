# ADR-017: NATS JetStream as carrier; durability owned by the data plane agent

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-055](ADR-055-value-identity-and-conflicts.md), [ADR-056](ADR-056-confirmed-commit-durability-level.md), [ADR-059](ADR-059-scope-of-the-zero-loss-claim.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Transport and integration |
| Related | [ADR-012](ADR-012-storage-contract.md), [ADR-016](ADR-016-edge-ride-through.md), [ADR-018](ADR-018-boundary-contract-two-profiles.md), [ADR-038](ADR-038-plant-three-node-cluster.md) |

## Decision

NATS JetStream carries data between tiers, behind an FxTS transport contract. The data plane agent owns durability: it writes each value to its own fsync'd append-only log first and releases it only when the upstream store confirms the commit. Messages carry deterministic IDs. Commands use non-persistent request/reply with a validity window, a state precondition and an execution acknowledgement from the controller side.

## Context

The first inclination was gRPC with temperOS's own buffering. Jepsen's December 2025 analysis of NATS 2.12.1 found that JetStream acknowledges writes immediately but flushes to disk only about every two minutes by default, that simulated power failures lost about 30 seconds of acknowledged writes, and that some file-corruption issues were still open. Plants lose power to whole racks at once, and edge gateways are single nodes.

## Consequences

- A broker failure cannot lose data the edge agent has made durable.
- Duplicates are harmless because writes are idempotent; the JetStream dedup window only needs to cover publisher retries.
- Order comes from timestamps, so the transport does not need global ordering.
- JetStream replication at the plant needs three nodes (ADR-038).
- The status of the Jepsen findings must be re-checked against the current NATS release line before Phase 1 exit.
- Stale setpoints are never replayed after an outage.
- The transport can be replaced by any implementation that passes the contract's suite.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| MQTT 5 broker hierarchy | Persistence and replay depend on the broker; weaker fit for the internal backbone. |
| Kafka upstream, MQTT at the edge | Two systems to run and secure. |
| gRPC with temperOS's own buffering | The buffering is kept (it is the agent's log), but fan-out, replay and subject routing would also have to be built. |

[Back to the ADR index](README.md)
