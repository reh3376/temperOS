# temperOS

temperOS is a Linux distribution for manufacturing, built on Ubuntu 26.04 LTS around the Forge framework. It puts the collection, governance, storage, curation and service of reliable, temporally correct data on every tier of a plant, and lets new technology in without disturbing the base system.

## Status

This repository holds the design baseline (version 0.3, 2026-12-13) and its first code: the Rust reader of Forge's canonical form in [agents/c14n/](agents/c14n/), the definition of the core image in [os/core/](os/core/), and the test machine in [tests/machine/](tests/machine/), which builds that image and stand-in images and boots them in a virtual machine to prepare the bench proofs. No release is promised yet. Phase 0, Part B of the [roadmap](docs/temperOS-design-package/90-roadmap.md) is the current work: to prove the boot chain, the update path and the layer approach on a bench, and to write the first contracts. Part A closed on 2026-12-15 ([ADR-068](docs/temperOS-design-package/adr/ADR-068-questions-to-canonical-not-sent.md)).

## What temperOS is

1. One read-only A/B core image runs on every tier, in a real-time or generic kernel variant: edge gateway, area server, plant cluster and stations.
2. Four agents live in the core on every node: a time authority, a data plane agent that owns durability, an FxTS governance agent, and hardware-rooted identity.
3. A node gets its role from signed systemd-sysext layers, an approach that Phase 0 puts on proof. Applications and new technology run as OCI containers admitted by FxTS specs.
4. Every value carries two timestamps in TAI and is stored bitemporally. Nothing is overwritten.
5. Storage, transport, drivers, boundary profiles, hardware and remote access sit behind FxTS contracts with conformance suites. Anything that passes can plug in.

## Design documents

| If you want | Read |
|---|---|
| The conclusions in five minutes | [Executive summary](docs/temperOS-design-package/00-executive-summary.md) |
| How the pieces fit | [Architecture overview](docs/temperOS-design-package/01-architecture-overview.md) |
| Why each choice was made | [66 decision records](docs/temperOS-design-package/adr/README.md) |
| The subsystem specifications | [Design package index](docs/temperOS-design-package/README.md) |
| What happens when | [Roadmap](docs/temperOS-design-package/90-roadmap.md) |
| The order of work that finishes Phase 0 | [Phase 0 work plan](docs/temperOS-design-package/94-phase-0-plan.md) |
| What could go wrong and what is still to do | [Risks and actions](docs/temperOS-design-package/91-risks-and-actions.md) |

## Security and contributing

| If you want | Read |
|---|---|
| To report a vulnerability, in private | [Security policy](SECURITY.md) |
| To know what happens to a report | [How a vulnerability is handled](docs/security/vulnerability-handling.md) |
| To open an issue, and why pull requests from outside wait | [Contributing](CONTRIBUTING.md) |
| The rules of conduct | [Code of conduct](CODE_OF_CONDUCT.md) |
| What could go wrong in the reader, and what stops it | [The reader's threat model](agents/c14n/THREAT-MODEL.md) |
| How a threat model is written here | [Threat model template](docs/security/threat-model-template.md) |
| Which document serves which IEC 62443-4-1 requirement | [Evidence index](docs/security/evidence-index.md) |
| What the cryptographic modules' certificates cover, and what they do not | [Module certificates](docs/security/module-certificates.md) |

## Repository layout

| Path | Contents |
|---|---|
| [agents/](agents/README.md) | The four core agents, in Rust |
| [contracts/](contracts/README.md) | FxTS contracts and their conformance suites |
| [os/core/](os/core/README.md) | The mkosi definition of the core image |
| [image/](image/README.md) | Left from the first skeleton. The core image's definition is in `os/core/` |
| [layers/](layers/README.md) | Signed sysext role and platform layers |
| [tests/](tests/README.md) | Tests that span components, including power-cut and partition tests |
| [docs/](docs/temperOS-design-package/README.md) | The design package, and the security process documents in [docs/security/](docs/security/) |

Apart from `docs/`, the reader in `agents/c14n/`, the Forge pin in `contracts/`, the core image's definition in `os/core/` and the test machine in `tests/machine/`, every directory of this table is a placeholder.

## License

temperOS is released under the Apache License 2.0. See [LICENSE](LICENSE). Third-party components keep their own licenses.
