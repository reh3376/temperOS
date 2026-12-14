# ADR-002: Minimal core plus signed role layers

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-054](ADR-054-role-layers-on-proof.md), [ADR-066](ADR-066-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform |
| Related | [ADR-003](ADR-003-image-based-ubuntu-server.md), [ADR-004](ADR-004-core-agent-scope.md), [ADR-005](ADR-005-ubuntu-2604-and-kernel-variants.md), [ADR-023](ADR-023-spec-registry.md), [ADR-032](ADR-032-extension-runtime.md) |

## Decision

Every node runs one minimal core image. Each role (edge, line, plant, operator, engineering, enterprise, and platform services such as drivers or the access gateway) is a signed systemd-sysext layer added at provisioning, declared in an FxTS spec and validated by the governance agent.

## Context

Four tiers have different workloads, but building, testing and certifying a separate image per tier multiplies cost. Every node also needs the same guarantees for time, durability, governance and identity.

## Consequences

- One image to certify per kernel variant; roles are composed rather than forked.
- Each layer declares the core versions and spec versions it conforms to (ADR-023), which creates a compatibility matrix to maintain.
- Kernels cannot ship inside a sysext layer, so the two kernels are separate image variants (ADR-005).
- Unsigned or non-conformant layers are refused at activation.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| One image with role profiles | Every node carries every service, which enlarges the attack surface and the update payload. |
| Separate image per tier | Four images to build, test and certify; drift between them is likely. |
| Thin OS with everything in containers | Weakens OS-level guarantees for drivers that need real-time scheduling and host networking, and for platform services that must be verified at boot. |

[Back to the ADR index](README.md)
