# Spec 20: Transport and Integration

| | |
|---|---|
| Version | 0.1 (design baseline) |
| Date | 2026-12-07 |
| Decisions | [ADR-017](../adr/ADR-017-nats-transport-agent-durability.md), [ADR-018](../adr/ADR-018-boundary-contract-two-profiles.md), [ADR-019](../adr/ADR-019-driver-contract.md), [ADR-020](../adr/ADR-020-first-release-drivers.md), [ADR-021](../adr/ADR-021-tsn-scope.md), [ADR-007](../adr/ADR-007-local-grpc-boundary.md) |

## Summary

NATS JetStream is the internal carrier between tiers, but it is not the system of record. The data plane agent's fsync'd log and end-to-end commit acknowledgements make data durable. Commands travel a separate, non-persistent path with validity windows, state preconditions and controller-side acknowledgements. Outside systems connect through one boundary contract with two profiles, Forge MQTT 5 and Sparkplug B. Devices connect through drivers that implement a common contract. TSN provides time sync and scheduled traffic on edge and line tiers.

## 1. Internal transport

### 1.1 Topology

| Tier | NATS role | Notes |
|---|---|---|
| Edge | Leaf node connected to its line server | Local consumers (for example a line-side HMI) can subscribe locally. Durability comes from the edge agent's log, not from edge JetStream. |
| Line | NATS server with JetStream | Receives edge traffic, feeds the line store, forwards to the plant. |
| Plant | Three-node JetStream cluster, replication factor 3 | Site hub ([ADR-038](../adr/ADR-038-plant-three-node-cluster.md)). |
| Enterprise | Separate domain joined to sites | Sites stay autonomous when the link is down. |

The exact use of leaf nodes, JetStream domains and stream placement is fixed in Phase 1 against measured load.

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
    A->>N: publish(value, msg-id = value_id)
    N->>U: deliver (at least once)
    U->>U: idempotent insert by value_id, commit
    U-->>A: commit-ack(value_id range)
    A->>L: mark released
    Note over A,U: No commit-ack within the retry interval: republish from the log with the same value_id
```

Rules:

1. A value is **acknowledged to its producer** only after the edge agent's fsync.
2. A value is **released** from the edge log only after the upstream store confirms commit. Broker acknowledgements do not release anything.
3. Republishing uses the same `value_id`, so duplicates are absorbed by the JetStream dedup window and by the store's idempotent insert.
4. Commit acknowledgements are batched by `value_id` ranges to keep overhead low.
5. The same protocol repeats line to plant and plant to enterprise.

### 1.4 Why the broker is not trusted with durability

Jepsen's December 2025 analysis of NATS 2.12.1 found that JetStream acknowledges writes immediately but, by default, flushes to disk only about every two minutes; that simulated power failures lost about 30 seconds of acknowledged writes; and that some file-corruption and split-brain issues were still open at the time of the report. A plant loses power to whole racks at once, and an edge gateway has no replica. The design therefore keeps NATS for what it does well (routing, fan-out, replay, request/reply) and keeps durability in temperOS. Before Phase 1 exit, the status of the Jepsen findings is re-checked against the current NATS release line, and JetStream sync settings at the plant are chosen from measured results.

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
| `required_state` | Machine or process state that must hold at execution (FmsTS/FpsTS) |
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

| Protocol | Scope | Notes |
|---|---|---|
| OPC UA | Client; plus a temperOS OPC UA server exposing the ISA-95 model | Source timestamps and status codes carried through |
| EtherNet/IP (CIP) | Allen-Bradley Logix tag read/write including UDTs | Quality derived; PLC-stamped events supported where the program provides them |
| Modbus TCP/RTU | Drives, meters, skids, legacy instruments | Quality derived; gateway timestamps |
| MTConnect | CNC and machine-tool data | Conditions and availability mapped to quality |

Later through the same contract: Siemens S7, PROFINET, BACnet, DNP3, serial instruments.

## 5. TSN

| Capability | First release | Notes |
|---|---|---|
| IEEE 802.1AS time sync | Yes | Coexists with the IEEE 1588 hierarchy; the time authority contract defines how |
| IEEE 802.1Qbv scheduled traffic | Yes, edge and line | Schedules generated from FxTS specs and applied through the kernel's time-aware scheduling queue discipline |
| Real-time kernel | Yes, edge and line | [ADR-005](../adr/ADR-005-ubuntu-2604-and-kernel-variants.md) |
| OPC UA FX controller-to-controller | Deferred | Needs certified hardware |
| Frame preemption, redundancy (802.1CB) | Deferred | Revisit with the first customer that needs them |

Hard real-time cell traffic is exempt from in-site encryption and protected by segmentation of the cell zone ([ADR-027](../adr/ADR-027-security-baseline.md)).

## 6. Details to specify in Phase 0 and Phase 1

- NATS topology details (leaf nodes, domains, stream placement) from measured load.
- Commit acknowledgement batching and retry intervals.
- Subject generator rules and reserved prefixes.
- Forge MQTT 5 payload schema and property names.
- Controller-side execution acknowledgement patterns per controller family.
- Qbv schedule generation inputs and validation.
