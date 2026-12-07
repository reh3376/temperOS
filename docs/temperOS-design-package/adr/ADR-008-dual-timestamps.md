# ADR-008: Dual timestamps with a spec-selected authority

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Related | [ADR-009](ADR-009-ptp-clock-hierarchy.md), [ADR-010](ADR-010-tai-time-scale.md), [ADR-011](ADR-011-bitemporal-append-only.md), [ADR-019](ADR-019-driver-contract.md) |

## Decision

Every value carries the device timestamp (when the device provides one) and the gateway timestamp. An FxTS spec per signal class names which one is authoritative. Both are always kept.

## Context

Some devices stamp values from a disciplined clock, many do not, and some stamp from an undisciplined clock. Temporal correctness needs a rule per signal class, not a global guess.

## Consequences

- Skew between device and gateway time becomes a measurable data quality signal.
- Storage cost of a second timestamp per value.
- The driver contract must report whether a device timestamp exists and how the value was acquired (ADR-019).

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Source first, gateway fallback | Loses the comparison that reveals a drifting device clock. |
| Always at the source | Excludes devices without a usable clock. |
| Always at the gateway | Discards better timestamps when the device has them. |

[Back to the ADR index](README.md)
