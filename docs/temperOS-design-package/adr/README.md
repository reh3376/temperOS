# temperOS Architecture Decision Records

The decisions below were made by Roger Henley, ADR-001 to ADR-065 on 2026-12-07. ADR-001 to ADR-047 come from the temperOS design interview and form version 0.1. ADR-048 to ADR-065 were added in version 0.2, after the plan review of the same day. Version 0.3 holds the records made since, each with its own date. Each record states the decision first, then its context, consequences and the alternatives considered.

Total: 69 decisions. 47 are from version 0.1, and 27 of those are amended by a version 0.2 record. 18 were added in version 0.2 and are listed in [Added in version 0.2](#added-in-version-02). Four were added in version 0.3 and are listed in [Added in version 0.3](#added-in-version-03).

## Scope

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-001](ADR-001-deployment-tiers.md) | Deployment tiers | Edge, line, plant and operator/engineering stations | Accepted; amended by ADR-067 |

## Platform

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-002](ADR-002-core-plus-role-layers.md) | Minimal core plus signed role layers | One minimal core image; roles are signed sysext layers | Accepted; amended by ADR-054, ADR-067 |
| [ADR-003](ADR-003-image-based-ubuntu-server.md) | Image-based Ubuntu Server foundation | Read-only A/B image built from Ubuntu Server packages | Accepted; amended by ADR-052, ADR-053, ADR-065 |
| [ADR-004](ADR-004-core-agent-scope.md) | Core agent scope | Time authority, data plane agent, governance agent, identity on every node | Accepted |
| [ADR-005](ADR-005-ubuntu-2604-and-kernel-variants.md) | Ubuntu 26.04 LTS with real-time and generic kernel variants | 26.04 LTS; PREEMPT_RT on edge and line, generic on plant and stations | Accepted; amended by ADR-060, ADR-067 |
| [ADR-006](ADR-006-rust-core-go-above.md) | Rust for core agents, Go above | Core agents in Rust; MES, display and services in Go | Accepted; amended by ADR-051 |
| [ADR-007](ADR-007-local-grpc-boundary.md) | Local gRPC over Unix sockets to the core agents | Contract-generated gRPC on Unix sockets; peer-credential identity | Accepted; amended by ADR-050 |

## Time and data

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-008](ADR-008-dual-timestamps.md) | Dual timestamps with a spec-selected authority | Device and gateway timestamps on every value; a spec names the authority | Accepted |
| [ADR-009](ADR-009-ptp-clock-hierarchy.md) | GNSS-locked PTP clock hierarchy | Site PTP grandmaster on GNSS; line servers as boundary clocks; NTP fallback | Accepted; amended by ADR-067 |
| [ADR-010](ADR-010-tai-time-scale.md) | Store TAI, display UTC | TAI nanoseconds stored; UTC and local time only at display and export | Accepted |
| [ADR-011](ADR-011-bitemporal-append-only.md) | Bitemporal, append-only history | Valid time plus record time; corrections append, never overwrite | Accepted; amended by ADR-055, ADR-057, ADR-067 |
| [ADR-012](ADR-012-storage-contract.md) | Storage behind an FxTS contract with default engines | Storage contract; embedded log at edge, TimescaleDB at line and plant | Accepted; amended by ADR-058, ADR-061, ADR-067 |
| [ADR-013](ADR-013-isa95-88-canonical-model.md) | ISA-95/88 canonical model governed by FxTS | Equipment hierarchy, signal classes and batch context in FxTS specs | Accepted; amended by ADR-051, ADR-055 |
| [ADR-014](ADR-014-quality-and-units.md) | OPC UA-aligned quality and UCUM units | Good/Uncertain/Bad quality with substatus; UCUM unit codes | Accepted |
| [ADR-015](ADR-015-tiered-retention.md) | Tiered, spec-driven retention with legal holds | Retention per tier and data class; immutable archive; recorded expiry | Accepted; amended by ADR-067 |
| [ADR-016](ADR-016-edge-ride-through.md) | Seven-day edge ride-through | Edge hardware profile guarantees 7 days at rated load | Accepted; amended by ADR-058, ADR-059, ADR-067 |

