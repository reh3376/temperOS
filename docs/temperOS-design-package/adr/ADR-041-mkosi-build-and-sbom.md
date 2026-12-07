# ADR-041: mkosi builds with an SBOM for every image and layer

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-065](ADR-065-update-rollback-and-data-formats.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Build |
| Related | [ADR-003](ADR-003-image-based-ubuntu-server.md), [ADR-024](ADR-024-plant-update-server.md), [ADR-027](ADR-027-security-baseline.md) |

## Decision

mkosi builds the core images in both kernel variants, unified kernel images, sysext layers and dm-verity partitions, and pairs with systemd-sysupdate for A/B updates. Every image and layer gets an SBOM. Builds aim to be reproducible, and signing keys are protected in hardware (detail set in Phase 0).

## Context

The platform needs read-only A/B images, signed layers and verified boot. The EU Cyber Resilience Act explicitly requires an SBOM. IEC 62443-4-1 requires managing third-party components, which an SBOM satisfies.

## Consequences

- Little custom glue for sysext, UKI and A/B support.
- The SBOM pipeline feeds vulnerability handling.
- Build reproducibility becomes a CI check.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Canonical image tooling | More glue for sysext and A/B. |
| debos | The A/B and sysext pieces would have to be built. |
| Custom Go builder | Most to maintain. |

[Back to the ADR index](README.md)
