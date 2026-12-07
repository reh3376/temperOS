# Spec 40: Security

| | |
|---|---|
| Version | 0.1 (design baseline) |
| Date | 2026-12-07 |
| Decisions | [ADR-027](../adr/ADR-027-security-baseline.md), [ADR-028](../adr/ADR-028-human-identity.md), [ADR-029](../adr/ADR-029-brokered-jit-remote-access.md), [ADR-030](../adr/ADR-030-cui-enclave.md), [ADR-031](../adr/ADR-031-immutable-backup-and-rebuild.md), [ADR-041](../adr/ADR-041-mkosi-build-and-sbom.md) |

## Summary

temperOS is built to IEC 62443-4-1 and 4-2 at Security Level 2, with a path to SL3, and provides the controls customers need for CMMC assessments. Every node, layer, container and person has a verifiable identity. Traffic inside the site is authenticated and encrypted by default, except hard real-time cell traffic, which is protected by segmentation. Remote access enters through one brokered, just-in-time, recorded gateway. Controlled unclassified information stays in a labelled enclave. Backups are immutable and restores are drilled.

## 1. Frameworks and what each means for temperOS

| Framework | Role | What it requires of temperOS |
|---|---|---|
| IEC 62443-4-1 | Secure development lifecycle for the product | Threat modelling, secure coding, third-party component management, vulnerability handling, patch management, security documentation |
| IEC 62443-4-2 | Component security capabilities | SL2 capabilities now across all seven foundational requirements, with a documented path to SL3 |
| NIST SP 800-171 / CMMC | Customer's obligations for CUI | Controls that make a customer's assessment straightforward: access control, audit, MFA, encryption, managed remote access, FIPS-validated cryptography where CUI is protected |
| FIPS 140-3 | Validated cryptography | Optional site profile, delivered through Ubuntu Pro |
| NIST SP 800-82 | OT security guidance | Architecture reference for zones, monitoring and incident response |
| EU Cyber Resilience Act | Market access in the EU | Vulnerability and incident reporting from 11 September 2026; full requirements, including SBOMs and secure-by-default, from 11 December 2027 |

CMMC certifies organizations, not products. temperOS does not claim CMMC certification; it makes its customers' assessments easier.

## 2. Zones and conduits

| Zone | Members | Conduits out |
|---|---|---|
| Enterprise | Enterprise role nodes | Transport to plants (mTLS) |
| Plant | Plant cluster | Transport to lines and enterprise; boundary profiles to outside systems |
| Access | Access gateway (own node or VM) | Outbound-only to the remote relay; controlled hops into plant, line and cell zones |
| Line | Line servers, engineering stations for that line | Transport to plant and edges |
| Cell | Edge gateways and devices | Device protocols to devices; transport to line |
| Station | Operator kiosks | forge-display connections to line and plant |
| CUI enclave | Named nodes that hold CUI, FIPS profile on | No CUI conduit leaves the enclave |

Tier boundaries are zone boundaries. The transport is the conduit, and its permissions are generated from specs.

## 3. Encryption inside the site

- Every connection between nodes uses mutual TLS with certificates from TPM-backed node identity.
- **Exception:** hard real-time cell traffic (for example CIP implicit I/O or TSN-scheduled frames) is not encrypted, for latency reasons. The cell zone is segmented, and nothing outside it can reach that traffic.

## 4. Node security

| Control | Mechanism |
|---|---|
| Verified boot | Signed unified kernel images, Secure Boot |
| Immutable base | Read-only `/usr` protected by dm-verity; A/B images |
| Measured boot and attestation | TPM 2.0 measurements, checked by the identity agent |
| Signed extensions | Signed sysext layers and container images, admitted by the governance agent |
| Least privilege | Every service runs under its own systemd unit with minimal capabilities and a confinement profile |
| Minimal surface | Only the services a role declares are present on a node |
| Local API control | Callers of core agents identified by peer credentials and authorized per spec ([ADR-007](../adr/ADR-007-local-grpc-boundary.md)) |

## 5. Identity

### 5.1 Nodes and services

- Each node enrolls at provisioning and receives certificates bound to its TPM.
- Services authenticate locally by peer credentials and remotely by mutual TLS.
- NATS credentials are derived from node identity.

### 5.2 People

- The enterprise identity provider (for example Entra ID or Active Directory) federates to a plant identity service that keeps working offline.
- Stations use badge plus PIN.
- Signed actions (break-glass, batch sign-off, remote-session approval) require per-action re-authentication.
- MFA uses FIDO2 keys or TOTP so it works without internet. Phone push is not relied on.
- Stations cache credentials for recently authorized users so sign-in continues during a plant-tier outage (detail in the identity contract).

