# ADR-027: Security baseline

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-060](ADR-060-cui-on-generic-kernel-fips-when-validated.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Security |
| Related | [ADR-028](ADR-028-human-identity.md), [ADR-029](ADR-029-brokered-jit-remote-access.md), [ADR-030](ADR-030-cui-enclave.md), [ADR-031](ADR-031-immutable-backup-and-rebuild.md), [ADR-041](ADR-041-mkosi-build-and-sbom.md) |

## Decision

temperOS is built to IEC 62443-4-1 (secure development lifecycle) and IEC 62443-4-2 component requirements at Security Level 2, with a path to SL3. It provides CMMC-ready controls aligned to NIST SP 800-171, offers FIPS 140-3 validated cryptography as an optional profile through Ubuntu Pro, and uses NIST SP 800-82 zones as architecture guidance. Traffic inside the site is authenticated and encrypted by default; hard real-time cell traffic (for example CIP I/O or TSN-scheduled frames) is exempt and protected by segmentation.

## Context

The initial view was that traffic inside a site's intranet needed little protection, and security frameworks were an area to get help on. Manufacturing was the most attacked sector in IBM X-Force's 2025 incident data, at 27.7%, for the fifth year running, and lateral movement inside trusted networks is what makes most incidents costly. CMMC Phase 2, requiring third-party Level 2 certification where applicable, began on 10 November 2026. EU Cyber Resilience Act reporting obligations apply from 11 September 2026, with full application on 11 December 2027.

## Consequences

- Secure development process obligations: threat modelling, vulnerability handling, patch management, SBOMs.
- Mutual TLS between nodes is cheap because identity is already in the core.
- Tiers map onto 62443 zones, with the transport as the conduit.
- CMMC certifies organizations, not products; temperOS makes a customer's assessment easier rather than being certified itself.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Same frameworks with a trusted intranet | Leaves lateral movement unchecked. |
| Minimal now, frameworks later | Retrofitting a secure development lifecycle is far harder than starting with one. |

[Back to the ADR index](README.md)
