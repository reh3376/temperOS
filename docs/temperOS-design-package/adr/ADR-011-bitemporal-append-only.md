# ADR-011: Bitemporal, append-only history

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-055](ADR-055-value-identity-and-conflicts.md), [ADR-057](ADR-057-record-time-per-tier.md), [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Related | [ADR-010](ADR-010-tai-time-scale.md), [ADR-012](ADR-012-storage-contract.md), [ADR-015](ADR-015-tiered-retention.md), [ADR-033](ADR-033-platform-ai-services.md) |

## Decision

Every record carries valid time (when it happened) and record time (when the system learned it). Late data and corrections are appended as new versions. Nothing is overwritten.

## Context

Audits, investigations and AI training all need to know what the system knew at a given moment, and late or corrected data must never silently rewrite history.

## Consequences

- Queries can ask for the state of the world as known at any time.
- Point-in-time correct training sets for AI models without leakage (ADR-033).
- Storage grows monotonically and is managed by governed retention (ADR-015).
- Every storage engine must support efficient as-of queries (ADR-012).

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Versioned on correction only | Loses record time for late-arriving data. |
| Overwrite with an audit log | History must be reconstructed from the log rather than queried directly. |
| Bitemporal at the plant only | Edge and line histories could not be audited the same way. |

[Back to the ADR index](README.md)
