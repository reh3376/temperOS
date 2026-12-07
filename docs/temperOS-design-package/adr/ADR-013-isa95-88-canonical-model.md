# ADR-013: ISA-95/88 canonical model governed by FxTS

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-051](ADR-051-fsmts-and-forge-as-it-stands.md), [ADR-055](ADR-055-value-identity-and-conflicts.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Related | [ADR-014](ADR-014-quality-and-units.md), [ADR-018](ADR-018-boundary-contract-two-profiles.md), [ADR-025](ADR-025-state-gated-activation.md) |

## Decision

Every value is bound to a canonical model: the ISA-95 equipment hierarchy, signal classes and ISA-88 batch context, all defined in FxTS specs. OPC UA and Sparkplug B are mapped in and out by spec.

## Context

A tag name is not information. Context (equipment, batch, unit, quality, lineage) has to attach at ingest so data is curated rather than merely collected.

## Consequences

- Context attaches at the edge, not in downstream reports.
- Ties directly to Forge's FmsTS and FpsTS state frameworks, including the split of state ownership between PLC (equipment and phase) and MES (procedure and above).
- Each external protocol needs a mapping spec.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| OPC UA information models as canonical | Ties the model to one protocol's companion specifications. |
| Unified Namespace over MQTT | The topic tree becomes the model, with weak typing and governance. |
| Knowledge graph as canonical | Flexible, but harder to govern and validate at the edge. |

[Back to the ADR index](README.md)
