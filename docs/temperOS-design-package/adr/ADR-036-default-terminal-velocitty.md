# ADR-036: Velocitty as the default terminal

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform services |
| Related | [ADR-026](ADR-026-lts-release-model.md), [ADR-029](ADR-029-brokered-jit-remote-access.md), [ADR-035](ADR-035-station-desktops.md) |

## Decision

Velocitty, the terminal emulator from the Linux Mint XApp project, is the default terminal on engineering stations and any desktop role. temperOS pins a tested version and keeps Ubuntu's stock terminal as a fallback. Velocitty is not installed on operator kiosks or headless tiers.

## Context

Velocitty is written in Python on GTK 4, libadwaita and VTE, licensed GPLv3+, and declares itself an x-terminal-emulator. Version 1.1.1 was released on 24 November 2026. As of 7 December 2026 the repository had no SECURITY.md, and the project was only weeks old.

## Consequences

- Under IEC 62443-4-1, Velocitty is a tracked third-party component that temperOS must be ready to patch itself; Ubuntu Pro does not cover it.
- Its dependencies python3-xapp and xapp-symbolic-icons must be confirmed in the Ubuntu 26.04 archive or packaged in the engineering layer.
- Its highlighting of remote and admin sessions makes onward hops through the access gateway visually obvious.
- Saved, restorable tabs can be preconfigured per role for the nodes that role can reach.
- GPLv3+ does not affect temperOS's Apache 2.0 code; its source ships alongside.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Ubuntu's stock terminal as default | Kept as the fallback; Velocitty was chosen as the default. |

[Back to the ADR index](README.md)
