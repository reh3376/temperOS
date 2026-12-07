# ADR-053: Secure Boot with temperOS's own keys and no shim

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Platform |
| Amends | [ADR-003](ADR-003-image-based-ubuntu-server.md) |
| Related | [ADR-041](ADR-041-mkosi-build-and-sbom.md), [ADR-049](ADR-049-phase-0-in-two-parts.md), [ADR-065](ADR-065-update-rollback-and-data-formats.md) |

## Decision

A node's firmware trusts temperOS keys. They are enrolled in the firmware at commissioning. systemd-boot loads unified kernel images signed with those keys. There is no shim and no loader signed by anyone else.

## Context

v0.1 requires "a signed core image boots on reference hardware" and never says whose keys the firmware trusts. The projects closest to this design, ParticleOS, IncusOS and Kairos, all enrol their own keys and use no shim. A Microsoft-signed shim of one's own needs a verifiable legal entity and a review that can reach two to three months ([shim-review](https://github.com/rhboot/shim-review)).

## Consequences

- Each node's firmware is put in Setup Mode once, at commissioning. Enrolment then runs from the installer.
- temperOS carries its own update path for the firmware's key lists.
- The key ceremony and custody of action A6 become Phase 0 Part B work.
- The decision is subject to one bench test: Ubuntu's kernel, booted this way, must enable lockdown and accept the enrolled key for signatures on out-of-tree drivers. If it does not, this record is reopened.

## Choices made on mechanics

Settled while taking this decision through the ten design cases.

- Disk unlock is bound to a signed measurement policy and not to literal measurements, so an update or a key rotation does not strand a node waiting for a recovery key. A bench proof covers both.
- The platform key is enrolled last, so a power cut during enrolment leaves a recoverable state.
- Microsoft's certificates are removed from a machine's firmware where the machine boots without them. This is tested per hardware model. Where an option ROM needs one, it stays and the hardware profile says so.
- Phase 0's exit criterion counts only with Secure Boot enforcing.

## Still open

- Who owns the platform key at a site: temperOS or the site.
- How a recovery key is obtained when the plant is cut off from everything above it.

Both are due with the identity work in Phase 1.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Ubuntu's signed shim with a temperOS certificate enrolled per machine | It adds an interactive step at first boot and trusts everything Canonical signs. |
| A Microsoft-signed shim of temperOS's own | A legal entity, a long review and standing obligations, for a benefit that commissioning already provides. |

[Back to the ADR index](README.md)
