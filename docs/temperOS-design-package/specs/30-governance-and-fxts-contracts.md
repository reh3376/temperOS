# Spec 30: Governance and the FxTS Contract Catalog

| | |
|---|---|
| Version | 0.2 |
| Date | 2026-12-07 |
| Decisions | [ADR-022](../adr/ADR-022-enforcement-break-glass.md), [ADR-023](../adr/ADR-023-spec-registry.md), [ADR-025](../adr/ADR-025-state-gated-activation.md), [ADR-012](../adr/ADR-012-storage-contract.md), [ADR-018](../adr/ADR-018-boundary-contract-two-profiles.md), [ADR-019](../adr/ADR-019-driver-contract.md), [ADR-040](../adr/ADR-040-hardware-profiles.md), [ADR-050](../adr/ADR-050-fxts-work-pulled-forward.md), [ADR-051](../adr/ADR-051-fsmts-and-forge-as-it-stands.md), [ADR-054](../adr/ADR-054-role-layers-on-proof.md), [ADR-058](../adr/ADR-058-edge-durable-log-contract.md), [ADR-064](../adr/ADR-064-baseline-versions-merges-and-rules.md), [ADR-065](../adr/ADR-065-update-rollback-and-data-formats.md) |

## Summary

In temperOS, behaviour is declared in FxTS specs and enforced by the governance agent on every node. Nothing depends on hand-written tables. Every replaceable part of the platform sits behind an FxTS contract with a conformance suite, and anything that passes can plug in. The governance agent refuses non-conformant changes and keeps the node on its last-known-good state, with a signed, time-limited break-glass override for emergencies. Specs are to live in a signed registry and are versioned separately from code.

FxTS today is a working Python framework in Forge. Signed approvals, a working registry, a conformance driver for separate processes and the frameworks for temperOS's first contracts are not built yet. They are Phase 0 work in Forge, and no contract is called signed before FxTS can sign it ([ADR-050](../adr/ADR-050-fxts-work-pulled-forward.md)).

## 1. Principles

1. **Declared, not configured by hand.** If a behaviour matters, a spec declares it and the agent enforces it.
2. **Contracts define replaceability.** A default implementation ships with every contract. Any implementation that passes the conformance suite may replace it.
3. **Specs inherit and only tighten.** Enterprise floors apply to every site; sites and lines may tighten but never loosen.
4. **Every decision the agent makes is data.** Approvals, refusals and overrides are stored bitemporally as platform health data ([ADR-037](../adr/ADR-037-health-as-governed-data.md)).

## 2. Contract catalog

