# temperOS Roadmap

| | |
|---|---|
| Version | 0.1 (design baseline) |
| Date | 2026-12-07 |
| Decisions | [ADR-046](adr/ADR-046-first-milestone-vertical-slice.md), [ADR-047](adr/ADR-047-pilot-lab-then-batch-line.md) |

## Summary

The roadmap proves the hardest properties first and widens scope only after they hold. Phase 0 lays foundations (name, Canonical agreement, contracts, a signed image). Phase 1 builds the vertical slice on a lab rig and tries to break it. Phase 2 runs it on a real batch line, first in shadow mode. Phase 3 hardens it for IEC 62443 and CMMC-ready customers. Phases 4 and 5 add breadth, then scale and AI. Each phase ends on exit criteria, not dates. Durations get set once team size and funding are known.

```mermaid
flowchart LR
    P0["Phase 0: Foundations"] --> P1["Phase 1: Lab rig vertical slice"]
    P1 --> P2["Phase 2: Batch line pilot"]
    P2 --> P3["Phase 3: Hardening and compliance"]
    P2 --> P4["Phase 4: Breadth"]
    P3 --> P5["Phase 5: Scale and intelligence"]
    P4 --> P5
```

## Phase 0: Foundations

**Goal:** everything the vertical slice depends on exists and is signed.

| Workstream | Deliverables |
|---|---|
| Name and brand | Trademark clearance for temperOS in Classes 9 and 42 (US, EU, and Brazil if targeted); intent-to-use filing if the attorney advises it. Domains temperos.dev and temper-os.com are registered (done 2026-12-07). |
| Canonical | First conversation on an embedding or partner agreement and Ubuntu Pro for Devices pricing |
| Repository and process | temperOS repository structure, contribution rules, security policy, IEC 62443-4-1 process skeleton (threat model template, SBOM pipeline, vulnerability handling) |
| Contracts | First FxTS contracts: core local APIs, time authority, canonical value envelope, storage, transport, command, driver, hardware profile, role layer manifest |
| Build | mkosi build of the core image in `rt` and `generic` variants (x86-64 first), UKIs, dm-verity, one sysext layer, A/B update and rollback, SBOM, signing with hardware-protected keys |
| Core agents | Rust scaffolds for the four agents with their gRPC APIs on Unix sockets |
| Lab | Lab rig bill of materials ordered: real PLCs (Logix and an OPC UA-capable controller), GNSS PTP grandmaster, TSN switch, edge, line and three plant nodes, power-cut controller |

**Exit criteria**

1. A signed core image boots on reference hardware in both kernel variants.
2. An A/B update applies, a deliberately failed update rolls back, and both are recorded.
3. Every image and layer has an SBOM.
4. The first contracts are reviewed and signed in the spec registry.

## Phase 1: Lab rig vertical slice

**Goal:** the riskiest properties hold under destructive testing.

| Workstream | Deliverables |
|---|---|
| Time | Time authority agent on linuxptp; clock quality recording; TAI storage and leap-second table |
| Data plane | Edge agent with fsync'd log, deterministic `value_id`, end-to-end commit acks; line and plant stores on TimescaleDB with bitemporal schema |
| Transport | NATS topology (edge leaf, line, three-node plant cluster) and the commit-ack protocol |
| Drivers | OPC UA and EtherNet/IP drivers passing the driver conformance suite |
| Governance | Governance agent enforcing layer, spec and configuration checks; break-glass |
| Identity | Node enrollment with TPM; mTLS on all node connections |
| Test harness | Automated power-cut (single node, correlated rack, repeated) and network partition tests |

**Exit criteria**

1. **Zero loss of acknowledged values** across repeated single-node and correlated power cuts and network partitions, verified by reconciling every `value_id`.
2. Timestamp accuracy measured against the grandmaster and recorded per tier; device and gateway skew detection demonstrated.
3. Seven-day ride-through demonstrated at rated load, or by an accelerated equivalent agreed in advance.
4. The governance agent refuses a non-conformant layer and a loosening spec; a break-glass override activates, expires and is recorded.
5. The status of Jepsen's NATS findings is re-checked against the current release line, and plant JetStream settings are chosen from measured results.
6. Edge hardware profile values (latency budget, storage size, rated load) are set from measurements.

## Phase 2: Batch line pilot

**Goal:** the slice runs on a production batch line without disturbing it.

| Workstream | Deliverables |
|---|---|
| Install | Edge and line nodes on the pilot line; plant cluster on site |
| Shadow mode | Read-only collection alongside the existing historian; no commands |
| Model | ISA-88 batch context binding; FmsTS and FpsTS state integration |
| Lifecycle | Plant update server with staged rollout; state-gated activation |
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
| IEC 62443-4-1 | Process evidence across the secure development lifecycle |
| IEC 62443-4-2 | SL2 capability statement; SL3 gap analysis |
| CMMC readiness | Control mapping to NIST SP 800-171 for customers' assessments |
| FIPS | FIPS profile through Ubuntu Pro |
| CUI | Data-class labelling and enclave enforcement |
| Backup and recovery | Immutable backups on separate hardware and credentials; full-site rebuild drill |
| EU CRA | Reporting process ready before any EU sale |
| Testing | External penetration test |

**Exit criteria**

1. Ready for a third-party IEC 62443 assessment.
2. A full-site rebuild drill meets the RTO and RPO set in specs.
3. Penetration test findings at high severity or above are closed.

## Phase 4: Breadth

| Workstream | Deliverables |
|---|---|
| Drivers | Modbus TCP/RTU and MTConnect |
| TSN | 802.1Qbv schedule generation and enforcement on edge and line |
| Boundary | Forge MQTT 5 profile and Sparkplug B profile passing the boundary suite |
| Stations | forge-display designer on engineering stations; Velocitty with role tabs; operator kiosk compositor chosen |
| Hardware | ARM64 reference hardware; public hardware conformance suite |
| Retention | Archive tier and legal holds |

**Exit criteria:** every first-release contract has a default implementation passing its suite, on both architectures.

## Phase 5: Scale and intelligence

| Workstream | Deliverables |
|---|---|
| Enterprise | Enterprise role: spec floors, fleet view, update staging, cross-site analytics |
| AI services | Governed AI data access, model registry with promotion, local inference |
| MDEMG | Optional MDEMG role on the AI services |
| Second pilot | Aerospace machining cell with MTConnect and CUI enclave |
| Commercial | Certified long-life builds with Ubuntu Pro for Devices; compliance packs |

**Exit criteria:** two sites running under one enterprise role, and one AI model promoted to supervised level through the governed path.

## Dependencies that can stall the plan

| Dependency | Affects | Fallback |
|---|---|---|
| Trademark clearance | Public launch | Metallurgy as the fallback name |
| Canonical agreement | Redistribution, long-life support | Customers supply their own Ubuntu Pro while terms are settled |
| Lab rig hardware lead times | Phase 1 | Start with software-only partition tests; add power cuts when hardware arrives |
| Pilot line access | Phase 2 | Extend lab testing with recorded production data |
