# ADR-033: Platform AI services

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Extensibility |
| Related | [ADR-011](ADR-011-bitemporal-append-only.md), [ADR-017](ADR-017-nats-transport-agent-durability.md), [ADR-030](ADR-030-cui-enclave.md), [ADR-034](ADR-034-mdemg-optional-role.md) |

## Decision

Three AI capabilities are part of the platform: governed AI data access (models read through the same governed, bitemporal API, and every training set and inference records exactly what data it saw); a model registry with signed, versioned models and FxTS-governed promotion from advisory to supervised to closed-loop, where closed-loop actions go through the command path; and a local plant-tier inference service for LLMs and embeddings, GPU optional, with no cloud dependency.

## Context

Bitemporal storage already lets the platform rebuild exactly what was known at any past moment, which prevents training-data leakage. AI that can act on a process needs the same governance as any other actor.

## Consequences

- Every model output is traceable to its inputs.
- Closed-loop AI must pass promotion gates and then the same validity, state and acknowledgement rules as any command.
- CUI rules apply to AI services (ADR-030).

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Leave AI to individual applications | Each app would solve governance, lineage and inference hosting differently. |

[Back to the ADR index](README.md)
