# ADR-062: Three commercial decisions are held open, and the claims that read as promises are corrected

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Business |
| Amends | [ADR-026](ADR-026-lts-release-model.md), [ADR-029](ADR-029-brokered-jit-remote-access.md), [ADR-042](ADR-042-canonical-agreement.md), [ADR-043](ADR-043-open-core-licensing.md), [ADR-044](ADR-044-open-core-line.md) |
| Related | [ADR-048](ADR-048-delivery-solo-no-release-promised.md), [ADR-052](ADR-052-ubuntu-now-debian-fallback.md), [ADR-060](ADR-060-cui-on-generic-kernel-fips-when-validated.md) |

## Decision

Three commercial decisions are held open until a release is scoped:

| Open decision | Who must advise | Decide by |
|---|---|---|
| The licence line, and the conformity route under the EU Cyber Resilience Act | Counsel | Before any offer in the EU |
| The long-life support promise | Canonical, on its terms | When a release is scoped |
| Who operates the remote-access relay, where session recordings are stored, and the emergency fallback | Counsel, on whether a relay transmits CUI | Before the Phase 2 pilot |

The statements in v0.1 that read as promises are corrected below.

## Corrections

1. **"Up to 15 years of security maintenance per device" for a one-time fee.** Canonical's one-time device fee covers up to 10 years. Years 11 to 15 need the Legacy add-on. The years are counted from the Ubuntu release, not from the day a device ships. For 26.04 that is May 2036, or May 2041 with the add-on ([device pricing](https://ubuntu.com/pricing/devices), [release cycle](https://ubuntu.com/about/release-cycle)).
2. **"FIPS through Ubuntu Pro."** See [ADR-060](ADR-060-cui-on-generic-kernel-fips-when-validated.md).
3. **"Customers supply their own Ubuntu Pro" as the fallback.** See [ADR-052](ADR-052-ubuntu-now-debian-fallback.md).
4. **What Ubuntu Pro covers.** Pro covers packages in Ubuntu's archive. The NATS server in the 26.04 archive is version 2.10.27, from a line that upstream stopped releasing in May 2025, and the archive's TimescaleDB is the Apache-only build ([ADR-061](ADR-061-store-edition-for-the-lab-slice.md)). A current NATS and any other TimescaleDB edition are packaged by temperOS and sit outside Pro.
5. **The Cyber Resilience Act.** An operating system is an important product in Class I ([Implementing Regulation (EU) 2025/2392](https://eur-lex.europa.eu/eli/reg_impl/2025/2392/oj/eng)). The plan review found no harmonised standard cited for it yet, and IEC 62443 gives no presumption of conformity. Risk R14 is raised to high impact.

## Context

No release is promised ([ADR-048](ADR-048-delivery-solo-no-release-promised.md)), so nothing is offered to anyone yet. Each of the three decisions needs advice that costs money or time and that would be wasted if the lab slice changed the product.

## Consequences

- ADR-043 and ADR-044 stand as the intent: open core under Apache 2.0, with everything one site needs in the open.
- Whether the one-site line lives in a licence or in the paid additions belongs to the licence decision. It affects the conformity route, so counsel is asked first.
- The package no longer states a number of years of support.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Decide all three now | Each needs advice that no release yet justifies. |
| Correct the facts and leave the commercial sections alone | The sections would still read as promises. |

[Back to the ADR index](README.md)
