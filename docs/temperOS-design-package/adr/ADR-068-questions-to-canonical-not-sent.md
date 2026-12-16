# ADR-068: The questions to Canonical are not sent, and the Ubuntu Pro questions wait for a release

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-15 |
| Decider | Roger Henley |
| Area | Delivery |
| Amends | [ADR-042](ADR-042-canonical-agreement.md), [ADR-049](ADR-049-phase-0-in-two-parts.md), [ADR-052](ADR-052-ubuntu-now-debian-fallback.md) |
| Related | [ADR-060](ADR-060-cui-on-generic-kernel-fips-when-validated.md), [ADR-062](ADR-062-commercial-decisions-held-open.md) |

## Decision

1. The written questions to Canonical are not sent. Part A of Phase 0 no longer holds them, and the roadmap's exit criterion for them is withdrawn.
2. Part A is done. Its two other exit criteria were met on 2026-12-07 and 2026-12-09. Part B may start.
3. Two of the seven questions are dropped: whether a rebranded image built from Ubuntu's packages may be redistributed, and what must be removed from inside it.
4. The other five are about Ubuntu Pro. They are kept as one action with no date, and are asked only when a release that uses Ubuntu Pro is planned: packages from Pro repositories inside images, devices that never attach, hardware Canonical has not certified, a dated FIPS roadmap for 26.04 that includes the real-time kernel, and what the device fee covers.
5. An agreement with Canonical is not a condition of building temperOS. Whether one is sought is decided with point 4.
6. Unchanged: development builds use Ubuntu 26.04 LTS packages and do not leave the owner's machines, Debian is the recorded fallback, and the image definition stays portable ([ADR-052](ADR-052-ubuntu-now-debian-fallback.md), points 1, 3 and 4).

## Context

ADR-049 put "written questions to Canonical" into Part A, and let nothing in Part B start before Part A was done, "except reading and bench preparation". ADR-052 decided that the questions "go to Canonical now" and listed the seven. A letter was drafted on 2026-12-07 and was not sent.

On 2026-12-15 the owner decided that the letter is not necessary: thousands of distributions are built on Linux without one. Asked how far that goes, the owner dropped the two questions on redistributing a rebranded image and kept the five on Ubuntu Pro for the day a release uses it.

Three facts bear on the decision:

- No step of Part B needs an answer. None of the seven questions has to be settled to build an image or to test one, and ADR-052 already keeps development builds on the owner's machines.
- The two dropped questions concern redistribution. Canonical's published policy, as ADR-042 and ADR-052 read it, stays on record, and this record does not read it again. What is withdrawn is asking Canonical about it now.
- The five kept questions concern a paid product. The design relies on Ubuntu Pro for long-life security maintenance ([ADR-062](ADR-062-commercial-decisions-held-open.md)) and for FIPS modules ([ADR-060](ADR-060-cui-on-generic-kernel-fips-when-validated.md)), and Canonical's public pages do not answer them.

## Consequences

- The core image, step S5 of the [Phase 0 work plan](../94-phase-0-plan.md), and the steps after it may start.
- Canonical has not been asked, so its view of a rebranded image built from its binaries is not known. The owner accepts that risk (R4 of the [risk register](../91-risks-and-actions.md)). If Canonical objects when a release is scoped, the fallback is Debian, which gives up Ubuntu Pro, Canonical's real-time kernel build and Canonical's FIPS modules ([ADR-052](ADR-052-ubuntu-now-debian-fallback.md)).
- Nothing is redistributed before a release is scoped. How a release ships, and on what terms, is decided then, beside the commercial decisions that [ADR-062](ADR-062-commercial-decisions-held-open.md) holds open. It no longer waits on an answer from Canonical, and it is listed with the open decisions of the [risk register](../91-risks-and-actions.md#3-open-decisions).
- A public mirror of the archive is redistribution and waits for the same decision. Part B uses a private copy.
- FIPS is promised only when validated ([ADR-060](ADR-060-cui-on-generic-kernel-fips-when-validated.md)). Until the question is asked, the date for 26.04 is whatever Canonical publishes.
- The roadmap, the Phase 0 work plan, the risk register, the executive summary and Spec 50 are brought in line with this record.

## Choices made on mechanics

- ADR-042, ADR-049 and ADR-052 keep their text. Only their status lines and their rows in the index change ([ADR-064](ADR-064-baseline-versions-merges-and-rules.md)).
- The roadmap keeps the number of the withdrawn exit criterion, so that criterion 3 keeps its number.
- The action keeps its id, A2, with its new wording, and the plan's step O1 stays in its table as withdrawn.
- The baseline stays at version 0.3, which holds the decisions made while Phase 0 is carried out.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Send the letter as drafted | The owner judged it unnecessary for building a distribution, and no step of Part B needs an answer. |
| Keep the exit criterion and let Part B start anyway | Part A would stay open on a criterion nobody means to meet, and the plan would disagree with the record it serves. |
| Drop all seven questions | The design relies on Ubuntu Pro for long-life maintenance and for FIPS, and its terms for devices that never attach are not public. |

[Back to the ADR index](README.md)
