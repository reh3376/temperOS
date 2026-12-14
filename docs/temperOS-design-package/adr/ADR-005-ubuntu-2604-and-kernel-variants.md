# ADR-005: Ubuntu 26.04 LTS with real-time and generic kernel variants

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-060](ADR-060-cui-on-generic-kernel-fips-when-validated.md), [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform |
| Related | [ADR-002](ADR-002-core-plus-role-layers.md), [ADR-021](ADR-021-tsn-scope.md), [ADR-026](ADR-026-lts-release-model.md) |

## Decision

temperOS is based on Ubuntu 26.04 LTS. Edge and line images use the real-time (PREEMPT_RT) kernel; plant and station images use the generic kernel. The core image is built in two kernel variants with identical userspace.

## Context

Edge and line tiers run TSN scheduling and deterministic I/O, which need a real-time kernel. Ubuntu 26.04 LTS ships the PREEMPT_RT kernel in its main archive outside Ubuntu Pro now that the patches are upstream.

## Consequences

- Two kernels to validate per release.
- No subscription dependency for the real-time kernel itself; Ubuntu Pro is still needed for long-life support (ADR-026).
- Server tiers avoid the throughput cost of a real-time kernel.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Real-time kernel on every tier | One kernel to validate, but servers pay a throughput cost for determinism they do not need. |
| Custom temperOS kernel | Full control, but temperOS would own kernel security maintenance. |
| Ubuntu 24.04 with the Ubuntu Pro real-time kernel | Older base and a subscription dependency for the real-time kernel. |

[Back to the ADR index](README.md)
