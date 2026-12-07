# ADR-051: One state framework, FSMTS, and Forge as it stands today

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Governance |
| Amends | [ADR-006](ADR-006-rust-core-go-above.md), [ADR-013](ADR-013-isa95-88-canonical-model.md), [ADR-025](ADR-025-state-gated-activation.md) |
| Related | [ADR-050](ADR-050-fxts-work-pulled-forward.md) |

## Decision

Machine state and process state in temperOS follow Forge's single state framework, FSMTS. It replaced the working names FmsTS and FpsTS. Wherever v0.1 says FmsTS or FpsTS, read FSMTS.

The statements in v0.1 about what Forge already has are corrected:

1. The Forge hub is written in Python.
2. forge-mes in Go is designed and not built. An interim bridge stands in for it.
3. forge-display is designed and not built.
4. FSMTS is designed and not built.

## Context

ADR-006 says "Forge is written in Go today". ADR-025 says "Forge already models PackML and ISA-88 state". Neither holds. Forge's signed decision D-25 merged the two proposed state frameworks into one and records that nothing in it is built yet.

## Consequences

- ADR-006's decision stands as the target: core agents in Rust, services above them in Go. Only its context is corrected.
- State-gated activation, the command envelope's `required_state` and the Phase 2 operator kiosk depend on Forge work that is not built. They are entry conditions for Phase 2 in the roadmap.
- Risk R18 (maturity of Forge and FxTS) is added to the register.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Keep two state frameworks | Forge decided on one. |
| A state engine built in temperOS | It would duplicate Forge and split the model. |

[Back to the ADR index](README.md)
