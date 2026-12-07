# ADR-037: Platform health stored as governed data

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform services |
| Related | [ADR-011](ADR-011-bitemporal-append-only.md), [ADR-022](ADR-022-enforcement-break-glass.md), [ADR-029](ADR-029-brokered-jit-remote-access.md) |

## Decision

Platform telemetry (OS metrics, logs, clock quality, transport health, spec violations, break-glass events, remote-access sessions) is stored in the same bitemporal store, bound to the ISA-95 model, and exported through OpenTelemetry to outside tools.

## Context

The core objective is reliable, temporally correct data, and the platform's own health is data too.

## Consequences

- One query surface for process and platform data.
- Customer SIEM and OT monitoring tools receive data through OpenTelemetry export.
- Retention rules apply to telemetry as a data class.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Separate OpenTelemetry stack | A second storage and query system to run. |
| External SIEM only | Nothing kept locally when links are down. |
| Minimal local logs | Insufficient for IEC 62443 and CMMC audit needs. |

[Back to the ADR index](README.md)