## Transport and integration

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-017](ADR-017-nats-transport-agent-durability.md) | NATS JetStream as carrier; durability owned by the data plane agent | NATS behind a transport contract; agent-owned durability; non-persistent commands | Accepted; amended by ADR-055, ADR-056, ADR-059 |
| [ADR-018](ADR-018-boundary-contract-two-profiles.md) | Boundary contract with Forge MQTT 5 and Sparkplug B profiles | One FxTS boundary contract; Forge MQTT 5 primary, Sparkplug B for existing tools | Accepted |
| [ADR-019](ADR-019-driver-contract.md) | Driver contract with mixed sourcing | FxTS driver contract; native Go, wrapped C or vendor gateway | Accepted |
| [ADR-020](ADR-020-first-release-drivers.md) | First-release drivers | OPC UA, EtherNet/IP (CIP), Modbus TCP/RTU, MTConnect | Accepted; amended by ADR-048 |
| [ADR-021](ADR-021-tsn-scope.md) | TSN time sync and scheduled traffic on edge and line | 802.1AS plus 802.1Qbv on edge and line; OPC UA FX deferred | Accepted; amended by ADR-048, ADR-067 |

## Governance

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-022](ADR-022-enforcement-break-glass.md) | Enforcement with a signed break-glass override | Refuse non-conformant changes; signed, time-limited, recorded override | Accepted |
| [ADR-023](ADR-023-spec-registry.md) | Signed spec registry with independent versioning | Git-backed signed registry; specs versioned apart from code | Accepted; amended by ADR-050 |

## Lifecycle

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-024](ADR-024-plant-update-server.md) | Plant update server with staged, health-gated rollout | Signed bundles via a plant server; staged rollout; automatic A/B rollback | Accepted; amended by ADR-065 |
| [ADR-025](ADR-025-state-gated-activation.md) | Update activation gated by machine and process state | Switch images or layers only when FxTS state specs allow | Accepted; amended by ADR-051 |
| [ADR-026](ADR-026-lts-release-model.md) | LTS-aligned releases with long-life support | One major per Ubuntu LTS; quarterly points; Ubuntu Pro for Devices for long life | Accepted; amended by ADR-062 |

## Security

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-027](ADR-027-security-baseline.md) | Security baseline | IEC 62443-4-1/4-2 at SL2 to SL3; CMMC-ready; FIPS profile; encrypted internally | Accepted; amended by ADR-060 |
| [ADR-028](ADR-028-human-identity.md) | Federated human identity with an offline plant cache | Enterprise IdP federated to a plant identity service; badge plus PIN | Accepted |
| [ADR-029](ADR-029-brokered-jit-remote-access.md) | Brokered just-in-time remote access through an access gateway | Outbound-only broker to an access gateway; onward hops by password plus MFA | Accepted; amended by ADR-062 |
| [ADR-030](ADR-030-cui-enclave.md) | CUI labelled by spec and kept in a site enclave | Data classes labelled in specs; CUI stays in named enclave nodes | Accepted; amended by ADR-060 |
| [ADR-031](ADR-031-immutable-backup-and-rebuild.md) | Immutable backups and tested full-site rebuild | Immutable copies on separate hardware and credentials; rebuild drills | Accepted |

## Extensibility

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-032](ADR-032-extension-runtime.md) | Sysext layers for the platform, OCI containers for applications | Platform as sysext layers; apps and new tech as governed OCI containers | Accepted; amended by ADR-054, ADR-067 |
| [ADR-033](ADR-033-platform-ai-services.md) | Platform AI services | Governed AI data access, model registry with promotion, local inference | Accepted |
| [ADR-034](ADR-034-mdemg-optional-role.md) | MDEMG as an optional first-party role | Not in the OS framework; an optional plant-tier role consuming platform AI | Accepted |

