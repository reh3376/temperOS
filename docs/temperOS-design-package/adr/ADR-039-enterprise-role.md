# ADR-039: Optional enterprise role layer

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform services |
| Related | [ADR-001](ADR-001-deployment-tiers.md), [ADR-023](ADR-023-spec-registry.md), [ADR-024](ADR-024-plant-update-server.md), [ADR-031](ADR-031-immutable-backup-and-rebuild.md), [ADR-044](ADR-044-open-core-line.md) |

## Decision

An optional enterprise role runs on the same core. It joins sites over the transport and owns enterprise spec floors, the fleet view, update staging, cross-site analytics and enterprise backup copies. Each site keeps running fully if its link to the enterprise is down.

## Context

Forge is meant to scale to multi-site enterprises, and specs already support enterprise, site and line inheritance.

## Consequences

- Enterprise is a paid tier under the open-core model (ADR-044).
- CUI does not reach the enterprise tier unless the enterprise node is inside an enclave (ADR-030).

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Cloud-hosted enterprise service | Could be offered later; the role keeps one platform. |
| No enterprise tier | Multi-site governance would be left to others. |
| Defer | The hooks are needed in the design now. |

[Back to the ADR index](README.md)
