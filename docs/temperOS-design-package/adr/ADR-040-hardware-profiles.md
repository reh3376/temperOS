# ADR-040: FxTS hardware profiles and a reference list

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Hardware |
| Related | [ADR-009](ADR-009-ptp-clock-hierarchy.md), [ADR-016](ADR-016-edge-ride-through.md), [ADR-021](ADR-021-tsn-scope.md) |

## Decision

Supported hardware is defined by an FxTS hardware profile per tier. Any box that passes the profile's conformance suite is supported. A published reference list for x86-64 and ARM64 seeds it.

## Context

Edge and line tiers need TPM 2.0, PTP hardware timestamping, TSN-capable NICs, a real-time latency budget and storage for 7-day ride-through. Plant and station tiers have lighter needs.

## Consequences

- A hardware test lab running the conformance suites.
- Two CPU architectures to build and test.
- Customers can buy off-the-shelf hardware that passes.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Certified list, x86-64 first | Narrower choice and slower ARM64 support. |
| temperOS-branded appliances | Adds a hardware business. |
| Any hardware, best effort | No guarantees for time, TSN or ride-through. |

[Back to the ADR index](README.md)
