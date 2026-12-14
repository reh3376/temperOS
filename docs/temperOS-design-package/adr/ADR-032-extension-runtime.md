# ADR-032: Sysext layers for the platform, OCI containers for applications

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-054](ADR-054-role-layers-on-proof.md), [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Extensibility |
| Related | [ADR-002](ADR-002-core-plus-role-layers.md), [ADR-007](ADR-007-local-grpc-boundary.md), [ADR-033](ADR-033-platform-ai-services.md) |

## Decision

Platform capabilities ship as signed sysext layers. Applications and new technology (ML models, analytics engines, vendor apps, new protocols) run as OCI containers under Podman, managed as systemd units (for example through Podman Quadlet), each declared and admitted by an FxTS spec.

## Context

New technology must be adoptable quickly without touching the base OS, and it must be isolated from the core services.

## Consequences

- New technology arrives without a base change.
- Container images are signed and admitted by the governance agent.
- Containers reach the core only through the local APIs (ADR-007).

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Lightweight Kubernetes on line and plant | More operational complexity than a site needs at first. |
| WebAssembly plus containers | Promising for small edge extensions; can be added later behind the same admission spec. |
| Sysext layers only | Slowest path for new technology. |

[Back to the ADR index](README.md)
