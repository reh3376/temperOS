# temperOS Design Package

temperOS is a Linux distribution for manufacturing, built on Ubuntu 26.04 LTS around the Forge framework. It puts the collection, governance, storage, curation and service of reliable, temporally correct data at the user's fingertips, on every tier of a plant, and lets new technology in without disturbing the base system.

This package is the design baseline (version 0.1, 2026-12-07). It records 47 decisions made in the design interview, the specifications that follow from them, a phased roadmap and a risk register.

## How to read it

| If you want | Read |
|---|---|
| The conclusions in five minutes | [00-executive-summary.md](00-executive-summary.md) |
| How the pieces fit | [01-architecture-overview.md](01-architecture-overview.md) |
| Why each choice was made | [adr/README.md](adr/README.md) (47 decision records) |
| Timestamps, clocks, bitemporal storage, quality, retention | [specs/10-time-and-data.md](specs/10-time-and-data.md) |
| NATS, durability, commands, boundary profiles, drivers, TSN | [specs/20-transport-and-integration.md](specs/20-transport-and-integration.md) |
| FxTS contracts, enforcement, spec lifecycle | [specs/30-governance-and-fxts-contracts.md](specs/30-governance-and-fxts-contracts.md) |
| Security baseline, identity, remote access, CUI, backups | [specs/40-security.md](specs/40-security.md) |
| Image, kernels, build, updates, release model, hardware | [specs/50-lifecycle-build-release.md](specs/50-lifecycle-build-release.md) |
| AI services, MDEMG, stations, observability, HA, enterprise | [specs/60-platform-services.md](specs/60-platform-services.md) |
| What happens when | [90-roadmap.md](90-roadmap.md) |
| What could go wrong and what is still to do | [91-risks-and-actions.md](91-risks-and-actions.md) |
| Terms | [92-glossary.md](92-glossary.md) |
| Sources | [93-references.md](93-references.md) |

## Package layout

```
temperOS-design-package/
  README.md
  00-executive-summary.md
  01-architecture-overview.md
  adr/            47 architecture decision records and an index
  specs/          six subsystem specifications
  90-roadmap.md
  91-risks-and-actions.md
  92-glossary.md
  93-references.md
```

## Conventions

- Every document states its conclusions first, then explains them.
- Diagrams are Mermaid and render on GitHub and most Markdown viewers.
- Decisions are never edited in place once accepted. A change is a new ADR that supersedes the old one.
- "Spec" means an FxTS specification. "Contract" means an FxTS contract with a conformance suite.
- All times in the design are TAI unless a document says otherwise.

## Status

All design questions from the interview are closed except one (the emergency remote-access fallback, in [91-risks-and-actions.md](91-risks-and-actions.md#3-open-design-decision)). The name temperOS is pending trademark clearance; temperos.dev and temper-os.com are registered.
