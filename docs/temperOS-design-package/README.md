# temperOS Design Package

temperOS is a Linux distribution for manufacturing, built on Ubuntu 26.04 LTS around the Forge framework. It puts the collection, governance, storage, curation and service of reliable, temporally correct data at the user's fingertips, on every tier of a plant, and lets new technology in without disturbing the base system.

This package is the design baseline (version 0.3, 2026-12-13). It records 68 decisions, the specifications that follow from them, a phased roadmap and a risk register.

- Version 0.1 holds the 47 decisions of the design interview. It is frozen at commit `822eaf4`.
- Version 0.2 adds 18 decisions that followed a plan review of the same day. It corrects the specifications, the roadmap and the risk register ([ADR-064](adr/ADR-064-baseline-versions-merges-and-rules.md)).
- Version 0.3 holds the decisions made while Phase 0 is carried out. The first is [ADR-066](adr/ADR-066-images-tested-in-a-virtual-machine-first.md), on how images are tested before the bench.

## How to read it

| If you want | Read |
|---|---|
| The conclusions in five minutes | [00-executive-summary.md](00-executive-summary.md) |
| How the pieces fit | [01-architecture-overview.md](01-architecture-overview.md) |
| Why each choice was made | [adr/README.md](adr/README.md) (67 decision records) |
| Timestamps, clocks, bitemporal storage, quality, retention | [specs/10-time-and-data.md](specs/10-time-and-data.md) |
| NATS, durability, commands, boundary profiles, drivers, TSN | [specs/20-transport-and-integration.md](specs/20-transport-and-integration.md) |
| FxTS contracts, enforcement, spec lifecycle | [specs/30-governance-and-fxts-contracts.md](specs/30-governance-and-fxts-contracts.md) |
| Security baseline, identity, remote access, CUI, backups | [specs/40-security.md](specs/40-security.md) |
| Image, kernels, build, updates, release model, hardware | [specs/50-lifecycle-build-release.md](specs/50-lifecycle-build-release.md) |
| AI services, MDEMG, stations, observability, HA, enterprise | [specs/60-platform-services.md](specs/60-platform-services.md) |
| What happens when | [90-roadmap.md](90-roadmap.md) |
| The order of work that finishes Phase 0 | [94-phase-0-plan.md](94-phase-0-plan.md) |
| What could go wrong and what is still to do | [91-risks-and-actions.md](91-risks-and-actions.md) |
| Terms | [92-glossary.md](92-glossary.md) |
| Sources | [93-references.md](93-references.md) |

## Package layout

```
temperOS-design-package/
  README.md
  00-executive-summary.md
  01-architecture-overview.md
  adr/            67 architecture decision records and an index
  specs/          six subsystem specifications
  90-roadmap.md
  91-risks-and-actions.md
  92-glossary.md
  93-references.md
  94-phase-0-plan.md
```

## Conventions

- Every document states its conclusions first, then explains them.
- Diagrams are Mermaid and render on GitHub and most Markdown viewers.
- Decisions are never edited in place once accepted. A change is a new ADR that amends or supersedes the old one, and only the old record's status line changes.
- Specifications, the roadmap and the risk register carry a version and end with a list of what changed.
- "Spec" means an FxTS specification. "Contract" means an FxTS contract with a conformance suite.
- All times in the design are TAI unless a document says otherwise.

## Status

A plan review on 2026-12-07 found the design sound in direction and not ready to execute. Version 0.2 records the decisions that followed. No release is promised yet, and Phase 0, Part B of the roadmap is the current work. Part A closed on 2026-12-15 ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)). Eight decisions are open and are listed in [91-risks-and-actions.md](91-risks-and-actions.md#3-open-decisions). The name temperOS is pending trademark clearance; temperos.dev and temper-os.com are registered.
