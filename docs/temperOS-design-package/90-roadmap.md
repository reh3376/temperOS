# temperOS Roadmap

| | |
|---|---|
| Version | 0.2 |
| Date | 2026-12-07 |
| Decisions | [ADR-046](adr/ADR-046-first-milestone-vertical-slice.md), [ADR-047](adr/ADR-047-pilot-lab-then-batch-line.md), [ADR-048](adr/ADR-048-delivery-solo-no-release-promised.md), [ADR-049](adr/ADR-049-phase-0-in-two-parts.md), [ADR-063](adr/ADR-063-lab-bench-first.md) |

## Summary

The roadmap proves the hardest properties first and widens scope only after they hold. No release is promised yet ([ADR-048](adr/ADR-048-delivery-solo-no-release-promised.md)). Phase 0 has two parts. Part A decided and corrected the record, and it is done ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)). Part B proves the boot chain and the layer approach on a bench, builds the missing FxTS work in Forge, and then writes the first contracts. Phase 1 builds the vertical slice on a lab rig and tries to break it. Phase 2 runs it on a real batch line, first in shadow mode. Phase 3 hardens it for IEC 62443 and CMMC-ready customers. Phases 4 and 5 add breadth, then scale and AI. Each phase ends on exit criteria that a run can pass or fail. The team is one person plus coding agents, so phases carry no dates.

```mermaid
flowchart LR
    P0A["Phase 0, Part A: Decide, correct, ask"] --> P0B["Phase 0, Part B: Prove, then contracts"]
    P0B --> P1["Phase 1: Lab rig vertical slice"]
    P1 --> P2["Phase 2: Batch line pilot"]
    P2 --> P3["Phase 3: Hardening and compliance"]
    P2 --> P4["Phase 4: Breadth"]
    P3 --> P5["Phase 5: Scale and intelligence"]
    P4 --> P5
```

## Phase 0, Part A: Decide, correct and ask

The order of work that finishes Phase 0 is in the [Phase 0 work plan](94-phase-0-plan.md).

**Goal:** the record is right. Part A closed on 2026-12-15 ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)).

| Workstream | Deliverables |
|---|---|
| Record | Version 0.2 of this design package: 18 new decision records, corrected specifications, this roadmap and the risk register |
| Canonical | Withdrawn on 2026-12-15 ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)): the written questions are not sent. The two on redistributing a rebranded image are dropped. The five on Ubuntu Pro wait for a release that uses it (action A2 of the [risk register](91-risks-and-actions.md#2-actions)) |
| FxTS hash | A Rust program and a Go program that each reproduce the hash of an approved FxTS spec ([ADR-050](adr/ADR-050-fxts-work-pulled-forward.md)). Done 2026-12-09: Go in Forge's `c14n` package, Rust in temperOS's `fxts-c14n` crate ([agents/c14n](../../agents/c14n/)), both held to Forge's vectors at the commit in [contracts/forge.pin](../../contracts/forge.pin). |
| Name and brand | Trademark clearance for temperOS in Classes 9 and 42 (US, EU, and Brazil if targeted); intent-to-use filing if the attorney advises it. Domains temperos.dev and temper-os.com are registered (done 2026-12-07). |

**Exit criteria**

1. Version 0.2 is merged.
2. Withdrawn on 2026-12-15 ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)). It read: "The questions to Canonical are sent, and the date is recorded."
3. The Rust program and the Go program each produce the same hash as Forge's own tooling for the same approved spec, byte for byte. Met on 2026-12-09 for all 75 documents in Forge that recorded a spec hash at the commit pinned that day. This repository's tests hold the Rust program to it for every hashed document at whatever commit [contracts/forge.pin](../../contracts/forge.pin) names. Forge's own tests hold the Go program to Forge's vectors.

## Phase 0, Part B: Prove, then write contracts

**Goal:** the boot chain, the update path and the layer approach are proven on a bench, and the first contracts are signed by a mechanism that exists.

