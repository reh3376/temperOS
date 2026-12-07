# ADR-006: Rust for core agents, Go above

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-051](ADR-051-fsmts-and-forge-as-it-stands.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform |
| Related | [ADR-004](ADR-004-core-agent-scope.md), [ADR-007](ADR-007-local-grpc-boundary.md) |

## Decision

The four core agents are written in Rust. forge-mes, forge-display and other services above the core remain in Go. Contracts are language-neutral.

## Context

Forge is written in Go today, and Rust had been under consideration for multi-site scale. The core agents run on every tier, including real-time edge nodes, and fall under IEC 62443-4-1 for their whole life.

## Consequences

- Memory safety and no garbage-collection pauses where they matter most.
- Two languages and toolchains in the project; Rust skills are required for the core.
- Velocity is preserved for the larger body of service code in Go.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Go everywhere | Fastest to build, but garbage-collection pauses on real-time nodes and no compile-time memory safety in the most security-critical code. |
| Rust everywhere | Migrating all of Forge is a large cost with little benefit for application-level services. |
| No platform rule | Inconsistent quality where consistency matters most. |

[Back to the ADR index](README.md)
