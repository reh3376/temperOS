# ADR-029: Brokered just-in-time remote access through an access gateway

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-062](ADR-062-commercial-decisions-held-open.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Security |
| Related | [ADR-025](ADR-025-state-gated-activation.md), [ADR-027](ADR-027-security-baseline.md), [ADR-028](ADR-028-human-identity.md), [ADR-030](ADR-030-cui-enclave.md), [ADR-035](ADR-035-station-desktops.md) |

## Decision

Remote users reach a dedicated access gateway on the plant tier through an outbound-only broker. Sessions are requested per purpose, approved on site by default (a spec may auto-approve the named on-call engineer during an open incident), time-limited and recorded. From the gateway, onward hops to line, edge and engineering systems use username, password and MFA, issued behind the scenes as short-lived certificates bound to the parent session, scoped by role and purpose, closed when the parent closes, and logged with lineage. Write access remains state-gated. Remote access sits behind an FxTS remote-access contract with a reference implementation.

## Context

Vendors, integrators and engineers need remote access, and vendor remote access is one of the most common ways attackers enter OT networks. Landing on a single entry point and hopping onward with normal authentication was preferred over approving every target separately.

## Consequences

- No inbound connections to the site; a relay outside the plant is required.
- The gateway is separate from the plant hub, so a compromised session does not sit next to the system of record.
- No standing vendor accounts or passwords on nodes.
- Tools that need network discovery run on an engineering station inside the cell zone, reached by remote desktop.
- Session recordings may contain CUI and are handled as such (ADR-030).
- The reference implementation can use browser-based sessions (for example Apache Guacamole) and short-lived OpenSSH certificates; a commercial product may replace it if it passes the contract.
- The emergency fallback path when the relay or broker is down is still to be specified (see the risk register).

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Land directly on the plant hub | Puts interactive sessions next to the historian, MES and governance services. |
| VPN into the OT network | Broad network exposure once connected. |
| No remote access | Slowest support. |
| Separate approval for every target | Too slow for real support work. |

[Back to the ADR index](README.md)
