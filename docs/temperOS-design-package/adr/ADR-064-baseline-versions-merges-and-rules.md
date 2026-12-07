# ADR-064: Baseline versions, merge commits, and one source of working rules

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Delivery |
| Related | [ADR-034](ADR-034-mdemg-optional-role.md), [ADR-049](ADR-049-phase-0-in-two-parts.md) |

## Decision

1. Version 0.1 of this package is frozen at commit `822eaf4`. Corrections and new decisions arrive as numbered baseline versions. Version 0.2 is the first.
2. The text of an accepted record is never edited. Only its status line and its row in the index change, to "amended by" or "superseded by" the newer record.
3. Pull requests are merged with merge commits. Squash and rebase merging are turned off in the repository.
4. `CLAUDE.md` and the gates skill are the one source of working rules for this repository. Jiminy does not govern work on temperOS yet. The question returns when the optional MDEMG role is built ([ADR-034](ADR-034-mdemg-optional-role.md)).

## Context

The plan review of 2026-12-07 found thirteen statements in v0.1 that needed correcting, and the package's own rule is that an accepted decision is never edited in place. v0.1 did not say whether corrections join the baseline one at a time or as a new version.

The branch is synchronised after each merge with a fast-forward. That works only after a merge commit, and the repository also allowed squash and rebase merges.

Work in this repository had run under `CLAUDE.md` and the gates alone, because no MDEMG instance exists for it. Neither file said so.

## Consequences

- "Amended by" joins "superseded by" as a status. An amended record stays in force where the newer record does not change it, so both are read together.
- Specifications, the roadmap and the risk register are living documents. Each carries a version and a list of what changed.
- The check that old records are untouched is a diff against the frozen commit.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Add records to v0.1 as they come | The baseline would have no fixed content to refer to. |
| Edit old records in place | It breaks the package's own rule and loses what was decided when. |

[Back to the ADR index](README.md)
