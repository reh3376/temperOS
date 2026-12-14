# Threat model template

Template version 1, 2026-12-13.

A threat model says what a component protects, where data it does not trust comes in, what could go wrong at each of those places, and what stops it. This page says how one is written here. The first is [the reader's](../../agents/c14n/THREAT-MODEL.md), and it is the worked example.

## The rules

1. **One model per FxTS contract and per role**, and one per component that reads data it does not trust ([Spec 40, section 9](../temperOS-design-package/specs/40-security.md#9-secure-development-lifecycle-iec-62443-4-1)). The model is a file named `THREAT-MODEL.md` beside what it models, so a change to the code and the change to its model are one commit.
2. **It is written before the component is used**, and it is true for the commit it sits in. It describes what exists. What is planned goes in the design package.
3. **It is read again** when the component, its inputs, its dependencies or its build path change, when a vulnerability is handled in it, and at least once a year. A read that changes nothing still adds a dated line to the model's changes.
4. **Every threat has one of three answers:** something that stops it and a test that fails without it, an open gap, or a risk the owner has accepted. A threat with none of the three is not finished.
5. **Only the owner accepts a risk.** The model puts a risk forward, and the owner accepts it by merging the change that adds it.
6. **Ids are stable and are never used again.** Threats are `T-01`, `T-02` and so on, gaps are `G-01`, accepted risks are `A-01`. A threat that no longer applies keeps its row, and its "Held by" cell begins "Withdrawn", with the date and the reason. A gap that is closed keeps its row, and its last cell, "State", begins "Closed", with the date and the commit. A closed gap holds nothing: every threat it held needs another answer.
7. **An id begins a table row only where it is defined.** A test reads the model by that rule.
8. **Measurements are not tests.** A fuzz run or a timing made by hand goes in "What was observed", with its date, its tools and what it asserted. Nothing may be held by an observation: it becomes a test, or the threat keeps a gap.
9. **A test holds the model to the code.** For the reader it is `tests::model::the_model_names_only_what_exists`. It fails when the model names a test that the test binary does not run (the binary is asked for its tests, and for those it ignores), names a line that is not a whole line of the CI workflow, leaves a threat with no test, no line of CI, no open gap and no accepted risk, or was reviewed at another Forge pin than the one in git. A new model gets the same test, in its own language.
10. **That test checks names, and a person checks meaning.** It does not show that a named test can fail for the reason the model gives, or that a named line of CI does what the model says of it. It catches a model and its code drifting apart, not a change made to deceive it. Where a model states a fact about the code that a test can hold, such as what a CI job may do or which functions a library offers, it gets a test of its own, named in "Held by". The rest is for whoever reviews the change.

## How a threat is found

Walk each crossing of the picture: each arrow where data passes from a party that is trusted less to one that is trusted more. At each crossing ask the six questions below. An answer of "does not apply" is written down with its reason.

| Question | In plain words |
|---|---|
| Spoofing | Can something pretend to be the sender? |
| Tampering | Can the data, or the code, be changed on the way? |
| Repudiation | Can someone do this and later deny it? |
| Information disclosure | Can something be read that should not be? |
| Denial of service | Can it be stopped, slowed or filled up? |
| Elevation of privilege | Can it be made to do more than it is allowed? |

## How severity is scored

Each threat gets a CVSS 4.0 base score: how bad it is if what stops it fails. The score says nothing about how likely that is. The vector is written down, so that anyone can check the score, and the score is computed by a tool, not by hand. A library or a contract has no deployment of its own, so it is scored for its worst reasonable use, and the model says which use that is.

## How "Held by" is written

| Written as | Means | Checked by the test |
|---|---|---|
| `tests::module::name` in backticks | A test of the component that fails when the mitigation is removed | The test binary lists it, and does not ignore it |
| `ci:` and a space, then text, in backticks | A line of the CI workflow that holds the mitigation | The text is a whole line of the workflow, or the whole of what a step runs or uses, comments aside. It stands in the component's own job or at the top of the workflow: the same words in another job do not count |
| `G-` and a number | An open gap | The model defines it, and it is not closed |
| `A-` and a number | An accepted risk | The model defines it |

## The sections of a model

Copy these headings. A section that does not apply stays, and says why in one line.

### Header

A table: what is modelled and its version, the model's version and date, the commit it was written against, the Forge pin it was reviewed at when the component reads Forge, the template's version, who reviewed it, and when it is read next.

### Conclusions

Three to five numbered sentences. A reader who stops here knows the worst threat, what holds it, and what is open.

### 1. Scope

What is in and what is out, each as a list. Whatever is out says where it is modelled, or that it is not.

### 2. What it is for, and what is protected

Two paragraphs at most, then a table of assets: each asset, and what an attacker wants with it. Say plainly which secrets and which state the component holds, or that it holds none.

### 3. The picture

One data-flow picture, drawn with Mermaid. It shows the outside parties, the processes, the data stores and the trust boundaries, and it numbers each crossing. Four tables follow it: outside parties and whether each is trusted, processes and the rights each runs with, data stores and what each holds, and crossings and what crosses.

### 4. Interfaces

The programming interface, the protocols, the files, the accounts and secrets, and the physical ports, debug ports and board connections. "None" is an answer.

### 5. Code that is not written here

Every component that is linked in or that runs while the component is built or tested: what pins it, whether it is linked into what ships, and whether it runs code at build or test time.

### 6. Threats

One table per crossing, with these columns: the id, the threat, the score, what stops it, and "Held by" last. Under each table, one line for what was considered and left out.

### 7. Gaps

A table: the id, the gap, the threats it leaves open, since when, and its state last: "Open", or "Closed" with the date and the commit. A gap is the owner's to place in the order of work.

### 8. Accepted risks

A table: the id, the risk, why it is accepted, and the threats it answers.

### 9. What a user of the component must do

The duties the component cannot carry for its caller, numbered. If nothing holds them yet, a gap says so.

### 10. What was observed

Measurements made by hand: the date, the machine, the tools and their versions, what was asserted and what was seen. Enough that someone else could repeat it.

### 11. Security issues found while writing the model

A numbered list. "None" is an answer. A vulnerability found here is handled as [any other](vulnerability-handling.md), not written into a public file first.

### 12. Changes

A dated line for every version and for every read that changed nothing.

### Appendix: the CVSS 4.0 vectors

A table with the score first, then the threat's id, then the vector.

## What the standard asks, and where the model answers

IEC 62443-4-1 asks for a threat model in its requirement SR-2. The list below is this project's short wording of what that requirement asks, taken from public descriptions of it. It is not the standard's text, and it is checked against the standard before any assessment.

| What is asked | Section |
|---|---|
| The flow of information through the component | 3 |
| Trust boundaries | 3 |
| Processes | 3 |
| Data stores | 3 |
| Outside parties it deals with | 3 |
| Protocols, inside and outside | 4 |
| Physical ports that can be reached, debug ports included | 4 |
| Board connections that could be used to attack the hardware | 4 |
| Ways in for an attack, on the hardware too where there is any | 3 and 6 |
| Threats and their severity, by a scoring system such as CVSS | 6 and the appendix |
| What is done about each threat | 6, 7 and 8 |
| Security issues found | 11 |
| Code from others that is linked in | 5 |
| Reviewed by the people who build it, and read again at least yearly | The header and 12 |

## Changes

- 2026-12-13: version 1.
- 2026-12-13: a line of CI counts only in the component's own job or at the top of the workflow. The workflow gained a second job that holds some of the same lines, and a model's test took a line from either. No model written by version 1 changes, so the version stays 1.
