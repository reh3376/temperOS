# ADR-055: Value identity: a permanent signal key, a payload digest and a recorded conflict

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Amends | [ADR-011](ADR-011-bitemporal-append-only.md), [ADR-013](ADR-013-isa95-88-canonical-model.md), [ADR-017](ADR-017-nats-transport-agent-durability.md) |
| Related | [ADR-056](ADR-056-confirmed-commit-durability-level.md), [ADR-057](ADR-057-record-time-per-tier.md) |

## Decision

1. Each signal has a permanent key, assigned when the signal is first defined. The key goes into `value_id`. The ISA-95 path is an attribute of the signal with its own history.
2. `value_id` stays a hash of the signal, the authoritative event time and the version, as in v0.1. It is prefixed with a scheme version.
3. Each value also carries a digest of its payload. Two arrivals with the same `value_id` and the same digest are one value. A second digest under the same `value_id` is stored as a recorded conflict.

Nothing is dropped and nothing is overwritten.

## Context

In v0.1 `value_id` did not cover the payload. Two different readings with the same signal, event time and version had the same identity, and the idempotent insert dropped the second one silently. The Phase 1 reconciliation compared identities and could not see it. Example: a gateway restarts mid-scan and resends a tag at the same device timestamp with a different value.

In v0.1 `signal_id` was the ISA-95 path. Renaming a line or moving a machine to another cell changed the path, so the same sensor became a new signal and its history no longer lined up.

## Consequences

- A rename changes the path and nothing else. History, corrections and replays continue unbroken.
- Phase 1's first exit criterion reconciles every identity and every payload digest, and every recorded conflict is explained.
- Conflicts raise a health signal ([ADR-037](ADR-037-health-as-governed-data.md)).
- Known limit: a source whose clock is coarser than its event rate produces recorded conflicts for legitimate events. Nothing is lost, but the events are labelled as conflicts until the signal's contract gives that source a finer rule.

## Choices made on mechanics

Settled while taking this decision through the ten design cases.

- The transport message ID is `value_id` plus the payload digest. With `value_id` alone, the broker's duplicate window would drop a conflicting payload before any store saw it.
- The digest covers the value, its unit and its quality. The gateway timestamp, acquisition details and provenance are left out, so a second read of the same device value after a crash is absorbed and is not a conflict.
- A conflict is stored once per distinct digest, so a faulty source cannot multiply records.
- A store's uniqueness key includes valid time, as partitioned stores require.
- The identity is computed once at the edge and never recomputed downstream.
- The exact construction is set in the value envelope contract.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Add the payload to the identity | A resend with a changed payload would look like a second legitimate value, and every reader would have to handle two values for one signal and time. |
| Keep the path as the identity | Every rename becomes a migration, and every query across it must follow an alias. |

[Back to the ADR index](README.md)
