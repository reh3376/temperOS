# ADR-001: Deployment tiers

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Scope |
| Related | [ADR-002](ADR-002-core-plus-role-layers.md), [ADR-005](ADR-005-ubuntu-2604-and-kernel-variants.md), [ADR-039](ADR-039-enterprise-role.md), [ADR-040](ADR-040-hardware-profiles.md) |

## Decision

temperOS targets four tiers: edge gateway, line or cell server, plant server, and operator and engineering stations. An optional enterprise role sits above the plant (ADR-039).

## Context

Manufacturing data is born at the device and consumed at line, plant and enterprise level. Forge's objective is trustworthy data end to end, which is only achievable if the same platform controls where timestamps are created, where data is first made durable, and where it is governed and served.

## Consequences

- One design has to span a small fanless gateway and a three-node plant cluster.
- Drives the layered packaging (ADR-002), the two kernel variants (ADR-005) and per-tier hardware profiles (ADR-040).
- The test matrix covers every tier and every role combination that a site can deploy.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Edge only | Leaves storage, governance and serving to other products, so end-to-end correctness cannot be guaranteed. |
| Plant only | No control over where timestamps are created or where data first becomes durable. |

[Back to the ADR index](README.md)
