# ADR-021: TSN time sync and scheduled traffic on edge and line

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-048](ADR-048-delivery-solo-no-release-promised.md), [ADR-066](ADR-066-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Transport and integration |
| Related | [ADR-005](ADR-005-ubuntu-2604-and-kernel-variants.md), [ADR-009](ADR-009-ptp-clock-hierarchy.md), [ADR-040](ADR-040-hardware-profiles.md) |

## Decision

The core supports IEEE 802.1AS time sync alongside IEEE 1588. Edge and line role layers configure 802.1Qbv scheduled traffic from FxTS specs. Those tiers run the real-time kernel. OPC UA FX controller-to-controller traffic is deferred.

## Context

TSN was added to the first release. It is network infrastructure (time sync, scheduled traffic, frame preemption, redundancy), not an application protocol.

## Consequences

- TSN-capable NICs and switches are required in the edge and line hardware profiles.
- Qbv schedules are generated from specs, not hand-written.
- How 802.1AS coexists with the GNSS PTP hierarchy is specified in the time authority contract.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Full TSN end station including OPC UA FX | Needs certified hardware and is not required for the first use cases. |
| Time sync only | Leaves deterministic traffic for later. |
| Hardware readiness only | No TSN value in the first release. |

[Back to the ADR index](README.md)
