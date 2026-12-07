# ADR-024: Plant update server with staged, health-gated rollout

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-065](ADR-065-update-rollback-and-data-formats.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Lifecycle |
| Related | [ADR-003](ADR-003-image-based-ubuntu-server.md), [ADR-025](ADR-025-state-gated-activation.md), [ADR-041](ADR-041-mkosi-build-and-sbom.md) |

## Decision

Signed update bundles are imported to a plant update server, online or by media. Rollout is staged by tier and line. Health checks gate each stage, and a failed check triggers automatic A/B rollback.

## Context

Many plants are segmented or air-gapped, and a bad update on a running line costs production.

## Consequences

- Works for connected and air-gapped sites.
- The enterprise role can stage bundles for many sites (ADR-039).
- Health checks are defined in specs.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Direct from upstream | Requires internet access from every node. |
| Enterprise fleet manager only | Plants depend on the enterprise link to update. |
| Manual media per node | Does not scale. |

[Back to the ADR index](README.md)
