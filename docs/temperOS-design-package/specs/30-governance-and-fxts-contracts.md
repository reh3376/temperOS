# Spec 30: Governance and the FxTS Contract Catalog

| | |
|---|---|
| Version | 0.1 (design baseline) |
| Date | 2026-12-07 |
| Decisions | [ADR-022](../adr/ADR-022-enforcement-break-glass.md), [ADR-023](../adr/ADR-023-spec-registry.md), [ADR-025](../adr/ADR-025-state-gated-activation.md), [ADR-012](../adr/ADR-012-storage-contract.md), [ADR-018](../adr/ADR-018-boundary-contract-two-profiles.md), [ADR-019](../adr/ADR-019-driver-contract.md), [ADR-040](../adr/ADR-040-hardware-profiles.md) |

## Summary

In temperOS, behaviour is declared in FxTS specs and enforced by the governance agent on every node. Nothing depends on hand-written tables. Every replaceable part of the platform sits behind an FxTS contract with a conformance suite, and anything that passes can plug in. The governance agent refuses non-conformant changes and keeps the node on its last-known-good state, with a signed, time-limited break-glass override for emergencies. Specs live in a signed registry and are versioned separately from code.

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
| State frameworks (FmsTS, FpsTS) | Machine and process state engines and their bindings | Forge state engines | State transition validity, binding rules | [ADR-025](../adr/ADR-025-state-gated-activation.md) |
| Quality and units | Quality mapping and derivation per protocol; UCUM units | Mapping specs per driver | Mapping correctness, derived-quality rules | [ADR-014](../adr/ADR-014-quality-and-units.md) |
| Storage | Bitemporal store semantics | Edge log; TimescaleDB | Idempotency, as-of queries, durability under power cuts | [ADR-012](../adr/ADR-012-storage-contract.md) |
| Transport | Subjects, durability protocol, permissions | NATS JetStream | Commit-ack protocol, duplicate handling, partition behaviour | [ADR-017](../adr/ADR-017-nats-transport-agent-durability.md) |
| Command | Command envelope, validity, state preconditions, acknowledgements | Edge agent and drivers | Expiry, state rejection, no late execution | [ADR-017](../adr/ADR-017-nats-transport-agent-durability.md) |
| Boundary | External integration and its profiles | Forge MQTT 5 profile; Sparkplug B profile | Metadata carriage, data-class enforcement | [ADR-018](../adr/ADR-018-boundary-contract-two-profiles.md) |
| Driver | Device protocol drivers | OPC UA, EtherNet/IP, Modbus, MTConnect drivers | Timestamp handling, quality, reconnect, load | [ADR-019](../adr/ADR-019-driver-contract.md) |
| TSN schedule | Qbv schedules for edge and line | Schedule generator | Schedule validity against topology and traffic classes | [ADR-021](../adr/ADR-021-tsn-scope.md) |
| Hardware profile | Per-tier hardware requirements | Reference hardware list | TPM, PTP timestamping, TSN, RT latency, ride-through storage | [ADR-040](../adr/ADR-040-hardware-profiles.md) |
| Role layer manifest | What a sysext layer declares: role, core versions, spec versions, signatures | temperOS layers | Signature, compatibility, declared dependencies | [ADR-002](../adr/ADR-002-core-plus-role-layers.md) |
| Container admission | Which OCI containers may run, with what access | Podman with systemd units | Signature, declared capabilities, local API scopes | [ADR-032](../adr/ADR-032-extension-runtime.md) |
| Identity | Node and human identity, offline cache, MFA | Plant identity service | Offline behaviour, re-authentication for signed actions | [ADR-028](../adr/ADR-028-human-identity.md) |
| Remote access | Brokered JIT sessions, approvals, onward hops, recording | Reference broker and gateway | Session scoping, lineage, expiry, recording | [ADR-029](../adr/ADR-029-brokered-jit-remote-access.md) |
| Data classes | Classification, including CUI labels and enclave membership | Data-class specs | No CUI movement outside the enclave | [ADR-030](../adr/ADR-030-cui-enclave.md) |
| Retention | Per-tier and per-class retention, legal holds | Retention specs | Recorded expiry, hold enforcement | [ADR-015](../adr/ADR-015-tiered-retention.md) |
| Backup and recovery | RTO and RPO per data class, immutable copies, drills | Backup layer | Restore consistency with images, layers and specs | [ADR-031](../adr/ADR-031-immutable-backup-and-rebuild.md) |
| Update rollout | Staging, health checks, rollback | Plant update server | Rollback on failed health checks | [ADR-024](../adr/ADR-024-plant-update-server.md) |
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

- **Registry.** Specs live in a Git-backed registry on the plant tier, mirrored from the enterprise role where one exists.
- **Signing.** Every released spec version is signed. Signing roles and review steps are defined in Phase 0.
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

The rules are expressed against FmsTS and FpsTS state models. Nodes waiting for a window are visible in the fleet view. Urgent security fixes that cannot wait use break-glass.

## 6. Governance precedence with MDEMG and Jiminy

MDEMG is an optional first-party role ([ADR-034](../adr/ADR-034-mdemg-optional-role.md)). Jiminy may govern MDEMG's agents inside MDEMG's own domain. On any matter that touches the platform (data access, commands, layers, specs), the FxTS governance agent is the final authority, and MDEMG is treated like any other admitted container.

## 7. Formal verification candidates

Where FxTS adopts formal proofs (for example the Lean 4 work planned for Forge), the strongest first candidates in temperOS are:

1. The durability protocol: no value is released before an upstream commit.
2. The command rules: no command executes outside its validity window or required state.
3. Spec inheritance: a lower-level spec can never loosen an inherited rule.
4. State-gated activation over FmsTS and FpsTS transitions.

## 8. Details to specify in Phase 0

- Spec signing roles and the review workflow.
- The role layer manifest schema.
- Container admission capabilities and API scopes.
- Break-glass duration caps and approver roles per site.
- Conformance suite structure shared across contracts.
