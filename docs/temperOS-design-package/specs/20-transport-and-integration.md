# Spec 20: Transport and Integration

| | |
|---|---|
| Version | 0.2 |
| Date | 2026-12-07 |
| Decisions | [ADR-017](../adr/ADR-017-nats-transport-agent-durability.md), [ADR-018](../adr/ADR-018-boundary-contract-two-profiles.md), [ADR-019](../adr/ADR-019-driver-contract.md), [ADR-020](../adr/ADR-020-first-release-drivers.md), [ADR-021](../adr/ADR-021-tsn-scope.md), [ADR-007](../adr/ADR-007-local-grpc-boundary.md), [ADR-048](../adr/ADR-048-delivery-solo-no-release-promised.md), [ADR-051](../adr/ADR-051-fsmts-and-forge-as-it-stands.md), [ADR-055](../adr/ADR-055-value-identity-and-conflicts.md), [ADR-056](../adr/ADR-056-confirmed-commit-durability-level.md), [ADR-059](../adr/ADR-059-scope-of-the-zero-loss-claim.md) |

## Summary

NATS JetStream is the internal carrier between tiers, but it is not the system of record. The data plane agent's fsync'd log and end-to-end commit acknowledgements make data durable. Commands travel a separate, non-persistent path with validity windows, state preconditions and controller-side acknowledgements. Outside systems connect through one boundary contract with two profiles, Forge MQTT 5 and Sparkplug B. Devices connect through drivers that implement a common contract. TSN provides time sync, and scheduled traffic on edge and line tiers follows in Phase 4.

## 1. Internal transport

### 1.1 Topology

| Tier | NATS role | Notes |
|---|---|---|
| Edge | Leaf node connected to its area server | Local consumers (for example a line-side HMI) can subscribe locally. Durability comes from the edge agent's log, not from edge JetStream. |
| Area | NATS server with JetStream | Receives edge traffic, feeds the area store, forwards to the plant. |
| Plant | Three-node JetStream cluster, replication factor 3 | Site hub ([ADR-038](../adr/ADR-038-plant-three-node-cluster.md)). |
| Enterprise | Separate domain joined to sites | Sites stay autonomous when the link is down. |

The exact use of leaf nodes, JetStream domains and stream placement is fixed in Phase 1 against measured load.

temperOS packages a current NATS release itself. Ubuntu 26.04's archive carries NATS 2.10.27, from a line whose last upstream release was in May 2025. A NATS that temperOS packages sits outside Ubuntu Pro ([ADR-062](../adr/ADR-062-commercial-decisions-held-open.md)).

### 1.2 Subjects

Subjects are **generated from the ISA-95 model**, never hand-written. An illustrative shape:

```
t.<site>.<area>.<line>.<cell>.<signal_class>.<signal>
cmd.<site>.<area>.<line>.<cell>.<equipment>
sys.<site>.<tier>.<node>.<subsystem>
```

The generator, the naming rules and the reserved prefixes are part of the FxTS transport contract.

### 1.3 Durability protocol

```mermaid
sequenceDiagram
    participant A as Edge data plane agent
    participant L as Edge log (fsync)
    participant N as NATS
    participant U as Upstream agent + store
    A->>L: append(value) and fsync
    A->>N: publish(value, msg-id = value_id + payload digest)
    N->>U: deliver (at least once)
    U->>U: idempotent insert by value_id and digest, commit at the required level
    U-->>A: commit-ack(log sequence, durability level)
    A->>L: mark released
    Note over A,U: No commit-ack within the retry interval: republish from the log with the same message ID
```

Rules:

1. A value is **acknowledged to its producer** only after the edge agent's fsync.
2. A value is **released** from the edge log only after the upstream store confirms commit at the level its tier requires. Broker acknowledgements do not release anything.
3. A commit acknowledgement states how many nodes hold the value durably. A governing spec states how many each tier requires: one at an area server, two of three at the plant ([ADR-056](../adr/ADR-056-confirmed-commit-durability-level.md)).
4. An acknowledgement comes only from a commit that returned at the required level. It is never produced by reading a value back.
5. The plant store never lowers its level on its own. With one plant node up, the plant stops confirming and the tiers below buffer. Lowering the level is a governed, recorded act by a person.
6. Republishing uses the same message ID, which is `value_id` plus the payload digest. Duplicates are absorbed by the JetStream dedup window and by the store's idempotent insert. A different payload under the same `value_id` has a different message ID, reaches the store and is recorded as a conflict ([ADR-055](../adr/ADR-055-value-identity-and-conflicts.md)).
7. Commit acknowledgements are batched by each producer's log sequence to keep overhead low.
8. The same protocol repeats area to plant and plant to enterprise.

