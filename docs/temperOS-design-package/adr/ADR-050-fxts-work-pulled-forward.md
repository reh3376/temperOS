# ADR-050: The missing FxTS work is pulled forward, in Forge, before the first contracts

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Governance |
| Amends | [ADR-007](ADR-007-local-grpc-boundary.md), [ADR-023](ADR-023-spec-registry.md) |
| Related | [ADR-049](ADR-049-phase-0-in-two-parts.md), [ADR-051](ADR-051-fsmts-and-forge-as-it-stands.md) |

## Decision

The FxTS capabilities that temperOS's first contracts need are built in Forge, as Phase 0 work, before any temperOS contract is written. In order:

1. A spec hash that Rust and Go can reproduce.
2. Signed approvals.
3. A working register of approved specs.
4. A conformance driver that can test a separate process written in any language.
5. The frameworks for the first contracts.

Image and boot work in temperOS runs alongside, because it needs none of this.

## Context

v0.1 says the first contracts are "reviewed and signed in the spec registry" and that the local APIs are "generated from FxTS contracts". The plan review of 2026-12-07 read the Forge repository and found:

- FxTS is a working Python framework. Specs are JSON files validated against versioned, hashed schemas and checked in continuous integration.
- An approval is a name in a field. It carries no signature. Signed approvals are designed and not built.
- The registry exists as code that nothing uses.
- The conformance kit runs inside one Python process. It cannot test a Rust agent or a Go service.
- No code generator exists.
- No framework exists for agent APIs, storage, drivers, hardware profiles, role layer manifests or commands.

Forge's own rules require a signed decision record and its baseline requirements for every new framework.

## Consequences

- Forge's current line of work slows down while this is built.
- No contract is called signed before FxTS can sign it. There is no interim signing scheme.
- temperOS pins the Forge version whose tooling it uses.
- Until a generator exists, an API's protobuf definition is the contract artifact and bindings come from standard protobuf tools.
- ADR-023's registry depends on this work.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Image and boot first, contracts later | It leaves the governance agent with nothing to enforce for longer. |
| Local contracts now, converge later | Two contract systems and a migration. |
| Finish Forge's current line first | Nothing in temperOS would start. |

[Back to the ADR index](README.md)