| Workstream | Deliverables |
|---|---|
| Bench | Two or three x86-64 machines with TPM 2.0, Intel i226 network cards and candidate drives with power-loss protection, plus a power-cut controller ([ADR-063](adr/ADR-063-lab-bench-first.md)) |
| Build | mkosi build of the core image in `rt` and `generic` variants for x86-64, pinned to an upstream mkosi commit and to an archive snapshot the project mirrors; UKIs; dm-verity; temperOS's own os-release identity; an SBOM for every image and layer |
| Trust | Key ceremony and custody; temperOS keys enrolled in firmware; signing with hardware-protected keys ([ADR-053](adr/ADR-053-secure-boot-own-keys.md)) |
| Proofs | Boot with temperOS keys; one stateful service as a signed layer ([ADR-054](adr/ADR-054-role-layers-on-proof.md)); an A/B update with both rollback cases ([ADR-065](adr/ADR-065-update-rollback-and-data-formats.md)); disk unlock across an update and a key rotation |
| FxTS, in Forge | Signed approvals, a working register, a conformance driver for separate processes, and the frameworks for the first contracts ([ADR-050](adr/ADR-050-fxts-work-pulled-forward.md)) |
| Contracts | First FxTS contracts: core local APIs, time authority, canonical value envelope, storage, edge durable log, transport, command, driver, hardware profile, role layer manifest |
| Core agents | Rust scaffolds for the four agents with their gRPC APIs on Unix sockets, on validated cryptographic modules from the start ([ADR-060](adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md)) |
| Repository and process | Contribution rules, security policy, and IEC 62443-4-1 evidence recorded from the first commit of code (threat model template, SBOM pipeline, vulnerability handling) |

**Exit criteria**

1. A core image signed with temperOS keys boots on the bench machines in both kernel variants, with Secure Boot enforcing and the firmware out of Setup Mode. An image with a wrong signature is refused.
2. Ubuntu's kernel, booted this way, loads an out-of-tree driver signed with the enrolled key and refuses an unsigned one.
3. An A/B update applies. Two failures are tested and recorded: a boot that never completes reverts through boot counting, and a health check that fails after boot reverts through a minimal form of the node's own agent.
4. The data partition unlocks unattended after an update and after a signing-key rotation.
5. The layer proof of [ADR-054](adr/ADR-054-role-layers-on-proof.md) passes all four steps, or a new record narrows ADR-002.
6. Every image and layer has an SBOM.
7. The first contracts are approved and signed by FxTS's own mechanism. No contract counts as signed before that mechanism exists.

## Phase 1: Lab rig vertical slice

**Goal:** the riskiest properties hold under destructive testing.

| Workstream | Deliverables |
|---|---|
| Lab rig | Ordered after Part B, with the bill of materials reviewed against the bench results: real PLCs (Logix and an OPC UA-capable controller), GNSS PTP grandmaster with a stated holdover figure, TSN switch, edge, area and three plant nodes |
| Time | Time authority agent on linuxptp; clock quality recording; TAI storage and leap-second table; the agent sets and checks the kernel's TAI offset before it stamps anything |
| Data plane | Edge agent with the durable log ([ADR-058](adr/ADR-058-edge-durable-log-contract.md)); value identity with a payload digest and recorded conflicts ([ADR-055](adr/ADR-055-value-identity-and-conflicts.md)); commit acknowledgements that state the durability level ([ADR-056](adr/ADR-056-confirmed-commit-durability-level.md)); area and plant stores on PostgreSQL 18 with the archive's TimescaleDB ([ADR-061](adr/ADR-061-store-edition-for-the-lab-slice.md)); a bitemporal schema with record time per tier ([ADR-057](adr/ADR-057-record-time-per-tier.md)) |
| Transport | NATS topology (edge leaf, area, three-node plant cluster) on a current NATS packaged by temperOS, and the commit-ack protocol |
| Drivers | OPC UA and EtherNet/IP drivers passing the driver conformance suite |
| Governance | Governance agent enforcing layer, spec and configuration checks; break-glass; the node's update agent ([ADR-065](adr/ADR-065-update-rollback-and-data-formats.md)) |
| Identity | Node enrollment with TPM; mTLS on all node connections; a minimal human identity for break-glass; recovery keys and ownership of the platform key decided ([ADR-053](adr/ADR-053-secure-boot-own-keys.md)) |
| Health | First health data: recorded conflicts, clock quality, refusals ([ADR-037](adr/ADR-037-health-as-governed-data.md)) |
| Test harness | Automated power-cut (single node, correlated rack, repeated) and network partition tests; drive qualification |

