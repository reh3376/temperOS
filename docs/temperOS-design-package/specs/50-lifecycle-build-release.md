# Spec 50: Lifecycle, Build and Release

| | |
|---|---|
| Version | 0.2 |
| Date | 2026-12-07 |
| Decisions | [ADR-003](../adr/ADR-003-image-based-ubuntu-server.md), [ADR-005](../adr/ADR-005-ubuntu-2604-and-kernel-variants.md), [ADR-024](../adr/ADR-024-plant-update-server.md), [ADR-025](../adr/ADR-025-state-gated-activation.md), [ADR-026](../adr/ADR-026-lts-release-model.md), [ADR-036](../adr/ADR-036-default-terminal-velocitty.md), [ADR-040](../adr/ADR-040-hardware-profiles.md), [ADR-041](../adr/ADR-041-mkosi-build-and-sbom.md), [ADR-042](../adr/ADR-042-canonical-agreement.md), [ADR-052](../adr/ADR-052-ubuntu-now-debian-fallback.md), [ADR-053](../adr/ADR-053-secure-boot-own-keys.md), [ADR-054](../adr/ADR-054-role-layers-on-proof.md), [ADR-059](../adr/ADR-059-scope-of-the-zero-loss-claim.md), [ADR-062](../adr/ADR-062-commercial-decisions-held-open.md), [ADR-063](../adr/ADR-063-lab-bench-first.md), [ADR-065](../adr/ADR-065-update-rollback-and-data-formats.md), [ADR-068](../adr/ADR-068-questions-to-canonical-not-sent.md) |

## Summary

temperOS is built with mkosi from Ubuntu 26.04 LTS packages into a read-only A/B core image, in a real-time and a generic kernel variant with identical userspace. Roles and platform services ship as signed systemd-sysext layers, an approach that is on proof in Phase 0 ([ADR-054](../adr/ADR-054-role-layers-on-proof.md)). Nodes boot with temperOS's own keys ([ADR-053](../adr/ADR-053-secure-boot-own-keys.md)). Every image and layer gets an SBOM. Signed update bundles reach each plant through a plant update server and roll out in stages gated by health checks and by machine and process state. A failed update reverts the core image: by boot counting before boot completes, and by the node's own agent after ([ADR-065](../adr/ADR-065-update-rollback-and-data-formats.md)). One major release follows each Ubuntu LTS. Redistribution terms and the long-life support promise are open until Canonical answers ([ADR-052](../adr/ADR-052-ubuntu-now-debian-fallback.md), [ADR-062](../adr/ADR-062-commercial-decisions-held-open.md)).

## 1. Image layout

| Part | Contents | Mutability |
|---|---|---|
| EFI system partition | systemd-boot and unified kernel images (UKIs) for slots A and B, signed with temperOS keys | Written only by updates |
| `/usr` slot A, slot B | Core userspace, protected by dm-verity | Read-only |
| sysext layers | Role and platform layers, signed | Added or replaced only through the governance agent |
| `/etc` | Base configuration plus governed overlays generated from specs | Changed only through specs |
| `/var` | Logs, the data plane agent's log, stores, caches | Read-write, encrypted at rest |

Kernel variants: `rt` (PREEMPT_RT) for edge and area, `generic` for plant, stations and enterprise. Userspace is identical across variants.

- A node that holds CUI runs `generic`, whatever its tier ([ADR-060](../adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md)).
- A/B covers the core image and its kernel. Layers, `/etc` overlays and `/var` sit outside it ([ADR-065](../adr/ADR-065-update-rollback-and-data-formats.md)).
- The image carries temperOS's own os-release identity and extension level. Layers match the host on those, and not on the base distribution's name ([ADR-052](../adr/ADR-052-ubuntu-now-debian-fallback.md)).

## 2. Build pipeline

### 2.1 Inputs

- A pinned snapshot of the Ubuntu 26.04 archive, mirrored by the project. Ubuntu's snapshot service states an intent to keep snapshots for at least two years, which is shorter than a plant's life.
- temperOS packages (core agents, tooling).
- Layer definitions (role and platform layers).
- Third-party components that are not in the Ubuntu archive, or are newer than the archive's version (for example Velocitty and a current NATS), each pinned and tracked.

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

