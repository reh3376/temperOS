# ADR-023: Signed spec registry with independent versioning

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-050](ADR-050-fxts-work-pulled-forward.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Governance |
| Related | [ADR-002](ADR-002-core-plus-role-layers.md), [ADR-022](ADR-022-enforcement-break-glass.md), [ADR-039](ADR-039-enterprise-role.md) |

## Decision

FxTS specs live in a signed, Git-backed registry and are released and signed separately from code. Nodes pull specs over the transport and cache last-known-good. Each layer declares the spec versions it conforms to. Specs may inherit down enterprise, site and line, where lower levels can tighten but never loosen.

## Context

Specs change more often than software, and air-gapped edge nodes need a clear source of truth.

## Consequences

- A spec change does not require a software release.
- A compatibility matrix between layers and spec versions must be maintained.
- Enterprise spec floors are published by the enterprise role (ADR-039).

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Specs shipped inside layers | Every spec change needs a layer release. |
| Specs in the core image | Changes only with OS updates; too slow. |

[Back to the ADR index](README.md)