**Exit criteria**

1. **Zero loss of acknowledged values**, within the scope of [ADR-059](adr/ADR-059-scope-of-the-zero-loss-claim.md), across repeated single-node and correlated power cuts, network partitions and the loss of one plant node. It is verified by reconciling every `value_id` and every payload digest, and every recorded conflict is explained.
2. Timestamp accuracy measured against the grandmaster and recorded per tier; device and gateway skew detection demonstrated.
3. Seven-day ride-through demonstrated at rated load, or by an accelerated equivalent agreed in advance.
4. A seven-day backlog drains while live data keeps flowing, and the time it takes is recorded.
5. The governance agent refuses a non-conformant layer and a loosening spec; a break-glass override activates, expires and is recorded.
6. The status of Jepsen's NATS findings is re-checked against the current release line, and plant JetStream settings are chosen from measured results.
7. Edge hardware profile values (latency budget, storage size, rated load, the list of qualified drives) are set from measurements.
8. The remedy for a dead disk on an edge gateway or an area server is chosen ([ADR-059](adr/ADR-059-scope-of-the-zero-loss-claim.md)).

## Phase 2: Batch line pilot

**Goal:** the slice runs on a production batch line without disturbing it.

**Entry conditions:** FSMTS and forge-display exist in Forge ([ADR-051](adr/ADR-051-fsmts-and-forge-as-it-stands.md)). The relay operator and the emergency fallback are decided ([ADR-062](adr/ADR-062-commercial-decisions-held-open.md)).

| Workstream | Deliverables |
|---|---|
| Install | Edge and area nodes on the pilot line; plant cluster on site |
| Shadow mode | Read-only collection alongside the existing historian; no commands |
| Model | ISA-88 batch context binding; FSMTS state integration |
| Lifecycle | Plant update server with staged rollout; state-gated activation |
| Identity | Plant identity service for people ([ADR-028](adr/ADR-028-human-identity.md)) |
| Containers | Container admission ([ADR-032](adr/ADR-032-extension-runtime.md)) |
| Stations | Read-only operator kiosk on forge-display |
| Remote access | Access gateway with brokered JIT sessions and onward hops |

**Exit criteria**

1. An agreed shadow period with temperOS data reconciled against the existing historian, with every discrepancy explained.
2. At least one update rolled out in allowed states only, plus one rollback, on production nodes.
3. A break-glass drill and a remote-access session completed and audited.
4. A plant-tier outage simulated during planned downtime, with lines and operator kiosks continuing.
5. A decision on enabling the command path for a limited set of setpoints.

## Phase 3: Hardening and compliance

**Goal:** temperOS can be offered to security-conscious and defense-supply-chain customers.

| Workstream | Deliverables |
|---|---|
| IEC 62443-4-1 | Process evidence across the secure development lifecycle, collected since Phase 0 |
| IEC 62443-4-2 | SL2 capability statement; SL3 gap analysis; the product and hardware to be assessed are named |
| CMMC readiness | Control mapping to NIST SP 800-171 for customers' assessments |
| FIPS | FIPS profile once validated modules exist for the base ([ADR-060](adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md)) |
| CUI | Data-class labelling and enclave enforcement on generic-kernel nodes |
| Backup and recovery | Immutable backups on separate hardware and credentials; full-site rebuild drill |
| EU CRA | The conformity route decided with counsel, and the reporting process ready, before any EU sale ([ADR-062](adr/ADR-062-commercial-decisions-held-open.md)) |
| Testing | External penetration test |

**Exit criteria**

1. Ready for a third-party IEC 62443 assessment.
2. A full-site rebuild drill meets the RTO and RPO set in specs.
3. Penetration test findings at high severity or above are closed.

## Phase 4: Breadth

| Workstream | Deliverables |
|---|---|
| Drivers | Modbus TCP/RTU and MTConnect |
| TSN | 802.1Qbv schedule generation and enforcement on edge and area |
| Boundary | Forge MQTT 5 profile and Sparkplug B profile passing the boundary suite; the temperOS OPC UA server ([ADR-020](adr/ADR-020-first-release-drivers.md)) |
| Stations | forge-display designer on engineering stations; Velocitty with role tabs; operator kiosk compositor chosen |
| Hardware | ARM64 reference hardware; public hardware conformance suite |
| Retention | Archive tier and legal holds |

