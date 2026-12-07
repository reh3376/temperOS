# ADR-004: Core agent scope

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform |
| Related | [ADR-002](ADR-002-core-plus-role-layers.md), [ADR-006](ADR-006-rust-core-go-above.md), [ADR-007](ADR-007-local-grpc-boundary.md), [ADR-009](ADR-009-ptp-clock-hierarchy.md), [ADR-017](ADR-017-nats-transport-agent-durability.md), [ADR-022](ADR-022-enforcement-break-glass.md) |

## Decision

The core image on every tier includes four agents: the time authority, the data plane agent (with its fsync'd append-only log and schema registry client), the FxTS governance agent, and TPM-backed identity and trust.

## Context

These four capabilities decide whether any data the node produces can be trusted. If they were role layers, a node could exist without them.

## Consequences

- The agents must be small, robust and long-lived, which motivates Rust (ADR-006).
- Each agent exposes a contract-generated local API (ADR-007).
- Everything else on a node is optional and layered.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Ship the agents as role layers | A node could run without one of them, which breaks the platform's guarantees. |
| Leave them to applications | Each application would reimplement time, durability and identity differently. |

[Back to the ADR index](README.md)