What this protocol protects against, and what it does not, is stated in [ADR-059](../adr/ADR-059-scope-of-the-zero-loss-claim.md). Between the edge's acknowledgement and the plant's confirmation, a value is on one disk at a time.

### 1.4 Why the broker is not trusted with durability

Jepsen's December 2025 analysis of NATS 2.12.1 found that JetStream acknowledges writes immediately but, by default, flushes to disk only about every two minutes; that simulated power failures lost about 30 seconds of acknowledged writes; and that some file-corruption and split-brain issues were still open at the time of the report. A plant loses power to whole racks at once, and an edge gateway has no replica. The design therefore keeps NATS for what it does well (routing, fan-out, replay, request/reply) and keeps durability in temperOS. At the plan review of 2026-12-07, the four issues Jepsen left open were all still open. Before Phase 1 exit, the status of the Jepsen findings is re-checked against the current NATS release line, and JetStream sync settings at the plant are chosen from measured results.

### 1.5 Security

- Mutual TLS on every NATS connection, with certificates issued from the node's TPM-backed identity.
- NATS accounts separate tiers, sites and data classes. CUI subjects exist only inside the CUI enclave ([ADR-030](../adr/ADR-030-cui-enclave.md)).
- Publish and subscribe permissions are generated from specs, per role.

## 2. Command path

Telemetry and commands have opposite needs. Telemetry must never be lost; a command must never be executed late.

### 2.1 Command envelope

| Field | Meaning |
|---|---|
| `command_id` | Idempotency key |
| `target` | Equipment or signal in the ISA-95 model |
| `payload` | Setpoint, mode change or action, typed by the target's spec |
| `not_before`, `not_after` | Validity window (TAI ns) |
| `required_state` | Machine or process state that must hold at execution (FSMTS) |
| `issuer` | Person, service or model identity |
| `authority` | Signature or session reference proving the issuer may send it |
| `promotion_level` | For AI-originated commands: the model's promotion level ([ADR-033](../adr/ADR-033-platform-ai-services.md)) |

### 2.2 Rules

