# ADR-007: Local gRPC over Unix sockets to the core agents

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-050](ADR-050-fxts-work-pulled-forward.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform |
| Related | [ADR-004](ADR-004-core-agent-scope.md), [ADR-006](ADR-006-rust-core-go-above.md), [ADR-019](ADR-019-driver-contract.md) |

## Decision

Services talk to the core agents through local gRPC APIs generated from FxTS contracts and served on Unix domain sockets. Callers are identified by kernel peer credentials and their systemd unit. High-rate drivers may use an optional shared-memory fast path with its own contract.

## Context

Core agents are Rust; callers are Go, wrapped C, vendor code and containers. The interface sets most of the node's local security and performance properties.

## Consequences

- No FFI coupling between languages.
- Per-caller authorization is possible without network credentials on the node.
- The shared-memory fast path needs its own contract and conformance tests.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Shared libraries through cgo | Fastest calls, but tight coupling and a memory-safety boundary crossing in-process. |
| Local NATS for everything | Puts the broker in the node-local critical path. |
| gRPC for control, NATS for data | Two local interfaces to secure and test for little gain. |

[Back to the ADR index](README.md)