| Contract | Governs | Default implementation | Conformance focus | Decision |
|---|---|---|---|---|
| Core local APIs | The gRPC APIs of the four core agents | Rust core agents | API compatibility, peer-credential authorization, fast-path correctness | [ADR-007](../adr/ADR-007-local-grpc-boundary.md) |
| Time authority | Clock hierarchy, 802.1AS coexistence, holdover, clock quality | linuxptp-based time authority agent | Offset accuracy, holdover behaviour, quality reporting | [ADR-009](../adr/ADR-009-ptp-clock-hierarchy.md) |
| Leap-second table | TAI to UTC conversion | Governed table artifact | Conversion correctness across historical leap seconds | [ADR-010](../adr/ADR-010-tai-time-scale.md) |
| Canonical model | ISA-95 hierarchy, signal classes, ISA-88 context, timestamp authority rules | Forge model specs | Binding completeness, authority rule coverage | [ADR-013](../adr/ADR-013-isa95-88-canonical-model.md) |
| State framework (FSMTS) | Machine and process state engines and their bindings | Forge's state engine, designed and not yet built | State transition validity, binding rules | [ADR-025](../adr/ADR-025-state-gated-activation.md), [ADR-051](../adr/ADR-051-fsmts-and-forge-as-it-stands.md) |
| Quality and units | Quality mapping and derivation per protocol; UCUM units | Mapping specs per driver | Mapping correctness, derived-quality rules | [ADR-014](../adr/ADR-014-quality-and-units.md) |
| Storage | Bitemporal store semantics at area and plant | TimescaleDB; the archive's Apache-only build for the lab slice | Idempotency, recorded conflicts, as-of queries, durability level, power cuts | [ADR-012](../adr/ADR-012-storage-contract.md), [ADR-061](../adr/ADR-061-store-edition-for-the-lab-slice.md) |
| Edge durable log | Append, sync, hold, replay and release at the edge | Embedded append-only log | Sync before acknowledgement, torn records, behaviour at capacity, replay order | [ADR-058](../adr/ADR-058-edge-durable-log-contract.md) |
| Transport | Subjects, durability protocol, permissions | NATS JetStream | Commit-ack protocol and durability level, duplicate and conflict handling, partition behaviour | [ADR-017](../adr/ADR-017-nats-transport-agent-durability.md), [ADR-056](../adr/ADR-056-confirmed-commit-durability-level.md) |
| Command | Command envelope, validity, state preconditions, acknowledgements | Edge agent and drivers | Expiry, state rejection, no late execution | [ADR-017](../adr/ADR-017-nats-transport-agent-durability.md) |
| Boundary | External integration and its profiles | Forge MQTT 5 profile; Sparkplug B profile | Metadata carriage, data-class enforcement | [ADR-018](../adr/ADR-018-boundary-contract-two-profiles.md) |
| Driver | Device protocol drivers | OPC UA, EtherNet/IP, Modbus, MTConnect drivers | Timestamp handling, quality, reconnect, load | [ADR-019](../adr/ADR-019-driver-contract.md) |
| TSN schedule | Qbv schedules for edge and line | Schedule generator | Schedule validity against topology and traffic classes | [ADR-021](../adr/ADR-021-tsn-scope.md) |
| Hardware profile | Per-tier hardware requirements | Reference hardware list | TPM, PTP timestamping, TSN, RT latency, ride-through storage | [ADR-040](../adr/ADR-040-hardware-profiles.md) |
| Role layer manifest | What a sysext layer declares: role, core versions, spec versions, signatures | temperOS layers, on proof in Phase 0 | Signature, compatibility, declared dependencies | [ADR-002](../adr/ADR-002-core-plus-role-layers.md), [ADR-054](../adr/ADR-054-role-layers-on-proof.md) |
| Container admission | Which OCI containers may run, with what access | Podman with systemd units | Signature, declared capabilities, local API scopes | [ADR-032](../adr/ADR-032-extension-runtime.md) |
| Identity | Node and human identity, offline cache, MFA | Plant identity service | Offline behaviour, re-authentication for signed actions | [ADR-028](../adr/ADR-028-human-identity.md) |
| Remote access | Brokered JIT sessions, approvals, onward hops, recording | Reference broker and gateway | Session scoping, lineage, expiry, recording | [ADR-029](../adr/ADR-029-brokered-jit-remote-access.md) |
| Data classes | Classification, including CUI labels and enclave membership | Data-class specs | No CUI movement outside the enclave; no CUI label on a signal that a real-time node collects | [ADR-030](../adr/ADR-030-cui-enclave.md), [ADR-060](../adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md) |
| Retention | Per-tier and per-class retention, legal holds | Retention specs | Recorded expiry, hold enforcement | [ADR-015](../adr/ADR-015-tiered-retention.md) |
| Backup and recovery | RTO and RPO per data class, immutable copies, drills | Backup layer | Restore consistency with images, layers and specs | [ADR-031](../adr/ADR-031-immutable-backup-and-rebuild.md) |
| Update rollout | Staging, health checks, rollback | Plant update server and the node's update agent | Rollback before and after boot completes; no data format that the previous version cannot read | [ADR-024](../adr/ADR-024-plant-update-server.md), [ADR-065](../adr/ADR-065-update-rollback-and-data-formats.md) |
| Activation gating | Which states allow activation and remote writes | State-gating rules | No activation outside allowed states | [ADR-025](../adr/ADR-025-state-gated-activation.md) |
| Break-glass | Who may override, for how long, with what record | Governance agent | Expiry, re-authentication, visibility until closed | [ADR-022](../adr/ADR-022-enforcement-break-glass.md) |
| Model promotion | AI model levels: advisory, supervised, closed-loop | Model registry | Gate evidence, command-path compliance | [ADR-033](../adr/ADR-033-platform-ai-services.md) |

## 3. Enforcement

### 3.1 When the governance agent validates

| Trigger | What is checked |
|---|---|
| Boot | Core image signature, layer signatures and manifests, spec versions, node role |
| Layer activation | Layer manifest, compatibility with core and specs |
| Spec change | Registry signature, inheritance rules (tighten, never loosen), compatibility with active layers |
| Container admission | Image signature, declared capabilities, local API scopes |
| Configuration change | Conformance with the governing spec |
| Update activation | Bundle signature, health checks, allowed machine or process state |
| Remote write | Session scope, allowed state |

### 3.2 Outcomes

- **Conformant:** the change activates (subject to state gating).
- **Non-conformant:** the change is refused and the node stays on its last-known-good state. The refusal is recorded and visible in the fleet view.
- **Override:** an authorized role signs a break-glass override (section 3.3).

### 3.3 Break-glass

1. A person holding a break-glass role re-authenticates with MFA ([ADR-028](../adr/ADR-028-human-identity.md)).
2. They sign an override naming the change, the reason and the duration. Durations are capped by spec.
3. The agent activates the change and records the override bitemporally.
4. The override stays flagged in platform health data until it is resolved, either by a conforming spec or change, or by rollback.
5. When the override expires, the agent returns the node to a conformant state.

Break-glass drills are part of the pilot exit criteria ([90-roadmap.md](../90-roadmap.md)).

## 4. Spec lifecycle

