# ADR-015: Tiered, spec-driven retention with legal holds

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-066](ADR-066-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Related | [ADR-011](ADR-011-bitemporal-append-only.md), [ADR-016](ADR-016-edge-ride-through.md), [ADR-030](ADR-030-cui-enclave.md), [ADR-031](ADR-031-immutable-backup-and-rebuild.md) |

## Decision

The edge keeps data until the upstream commit plus a buffer. The line keeps weeks at full resolution. The plant keeps data according to per-data-class retention specs. Expired data moves to an immutable archive. Expiry is itself recorded, and legal holds block it.

## Context

History is append-only, so storage only grows, while some records (aerospace quality records, regulatory batch records) must be kept for years.

## Consequences

- Retention is declared per data class in specs.
- An immutable archive store is required.
- Regulatory retention periods are explicit and auditable.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Keep everything at the plant | Storage grows without bound. |
| Fixed windows per tier | Ignores data class and regulatory differences. |
| Customer-defined only | No safe defaults. |

[Back to the ADR index](README.md)
