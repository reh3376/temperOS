# ADR-044: Open-core line: one site free, scale paid

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-062](ADR-062-commercial-decisions-held-open.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Business |
| Related | [ADR-039](ADR-039-enterprise-role.md), [ADR-043](ADR-043-open-core-licensing.md) |

## Decision

Everything needed to run one site is open, including forge-display, core forge-mes and the remote-access gateway. Paid offerings are the enterprise role, certified long-life builds (with Ubuntu Pro for Devices), FIPS and CMMC compliance packs, and support. Security features are never behind the paywall.

## Context

Adoption needs a single site to work end to end at no cost, while enterprises pay for scale, compliance and long life. The CRA expects secure-by-default products, and free sites that run insecurely would hurt the brand.

## Consequences

- A single site can evaluate the whole platform.
- The paid line is clear and defensible.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Platform open, applications paid | Sites cannot evaluate the full value. |
| Display open, MES paid | Splits the core product. |
| Runtimes open, designer paid | Blocks customization on free sites. |

[Back to the ADR index](README.md)
