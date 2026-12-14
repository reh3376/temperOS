# ADR-067: The area server replaces the line or cell server

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-14 |
| Decider | Roger Henley |
| Area | Scope |
| Amends | [ADR-001](ADR-001-deployment-tiers.md), [ADR-002](ADR-002-core-plus-role-layers.md), [ADR-005](ADR-005-ubuntu-2604-and-kernel-variants.md), [ADR-009](ADR-009-ptp-clock-hierarchy.md), [ADR-011](ADR-011-bitemporal-append-only.md), [ADR-012](ADR-012-storage-contract.md), [ADR-015](ADR-015-tiered-retention.md), [ADR-016](ADR-016-edge-ride-through.md), [ADR-021](ADR-021-tsn-scope.md), [ADR-032](ADR-032-extension-runtime.md), [ADR-035](ADR-035-station-desktops.md), [ADR-040](ADR-040-hardware-profiles.md), [ADR-046](ADR-046-first-milestone-vertical-slice.md), [ADR-056](ADR-056-confirmed-commit-durability-level.md), [ADR-057](ADR-057-record-time-per-tier.md), [ADR-058](ADR-058-edge-durable-log-contract.md), [ADR-059](ADR-059-scope-of-the-zero-loss-claim.md), [ADR-060](ADR-060-cui-on-generic-kernel-fips-when-validated.md), [ADR-061](ADR-061-store-edition-for-the-lab-slice.md) |
| Related | [ADR-064](ADR-064-baseline-versions-merges-and-rules.md), [ADR-051](ADR-051-fsmts-and-forge-as-it-stands.md) |

## Decision

The second tier is the **area server**. It has no cell server and no separate line server. Wherever the records of version 0.1 or 0.2 say "line server", "cell server" or "line or cell server", read **area server**. Where they name the line as a tier, role, kernel or hardware profile ("edge and line", "the line tier", "line and plant", "the line keeps"), read area in the same way. The area server keeps every role those words carried: it is the PTP boundary clock for its edge nodes, it holds a value on one node when it confirms a commit at its level, and operator kiosks talk to it directly.

The store the area server hosts is the **area store**. Where the records say "line store", read area store, and where they say "line-level state engines", read area-level state engines.

The tiers are therefore: edge gateway, area server, plant server (the plant cluster), and operator and engineering stations, with an optional enterprise role above the plant ([ADR-039](ADR-039-enterprise-role.md)). The icons for these tiers (edge gateway, area server, plant cluster, operator station, engineering station, enterprise) were approved by the owner on 2026-12-14.

## Context

The owner ruled out a cell server on 2026-12-14, while approving the tier icons, and named the second tier by the ISA-95 level it serves: the area. Version 0.1 and 0.2 describe it as a "line or cell server". That wording is in 19 accepted records and in the specifications, the roadmap and the risk register.

## Consequences

- The 19 records above are not edited. Their status lines and their rows in the index say "amended by ADR-067", and they are read together with this record ([ADR-064](ADR-064-baseline-versions-merges-and-rules.md)).
- The specifications, the roadmap, the risk register, the executive summary, the architecture overview and the glossary are corrected to say area server, each with a line in its list of changes.
- Words that are not the tier are unchanged: the ISA-95 path segments `<area>.<line>.<cell>` in subjects, a plant's own lines and machine cells, "line-side HMI", the "cell zone" of a plant network, and rollout stages that name lines.
- No requirement changes. The roles, the durability level and the clock role are the ones the line server had.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Keep "line or cell server" and rename only the icon | Two names for one tier in the same package. |
| Edit the seven accepted records in place | It breaks the package's own rule ([ADR-064](ADR-064-baseline-versions-merges-and-rules.md)). |
| Make the area server a tier above the line server | The owner named the server nodes as edge, area, site and enterprise, with no line server between. |

[Back to the ADR index](README.md)