## Platform services

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-035](ADR-035-station-desktops.md) | Operator kiosk and engineering desktop | Locked Wayland kiosk for operators; GNOME for engineering | Accepted; amended by ADR-067 |
| [ADR-036](ADR-036-default-terminal-velocitty.md) | Velocitty as the default terminal | Velocitty on engineering and desktop roles; pinned, with a fallback | Accepted |
| [ADR-037](ADR-037-health-as-governed-data.md) | Platform health stored as governed data | Telemetry in the bitemporal store, bound to the model; OpenTelemetry export | Accepted |
| [ADR-038](ADR-038-plant-three-node-cluster.md) | Three-node plant cluster | Three plant nodes on separate power feeds; access gateway separate | Accepted; amended by ADR-056 |
| [ADR-039](ADR-039-enterprise-role.md) | Optional enterprise role layer | Optional role above the plants; sites stay autonomous | Accepted |

## Hardware

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-040](ADR-040-hardware-profiles.md) | FxTS hardware profiles and a reference list | Per-tier hardware conformance suite; reference list for x86-64 and ARM64 | Accepted; amended by ADR-067 |

## Build

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-041](ADR-041-mkosi-build-and-sbom.md) | mkosi builds with an SBOM for every image and layer | mkosi for images, UKIs, sysext layers and dm-verity; SBOM per artifact | Accepted; amended by ADR-065 |

## Business

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-042](ADR-042-canonical-agreement.md) | temperOS brand under a Canonical agreement | Own brand, built on Ubuntu under an embedding or partner agreement | Accepted; amended by ADR-052, ADR-062, ADR-068 |
| [ADR-043](ADR-043-open-core-licensing.md) | Open-core licensing under Apache 2.0 | Core, contracts, conformance suites and reference implementations open | Accepted; amended by ADR-062 |
| [ADR-044](ADR-044-open-core-line.md) | Open-core line: one site free, scale paid | Everything for one site is open; enterprise, certified builds, compliance packs paid | Accepted; amended by ADR-062 |
| [ADR-045](ADR-045-name-temperos.md) | Name: temperOS | temperOS, pending trademark clearance; Metallurgy as fallback | Accepted, pending trademark clearance |

## Delivery

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-046](ADR-046-first-milestone-vertical-slice.md) | First milestone: a vertical slice on one line | Core, edge, line and plant roles end to end on one real line | Accepted; amended by ADR-048, ADR-049, ADR-067 |
| [ADR-047](ADR-047-pilot-lab-then-batch-line.md) | Pilot: lab rig first, then a batch process line | Destructive tests on a lab rig, then a production batch line | Accepted; amended by ADR-063 |

## Added in version 0.2

