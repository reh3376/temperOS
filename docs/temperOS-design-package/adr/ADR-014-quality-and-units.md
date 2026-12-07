# ADR-014: OPC UA-aligned quality and UCUM units

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Related | [ADR-013](ADR-013-isa95-88-canonical-model.md), [ADR-019](ADR-019-driver-contract.md) |

## Decision

Data quality follows OPC UA's Good, Uncertain and Bad model with substatus. Drivers map native quality indicators into it according to spec. Engineering units are UCUM codes. Every value carries both.

## Context

OPC UA has rich status codes, EtherNet/IP and Modbus often have none, and MTConnect has its own conditions. Without quality and units, a stale or substituted reading looks like a good one.

## Consequences

- Protocols without native quality get derived quality per spec (communication status, staleness, range checks).
- Unit conversion becomes computable and verifiable.
- Downsampling and other transformations are recorded as quality and lineage events.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| temperOS-native quality model | Reinvents a widely understood model. |
| Binary good/bad and free-text units | Too little information to trust a value. |
| Pass-through of native quality | Every consumer must understand every protocol. |

[Back to the ADR index](README.md)
