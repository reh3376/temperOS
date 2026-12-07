# ADR-043: Open-core licensing under Apache 2.0

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-062](ADR-062-commercial-decisions-held-open.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Business |
| Related | [ADR-042](ADR-042-canonical-agreement.md), [ADR-044](ADR-044-open-core-line.md) |

## Decision

The temperOS core layers, FxTS contracts, conformance suites and reference implementations are released under Apache 2.0. Revenue comes from certified builds, long-life support and enterprise layers.

## Context

Open contracts invite third-party drivers and layers that pass the conformance suites. Any paid offering makes the company a manufacturer under the EU Cyber Resilience Act either way.

## Consequences

- Third-party components keep their own licenses (for example Velocitty under GPLv3+).
- CRA manufacturer obligations apply to the commercial offering.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Fully open with paid support only | Weaker funding for long-life commitments. |
| Open contracts, closed code | Slower adoption. |
| Proprietary | Works against an ecosystem of conforming components. |

[Back to the ADR index](README.md)
