# ADR-042: temperOS brand under a Canonical agreement

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-052](ADR-052-ubuntu-now-debian-fallback.md), [ADR-062](ADR-062-commercial-decisions-held-open.md), [ADR-068](ADR-068-questions-to-canonical-not-sent.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Business |
| Related | [ADR-026](ADR-026-lts-release-model.md), [ADR-043](ADR-043-open-core-licensing.md), [ADR-045](ADR-045-name-temperos.md) |

## Decision

temperOS carries its own brand and is built on Ubuntu under a Canonical embedding or partner agreement covering redistribution, preinstalled hardware and Ubuntu Pro for Devices pricing.

## Context

Canonical's IP policy requires a modified redistribution of Ubuntu to remove the Ubuntu trademarks and rebuild binaries unless Canonical approves it, and shipping hardware with Ubuntu preinstalled requires an agreement with Canonical. Ubuntu Pro for Devices provides long-life security maintenance for a one-time fee per device.

## Consequences

- Redistribution rights and long-life security are settled in one agreement.
- Terms and cost depend on negotiation, which starts in Phase 0.
- The details should be confirmed with Canonical and counsel.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Rebrand with no agreement | Leaves redistribution ambiguity and per-node Pro purchasing to customers. |
| Customers own their Ubuntu | Shifts build and subscription burden to every customer. |
| Independent rebuild from source | temperOS would maintain long-life security alone. |

[Back to the ADR index](README.md)
