# ADR-061: The lab slice stores on the archive's Apache-only TimescaleDB

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-066](ADR-066-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Amends | [ADR-012](ADR-012-storage-contract.md) |
| Related | [ADR-055](ADR-055-value-identity-and-conflicts.md), [ADR-062](ADR-062-commercial-decisions-held-open.md) |

## Decision

The lab slice runs the line and plant stores on the TimescaleDB package in Ubuntu 26.04's archive, on PostgreSQL 18. That package is an Apache-only build. Old partitions are dropped by temperOS's own job. The storage contract stays neutral about the engine. Compression and the licence question are decided when a release is scoped.

## Context

ADR-012 names TimescaleDB as the default at line and plant and does not say which edition. The plan review of 2026-12-07 found:

- The archive's package contains no code under the Timescale License ([Ubuntu copyright file](https://changelogs.ubuntu.com/changelogs/pool/universe/t/timescaledb/timescaledb_2.25.1+dfsg-1/copyright)). It has hypertables. It has no compression, continuous aggregates, retention policies or background jobs ([editions](https://www.tigerdata.com/docs/about/latest/timescaledb-editions)).
- The Community edition is under the Timescale License. That licence permits embedding only where the customer is prohibited from defining or modifying the database schema ([licence text](https://github.com/timescale/timescaledb/blob/main/tsl/LICENSE-TIMESCALE)). A site engineer adding a table to the plant database would breach it.

## Consequences

- The lab slice proves durability and temporal correctness. It does not measure storage efficiency.
- Risk R16 (TimescaleDB licensing) is added to the register.
- PostgreSQL 18 leaves upstream support in November 2030, before Ubuntu 26.04's standard support ends.
- Whether the licence's schema condition can be met is a question for counsel when a release is scoped.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| The Community edition, packaged by temperOS | It binds the product to a licence condition before counsel has read it. |
| A commercial agreement with the vendor | No release exists to negotiate for. |
| Another engine behind the same contract | The archive's package is enough for what the lab slice must prove. |

[Back to the ADR index](README.md)
