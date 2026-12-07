# ADR-048: Delivery: one person plus coding agents, and no release promised yet

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Delivery |
| Amends | [ADR-020](ADR-020-first-release-drivers.md), [ADR-021](ADR-021-tsn-scope.md), [ADR-046](ADR-046-first-milestone-vertical-slice.md) |
| Related | [ADR-049](ADR-049-phase-0-in-two-parts.md), [ADR-062](ADR-062-commercial-decisions-held-open.md), [ADR-063](ADR-063-lab-bench-first.md) |

## Decision

temperOS is built by one person directing coding agents, with no outside funding assumed. No release is promised. The lab rig slice of ADR-046 is a research milestone, and the scope of a first release is set only after that slice passes its power-cut tests.

## Context

v0.1 left team size and funding open (action A5) and rated scope against team as a high risk (R5). It also used "first release" in several specifications without tying the term to a phase. Spec 20 lists IEEE 802.1Qbv scheduled traffic as first release, while the roadmap puts it in Phase 4.

The plan review of 2026-12-07 found no precedent of one small team carrying both a distribution and a certified industrial product. The Civil Infrastructure Platform was founded in 2016 and completed its IEC 62443-4-1 assessment in August 2024, with several companies behind it ([CIP assessment result](https://cip-documents.readthedocs.io/en/latest/iec-62443-assessment/iec-62443-4-1/iec-62443-4-1-assessment-result.html)).

## Consequences

- Phases end on exit criteria and carry no dates.
- Where a specification says "first release", it means the first release once one is scoped. Until then the roadmap decides the order. Qbv stays in Phase 4.
- Commercial commitments that depend on a release are held open ([ADR-062](ADR-062-commercial-decisions-held-open.md)).
- Action A5 is closed by this record. Risk R5 stays high.
- A larger team or funding changes this record, not the architecture.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| A narrow first release on x86-64 | It commits to a release before the slice has shown that the hard properties hold. |
| The first release as written in v0.1 | Two architectures, four drivers, Qbv, stations and a Security Level 2 baseline are beyond one person. |

[Back to the ADR index](README.md)
