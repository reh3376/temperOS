# Spec 50: Lifecycle, Build and Release

| | |
|---|---|
| Version | 0.1 (design baseline) |
| Date | 2026-12-07 |
| Decisions | [ADR-003](../adr/ADR-003-image-based-ubuntu-server.md), [ADR-005](../adr/ADR-005-ubuntu-2604-and-kernel-variants.md), [ADR-024](../adr/ADR-024-plant-update-server.md), [ADR-025](../adr/ADR-025-state-gated-activation.md), [ADR-026](../adr/ADR-026-lts-release-model.md), [ADR-036](../adr/ADR-036-default-terminal-velocitty.md), [ADR-040](../adr/ADR-040-hardware-profiles.md), [ADR-041](../adr/ADR-041-mkosi-build-and-sbom.md), [ADR-042](../adr/ADR-042-canonical-agreement.md) |

## Summary

temperOS is built with mkosi from Ubuntu 26.04 LTS packages into a read-only A/B core image, in a real-time and a generic kernel variant with identical userspace. Roles and platform services ship as signed systemd-sysext layers. Every image and layer gets an SBOM. Signed update bundles reach each plant through a plant update server, roll out in stages gated by health checks and by machine and process state, and roll back automatically. One major release follows each Ubuntu LTS, with long-life security maintenance through Ubuntu Pro for Devices under a Canonical agreement.

## 1. Image layout

| Part | Contents | Mutability |
|---|---|---|
| EFI system partition | Signed unified kernel images (UKIs) for slots A and B | Written only by updates |
| `/usr` slot A, slot B | Core userspace, protected by dm-verity | Read-only |
| sysext layers | Role and platform layers, signed | Added or replaced only through the governance agent |
| `/etc` | Base configuration plus governed overlays generated from specs | Changed only through specs |
| `/var` | Logs, the data plane agent's log, stores, caches | Read-write, encrypted at rest |

Kernel variants: `rt` (PREEMPT_RT) for edge and line, `generic` for plant, stations and enterprise. Userspace is identical across variants.

## 2. Build pipeline

### 2.1 Inputs

- A pinned snapshot of the Ubuntu 26.04 archive.
- temperOS packages (core agents, tooling).
- Layer definitions (role and platform layers).
- Third-party components not in the Ubuntu archive (for example Velocitty), each pinned and tracked.

### 2.2 Outputs per release

| Artifact | Variants |
|---|---|
| Core image | `rt` and `generic`, for x86-64 and ARM64 |
| UKIs | Per image variant |
| sysext layers | Per role and platform service, per architecture |
| SBOM | One per image and per layer (format chosen in Phase 0, SPDX or CycloneDX) |
| Signatures | Images, UKIs, layers, SBOMs, update bundles |
| Update bundles | Signed bundles combining images, layers and spec references |

### 2.3 Build rules

- mkosi builds images, UKIs, sysext layers and dm-verity partitions.
- Builds aim to be reproducible; reproducibility is checked in CI.
- Signing keys are protected in hardware. Key ceremony and custody are defined in Phase 0.
- The SBOM pipeline feeds vulnerability tracking for the secure development lifecycle ([Spec 40](40-security.md#9-secure-development-lifecycle-iec-62443-4-1)).

## 3. Update delivery

```mermaid
flowchart LR
    B["Signed update bundle"] -->|"online or by media"| U["Plant update server"]
    E["Enterprise role (optional)"] -->|"stages bundles for many sites"| U
    U --> S1["Stage 1: canary nodes per tier"]
    S1 -->|"health checks pass"| S2["Stage 2: one line"]
    S2 -->|"health checks pass"| S3["Stage 3: remaining lines and plant"]
    S1 -->|"fail"| RB["Automatic A/B rollback"]
    S2 -->|"fail"| RB
    S3 -->|"fail"| RB
```

- Bundles are verified on import and again on each node.
- Each stage waits for health checks defined in specs.
- Activation on a node waits for an allowed machine or process state ([Spec 30, section 5](30-governance-and-fxts-contracts.md#5-activation-gating)).
- A failed health check after activation triggers automatic A/B rollback.
- Air-gapped sites import bundles and spec bundles by media, with the same verification.

## 4. Release model

| Release | Cadence | Contents |
|---|---|---|
| Major | One per Ubuntu LTS | New base, kernel and core agent major versions |
| Point | Quarterly | Fixes, layer updates, new contracts and drivers |
| Security | As needed | Signed out-of-band bundles, activated under state gating or break-glass |

**Long-life support.** Ubuntu LTS standard support is 5 years, while plant equipment often runs 15 years or more. temperOS uses Ubuntu Pro for Devices, which Canonical offers with up to 15 years of security maintenance for a one-time fee per device, as part of the Canonical agreement ([ADR-042](../adr/ADR-042-canonical-agreement.md)).

**What Pro does not cover.** Ubuntu Pro covers packages in the Ubuntu archive. temperOS's own code and third-party components outside the archive (for example Velocitty and some driver libraries) are temperOS's responsibility for their whole support life.

**New technology** arrives as layers and containers on the current major release, not as base changes.

## 5. Hardware profiles

Supported hardware is defined by an FxTS hardware profile per tier. Any hardware that passes the profile's conformance suite is supported. A reference list for x86-64 and ARM64 is published with each release.

| Requirement | Edge | Line | Plant | Stations |
|---|---|---|---|---|
| TPM 2.0 | Required | Required | Required | Required |
| PTP hardware timestamping NIC | Required | Required | Recommended | Optional |
| TSN-capable NIC (802.1AS, Qbv) | Required | Required | Optional | No |
| Real-time latency budget | Required (value set in Phase 1) | Required | No | No |
| Storage | Sized for 7-day ride-through at rated load | Weeks at full resolution | Per retention specs | Minimal |
| GPU | No | No | Optional, for local inference | No |
| Power | Industrial supply | UPS | Separate feeds per cluster node | Per site |

Final values are set in Phase 1 from lab rig measurements.

## 6. Redistribution and branding

- temperOS carries its own brand and is built on Ubuntu under a Canonical embedding or partner agreement covering redistribution, preinstalled hardware and Ubuntu Pro for Devices ([ADR-042](../adr/ADR-042-canonical-agreement.md)).
- Canonical's IP policy requires a modified redistribution to remove Ubuntu trademarks and rebuild binaries unless Canonical approves it, and preinstalling Ubuntu on shipped hardware requires an agreement. The agreement settles both.
- Statements about being built on Ubuntu follow the agreement's terms.

## 7. Default desktop software

| Role | Default |
|---|---|
| Operator station | Minimal Wayland kiosk compositor running the forge-display run client full-screen (compositor chosen in Phase 4) |
| Engineering station | GNOME desktop, forge-display designer, engineering tools |
| Terminal (engineering and desktop roles) | Velocitty, pinned to a tested version; Ubuntu's stock terminal kept as fallback; not installed on operator kiosks or headless tiers |

Velocitty notes: it comes from the Linux Mint XApp project, is written in Python on GTK 4, libadwaita and VTE, and is licensed GPLv3+. Version 1.1.1 was released on 24 November 2026. Its dependencies `python3-xapp` and `xapp-symbolic-icons` must be confirmed in the Ubuntu 26.04 archive or packaged in the engineering layer.

## 8. Details to specify in Phase 0 and Phase 1

- Archive snapshot and mirror process.
- SBOM format.
- Key ceremony, custody and rotation.
- Health check definitions per role.
- Hardware profile values from lab measurements.
- Velocitty dependency packaging.