- mkosi builds images, UKIs, sysext layers and dm-verity partitions. mkosi is pinned to an upstream commit, because Ubuntu 26.04 ships an older mkosi than the reference projects build with.
- Settings that are specific to the distribution live in one place, so the image definition can move to Debian if it has to ([ADR-052](../adr/ADR-052-ubuntu-now-debian-fallback.md)).
- Builds aim to be reproducible; reproducibility is checked in CI.
- Signing keys are protected in hardware. Key ceremony and custody are defined in Phase 0, Part B. The same keys are enrolled in each node's firmware at commissioning ([ADR-053](../adr/ADR-053-secure-boot-own-keys.md)).
- The SBOM pipeline feeds vulnerability tracking for the secure development lifecycle ([Spec 40](40-security.md#9-secure-development-lifecycle-iec-62443-4-1)).

## 3. Update delivery

```mermaid
flowchart LR
    B["Signed update bundle"] -->|"online or by media"| U["Plant update server"]
    E["Enterprise role (optional)"] -->|"stages bundles for many sites"| U
    U --> S1["Stage 1: canary nodes per tier"]
    S1 -->|"health checks pass"| S2["Stage 2: one line"]
    S2 -->|"health checks pass"| S3["Stage 3: remaining lines and plant"]
    S1 -->|"fail"| RB["Rollback of the core image"]
    S2 -->|"fail"| RB
    S3 -->|"fail"| RB
```

- Bundles are verified on import and again on each node.
- Each stage waits for health checks defined in specs.
- Activation on a node waits for an allowed machine or process state ([Spec 30, section 5](30-governance-and-fxts-contracts.md#5-activation-gating)).
- systemd-sysupdate writes the inactive slot. If the new system fails before boot completes, the boot loader's boot counting reverts it. If a health check fails after boot, temperOS's own agent on the node reverts it ([ADR-065](../adr/ADR-065-update-rollback-and-data-formats.md)).
- A/B covers the core image and its kernel. The node's agent pairs each core version with its matching layers.
- Data is not rolled back. A new core version does not write a log or store format that the previous version cannot read until the update is confirmed.
- Plant cluster nodes are updated one at a time, and never while another is unhealthy.
- Air-gapped sites import bundles and spec bundles by media, with the same verification.

## 4. Release model

| Release | Cadence | Contents |
|---|---|---|
| Major | One per Ubuntu LTS | New base, kernel and core agent major versions |
| Point | Quarterly | Fixes, layer updates, new contracts and drivers |
| Security | As needed | Signed out-of-band bundles, activated under state gating or break-glass |

**Long-life support.** Ubuntu LTS standard support is 5 years, while plant equipment often runs 15 years or more. Canonical's one-time device fee for Ubuntu Pro for Devices covers up to 10 years, and years 11 to 15 need the Legacy add-on. The years are counted from the Ubuntu release, and not from the day a device ships. For 26.04 that is May 2036, or May 2041 with the add-on. temperOS states no number of years of support until a release is scoped and Canonical has answered ([ADR-062](../adr/ADR-062-commercial-decisions-held-open.md), [ADR-042](../adr/ADR-042-canonical-agreement.md)).

**What Pro does not cover.** Ubuntu Pro covers packages in the Ubuntu archive. temperOS's own code and third-party components outside the archive are temperOS's responsibility for their whole support life. That includes Velocitty, some driver libraries, a current NATS (the archive carries 2.10.27, from a line whose last upstream release was in May 2025) and any TimescaleDB edition other than the archive's Apache-only build ([ADR-062](../adr/ADR-062-commercial-decisions-held-open.md)).

**New technology** arrives as layers and containers on the current major release, not as base changes.

## 5. Hardware profiles

Supported hardware is defined by an FxTS hardware profile per tier. Any hardware that passes the profile's conformance suite is supported. A reference list for x86-64 and ARM64 is published with each release.

| Requirement | Edge | Area | Plant | Stations |
|---|---|---|---|---|
| TPM 2.0 | Required | Required | Required | Required |
| PTP hardware timestamping NIC | Required | Required | Recommended | Optional |
| TSN-capable NIC (802.1AS, Qbv) | Required | Required | Optional | No |
| Real-time latency budget | Required (value set in Phase 1) | Required | No | No |
| Storage | Sized for 7-day ride-through at rated load | Weeks at full resolution | Per retention specs | Minimal |
| GPU | No | No | Optional, for local inference | No |
| Power | Industrial supply | UPS | Separate feeds per cluster node | Per site |

Final values are set in Phase 1 from lab rig measurements.

- The first measurements come from a bench of two or three x86-64 machines ([ADR-063](../adr/ADR-063-lab-bench-first.md)).
- The profile carries a list of drive models that have passed the power-cut rig. Whether a drive honours a flush belongs to its model and firmware ([ADR-059](../adr/ADR-059-scope-of-the-zero-loss-claim.md)).
- Scheduled traffic needs a network card whose driver offloads the gate schedule (IEEE 802.1Qbv). In Linux 7.0 the Intel i225 and i226 have that. The i210 does not: its driver offloads launch time and credit-based shaping only, and it has no frame preemption.
- Of the i226 parts, Intel supports time-sensitive networking on the I226-LM and the I226-IT, and not on the I226-V. Linux's driver treats the three alike, so the profile names the part and not the family.

## 6. Redistribution and branding

- temperOS carries its own brand and is built from Ubuntu 26.04 LTS packages. An agreement with Canonical is not a condition of building. Whether one is sought, for redistribution, preinstalled hardware or Ubuntu Pro for Devices, is decided when a release is scoped ([ADR-068](../adr/ADR-068-questions-to-canonical-not-sent.md), which amends [ADR-042](../adr/ADR-042-canonical-agreement.md)).
- Canonical's IP policy requires a modified redistribution to remove Ubuntu trademarks and rebuild binaries unless Canonical approves it, and preinstalling Ubuntu on shipped hardware requires an agreement. How a release meets this is decided when one is scoped.
- Statements about being built on Ubuntu follow Canonical's published trademark policy, and the terms of an agreement if one is made.
- Development builds do not leave the owner's machines, and nothing is redistributed before a release is scoped. Canonical is not asked first ([ADR-068](../adr/ADR-068-questions-to-canonical-not-sent.md)). Debian is the recorded fallback ([ADR-052](../adr/ADR-052-ubuntu-now-debian-fallback.md)).
- Canonical allows images built from Ubuntu Pro content only where they are deployed to Pro-covered machines. "Customers supply their own Ubuntu Pro" therefore does not settle redistribution.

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
- The node's update agent: its health checks, its pairing of core and layers, and its handling of the firmware's key lists.
- What a service layer needs that sysext does not provide (its system user, its `/etc` content, its `/var` state, the activation of its units), from the layer proof.
- Health check definitions per role.
- Hardware profile values from lab measurements.
- Velocitty dependency packaging.

## Changes in version 0.2

- Secure Boot uses temperOS's own keys and no shim ([ADR-053](../adr/ADR-053-secure-boot-own-keys.md)).
- Role layers are on proof ([ADR-054](../adr/ADR-054-role-layers-on-proof.md)).
- What A/B rollback covers, the node's update agent and the data format rule are stated ([ADR-065](../adr/ADR-065-update-rollback-and-data-formats.md)).
- mkosi is pinned from upstream, and the archive snapshot is mirrored ([ADR-065](../adr/ADR-065-update-rollback-and-data-formats.md)).
- The long-life statement is corrected: 10 years, 15 with the Legacy add-on, counted from the Ubuntu release ([ADR-062](../adr/ADR-062-commercial-decisions-held-open.md)).
- What Ubuntu Pro does not cover is completed ([ADR-062](../adr/ADR-062-commercial-decisions-held-open.md)).
- Redistribution: questions to Canonical, Debian as the fallback, temperOS's own os-release identity ([ADR-052](../adr/ADR-052-ubuntu-now-debian-fallback.md)).
- The bench comes first, and the hardware profile carries a list of qualified drives ([ADR-063](../adr/ADR-063-lab-bench-first.md), [ADR-059](../adr/ADR-059-scope-of-the-zero-loss-claim.md)).

## Changes since version 0.2

- 2026-12-14: the second tier is the area server, and the line store is the area store; the "line or cell server" wording is replaced ([ADR-067](../adr/ADR-067-area-server-replaces-line-or-cell-server.md)). No requirement changes.
- 2026-12-16: section 5 is made exact on network cards. The i210's driver offloads launch time and credit-based shaping, and lacks the gate schedule and frame preemption. Intel supports time-sensitive networking on the I226-LM and the I226-IT only. Both were read for the bench's bill of materials (step S1 of the [Phase 0 work plan](../94-phase-0-plan.md)): the first from the kernel's `igb` and `igc` drivers at v7.0, the second from Intel's product brief for the I225 and I226. The conclusion is unchanged.
- 2026-12-16: section 6 follows [ADR-068](../adr/ADR-068-questions-to-canonical-not-sent.md). An agreement with Canonical is not a condition of building, the written questions are not sent, and how a release is redistributed is decided when one is scoped.
