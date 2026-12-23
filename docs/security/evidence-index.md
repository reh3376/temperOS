# Evidence index for IEC 62443-4-1

Version 1, 2026-12-13.

IEC 62443-4-1 sets 47 requirements for a secure development lifecycle, in eight practices. [Spec 40, section 9](../temperOS-design-package/specs/40-security.md#9-secure-development-lifecycle-iec-62443-4-1) commits temperOS to them and asks that the evidence is recorded from the first commit of code, so that it does not have to be made again later. This page is that record's index: for each requirement, the file an assessor would be shown.

**It lists only what exists.** A requirement with nothing on file has no row. Of the 47, 17 have a row, and every one of the 17 is met only in part. The other 30 have nothing yet.

**It is not an assessment, and it does not quote the standard.** The "What it asks" column is this project's short wording, taken from public descriptions of the standard, chiefly the Civil Infrastructure Platform's published [assessment result](https://cip-documents.readthedocs.io/en/latest/iec-62443-assessment/iec-62443-4-1/iec-62443-4-1-assessment-result.html) and [process description](https://cip-documents.readthedocs.io/en/latest/process/secure_development_process.html). Each row is checked against the standard's own text before it is used in an assessment.

## Practice 1: security management

| Id | What it asks, in short | What is on file | What is missing |
|---|---|---|---|
| SM-1 | A documented development process | The working rules in [CLAUDE.md](../../CLAUDE.md) and the [gates](../../.claude/skills/gates/SKILL.md): a stop before building and a stop before pushing, the checks before every push, the owner's review and merge | Nothing about a release, because there is none |
| SM-2 | Who is responsible for what | One owner reviews, approves and merges every change ([CLAUDE.md](../../CLAUDE.md), rules 6 to 8), receives every report ([security policy](../../SECURITY.md)) and accepts every risk ([template](threat-model-template.md), rule 5) | No second person, so nothing is separated |
| SM-7 | A development environment that is protected | Secrets are scanned for before every push ([CLAUDE.md](../../CLAUDE.md), rule 3). The CI job's rights and pins are in [ci.yml](../../.github/workflows/ci.yml), and the reader's [threat model](../../agents/c14n/THREAT-MODEL.md) covers the job (T-14, T-15) | Nothing technical protects `main` (gap G-07), and the pull request workflow has a weakness (gap G-06) |
| SM-9 | Security of components that come from outside | The reader's [threat model](../../agents/c14n/THREAT-MODEL.md), section 5, lists every outside component, its pin and whether it runs code. [Cargo.lock](../../agents/Cargo.lock) pins the crates | No audit and no record of a review (gap G-03) |
| SM-11 | Security issues found during development are assessed and addressed before release | [How a vulnerability is handled](vulnerability-handling.md), section 1, takes the project's own findings by the same route as a report. Open ones are the gaps of a threat model | No release, so no check before one |
| SM-12 | The process is shown to have been followed | The commit message of each change says which checks ran, in a `Checks:` line ([CLAUDE.md](../../CLAUDE.md), rule 4), and CI runs on every push | The two commits that set the repository up, before the rule, have no such line, and neither do the owner's merge commits. No periodic review of the record |

## Practice 2: specification of security requirements

| Id | What it asks, in short | What is on file | What is missing |
|---|---|---|---|
| SR-2 | A threat model for each product, kept up to date | The [template](threat-model-template.md), the [first model](../../agents/c14n/THREAT-MODEL.md), for the reader and its build path, and the [second](../../tests/machine/THREAT-MODEL.md), for the test machine | A model for each FxTS contract and each role. None of those exists yet |

## Practice 4: secure implementation

| Id | What it asks, in short | What is on file | What is missing |
|---|---|---|---|
| SI-1 | Implementation is reviewed for security | The owner reads every change before merging it ([CLAUDE.md](../../CLAUDE.md), rule 7) | No checklist for that review, and no record of what was looked at |
| SI-2 | Secure coding standards | `unsafe` code is forbidden for the whole workspace ([agents/Cargo.toml](../../agents/Cargo.toml)), and CI fails on any lint warning and on unformatted code ([ci.yml](../../.github/workflows/ci.yml)) | No written standard beyond those three rules |

## Practice 5: security verification and validation testing

| Id | What it asks, in short | What is on file | What is missing |
|---|---|---|---|
| SVV-2 | Each mitigation of the threat model is tested | The reader's [threat model](../../agents/c14n/THREAT-MODEL.md), section 6, names the tests that hold each threat, and a test fails when a named test is not one the test binary runs. The test machine's [threat model](../../tests/machine/THREAT-MODEL.md) does the same, with a test of its own. No test shows that a named test can fail for the reason the model gives | Seven open gaps in the reader's model and eight in the test machine's, where nothing is tested |
| SVV-3 | Testing for vulnerabilities, fuzzing included | Two fuzz runs and a measurement of time and memory, made once by hand, in the reader's [threat model](../../agents/c14n/THREAT-MODEL.md), section 10 | Nothing repeats them. The fuzz target is not in the repository (gap G-01) |

## Practice 6: management of security-related issues

| Id | What it asks, in short | What is on file | What is missing |
|---|---|---|---|
| DM-1 | A way to receive reports of security issues | The [security policy](../../SECURITY.md) and [how a vulnerability is handled](vulnerability-handling.md), sections 1 and 2 | The private form has not been tried with a real submission |
| DM-2 | Reports are reviewed | [How a vulnerability is handled](vulnerability-handling.md), section 3 | No report has been handled yet |
| DM-3 | Issues are assessed: severity, cause, related issues | The same, section 4 | The same |
| DM-4 | Issues are addressed | The same, section 5 | No private path for a fix |
| DM-5 | Issues are disclosed | The same, section 6 | No release to publish an update for |
| DM-6 | The handling of issues is itself reviewed | The same, section 10. The next reading is due by 2027-12-13 | No reading has taken place yet |

## Nothing on file yet

- Practice 1: SM-3, SM-4, SM-5, SM-6, SM-8, SM-10, SM-13.
- Practice 2: SR-1, SR-3, SR-4, SR-5. The design package holds security requirements as a design ([Spec 40](../temperOS-design-package/specs/40-security.md)), and they are not yet set out per product.
- Practice 3, secure by design: SD-1 to SD-4.
- Practice 5: SVV-1, SVV-4, SVV-5.
- Practice 7, security update management: SUM-1 to SUM-5. There is no release.
- Practice 8, security guidelines: SG-1 to SG-7. There is no product to write them for.

## Changes

- 2026-12-13: version 1.
- 2026-12-13: the test machine's threat model is added to SR-2 and SVV-2.
