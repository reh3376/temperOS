# ADR-026: LTS-aligned releases with long-life support

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-062](ADR-062-commercial-decisions-held-open.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Lifecycle |
| Related | [ADR-005](ADR-005-ubuntu-2604-and-kernel-variants.md), [ADR-036](ADR-036-default-terminal-velocitty.md), [ADR-042](ADR-042-canonical-agreement.md) |

## Decision

temperOS ships one major release per Ubuntu LTS, with quarterly point releases. Long-life security maintenance comes from Ubuntu Pro, through Ubuntu Pro for Devices, which Canonical offers with up to 15 years of security maintenance per device. New technology arrives as layers, not base changes.

## Context

Plant equipment often runs 15 years or more, while Ubuntu LTS standard support is 5 years.

## Consequences

- A subscription cost per device, covered by the Canonical agreement (ADR-042).
- Pro covers Ubuntu archive packages only; third-party components (for example Velocitty) remain temperOS's responsibility.
- The layer model keeps new technology off the base.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Two tracks (stable and fast) | Doubles the release burden early on. |
| Self-maintained long life | temperOS would backport security fixes for 15 years itself. |
| Always latest LTS | Forces sites to move the base every two years. |

[Back to the ADR index](README.md)
