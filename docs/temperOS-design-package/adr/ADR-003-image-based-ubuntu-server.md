# ADR-003: Image-based Ubuntu Server foundation

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-052](ADR-052-ubuntu-now-debian-fallback.md), [ADR-053](ADR-053-secure-boot-own-keys.md), [ADR-065](ADR-065-update-rollback-and-data-formats.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform |
| Related | [ADR-002](ADR-002-core-plus-role-layers.md), [ADR-005](ADR-005-ubuntu-2604-and-kernel-variants.md), [ADR-041](ADR-041-mkosi-build-and-sbom.md) |

## Decision

The core is built from Ubuntu Server packages into a read-only A/B image with verified boot. Role layers are systemd-sysext images. temperOS owns the image pipeline.

## Context

The platform needs immutability, atomic updates, rollback and verified boot, without tying every component to a single vendor's packaging and store tooling.

## Consequences

- /usr is read-only and protected by dm-verity; A/B switching is handled by systemd-sysupdate.
- Configuration under /etc is delivered through governed overlays; mutable state lives under /var.
- temperOS owns and maintains the build pipeline (ADR-041).

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Ubuntu Core (snaps) | Strong transactional updates, but every component must be a snap and the platform depends on snap store tooling. |
| Classic Ubuntu Server with apt | Simplest to start, weakest protection against configuration drift. |

[Back to the ADR index](README.md)
