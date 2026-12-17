# ADR-052: Ubuntu 26.04 now, Debian as the recorded fallback, and temperOS's own OS identity

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-068](ADR-068-questions-to-canonical-not-sent.md), [ADR-069](ADR-069-ci-builds-the-core-image-and-keeps-nothing.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform |
| Amends | [ADR-003](ADR-003-image-based-ubuntu-server.md), [ADR-042](ADR-042-canonical-agreement.md) |
| Related | [ADR-005](ADR-005-ubuntu-2604-and-kernel-variants.md), [ADR-062](ADR-062-commercial-decisions-held-open.md) |

## Decision

1. Development builds use Ubuntu 26.04 LTS packages and do not leave the owner's machines.
2. Written questions go to Canonical now.
3. Debian is the recorded fallback if Canonical will not license a rebranded image on workable terms.
4. The image definition is kept portable. temperOS has its own os-release identity and extension level from the first build, and settings that are specific to the distribution live in one place.

## Context

ADR-042 reads Canonical's policy correctly. A modified version must be approved by Canonical, or the trademarks removed and the binaries recompiled ([Canonical IP rights policy](https://canonical.com/legal/intellectual-property-policy)). Canonical counts replacing the kernel, adding or removing packages and pre-installation as modification ([FAQ](https://canonical.com/partners/isv-program/embedding-faq)).

The plan review of 2026-12-07 found two gaps:

- No public precedent covers a free public download of a rebranded image built from Canonical's binaries.
- The v0.1 fallback, "customers supply their own Ubuntu Pro", addresses Pro and not redistribution. Canonical also allows images built from Pro content only where they are deployed to Pro-covered machines ([Ubuntu Pro description](https://canonical.com/legal/ubuntu-pro-description)).

The same build stack runs in production on Debian 13 in IncusOS ([announcement](https://stgraber.org/2025/11/07/introducing-incusos/)).

## Consequences

- Nothing is redistributed until terms are settled or the base changes.
- Debian would give up Ubuntu Pro, Canonical's real-time kernel build and Canonical's FIPS modules.
- The fallback is corrected in the roadmap, in risk R4 and in the executive summary.
- The questions to Canonical cover: free and paid redistribution of a rebranded image; what must be removed from inside it; whether packages from Pro repositories may ship inside images; how devices that never attach are counted; hardware Canonical has not certified; a dated FIPS roadmap for 26.04, including the real-time kernel; and what the one-time device fee covers.

## Choices made on mechanics

Settled while taking this decision through the ten design cases.

- Layers match the host on temperOS's own identity and extension level, not on the base distribution's name. A change of base then does not invalidate every layer.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Ubuntu only, wait for Canonical | The build would have one dependency and no exit. |
| Debian from the start | It gives up the 26.04 real-time kernel and Canonical's FIPS route before Canonical has answered. |
| Ubuntu, with the free tier as a build recipe | ADR-042 rejected it: a recipe is not a product a site can install. |

[Back to the ADR index](README.md)
