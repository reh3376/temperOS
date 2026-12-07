# ADR-019: Driver contract with mixed sourcing

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Transport and integration |
| Related | [ADR-007](ADR-007-local-grpc-boundary.md), [ADR-008](ADR-008-dual-timestamps.md), [ADR-014](ADR-014-quality-and-units.md), [ADR-020](ADR-020-first-release-drivers.md) |

## Decision

Device drivers implement an FxTS driver contract with a conformance suite. A driver may be native Go, a wrapped C library, or a vendor gateway, provided it passes. Every driver must report how each value was acquired (poll, subscription, report-by-exception) and whether a device timestamp exists.

## Context

Protocol coverage is the slowest part of any industrial platform to build, and proven libraries and gateways already exist.

## Consequences

- Faster protocol coverage by reusing proven libraries.
- Acquisition mode becomes part of temporal fidelity.
- Wrapped C libraries and vendor gateways are tracked third-party components under IEC 62443-4-1.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Native Go drivers only | Most control, slowest coverage. |
| OPC UA only southbound | Depends on PLC-native servers or third-party gateways for everything else. |
| Third-party edge collector | temperOS would not control where timestamps are created. |

[Back to the ADR index](README.md)
