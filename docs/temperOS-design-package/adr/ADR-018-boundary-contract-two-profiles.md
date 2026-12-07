# ADR-018: Boundary contract with Forge MQTT 5 and Sparkplug B profiles

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Transport and integration |
| Related | [ADR-013](ADR-013-isa95-88-canonical-model.md), [ADR-014](ADR-014-quality-and-units.md), [ADR-017](ADR-017-nats-transport-agent-durability.md) |

## Decision

Outside systems connect through an FxTS boundary contract that every profile must pass. temperOS ships two profiles: a Forge MQTT 5 profile as primary, and a Sparkplug B profile for existing OT tools.

## Context

Most OT tooling speaks MQTT, often with Sparkplug B, but committing exclusively to Sparkplug B was not wanted. MQTT 5 adds user properties, message expiry and request/response, which can carry dual timestamps, clock quality, quality, units, lineage and command validity windows. The NATS server's built-in MQTT listener speaks MQTT 3.1.1, and its maintainers have declined to add MQTT 5.

## Consequences

- The boundary role layer includes an MQTT 5 broker separate from NATS.
- The Forge MQTT 5 profile defines topics, payload schema and required properties in FxTS.
- Two profiles to conformance-test; further profiles can be added the same way.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Forge MQTT 5 profile only | Cuts off existing Sparkplug B tools. |
| Sparkplug B 3.0 with FxTS extensions | Locks the boundary to one specification's namespace and lifecycle. |
| Contract now, profiles later | Delays integration with existing tools. |

[Back to the ADR index](README.md)
