# temperOS Architecture Overview

| | |
|---|---|
| Version | 0.2 |
| Date | 2026-12-07 |
| Related | [00-executive-summary.md](00-executive-summary.md), [adr/README.md](adr/README.md) |

## Summary

temperOS is one read-only core image that runs on every tier of a plant. The core carries four agents that every node needs to produce trustworthy data: time, durability, governance and identity. A node's role (edge gateway, area server, plant server, station, enterprise) comes from signed systemd-sysext layers added at provisioning. Applications and new technology run as OCI containers admitted by FxTS specs. Data moves up through NATS JetStream with end-to-end commit acknowledgement, is stored bitemporally against an ISA-95/88 model, and is served to people, systems and AI services through governed interfaces.

## 1. Design principles

1. **Trustworthy data is the product.** Every design choice is judged by whether it makes data more reliable, more correctly timed, better governed, or easier to serve.
2. **Specs, not tables.** Behaviour is declared in FxTS specs and enforced by the governance agent. Nothing depends on hand-maintained tables.
3. **Contracts, not products.** Storage, transport, drivers, boundary profiles, hardware and remote access sit behind FxTS contracts with conformance suites. Defaults ship, and anything that passes can replace them.
4. **Small, immutable core; everything else layered.** The base changes rarely. New capability arrives as a layer or a container.
5. **The plant must keep running.** Every tier degrades gracefully when the tier above it is unreachable.
6. **Secure by default.** Identity on every connection, signed everything, least privilege, recorded remote access.

## 2. Site topology

```mermaid
flowchart TB
    subgraph ENT["Enterprise tier (optional role)"]
        E1["Enterprise node(s): fleet view, spec floors, cross-site analytics, update staging"]
    end
    subgraph PLANT["Plant tier: 3-node cluster on separate power feeds"]
        P1["Plant node 1"]
        P2["Plant node 2"]
        P3["Plant node 3"]
        AG["Access gateway (own node or VM)"]
    end
    subgraph LINE["Area tier"]
        L1["Area server A (PTP boundary clock)"]
        L2["Area server B (PTP boundary clock)"]
    end
    subgraph EDGE["Edge tier"]
        G1["Edge gateway A1"]
        G2["Edge gateway A2"]
        G3["Edge gateway B1"]
    end
    subgraph DEV["Devices"]
        D1["PLCs (EtherNet/IP, OPC UA)"]
        D2["CNCs (MTConnect)"]
        D3["Drives, meters (Modbus)"]
    end
    subgraph ST["Stations"]
        OS1["Operator kiosk (forge-display run client)"]
        ES1["Engineering station (GNOME, designer)"]
    end
    GM["GNSS-locked PTP grandmaster"]
    RLY["Remote access relay (outside the plant)"]

    E1 <--> P1
    P1 --- P2 --- P3
    P1 <--> L1
    P1 <--> L2
    L1 <--> G1
    L1 <--> G2
    L2 <--> G3
    G1 --- D1
    G2 --- D2
    G3 --- D3
    OS1 --> L1
    OS1 -.-> P1
    ES1 --> P1
    GM --> P1
    GM --> L1
    GM --> L2
    AG -->|"outbound only"| RLY
    AG --> P1
```

**Degraded modes.**

| Lost | What keeps working |
|---|---|
| Enterprise link | Everything on site. Enterprise copies resume when the link returns. |
| Plant cluster (all three nodes) | Lines, edges and operator HMIs. Edges keep buffering, and operator kiosks talk to their area server directly. Site-wide services (MES, updates, remote access) are unavailable until recovery. Station sign-in falls back to credentials cached on the station for recently authorized users (detail to be set in the identity contract). |
| Two of the three plant nodes | The remaining node serves reads. The plant stops confirming commits, and lines and edges buffer until a second node returns ([ADR-056](adr/ADR-056-confirmed-commit-durability-level.md)). |
| Area server | Edges buffer for up to 7 days at rated load. Operator kiosks in that area lose live data from the area store. |
| GNSS reference | The grandmaster runs on holdover and every value records the degraded clock quality. |
| Remote access relay | Remote access only. Local operation is unaffected. |

