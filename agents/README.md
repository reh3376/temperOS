# agents

The four core agents that ship in every temperOS core image, written in Rust:

1. Time authority
2. Data plane agent, with its fsync'd append-only log
3. FxTS governance agent
4. Identity and trust

Each agent exposes a gRPC API on a Unix socket, defined by its contract.

Decisions: [ADR-004](../docs/temperOS-design-package/adr/ADR-004-core-agent-scope.md), [ADR-006](../docs/temperOS-design-package/adr/ADR-006-rust-core-go-above.md), [ADR-007](../docs/temperOS-design-package/adr/ADR-007-local-grpc-boundary.md).

Placeholder. The Rust scaffolds are a Phase 0, Part B deliverable.