**Exit criteria:** every contract planned through Phase 4 has a default implementation passing its suite, on both architectures.

## Phase 5: Scale and intelligence

| Workstream | Deliverables |
|---|---|
| Enterprise | Enterprise role: spec floors, fleet view, update staging, cross-site analytics |
| AI services | Governed AI data access, model registry with promotion, local inference |
| MDEMG | Optional MDEMG role on the AI services |
| Second pilot | Aerospace machining cell with MTConnect and a CUI enclave, once validated modules exist ([ADR-060](adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md)) |
| Commercial | Certified long-life builds and compliance packs, on the terms decided under [ADR-062](adr/ADR-062-commercial-decisions-held-open.md) |

**Exit criteria:** two sites running under one enterprise role, and one AI model promoted to supervised level through the governed path.

## Dependencies that can stall the plan

| Dependency | Affects | Fallback |
|---|---|---|
| Trademark clearance | Public launch | Metallurgy as the fallback name |
| Canonical's view of a rebranded image, and its terms for Ubuntu Pro. Neither has been asked for ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)) | Redistribution, long-life support, FIPS | Debian as the base ([ADR-052](adr/ADR-052-ubuntu-now-debian-fallback.md)) |
| The FxTS work in Forge | Phase 0, Part B contracts | None in place: ADR-050 is reopened at its own gate |
| FSMTS and forge-display in Forge | Phase 2 | Extend lab testing; shadow mode itself needs neither |
| Validated FIPS modules for Ubuntu 26.04 | Phase 3 FIPS profile, the Phase 5 aerospace pilot | None: no claim is made until they exist |
| Lab rig hardware lead times | Phase 1 | Start with software-only partition tests; add power cuts when hardware arrives |
| Pilot line access | Phase 2 | Extend lab testing with recorded production data |

## Changes in version 0.2

- Phase 0 is split into Part A and Part B, and every Phase 0 exit criterion is rewritten so that a run can pass or fail it ([ADR-049](adr/ADR-049-phase-0-in-two-parts.md)).
- The lab starts as a bench; the full rig is ordered after Part B ([ADR-063](adr/ADR-063-lab-bench-first.md)).
- Phase 1 gains exit criteria 4 and 8, and criterion 1 states the scope of the claim.
- Four services that sat in no phase are placed: a minimal human identity and first health data in Phase 1, the plant identity service and container admission in Phase 2, the OPC UA server in Phase 4. These placements were chosen while writing version 0.2.
- FmsTS and FpsTS are replaced by FSMTS, and Phase 2 has entry conditions ([ADR-051](adr/ADR-051-fsmts-and-forge-as-it-stands.md)).
- The fallback for the Canonical dependency is Debian, not customers supplying their own Ubuntu Pro ([ADR-052](adr/ADR-052-ubuntu-now-debian-fallback.md)).

## Changes since version 0.2

- 2026-12-09: the FxTS hash workstream of Part A is done, and its exit criterion 3 is met.
- 2026-12-10: the Forge pin moves to `d647775`, where the first part of signed approvals landed. The canonical form is unchanged. 77 documents now record a spec hash. The Rust reader reproduces each in this repository's tests, and Forge's Go reader did when run by hand at that commit.
- 2026-12-10: the order of work for the rest of Phase 0 is written down in the [Phase 0 work plan](94-phase-0-plan.md). It adds no decision and no exit criterion.
- 2026-12-14: the second tier is the area server, and the line store is the area store; the "line or cell server" wording is replaced ([ADR-067](adr/ADR-067-area-server-replaces-line-or-cell-server.md)). No requirement changes.
- 2026-12-16: the questions to Canonical are not sent, on the owner's decision of 2026-12-15 ([ADR-068](adr/ADR-068-questions-to-canonical-not-sent.md)). Part A's exit criterion 2 is withdrawn, and Part A is closed: criteria 1 and 3 were met on 2026-12-07 and 2026-12-09. Part B is the current work.
