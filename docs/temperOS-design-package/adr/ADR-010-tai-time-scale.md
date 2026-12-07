# ADR-010: Store TAI, display UTC

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Related | [ADR-008](ADR-008-dual-timestamps.md), [ADR-009](ADR-009-ptp-clock-hierarchy.md), [ADR-011](ADR-011-bitemporal-append-only.md) |

## Decision

Timestamps are stored as TAI nanoseconds since 1970-01-01 TAI (64-bit integer), with a governed leap-second table. Conversion to UTC or site local time happens only at display and export.

## Context

PTP distributes TAI, which never jumps. UTC inserts leap seconds (scheduled to be retired by 2035), some systems smear them over hours, and local time adds daylight-saving ambiguity. A repeated or smeared second breaks sub-microsecond ordering and makes bitemporal records ambiguous.

## Consequences

- Monotonic, unambiguous ordering of all stored time.
- Every display and export path must convert; tools that expect UTC get conversion views.
- The leap-second table becomes a governed, versioned spec artifact.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Store both TAI and UTC | Larger records for little gain, since conversion is deterministic. |
| UTC without smear | Ambiguous during a leap second. |
| UTC with smear | Skews against PTP during the smear window. |

[Back to the ADR index](README.md)