1. Commands use **non-persistent request/reply**. They are never stored in a stream and never queued across an outage.
2. The executing side (the edge agent or driver that talks to the controller) checks the validity window and the required state immediately before writing to the device.
3. Success is a **controller-side execution acknowledgement** (for example a read-back or handshake defined in the target's spec). A broker acknowledgement is not success.
4. Possible outcomes: `executed`, `rejected_expired`, `rejected_state`, `rejected_authority`, `failed_device`, `unknown` (no acknowledgement within the window). An `unknown` outcome is never retried automatically after the window closes.
5. Every command and outcome is recorded bitemporally.

## 3. Boundary contract

### 3.1 Contract requirements

Every boundary profile must:

- Map to and from the canonical model by spec.
- Carry, or make available, both timestamps, clock quality, quality, unit, data class and lineage.
- Enforce data-class rules, including never moving CUI to a destination outside the enclave.
- Support commands only through the command path rules in section 2.
- Pass the boundary conformance suite.

### 3.2 Forge MQTT 5 profile (primary)

- Topics are generated from the ISA-95 model.
- The payload schema is defined in the profile spec.
- MQTT 5 user properties carry metadata that has no native MQTT field (timestamps, clock quality reference, quality, unit, data class, lineage).
- Commands use MQTT 5 message expiry for the validity window and response topic plus correlation data for request/response.
- The boundary role layer runs its own MQTT 5 broker. The NATS server's built-in MQTT listener speaks MQTT 3.1.1, and its maintainers have said they do not plan to add MQTT 5.

### 3.3 Sparkplug B profile (compatibility)

- For existing OT tools that expect Sparkplug B.
- Births, deaths and data map to signals and equipment in the canonical model.
- Metadata that Sparkplug B has no field for travels as metric properties, defined in the profile spec.
- Sparkplug B runs on MQTT 3.1.1 or 5.

## 4. Drivers

### 4.1 Driver contract

Every driver, whether native Go, a wrapped C library or a vendor gateway, must:

1. Report acquisition mode per signal (`poll`, `subscription`, `report_by_exception`) and the configured or negotiated rate.
2. Report whether a device timestamp exists and pass it through unchanged.
3. Map native quality, or derive quality per spec where none exists ([Spec 10, section 6](10-time-and-data.md#6-quality-and-units)).
4. Hand values to the data plane agent through the local API, never directly to NATS.
5. Execute commands only under the command path rules.
6. Reconnect and resynchronize without operator action.
7. Pass the driver conformance suite (timestamp handling, quality mapping, reconnect, load, malformed input).

Wrapped libraries and vendor gateways are tracked third-party components under IEC 62443-4-1.

### 4.2 First-release drivers

No release is promised yet, so "first release" here means the first release once one is scoped ([ADR-048](../adr/ADR-048-delivery-solo-no-release-promised.md)). The roadmap sets the order: OPC UA and EtherNet/IP in Phase 1; Modbus, MTConnect and the OPC UA server in Phase 4.

| Protocol | Scope | Notes |
|---|---|---|
| OPC UA | Client; plus a temperOS OPC UA server exposing the ISA-95 model | Source timestamps and status codes carried through |
| EtherNet/IP (CIP) | Allen-Bradley Logix tag read/write including UDTs | Quality derived; PLC-stamped events supported where the program provides them |
| Modbus TCP/RTU | Drives, meters, skids, legacy instruments | Quality derived; gateway timestamps |
| MTConnect | CNC and machine-tool data | Conditions and availability mapped to quality |

Later through the same contract: Siemens S7, PROFINET, BACnet, DNP3, serial instruments.

## 5. TSN

| Capability | When | Notes |
|---|---|---|
| IEEE 802.1AS time sync | Phase 1 | Coexists with the IEEE 1588 hierarchy; the time authority contract defines how |
| IEEE 802.1Qbv scheduled traffic | Phase 4, edge and area | Schedules generated from FxTS specs and applied through the kernel's time-aware scheduling queue discipline |
| Real-time kernel | From Phase 0, edge and area | [ADR-005](../adr/ADR-005-ubuntu-2604-and-kernel-variants.md) |
| OPC UA FX controller-to-controller | Deferred | Needs certified hardware |
| Frame preemption, redundancy (802.1CB) | Deferred | Revisit with the first customer that needs them |

Hard real-time cell traffic is exempt from in-site encryption and protected by segmentation of the cell zone ([ADR-027](../adr/ADR-027-security-baseline.md)).

Scheduled traffic needs a network card whose driver offloads the gate schedule (IEEE 802.1Qbv). In Linux 7.0 the Intel i210's driver does not, while the driver of the i225 and i226 does, so the bench uses the i226 ([ADR-063](../adr/ADR-063-lab-bench-first.md)).

A node on the real-time kernel never holds CUI ([ADR-060](../adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md)).

## 6. Details to specify in Phase 0 and Phase 1

- NATS topology details (leaf nodes, domains, stream placement) from measured load.
- Commit acknowledgement batching and retry intervals.
- Subject generator rules and reserved prefixes.
- Forge MQTT 5 payload schema and property names.
- Controller-side execution acknowledgement patterns per controller family.
- Qbv schedule generation inputs and validation.

## Changes in version 0.2

- A commit acknowledgement states a durability level, and the plant requires two of its three nodes ([ADR-056](../adr/ADR-056-confirmed-commit-durability-level.md)).
- The message ID is `value_id` plus the payload digest, so a conflicting payload reaches the store ([ADR-055](../adr/ADR-055-value-identity-and-conflicts.md)).
- Acknowledgements are batched by log sequence. Version 0.1 said "by `value_id` ranges", and a hash has no order.
- The scope of the zero-loss claim is stated ([ADR-059](../adr/ADR-059-scope-of-the-zero-loss-claim.md)).
- Scheduled traffic is Phase 4 in the TSN table, as in the roadmap ([ADR-048](../adr/ADR-048-delivery-solo-no-release-promised.md)).
- FmsTS and FpsTS are replaced by FSMTS ([ADR-051](../adr/ADR-051-fsmts-and-forge-as-it-stands.md)).
- temperOS packages its own NATS ([ADR-062](../adr/ADR-062-commercial-decisions-held-open.md)).
- Left as it was, and not verified by the plan review: the statement in section 3.2 that the NATS maintainers do not plan to add MQTT 5.

## Changes since version 0.2

- 2026-12-14: the second tier is the area server, and the line store is the area store; the "line or cell server" wording is replaced ([ADR-067](../adr/ADR-067-area-server-replaces-line-or-cell-server.md)). No requirement changes.
- 2026-12-16: section 5's sentence on network cards is made exact. The i210 lacks the offload of the gate schedule, not every offload ([Spec 50](50-lifecycle-build-release.md), section 5). The conclusion is unchanged.
