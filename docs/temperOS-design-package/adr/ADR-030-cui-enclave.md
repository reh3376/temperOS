# ADR-030: CUI labelled by spec and kept in a site enclave

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-060](ADR-060-cui-on-generic-kernel-fips-when-validated.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Security |
| Related | [ADR-015](ADR-015-tiered-retention.md), [ADR-027](ADR-027-security-baseline.md), [ADR-029](ADR-029-brokered-jit-remote-access.md), [ADR-033](ADR-033-platform-ai-services.md) |

## Decision

FxTS specs label data classes. Controlled unclassified information (CUI) stays inside a site enclave of named nodes with the FIPS profile enabled. The transport and the AI services refuse to move CUI outside the enclave.

## Context

At aerospace and defense sites, CNC programs, drawings and some process data can be CUI, and every system that stores, processes or transmits CUI falls inside the customer's CMMC assessment boundary.

## Consequences

- The customer's assessment boundary stays as small as possible.
- The enterprise tier and AI services see CUI only if they run inside the enclave.
- Remote session recordings are treated as potential CUI.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Treat the whole site as CUI | Largest possible assessment boundary. |
| Keep CUI out of Forge entirely | Blocks Forge from CNC and quality data at aerospace sites. |
| Per-site decision | No consistent, testable rule. |

[Back to the ADR index](README.md)
