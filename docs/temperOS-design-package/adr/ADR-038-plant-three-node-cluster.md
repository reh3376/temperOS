# ADR-038: Three-node plant cluster

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-056](ADR-056-confirmed-commit-durability-level.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform services |
| Related | [ADR-017](ADR-017-nats-transport-agent-durability.md), [ADR-028](ADR-028-human-identity.md), [ADR-031](ADR-031-immutable-backup-and-rebuild.md) |

## Decision

The plant tier runs as a three-node cluster on separate power feeds, with NATS JetStream at replication factor 3, replicated TimescaleDB, and a replicated identity service. The access gateway runs on its own node or VM.

## Context

The plant tier hosts the historian, MES, spec registry, update server, identity service and remote-access gateway. Lines keep running without it, but nothing site-wide works.

## Consequences

- JetStream gets the quorum it needs for replication.
- Correlated power loss remains possible, so the agent's fsync'd log is still the durability guarantee (ADR-017).
- TimescaleDB replication and failover tooling is selected in Phase 1.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Active/standby pair | No quorum for JetStream replication. |
| Single node with autonomous lines | Site-wide services stop on one failure. |
| Site hypervisor HA | Depends on infrastructure temperOS does not control. |

[Back to the ADR index](README.md)