## 3. Anatomy of a node

```mermaid
flowchart TB
    subgraph IMG["Read-only A/B core image (dm-verity, signed UKI)"]
        K["Kernel: PREEMPT_RT (edge, area) or generic (plant, stations)"]
        SD["systemd, systemd-sysext, systemd-sysupdate"]
        subgraph CORE["Core agents (Rust)"]
            TA["Time authority"]
            DP["Data plane agent + fsync'd append-only log"]
            GA["FxTS governance agent"]
            ID["Identity and trust (TPM 2.0)"]
        end
    end
    subgraph LAY["Signed sysext role layers"]
        R1["Role: edge | area | plant | operator | engineering | enterprise"]
        R2["Platform layers: drivers, NATS, TimescaleDB, forge-display, forge-mes, access gateway, AI services"]
    end
    subgraph APP["OCI containers under Podman/systemd"]
        C1["Applications and new technology, admitted by FxTS spec"]
    end
    LAY -->|"local gRPC over Unix sockets"| CORE
    APP -->|"local gRPC over Unix sockets"| CORE
    GA -.->|"validates at boot and on change"| LAY
    GA -.->|"admits"| APP
```

- The core image is identical on every tier apart from the kernel variant. It is built once per release in two variants with identical userspace ([ADR-005](adr/ADR-005-ubuntu-2604-and-kernel-variants.md)).
- Role layers are signed systemd-sysext images. A node's role is declared in a spec and the governance agent refuses unsigned or non-conformant layers ([ADR-002](adr/ADR-002-core-plus-role-layers.md)). The approach is on proof in Phase 0: one stateful service must pass as a layer before anything else is built on it ([ADR-054](adr/ADR-054-role-layers-on-proof.md)).
- Services above the core are written in Go, wrapped C, vendor code or anything else that can call the local gRPC APIs that the contracts define ([ADR-007](adr/ADR-007-local-grpc-boundary.md)). No generator exists yet, so bindings come from standard protobuf tools ([ADR-050](adr/ADR-050-fxts-work-pulled-forward.md)).
- A node boots with temperOS's own Secure Boot keys, enrolled in its firmware at commissioning ([ADR-053](adr/ADR-053-secure-boot-own-keys.md)).
- A node that holds CUI runs the generic kernel, whatever its tier ([ADR-060](adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md)).

## 4. The data path

```mermaid
sequenceDiagram
    participant Dev as Device (PLC, CNC, meter)
    participant Drv as Driver (contract-conformant)
    participant Agt as Edge data plane agent
    participant Log as Edge fsync'd log
    participant Bus as NATS JetStream
    participant Lsv as Area data plane agent
    participant Sto as Area store (TimescaleDB)
    Dev->>Drv: Value (+ device timestamp if available)
    Drv->>Agt: Value, device time, acquisition mode, quality, unit
    Agt->>Agt: Add gateway timestamp (TAI), clock quality, identity, labels
    Agt->>Log: Append and fsync
    Agt->>Bus: Publish with deterministic message ID
    Bus->>Lsv: Deliver (at least once)
    Lsv->>Sto: Idempotent bitemporal insert
    Sto-->>Lsv: Commit confirmed
    Lsv-->>Agt: End-to-end commit ack (states the durability level)
    Agt->>Log: Mark released (eligible for retention)
```

Key properties:

- **An acknowledged value survives power cuts, partitions and the loss of one plant node.** It stays in the edge log until the upstream store confirms the commit at the level its tier requires, for up to 7 days at rated load ([ADR-016](adr/ADR-016-edge-ride-through.md), [ADR-017](adr/ADR-017-nats-transport-agent-durability.md), [ADR-056](adr/ADR-056-confirmed-commit-durability-level.md)). A dead disk on an edge gateway or an area server can still lose values that the tier above has not confirmed ([ADR-059](adr/ADR-059-scope-of-the-zero-loss-claim.md)).
- **Duplicates are harmless.** Each value has a deterministic identity (signal, event time, version), and every store write is idempotent. A second, different payload under the same identity is stored as a recorded conflict and is never dropped ([ADR-055](adr/ADR-055-value-identity-and-conflicts.md)).
- **Order comes from timestamps, not arrival.** The transport does not need to preserve global order ([ADR-008](adr/ADR-008-dual-timestamps.md)).
- The same pattern repeats from area to plant and from plant to enterprise.