- **Registry.** Specs live in a Git-backed registry on the plant tier, mirrored from the enterprise role where one exists. The registry depends on FxTS work that is built in Forge in Phase 0 ([ADR-050](../adr/ADR-050-fxts-work-pulled-forward.md)).
- **Signing.** Every released spec version is signed by FxTS's own mechanism. Until that mechanism exists, no spec or contract is called signed, and there is no interim scheme. Signing roles and review steps are defined in Phase 0, Part B.
- **Tooling.** temperOS pins the Forge version whose tooling it uses. Until a generator exists, an API's protobuf definition is the contract artifact, and bindings come from standard protobuf tools.
- **Versioning.** Specs are versioned separately from code. Each role layer declares the spec versions it conforms to.
- **Inheritance.** Enterprise floors, then site, then line. Lower levels may tighten, never loosen. The agent rejects a spec that loosens an inherited rule.
- **Distribution.** Nodes pull specs over the transport, verify signatures and cache last-known-good. Air-gapped sites import signed spec bundles with update bundles.
- **History.** The registry is itself bitemporal: what spec was in force, on which node, at any time, can always be answered.

## 5. Activation gating

Updates, layer activations and remote writes take effect only in states allowed by spec, for example:

| Equipment class | Allowed states for activation |
|---|---|
| Batch unit | Idle or Stopped, with no batch allocated |
| Packaging line (PackML) | Stopped, Idle or Aborted |
| CNC machine | Not executing a program, and in a state that allows program changes |

The rules are expressed against FSMTS state models ([ADR-051](../adr/ADR-051-fsmts-and-forge-as-it-stands.md)). Nodes waiting for a window are visible in the fleet view. Urgent security fixes that cannot wait use break-glass.

## 6. Governance precedence with MDEMG and Jiminy

MDEMG is an optional first-party role ([ADR-034](../adr/ADR-034-mdemg-optional-role.md)). Jiminy may govern MDEMG's agents inside MDEMG's own domain. On any matter that touches the platform (data access, commands, layers, specs), the FxTS governance agent is the final authority, and MDEMG is treated like any other admitted container.

This section is about the product. Work on the temperOS repository itself is governed by `CLAUDE.md` and the gates, and not by Jiminy ([ADR-064](../adr/ADR-064-baseline-versions-merges-and-rules.md)).

## 7. Formal verification candidates

Where FxTS adopts formal proofs (for example the Lean 4 work planned for Forge), the strongest first candidates in temperOS are:

1. The durability protocol: no value is released before an upstream commit at the required level.
2. The command rules: no command executes outside its validity window or required state.
3. Spec inheritance: a lower-level spec can never loosen an inherited rule.
4. State-gated activation over FSMTS transitions.

Version 0.2 names eight further statements. Their proofs are planned for the gates at which each contract is written.

1. A second payload under one `value_id` is never dropped and never overwrites the first ([ADR-055](../adr/ADR-055-value-identity-and-conflicts.md)).
2. A value is never released on an acknowledgement below the level its tier requires ([ADR-056](../adr/ADR-056-confirmed-commit-durability-level.md)).
3. An acknowledgement is never produced by reading a value back ([ADR-056](../adr/ADR-056-confirmed-commit-durability-level.md)).
4. A tier never expires a value that the tier above has not confirmed ([ADR-056](../adr/ADR-056-confirmed-commit-durability-level.md)).
5. Record time never goes backward within a store ([ADR-057](../adr/ADR-057-record-time-per-tier.md)).
6. An acknowledged record in an edge log is never truncated silently ([ADR-058](../adr/ADR-058-edge-durable-log-contract.md)).
7. A node on the real-time kernel never holds CUI ([ADR-060](../adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md)).
8. A new core version never writes a format that the previous version cannot read before the update is confirmed ([ADR-065](../adr/ADR-065-update-rollback-and-data-formats.md)).

## 8. Details to specify in Phase 0

- Spec signing roles and the review workflow.
- The role layer manifest schema.
- Container admission capabilities and API scopes.
- Break-glass duration caps and approver roles per site.
- Conformance suite structure shared across contracts.

## Changes in version 0.2

- The summary and section 4 say what FxTS has today and what is Phase 0 work in Forge ([ADR-050](../adr/ADR-050-fxts-work-pulled-forward.md)).
- FmsTS and FpsTS are replaced by FSMTS ([ADR-051](../adr/ADR-051-fsmts-and-forge-as-it-stands.md)).
- The catalog gains the edge durable log contract ([ADR-058](../adr/ADR-058-edge-durable-log-contract.md)). The storage, transport, role layer manifest, data class and update rollout rows are updated.
- Section 6 says which rules govern work on the repository ([ADR-064](../adr/ADR-064-baseline-versions-merges-and-rules.md)).
- Section 7 names eight further statements to prove.

## Changes since version 0.2

- 2026-12-14: the second tier is the area server, and the line store is the area store; the "line or cell server" wording is replaced ([ADR-067](../adr/ADR-067-area-server-replaces-line-or-cell-server.md)). No requirement changes.
