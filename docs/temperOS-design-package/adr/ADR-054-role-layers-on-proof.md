# ADR-054: Role layers stay on proof until one stateful service passes as a layer

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform |
| Amends | [ADR-002](ADR-002-core-plus-role-layers.md), [ADR-032](ADR-032-extension-runtime.md) |
| Related | [ADR-049](ADR-049-phase-0-in-two-parts.md), [ADR-065](ADR-065-update-rollback-and-data-formats.md) |

## Decision

ADR-002 stays in force and is on proof. In Phase 0 Part B, one stateful service ships as a signed sysext layer on a bench machine and must pass four steps:

1. Install.
2. Update while the service is running.
3. A core rollback that selects the matching layer.
4. Refusal, by the system itself, of an unsigned layer and of an altered one.

If the proof passes, ADR-002 stands. If it fails, a new record narrows sysext to tools and drivers bound to the operating system, and services move to portable services or containers.

## Context

ADR-002 ships every role and platform service as a sysext layer. The plan review of 2026-12-07 found:

- The systemd manual shipped in Ubuntu 26.04 says extension images are "not suitable for shipping system services or systemd-sysusers definitions" and that portable services "remain the recommended way to ship system services" ([systemd-sysext(8)](https://manpages.ubuntu.com/manpages/resolute/en/man8/systemd-sysext.8.html)).
- The default policy accepts unsigned images. Refusal must be configured.
- Flatcar has shipped services as extensions since 2022 and needed tools of its own to do it. No example was found of a database server or a desktop shipped this way.
- A layer built from distribution packages matches one core build, so each core release means rebuilding each layer.

## Consequences

- Until the proof passes, nothing else is built on service layers.
- The proof names what a service layer needs that sysext does not provide: its system user, its `/etc` content, its `/var` state and the activation of its units.
- The role layer manifest contract waits for the result.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Narrow sysext now | It gives up "one image to certify per kernel variant" without evidence that the layer approach fails. |
| Keep ADR-002 as it is | It commits every later layer to an approach the upstream manual advises against, untested. |

[Back to the ADR index](README.md)
