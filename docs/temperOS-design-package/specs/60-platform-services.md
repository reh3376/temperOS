# Spec 60: Platform Services

| | |
|---|---|
| Version | 0.1 (design baseline) |
| Date | 2026-12-07 |
| Decisions | [ADR-032](../adr/ADR-032-extension-runtime.md), [ADR-033](../adr/ADR-033-platform-ai-services.md), [ADR-034](../adr/ADR-034-mdemg-optional-role.md), [ADR-035](../adr/ADR-035-station-desktops.md), [ADR-037](../adr/ADR-037-health-as-governed-data.md), [ADR-038](../adr/ADR-038-plant-three-node-cluster.md), [ADR-039](../adr/ADR-039-enterprise-role.md) |

## Summary

Above the core, temperOS provides a small set of platform services: a governed runtime for new technology, three AI services, station desktops, observability that treats platform health as data, a three-node plant cluster and an optional enterprise role. MDEMG is offered as an optional first-party role on top of the AI services rather than as part of the platform.

## 1. Extension runtime

- Platform capabilities ship as signed sysext layers.
- Applications and new technology run as OCI containers under Podman, managed as systemd units (for example through Podman Quadlet).
- Every container is declared in a spec and admitted by the governance agent: image signature, declared capabilities, resource limits and the local API scopes it may use.
- Containers reach the core agents only through the contract-generated local APIs ([ADR-007](../adr/ADR-007-local-grpc-boundary.md)).
- WebAssembly modules for small edge extensions can be added later behind the same admission spec.

## 2. AI services

### 2.1 Governed AI data access

- Models read data through the same governed, bitemporal API as every other consumer.
- Every training set and every inference records exactly which data it saw: signal IDs, valid-time ranges and the record time of the as-of query.
- Because history is bitemporal, training sets are point-in-time correct, with no leakage of data that was not yet known.
- Data-class rules apply. CUI is available only to AI services running inside the enclave.

### 2.2 Model registry and promotion

Models are signed and versioned in a registry. Promotion is governed by FxTS:

| Level | What the model may do | Gate to reach it |
|---|---|---|
| Advisory | Produce recommendations shown to people | Registered, signed, evaluated on held-out history |
| Supervised | Propose actions that a person confirms | Evaluation evidence plus a defined operating envelope |
| Closed-loop | Send commands within its envelope | Supervised track record, envelope limits in spec, approval by a defined role |

Closed-loop commands use the command path with its validity windows, state preconditions and controller-side acknowledgements ([Spec 20, section 2](20-transport-and-integration.md#2-command-path)). A model can be demoted by spec at any time.

### 2.3 Local inference service

- Runs on the plant tier, with GPU optional per hardware profile.
- Serves LLMs and embeddings to any admitted container. No cloud dependency.
- Usage is recorded like any other data access.

## 3. MDEMG as an optional role

- MDEMG ships as a Forge-maintained, optional plant-tier role, admitted by spec like any container.
- It consumes the platform AI services and the governed data API. Its own dependencies (Neo4j, a fine-tuned local LLM) stay inside the role.
- Jiminy governs MDEMG's agents. The FxTS governance agent is the final authority on anything touching the platform.
- MDEMG can be promoted to a platform layer later if every site comes to rely on it and its interfaces stabilize.

## 4. Stations

### 4.1 Operator station

- A locked Wayland kiosk running the forge-display run client full-screen.
- Talks to its line server directly, so HMIs keep working when the plant tier is down.
- Badge plus PIN sign-in. No general-purpose shell or terminal.

### 4.2 Engineering station

- GNOME desktop with the forge-display designer and engineering tools.
- Velocitty as the default terminal, with preconfigured saved tabs for the nodes the role can reach.
- Stations placed inside a cell zone also serve as the remote-access landing point for vendor tools that need network discovery.

## 5. Observability

| Collected | Examples |
|---|---|
| Node health | CPU, memory, storage, temperatures, A/B slot state |
| Time | Clock quality intervals, PTP state, GNSS lock, holdover |
| Transport | Commit-ack latency, edge log depth, ride-through headroom |
| Governance | Refusals, active break-glass overrides, spec versions per node |
| Security | Sign-ins, remote sessions and hops, attestation results |
| Lifecycle | Update stages, rollbacks, nodes waiting for an activation window |

- Platform telemetry is stored in the same bitemporal store, bound to the ISA-95 model, so process and platform data share one query surface.
- OpenTelemetry export feeds customer SIEM and OT monitoring tools.
- forge-display provides the fleet and health views.

## 6. Plant cluster

| Component | Arrangement |
|---|---|
| Nodes | Three, on separate power feeds |
| NATS JetStream | Replication factor 3 |
| TimescaleDB | Replicated, with failover tooling chosen in Phase 1 |
| Identity service | Replicated |
| Spec registry and update server | Replicated |
| Access gateway | Its own node or VM, not on the cluster nodes |

Correlated power loss can still take down all three nodes, so the agents' fsync'd logs remain the durability guarantee.

## 7. Enterprise role

- Optional role on the same core, joined to sites over the transport.
- Owns enterprise spec floors, the fleet view, update staging, cross-site analytics and enterprise backup copies.
- Every site keeps running fully when its enterprise link is down.
- CUI reaches the enterprise tier only if an enterprise node is inside an enclave.
- Paid tier under the open-core model ([ADR-044](../adr/ADR-044-open-core-line.md)).

## 8. Details to specify

- Container admission schema and resource defaults.
- Model registry metadata and promotion evidence formats.
- Inference service API and capacity planning.
- TimescaleDB replication and failover tooling.
- Fleet view scope for the first release.
