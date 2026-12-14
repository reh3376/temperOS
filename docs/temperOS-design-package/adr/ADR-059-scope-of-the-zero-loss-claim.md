# ADR-059: What the zero-loss claim covers

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-066](ADR-066-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Time and data |
| Amends | [ADR-016](ADR-016-edge-ride-through.md), [ADR-017](ADR-017-nats-transport-agent-durability.md) |
| Related | [ADR-040](ADR-040-hardware-profiles.md), [ADR-056](ADR-056-confirmed-commit-durability-level.md) |

## Decision

The claim is stated with its limits.

**Covered.** No acknowledged value is lost through power cuts, repeated or correlated, through network partitions, or through the loss of any one plant node.

**Not covered.** A dead disk on an edge gateway or on a line server can lose values that the tier above has not yet confirmed.

Phase 1 chooses the remedy from bench measurements.

## Context

With the quorum rule of ADR-056, a value is on two plant nodes once the plant confirms it. Before that it exists in one place at a time:

| Where the value is | Copies |
|---|---|
| Acknowledged at the edge, not yet confirmed by the line | One, in the edge log |
| Confirmed by the line, not yet confirmed by the plant | One, on the line server |
| Confirmed by the plant | Two or three, on plant nodes |

v0.1 named power cuts and partitions and was silent about a dead disk.

The claim also rests on drives that honour a flush. In the reference study 13 of 15 SSDs misbehaved under power faults ([USENIX FAST '13](https://www.usenix.org/conference/fast13/technical-sessions/presentation/zheng)), so the property belongs to a drive model and its firmware, not to drives in general.

## Consequences

- The executive summary and Phase 1's first exit criterion state the scope.
- The claim holds only on drive models that have passed the power-cut rig. The hardware profile carries a list of qualified drives.
- Risk R20 (drives that do not honour a flush) is added to the register.
- Two remedies are weighed in Phase 1: holding each value at the edge until the plant confirms it, and mirrored drives on line servers.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Hold at the edge until the plant confirms, decided now | Edge storage would also have to cover plant outages. That number should come from the bench. |
| Mirrored drives on line servers, decided now | It fixes the line and leaves the edge as it is, before either has been measured. |

[Back to the ADR index](README.md)
