# ADR-049: Phase 0 in two parts, with exit criteria that can be tested

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-068](ADR-068-questions-to-canonical-not-sent.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Delivery |
| Amends | [ADR-046](ADR-046-first-milestone-vertical-slice.md) |
| Related | [ADR-050](ADR-050-fxts-work-pulled-forward.md), [ADR-053](ADR-053-secure-boot-own-keys.md), [ADR-054](ADR-054-role-layers-on-proof.md), [ADR-063](ADR-063-lab-bench-first.md), [ADR-065](ADR-065-update-rollback-and-data-formats.md) |

## Decision

Phase 0 is split in two.

**Part A: decide, correct and ask.**

1. Version 0.2 of this design record.
2. Written questions to Canonical ([ADR-052](ADR-052-ubuntu-now-debian-fallback.md)).
3. A proof that a Rust program and a Go program each reproduce the hash of an approved FxTS spec.

**Part B: prove, then write contracts.**

1. The bench proofs: boot with temperOS keys, one stateful service as a signed layer, rollback after boot, and disk unlock that survives an update.
2. The FxTS work of [ADR-050](ADR-050-fxts-work-pulled-forward.md).
3. The first contracts, the Rust scaffolds of the four agents, and the SBOM pipeline.

Every exit criterion is written so that a run can pass or fail it. The criteria are in [90-roadmap.md](../90-roadmap.md).

## Context

Phase 0 in v0.1 could not be finished as written. Exit criterion 4 required contracts "signed in the spec registry", and no registry exists. Criterion 1 required "a signed core image boots" without saying whose keys the firmware trusts. Criterion 2 required that "a deliberately failed update rolls back" without saying which failure. A boot that never completes is reverted by the boot loader. A health check that fails ten minutes later is not.

## Consequences

- Nothing in Part B starts before Part A is done, except reading and bench preparation.
- If a bench proof fails, it fails in weeks on a bench, not in a pilot plant. The record it tests is then reopened.
- Lab hardware beyond the bench is ordered after Part B's proofs ([ADR-063](ADR-063-lab-bench-first.md)).

## Choices made on mechanics

Settled while taking this decision through the ten design cases.

- The four services that v0.1 placed in no phase now have one. A minimal human identity for break-glass and the first health data are in Phase 1. The plant identity service and container admission are in Phase 2. The OPC UA server is in Phase 4 with the boundary work.
- Phase 1 gains an exit criterion for draining a seven-day backlog.
- Exit criterion 1 counts only with Secure Boot enforcing and the firmware out of Setup Mode.
- IEC 62443-4-1 evidence (threat models, reviews, the SBOM pipeline) is recorded from the first commit of code, so that Phase 3 does not have to recreate it.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| One Phase 0 with rewritten criteria | It hides the order. Decisions and corrections must come before proofs, and proofs before contracts. |

[Back to the ADR index](README.md)
