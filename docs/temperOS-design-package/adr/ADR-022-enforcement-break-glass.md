# ADR-022: Enforcement with a signed break-glass override

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Governance |
| Related | [ADR-023](ADR-023-spec-registry.md), [ADR-025](ADR-025-state-gated-activation.md), [ADR-028](ADR-028-human-identity.md), [ADR-037](ADR-037-health-as-governed-data.md) |

## Decision

When a change fails its spec, the governance agent refuses it and the node stays on its last-known-good state. An authorized role can sign a time-limited override, which is recorded bitemporally and flagged until it is resolved.

## Context

Strict enforcement protects data integrity, but a blocked change during a 2 a.m. outage can stop production.

## Consequences

- Break-glass authority is a role defined in specs and requires per-action re-authentication (ADR-028).
- Every override is visible in platform health data (ADR-037) until closed.
- Break-glass drills are part of pilot exit criteria.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Strict, no override | Can stop production for a spec defect. |
| Enforce integrity specs, advise on operational specs | Leaves operational drift ungoverned. |
| Audit first, enforce later | Allows drift during the period when patterns form. |

[Back to the ADR index](README.md)