## 6. Remote access

```mermaid
sequenceDiagram
    participant R as Remote user
    participant Y as Relay (outside plant)
    participant G as Access gateway (plant tier)
    participant A as On-site approver
    participant T as Line, edge or engineering node
    G->>Y: Outbound connection (always initiated from the plant)
    R->>Y: Sign in (federated identity + MFA), request session with purpose
    Y->>G: Session request
    G->>A: Approval request (or spec-defined auto-approval for on-call during an open incident)
    A-->>G: Approve
    G-->>R: Time-limited, recorded session on the gateway
    R->>G: Onward hop (username + password + MFA)
    G->>T: Short-lived certificate bound to the parent session, scoped by role and purpose
    Note over G,T: Onward sessions close when the parent session expires
```

Rules:

1. No inbound connections to the site.
2. The gateway is not the plant hub. It runs on its own node or VM.
3. Onward hops are scoped by role and purpose. An edge-vendor integrator reaches that vendor's edge nodes and engineering station, not the MES.
4. Write access is gated by machine and process state, as for updates.
5. No standing vendor accounts or stored passwords on nodes.
6. Tools that need network discovery (for example PLC programming software going online) run on an engineering station inside the cell zone, reached by remote desktop.
7. Every hop is logged with the parent session's ID. Session recordings are treated as potential CUI.
8. Remote access is behind an FxTS contract. The reference implementation can use browser-based sessions (for example Apache Guacamole) and short-lived OpenSSH certificates. A commercial product may replace it if it passes the contract.

**Open item:** the emergency fallback when the relay or broker is down (on-site only, or a pre-staged out-of-band path that is disabled until physically enabled) is still to be decided ([91-risks-and-actions.md](../91-risks-and-actions.md)).

## 7. CUI enclave

- Data classes are labelled in specs. CUI is one or more labelled classes.
- CUI is stored and processed only on named enclave nodes, which run the FIPS profile.
- The transport and the AI services refuse to move CUI outside the enclave. The boundary contract enforces the same rule for outside systems.
- Remote-session recordings are treated as potential CUI.
- The enterprise tier sees CUI only if an enterprise node is itself inside an enclave.

The goal is the smallest possible CMMC assessment boundary for the customer.

## 8. Backup and recovery

- Continuous archive plus snapshots to **immutable storage on separate hardware with separate credentials**, so a compromised plant administrator account cannot delete backups.
- Copies to the enterprise tier where one exists.
- Recovery time and recovery point objectives are set per data class in specs.
- Nodes are rebuilt from signed images, layers and specs. The data and the spec registry are restored from backup.
- Full-site rebuild drills run on a schedule and are recorded.

## 9. Secure development lifecycle (IEC 62443-4-1)

| Practice | temperOS approach |
|---|---|
| Threat modelling | One threat model per FxTS contract and per role |
| Secure coding | Rust for core agents; static analysis and fuzzing in CI for parsers and drivers |
| Third-party components | SBOM per image and layer; tracked components include NATS, TimescaleDB, wrapped driver libraries and Velocitty |
| Vulnerability handling | Public security policy and coordinated disclosure process on temperos.dev; triage and fix timelines by severity |
| Patch management | Signed update bundles; state-gated activation; break-glass for urgent fixes |
| Regulatory reporting | EU CRA reporting process ready before any EU sale: an early warning within 24 hours of becoming aware of an actively exploited vulnerability or severe incident, and a fuller notification within 72 hours |
| Security documentation | Hardening guide, zone and conduit guide, and SL capability statement per release |

## 10. IEC 62443-4-2 foundational requirements map

| Foundational requirement | Primary temperOS mechanisms |
|---|---|
| FR1 Identification and authentication control | TPM-backed node identity, federated human identity, MFA, peer-credential local auth |
| FR2 Use control | Role-scoped permissions from specs, state-gated writes, break-glass with re-authentication |
| FR3 System integrity | Verified boot, dm-verity, signed layers and containers, governance agent |
| FR4 Data confidentiality | mTLS everywhere except segmented real-time traffic, CUI enclave, FIPS profile |
| FR5 Restricted data flow | Zones per tier, spec-generated transport permissions, outbound-only remote access |
| FR6 Timely response to events | Platform health as governed data, OpenTelemetry export to SIEM and OT monitoring |
| FR7 Resource availability | Plant cluster, edge ride-through, A/B rollback, immutable backups |

An SL3 gap analysis is a Phase 3 deliverable.

## 11. Details to specify

- Emergency remote-access fallback (open decision).
- PKI design and signing-key protection in hardware.
- Confinement profile approach per service.
- Vulnerability triage timelines.
- SL3 gap analysis.
