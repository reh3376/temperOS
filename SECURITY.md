# Security policy

temperOS has no release yet. This policy covers what the repository holds today: the design documents and the first code, the Rust reader in [agents/c14n](agents/c14n/). One person maintains the project, and the policy promises only what one person can keep.

## Report a vulnerability in private

Use GitHub's private vulnerability reporting for this repository:

**<https://github.com/reh3376/temperOS/security/advisories/new>**

It is the only private channel. Your report reaches the maintainer and nobody else. There is no security mailbox yet. [Spec 40](docs/temperOS-design-package/specs/40-security.md#9-secure-development-lifecycle-iec-62443-4-1) names temperos.dev as the home of this policy. Until that site exists, this file is the policy.

Do not put a vulnerability in a public issue, a pull request or a discussion. If you cannot use GitHub's form, open a public issue that says only that you have a security report and how to reach you, with no details.

## What to put in the report

1. The commit you tested (`git rev-parse HEAD`).
2. What you ran, and the input. For the reader, attach the document's bytes as a file or in base64: some faults do not survive a copy and paste.
3. What happened, and what you expected.
4. What you think an attacker gains.
5. Whether anyone else knows, and any date on which you plan to publish.

## What happens next

| Step | Target |
|---|---|
| You get an acknowledgement | Within 3 business days |
| A fix or a written mitigation, for a critical vulnerability | Within 7 days of the acknowledgement |
| The same, for a high one | Within 30 days |
| The same, for a medium or a low one | Within 90 days |

These are targets, not promises. There is no on-call, so a report sent while the maintainer is away waits until the maintainer is back. If a target will be missed, you are told before it passes, with a new date.

The acknowledgement says when you will hear whether the report is accepted. Severity is scored with CVSS 4.0. [How a vulnerability is handled](docs/security/vulnerability-handling.md) describes every step, from the report to the published advisory.

Reports are read by the maintainer. The coding agents that work in this repository do not read a report unless the maintainer hands it to them, and they never reply to a reporter.

## Disclosure

Disclosure is coordinated. The advisory is published when the fix is on `main`, and you are credited in it unless you ask not to be. If no fix is ready 90 days after the acknowledgement, you and the maintainer agree what is published and when.

## Scope

In scope:

- the code in this repository: today the reader in `agents/c14n` and the fetch script in `contracts/`;
- the workflows in `.github/workflows/`;
- a design in `docs/` that would be insecure if it were built as written.

Out of scope:

- Forge, which the reader is held to. Forge has [its own policy](https://github.com/reh3376/forge/blob/main/SECURITY.md);
- Ubuntu, the Rust toolchain and the crates this code depends on. Report those to their own projects. If the fault also reaches temperOS, a report here is welcome too;
- a scanner's output with no way shown to reach the fault;
- anything that needs access to a system you do not own. Test only against your own copy.

## Supported versions

There is no release. Only `main` receives fixes. This section changes with the first release.

## Not in place yet

As of 2026-12-13:

- No release, so no security updates, no signed artefacts and no support period.
- No security mailbox and no encryption key for reports.
- No on-call.
- No private path for preparing a fix. Until a release exists, a fix is made in the open, so the fix and the advisory become public together. The private path is designed before the first release.
- No bug bounty.
- No procedure for the reporting duties of the EU Cyber Resilience Act. [Spec 40](docs/temperOS-design-package/specs/40-security.md#9-secure-development-lifecycle-iec-62443-4-1) requires one before any sale in the EU.