These records follow the plan review of 2026-12-07. Each one names the records it amends.

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-048](ADR-048-delivery-solo-no-release-promised.md) | Delivery: one person plus coding agents, and no release promised yet | The lab slice is a research milestone; release scope is set after it passes | Accepted |
| [ADR-049](ADR-049-phase-0-in-two-parts.md) | Phase 0 in two parts, with exit criteria that can be tested | Part A decides, corrects and asks; Part B proves, then writes contracts | Accepted; amended by ADR-068 |
| [ADR-050](ADR-050-fxts-work-pulled-forward.md) | The missing FxTS work is pulled forward, in Forge, before the first contracts | Hash, signed approvals, register, conformance driver and frameworks come first | Accepted |
| [ADR-051](ADR-051-fsmts-and-forge-as-it-stands.md) | One state framework, FSMTS, and Forge as it stands today | FSMTS replaces FmsTS and FpsTS; statements about Forge are corrected | Accepted |
| [ADR-052](ADR-052-ubuntu-now-debian-fallback.md) | Ubuntu 26.04 now, Debian as the recorded fallback, and temperOS's own OS identity | Builds stay private; questions go to Canonical; the image definition stays portable | Accepted; amended by ADR-068, ADR-069 |
| [ADR-053](ADR-053-secure-boot-own-keys.md) | Secure Boot with temperOS's own keys and no shim | Keys enrolled in firmware at commissioning; systemd-boot loads signed UKIs | Accepted |
| [ADR-054](ADR-054-role-layers-on-proof.md) | Role layers stay on proof until one stateful service passes as a layer | ADR-002 stands or is narrowed on a bench proof | Accepted |
| [ADR-055](ADR-055-value-identity-and-conflicts.md) | Value identity: a permanent signal key, a payload digest and a recorded conflict | A second payload under one identity is recorded, never dropped | Accepted |
| [ADR-056](ADR-056-confirmed-commit-durability-level.md) | A confirmed commit states how many nodes hold the value; the plant requires two of three | Release only when the acknowledgement meets the tier's required level | Accepted; amended by ADR-067 |
| [ADR-057](ADR-057-record-time-per-tier.md) | Record time is per tier | Each store stamps its own; "as known at" is asked of a named tier | Accepted; amended by ADR-067 |
| [ADR-058](ADR-058-edge-durable-log-contract.md) | The edge store meets a durable-log contract, not the full storage contract | Append, sync, hold seven days, replay, release; history lives at line and plant | Accepted; amended by ADR-067 |
| [ADR-059](ADR-059-scope-of-the-zero-loss-claim.md) | What the zero-loss claim covers | Power cuts, partitions and one plant node; not a dead disk at edge or line | Accepted; amended by ADR-067 |
| [ADR-060](ADR-060-cui-on-generic-kernel-fips-when-validated.md) | CUI lives only on generic-kernel nodes, and FIPS is promised only when validated | Real-time nodes never hold CUI; own code uses validated modules | Accepted; amended by ADR-067 |
| [ADR-061](ADR-061-store-edition-for-the-lab-slice.md) | The lab slice stores on the archive's Apache-only TimescaleDB | PostgreSQL 18 with the archive's package; the contract stays engine-neutral | Accepted; amended by ADR-067 |
| [ADR-062](ADR-062-commercial-decisions-held-open.md) | Three commercial decisions are held open, and the claims that read as promises are corrected | Licence line, long-life promise and relay operator wait for a scoped release | Accepted |
| [ADR-063](ADR-063-lab-bench-first.md) | Lab: a bench first, the full rig after the Phase 0 proofs | Two or three machines and a power-cut controller before anything else | Accepted |
| [ADR-064](ADR-064-baseline-versions-merges-and-rules.md) | Baseline versions, merge commits, and one source of working rules | v0.1 frozen; records amended, never edited; merges are merge commits | Accepted |
| [ADR-065](ADR-065-update-rollback-and-data-formats.md) | What A/B rollback covers, the node's own update agent, and the data format rule | A/B covers the core only; data is never rolled back | Accepted |

## Added in version 0.3

These records are made while Phase 0 is carried out. Each one carries its own date.

| ADR | Title | Decision in one line | Status |
|---|---|---|---|
| [ADR-066](ADR-066-images-tested-in-a-virtual-machine-first.md) | Images are tested in a virtual machine first, and the bench decides | QEMU with Secure Boot firmware and a software TPM; the host judges; every check has a control | Accepted |
| [ADR-067](ADR-067-area-server-replaces-line-or-cell-server.md) | The area server replaces the line or cell server | The second tier is the area server; read area server wherever the records say line, cell or line or cell server | Accepted |
| [ADR-068](ADR-068-questions-to-canonical-not-sent.md) | The questions to Canonical are not sent, and the Ubuntu Pro questions wait for a release | The letter is not sent and Part A is done; the five questions on Ubuntu Pro wait for a release that uses it | Accepted |
| [ADR-069](ADR-069-ci-builds-the-core-image-and-keeps-nothing.md) | CI builds the core image and keeps nothing | A build made, tested and deleted on a throwaway runner is handed to nobody; the job keeps no cache, no artefact and no upload | Accepted |

## Changing a decision

Decisions are not edited in place once accepted. A change is a new ADR, and the earlier record is marked as amended or superseded by it, so the decision history stays bitemporal like the data it governs. An amended record stays in force where the newer record does not change it. Only the status line of the earlier record and its row in this index change ([ADR-064](ADR-064-baseline-versions-merges-and-rules.md)).