## 5. The command path

Commands travel the opposite way and are treated differently from telemetry ([ADR-017](adr/ADR-017-nats-transport-agent-durability.md)):

- They use non-persistent request/reply. They are never queued across an outage.
- Each carries a validity window (not before, not after), an idempotency key and a required machine or process state.
- The controller side returns an execution acknowledgement. A broker acknowledgement does not count as success.
- Closed-loop commands from AI models pass through the same path after FxTS promotion gates ([ADR-033](adr/ADR-033-platform-ai-services.md)).

## 6. Governance loop

```mermaid
flowchart LR
    REG["Signed spec registry (Git-backed, plant tier)"] -->|"pull, verify signature"| GA["Governance agent (every node)"]
    GA -->|"validate"| CH["Change: layer, config, container, update"]
    CH -->|"conformant"| ACT["Activate (when machine/process state allows)"]
    CH -->|"non-conformant"| REF["Refuse; stay on last-known-good"]
    REF -->|"authorized role signs"| BG["Time-limited break-glass, recorded bitemporally"]
    ACT --> OBS["Health and audit stored as governed data"]
    BG --> OBS
```

Details are in [specs/30-governance-and-fxts-contracts.md](specs/30-governance-and-fxts-contracts.md). The signing and the registry depend on FxTS work that is built in Forge in Phase 0 ([ADR-050](adr/ADR-050-fxts-work-pulled-forward.md)).

## 7. Where to read next

| Topic | Document |
|---|---|
| Timestamps, clocks, bitemporal model, quality, retention | [specs/10-time-and-data.md](specs/10-time-and-data.md) |
| NATS, durability, commands, boundary profiles, drivers, TSN | [specs/20-transport-and-integration.md](specs/20-transport-and-integration.md) |
| FxTS contracts catalog, enforcement, spec lifecycle | [specs/30-governance-and-fxts-contracts.md](specs/30-governance-and-fxts-contracts.md) |
| Security baseline, identity, remote access, CUI, backup | [specs/40-security.md](specs/40-security.md) |
| Base image, kernels, build, updates, release model, hardware | [specs/50-lifecycle-build-release.md](specs/50-lifecycle-build-release.md) |
| AI services, MDEMG, stations, observability, HA, enterprise tier | [specs/60-platform-services.md](specs/60-platform-services.md) |
| Phased plan | [90-roadmap.md](90-roadmap.md) |
| Risks and follow-up actions | [91-risks-and-actions.md](91-risks-and-actions.md) |

## 8. Changes in version 0.2

- The durability claim is stated with its scope ([ADR-056](adr/ADR-056-confirmed-commit-durability-level.md), [ADR-059](adr/ADR-059-scope-of-the-zero-loss-claim.md)).
- A second payload under one identity is a recorded conflict ([ADR-055](adr/ADR-055-value-identity-and-conflicts.md)).
- The layer approach is on proof ([ADR-054](adr/ADR-054-role-layers-on-proof.md)).
- Nodes boot with temperOS's own keys ([ADR-053](adr/ADR-053-secure-boot-own-keys.md)), and a node that holds CUI runs the generic kernel ([ADR-060](adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md)).
- The local APIs are defined by contracts, and no generator exists yet ([ADR-050](adr/ADR-050-fxts-work-pulled-forward.md)).

## Changes since version 0.2

- 2026-12-14: the second tier is the area server, and the line store is the area store; the "line or cell server" wording is replaced ([ADR-067](adr/ADR-067-area-server-replaces-line-or-cell-server.md)). No requirement changes.
