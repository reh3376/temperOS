# agents

The four core agents that ship in every temperOS core image, written in Rust:

1. Time authority
2. Data plane agent, with its fsync'd append-only log
3. FxTS governance agent
4. Identity and trust

Each agent exposes a gRPC API on a Unix socket, defined by its contract.

Decisions: [ADR-004](../docs/temperOS-design-package/adr/ADR-004-core-agent-scope.md), [ADR-006](../docs/temperOS-design-package/adr/ADR-006-rust-core-go-above.md), [ADR-007](../docs/temperOS-design-package/adr/ADR-007-local-grpc-boundary.md).

The agents are a Phase 0, Part B deliverable. What is here now:

- [`c14n/`](c14n/): the crate `fxts-c14n`, the Rust reader of Forge's canonical form `sha256-c14n-v1`, for the FxTS governance agent. Bytes go in. Out come the canonical bytes, the digest and the spec hash, or the one cause the form's definition names for refusing them. It is held to Forge's vectors, and to Forge's own Python reader, at the commit in [contracts/forge.pin](../contracts/forge.pin). Its [threat model](c14n/THREAT-MODEL.md) says what could go wrong in it and in the path that builds it, and which test holds each answer.

## Checks

Run in this folder, as CI does ([ci.yml](../.github/workflows/ci.yml)):

```sh
python3 -I ../contracts/fetch_forge.py   # Forge at the pinned commit, into ../.forge/ (ignored by git)
cargo fmt --all --check
cargo clippy --all-targets --locked -- -D warnings
cargo test --locked
```

They need Rust at the version in [rust-toolchain.toml](rust-toolchain.toml), `python3` and `git`. When Forge is not fetched the tests fail; they never skip.

`C14N_SEED=<n> cargo test generated -- --ignored` compares 20,000 more generated documents with Forge's reader, from a seed of your choice.
