# ADR-035: Operator kiosk and engineering desktop

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform services |
| Related | [ADR-029](ADR-029-brokered-jit-remote-access.md), [ADR-036](ADR-036-default-terminal-velocitty.md) |

## Decision

The operator role is a locked Wayland kiosk running the forge-display run client full-screen, able to talk directly to its line server. The engineering role is a GNOME desktop with the forge-display designer and engineering tools.

## Context

Operator HMIs must stay available and render dependably even when the plant tier is down. Engineering work needs a full desktop.

## Consequences

- Operator stations have no general-purpose shell or terminal.
- Engineering stations inside a cell zone also serve as the remote-access landing point for vendor tools that need network discovery (ADR-029).

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Custom Forge Wayland shell | Most control and most to build. |
| Stock GNOME for both roles | Weak lockdown for operator stations. |
| Thin clients | Operator HMIs would depend on server availability. |

[Back to the ADR index](README.md)
