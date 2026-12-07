# ADR-034: MDEMG as an optional first-party role

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Extensibility |
| Related | [ADR-033](ADR-033-platform-ai-services.md) |

## Decision

MDEMG is not part of the OS framework. It ships as an optional, Forge-maintained plant-tier role, admitted by FxTS spec, that consumes the platform AI services. Jiminy governs MDEMG's agents and defers to the FxTS governance agent on anything touching the platform. MDEMG can be promoted to a platform layer later if every site comes to rely on it and its interfaces stabilize.

## Context

The idea of MDEMG as the memory layer was attractive, but it was unclear whether it belonged in the OS framework.

## Consequences

- The certified base does not take on MDEMG's research-speed change rate or its dependencies (Neo4j and a fine-tuned local LLM).
- MDEMG proves the platform contracts work for a real product.
- Governance precedence is clear: the FxTS governance agent is the final authority on the platform.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Platform layer now | Brings research-speed churn and extra dependencies into the certified base. |
| Separate product with no Forge packaging | Loses the first-party integration. |
| Defer | The boundary is clear enough to decide now. |

[Back to the ADR index](README.md)
