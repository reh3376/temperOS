# ADR-060: CUI lives only on generic-kernel nodes, and FIPS is promised only when validated

| Field | Value |
|---|---|
| Status | Accepted; amended by [ADR-066](ADR-066-area-server-replaces-line-or-cell-server.md) |
| Date | 2026-12-07 |
| Decider | Roger Henley |
| Area | Security |
| Amends | [ADR-005](ADR-005-ubuntu-2604-and-kernel-variants.md), [ADR-027](ADR-027-security-baseline.md), [ADR-030](ADR-030-cui-enclave.md) |
| Related | [ADR-052](ADR-052-ubuntu-now-debian-fallback.md), [ADR-062](ADR-062-commercial-decisions-held-open.md) |

## Decision

1. Any node that holds controlled unclassified information (CUI) runs the generic kernel. That includes an edge gateway. Real-time nodes never hold CUI.
2. FIPS is promised only once validated modules exist for the base. Until then temperOS makes no claim that a node is fit to hold CUI.
3. temperOS's own code uses validated cryptographic modules from the first scaffold: Go's cryptographic module in the Go services, and AWS-LC through rustls in the Rust agents.

## Context

v0.1 offers FIPS 140-3 "as an optional profile through Ubuntu Pro" on enclave nodes. The plan review of 2026-12-07 found three gaps:

- Canonical lists FIPS 140-3 for 26.04 as planned ([release cycle](https://ubuntu.com/about/release-cycle)). Earlier releases took 12 to 33 months from release to certificates.
- Canonical marks the real-time kernel as incompatible with its FIPS services ([Pro client compatibility matrix](https://documentation.ubuntu.com/pro-client/en/latest/references/compatibility_matrix/)). Every edge and line node in v0.1 runs the real-time kernel.
- temperOS's own Rust and Go programs carry their own cryptography, which an operating system's module does not cover.

ADR-027 also says CMMC Phase 2 "began on 10 November 2026". It did not. The Department suspended Phase 2 on 13 July 2026, and Phase 1, DFARS 252.204-7012 and NIST SP 800-171 remain in force ([Holland & Knight](https://hklaw.com/en/insights/publications/2026/07/dow-suspends-cmmc-phase-ii-requirements)).

## Consequences

- A site with CUI gives up real-time collection on the signals that carry it.
- The governance agent refuses a CUI label on a signal that a real-time node collects.
- The aerospace pilot in Phase 5 waits for validated modules.
- Which operating environments each module's certificate covers is checked before any claim is made.
- The question of a validated real-time kernel goes to Canonical ([ADR-052](ADR-052-ubuntu-now-debian-fallback.md)).

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Enclave images on Ubuntu 24.04 meanwhile | A second base doubles the image work and breaks ADR-005's single base. |
| Wait for Canonical's answer | It leaves the enclave design undecided for an unknown time. |
| Drop FIPS and CUI from the plan for now | The kernel rule costs nothing to record and shapes the enclave from the start. |

[Back to the ADR index](README.md)
