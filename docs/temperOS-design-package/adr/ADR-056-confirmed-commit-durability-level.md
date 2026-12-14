# ADR-056: A confirmed commit states how many nodes hold the value; the plant requires two of three

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-066](ADR-066-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Transport and integration |
| Amends | [ADR-017](ADR-017-nats-transport-agent-durability.md), [ADR-038](ADR-038-plant-three-node-cluster.md) |
| Related | [ADR-058](ADR-058-edge-durable-log-contract.md), [ADR-059](ADR-059-scope-of-the-zero-loss-claim.md) |

## Decision

A commit acknowledgement states how many nodes hold the value durably. A governing spec states how many each tier requires. The plant requires two of its three nodes. An agent releases a value from its log only when the acknowledgement meets the required level.

## Context

v0.1 releases a value when the store above "confirms commit" and does not say what that means on the three-node plant cluster. With asynchronous replication the primary can confirm a value and fail before a standby has it. The confirmed value is then gone, which contradicts the zero-loss claim.

Synchronous replication does not close every gap by itself. PostgreSQL's documentation notes that after a primary restarts there is no way to be certain all standbys received all outstanding data ([PostgreSQL 18](https://www.postgresql.org/docs/18/warm-standby.html)), and Patroni's default mode falls back to asynchronous replication when no standby is available ([Patroni](https://patroni.readthedocs.io/en/latest/replication_modes.html)).

## Consequences

- Zero loss holds across the failure of any one plant node.
- When only one plant node is up, the plant stops confirming. The tiers below buffer, which is what ride-through is for.
- The cost in latency is measured on the lab rig.

## Choices made on mechanics

Settled while taking this decision through the ten design cases.

- The plant store never falls back to single-node confirmation on its own. Lowering the level is a governed, recorded act by a person.
- An acknowledgement comes only from a commit that returned at the required level. It is never produced by reading a value back, and sessions that commit locally only are forbidden by the storage contract.
- Acknowledgements are batched by each producer's log sequence. Spec 20 said "by `value_id` ranges", and a hash has no order to form a range.
- A lab with one store node declares a level of one in its spec. It cannot pass as a quorum.
- A line server is one node, so its level is one ([ADR-059](ADR-059-scope-of-the-zero-loss-claim.md)).
- Retention at a tier never expires a value that the tier above has not confirmed.
- Plant nodes are updated one at a time, and never while another is unhealthy.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Confirm when the primary alone has the value | Faster and always available, but a failover can lose confirmed values. |

[Back to the ADR index](README.md)
