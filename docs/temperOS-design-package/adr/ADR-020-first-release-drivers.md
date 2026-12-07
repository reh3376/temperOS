# ADR-020: First-release drivers

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-048](ADR-048-delivery-solo-no-release-promised.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Transport and integration |
| Related | [ADR-019](ADR-019-driver-contract.md), [ADR-021](ADR-021-tsn-scope.md) |

## Decision

The first release supports OPC UA (client, plus a temperOS OPC UA server exposing the ISA-95 model), EtherNet/IP CIP (Allen-Bradley Logix tags including UDTs), Modbus TCP and RTU, and MTConnect.

## Context

The target sites are batch process plants and discrete machining, including aerospace.

## Consequences

- Covers batch process lines and CNC machining cells.
- Siemens S7, PROFINET, BACnet, DNP3 and serial instruments follow later through the same contract.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Fewer protocols in the first release | Would not cover both target site types. |

[Back to the ADR index](README.md)
