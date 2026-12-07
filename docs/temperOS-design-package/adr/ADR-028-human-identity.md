# ADR-028: Federated human identity with an offline plant cache

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Security |
| Related | [ADR-022](ADR-022-enforcement-break-glass.md), [ADR-027](ADR-027-security-baseline.md), [ADR-029](ADR-029-brokered-jit-remote-access.md) |

## Decision

People authenticate through the enterprise identity provider (for example Entra ID or Active Directory) federated to a plant identity service that keeps working offline. Stations use badge plus PIN. Signed actions (break-glass, batch sign-off) require per-action re-authentication. MFA must work offline, so FIDO2 keys or TOTP are used rather than phone push.

## Context

Floor reality includes gloves, shared stations and shift changes, and the plant must keep running when the corporate network or identity provider is down.

## Consequences

- The plant identity service is replicated on the plant cluster (ADR-038).
- Stations cache credentials for recently authorized users for plant-outage sign-in (detail in the identity contract).
- Supports the per-person audit trail required by CMMC and IEC 62443.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Site-local identity only | Duplicates corporate identity management. |
| Enterprise IdP only | No sign-in when the link is down. |
| Station accounts plus e-signature | Weak per-person accountability. |

[Back to the ADR index](README.md)
