# ADR-031: Immutable backups and tested full-site rebuild

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Security |
| Related | [ADR-015](ADR-015-tiered-retention.md), [ADR-023](ADR-023-spec-registry.md), [ADR-038](ADR-038-plant-three-node-cluster.md), [ADR-039](ADR-039-enterprise-role.md) |

## Decision

temperOS takes a continuous archive plus snapshots to immutable storage on separate hardware with separate credentials, and copies them to the enterprise tier. Full-site rebuild drills run on a schedule. Recovery time and recovery point objectives are set per data class in specs.

## Context

The plant cluster replicates corruption and ransomware encryption as faithfully as good data. Nodes can be rebuilt from signed images, layers and specs, so the real assets are the data and the spec registry.

## Consequences

- Separate credentials keep a compromised plant admin account from deleting backups.
- Rebuild drills prove that images, layers, specs and data restore together.
- Adds immutable storage hardware to the plant bill of materials.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Enterprise tier only | No local copy when the enterprise link is down. |
| Customer's backup product | No guarantee that restores are consistent with specs and layers. |
| Replication only | Replicates the damage. |

[Back to the ADR index](README.md)
