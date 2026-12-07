# ADR-065: What A/B rollback covers, the node's own update agent, and the data format rule

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Lifecycle |
| Amends | [ADR-003](ADR-003-image-based-ubuntu-server.md), [ADR-024](ADR-024-plant-update-server.md), [ADR-041](ADR-041-mkosi-build-and-sbom.md) |
| Related | [ADR-053](ADR-053-secure-boot-own-keys.md), [ADR-054](ADR-054-role-layers-on-proof.md), [ADR-058](ADR-058-edge-durable-log-contract.md) |

## Decision

1. A/B covers the core image and its kernel, and nothing else. systemd-sysupdate writes the inactive slot. The boot loader's boot counting reverts only when the new system fails before boot completes.
2. A health check that fails later is reverted by temperOS's own agent on the node. The same agent pairs each core version with its layers and manages the firmware's key lists. It is temperOS's own code.
3. Data is not rolled back. A new core version does not write a log or store format that the previous version cannot read until the update is confirmed. Schema changes happen after confirmation and stay readable by the previous version for one release.

## Context

This record corrects three statements in v0.1. It was written from the plan review of 2026-12-07 and the ten design cases, not from an interview answer.

- ADR-003 says "A/B switching is handled by systemd-sysupdate". sysupdate writes slots. It does not decide to switch back.
- Spec 50 says a failed health check after activation "triggers automatic A/B rollback". Boot counting covers only a boot that does not complete ([Automatic Boot Assessment](https://systemd.io/AUTOMATIC_BOOT_ASSESSMENT/)).
- ADR-041 expects "little custom glue". Every production user of this stack that the review found wrote its own node-side daemon. IncusOS runs one for keys and updates ([security reference](https://linuxcontainers.org/incus-os/docs/main/reference/security/)), and Flatcar built its own tools for extensions.

Layers, `/etc` overlays and `/var` sit outside A/B. After a rollback the old version must still read what the new version wrote.

## Consequences

- A minimal form of the node-side update agent is built for the Phase 0 proof. The full agent is Phase 1 work, as part of the governance agent.
- Phase 0's update criterion tests both failures: a boot that never completes, and a health check that fails after boot.
- mkosi is pinned to an upstream commit, because Ubuntu 26.04 ships an older mkosi than the reference projects build with.
- The archive snapshot that builds are pinned to is mirrored by the project. Ubuntu's snapshot service states an intent to keep snapshots for at least two years ([snapshot.ubuntu.com](https://snapshot.ubuntu.com/)), which is shorter than a plant's life.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Rely on boot counting alone | A node that boots and then fails its health check would stay on the bad version. |
| Roll the data back with the image | It would discard values that were already acknowledged. |

[Back to the ADR index](README.md)
