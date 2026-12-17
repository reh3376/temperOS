# Threat model: the reader of Forge's canonical form, and the path that builds it

| Field | Value |
|---|---|
| Models | The crate `fxts-c14n` in this folder, version 0.1.0, and the path that builds and tests it |
| Model version | 1 |
| Date | 2026-12-13 |
| Written against | Commit `9326862` of this repository |
| Forge pin reviewed | `d647775e17bb7e96ec81d81cff815f19dac98405` |
| Template | [Threat model template](../../docs/security/threat-model-template.md), version 1 |
| Reviewed by | The owner, by merging the change that adds this version |
| Next review | When the reader, its inputs, its dependencies, the CI job or the Forge pin change, and by 2027-12-13 at the latest |

## Conclusions

1. **The threat that matters most is disagreement.** A document that this reader and Forge's readers answer differently lets two parties hold different content under one hash. It scores 9.2. Twelve tests hold the agreement, and three more show that the tests catch a reader broken on purpose.
2. **No input was found that makes the reader panic, hang or grow without bound.** Two fuzz runs made 140 million reads and found none. The slowest document at the size limit took 7.8 ms, and the largest peak of heap memory was 17.2 MB, 65 times the document. This was observed once, by hand. It is not a test, because the fuzz target is not in the repository (gap G-01).
3. **The build path is trusted more than it is checked.** Forge's Python code, the crates below `sha2`, the toolchain and the runner image all run with the rights of whoever runs the tests. They are pinned, and the pins are read by the owner. Nothing audits them (gaps G-02 and G-03, accepted risks A-02 to A-04).
4. **The reader has no caller yet.** Five duties fall to whoever calls it first (section 9), and nothing holds them until that code exists (gap G-04).
5. **Seven gaps are open and four risks are put to the owner for acceptance.** Two of the gaps lie outside this model's scope and are recorded here so that they are not lost.

## 1. Scope

**In scope:**

- the library: [src/lib.rs](src/lib.rs), one public function, `read`;
- its tests, which run Forge's own Python reader: [src/tests/](src/tests/) and [tests/forge_answers.py](tests/forge_answers.py);
- the fetch of Forge at the pinned commit: [contracts/fetch_forge.py](../../contracts/fetch_forge.py) and [contracts/forge.pin](../../contracts/forge.pin);
- the crates the library and its tests are built from: [Cargo.lock](../Cargo.lock);
- the toolchain: [rust-toolchain.toml](../rust-toolchain.toml);
- the CI job that runs the checks: [ci.yml](../../.github/workflows/ci.yml).

**Out of scope:**

- the workflow that opens pull requests (`auto-pr.yml`) and the repository's settings. Two findings about them are recorded as gaps G-06 and G-07;
- Forge itself. It defines the form and holds its own two readers to it;
- a verifier. Whether a recorded hash is the right one is a verifier's question, and there is none here;
- the FxTS governance agent, which will call the reader and is not built.

## 2. What the reader is for, and what is protected

Forge defines `sha256-c14n-v1`: a function from bytes to either canonical bytes and their digest, or exactly one cause for refusing them. Every hash in Forge is taken over those canonical bytes. This crate is a third reader of the form, in Rust, for temperOS's governance agent. It is held to Forge's vectors, and, where the vectors are silent, to Forge's own Python reader at the pinned commit ([ADR-050](../../docs/temperOS-design-package/adr/ADR-050-fxts-work-pulled-forward.md)).

The reader holds no secret and no state. It has no key, opens no file and no socket, and keeps nothing between calls. The CI job holds no secret either.

| Asset | What an attacker wants |
|---|---|
| The answer: canonical bytes, digest and spec hash, or the cause | A different answer from the one Forge's readers give for the same bytes |
| The process that calls the reader | To stop it: a panic, a hang, or memory used up |
| The reference the tests compare against | A wrong reference, so that the tests prove agreement with the wrong thing |
| The built library | Code in it that the source does not show |
| The machine that runs the tests | To run code on it |

## 3. The picture

```mermaid
flowchart LR
    subgraph OUT["Outside: not trusted"]
        E1["E1 Author of a document"]
        E5["E5 A push, or a pull request from a fork"]
    end
    subgraph UP["Upstream: trusted at a pin"]
        E2["E2 Forge repository on GitHub"]
        E3["E3 crates.io"]
        E4["E4 Rust toolchain servers"]
        E6["E6 GitHub Actions: runner image and checkout action"]
    end
    subgraph CALLER["The calling process, not built yet"]
        P0["P0 Caller"]
        P1["P1 read"]
    end
    subgraph BUILD["Build and test: a developer's container or the CI runner"]
        P2["P2 fetch_forge.py"]
        D1[("D1 .forge at the pinned commit")]
        P3["P3 cargo: build and test"]
        P4["P4 Forge's Python reader"]
        D2[("D2 The pins, in git")]
    end
    E1 -- "C1 bytes" --> P0
    P0 -- "C1 bytes" --> P1
    P1 -- "C2 answer" --> P0
    E2 -- "C3 git over HTTPS" --> P2
    P2 --> D1
    D1 -- "C4 test data and Python code" --> P3
    P3 -- "documents" --> P4
    P4 -- "answers" --> P3
    E3 -- "C5 crates" --> P3
    E4 -- "C6 compiler and standard library" --> P3
    E5 -- "C7 code to run" --> P3
    E6 -- "C7 image and action" --> P3
    D2 --> P2
    D2 --> P3
```

| Id | Outside party | Trusted |
|---|---|---|
| E1 | The author of a document: whoever's bytes reach the caller | No |
| E2 | The Forge repository on GitHub, `reh3376/forge` | At the pinned commit only |
| E3 | crates.io | For the versions and checksums in `Cargo.lock` only |
| E4 | The Rust toolchain's servers, through `rustup` | For the version in `rust-toolchain.toml` |
| E5 | Whoever pushes a commit or opens a pull request from a fork | No |
| E6 | GitHub Actions: the runner image `ubuntu-24.04` and the action `actions/checkout` | The action at one commit id. The image as GitHub ships it |

| Id | Process | Runs with |
|---|---|---|
| P0 | The caller. The first will be the FxTS governance agent | Its own rights |
| P1 | `read`, inside the caller's process | The caller's rights. It opens no file and no socket |
| P2 | `contracts/fetch_forge.py`, which runs `git` | The rights of whoever runs the checks |
| P3 | `cargo`: it compiles the crates, runs their build scripts and runs the tests | The same |
| P4 | Forge's Python reader, which the tests start as `python3 -I -B` | The same |

| Id | Data store | Holds |
|---|---|---|
| D1 | `.forge/<commit>/`, ignored by git, made by P2 | Forge's definition, vectors, list of causes, Python reader and JSON documents at the pinned commit |
| D2 | The pins, in git | `contracts/forge.pin`, `agents/Cargo.lock`, `agents/rust-toolchain.toml`, and the action's commit id in `ci.yml` |

| Id | Crossing | What crosses |
|---|---|---|
| C1 | E1 to P0 to P1 | The document's bytes. Nothing about them is trusted |
| C2 | P1 to P0 | The answer |
| C3 | E2 to P2 to D1 | Forge's files, by `git` over HTTPS |
| C4 | D1 to P3 and P4 | Test data, and Python code that is run |
| C5 | E3 to P3 | The source of the crates. Some run a build script |
| C6 | E4 to P3 | The compiler and the standard library |
| C7 | E5 and E6 to P3 | The code the CI job runs, and what it runs on |

## 4. Interfaces

- **Programming interface.** One function, `read(&[u8]) -> Result<Document, Refused>`. A `Document` gives the canonical bytes, the digest and the spec hash. A `Refused` gives one of fifteen causes and a byte offset, and nothing of the input. Six constants give the limits.
- **Protocols.** The reader speaks none. The build path uses `git` over HTTPS (C3), cargo's registry over HTTPS (C5) and `rustup` over HTTPS (C6).
- **Files.** The reader reads none. The tests read the pins, D1 and files of this repository.
- **Physical ports, debug ports and board connections.** None. This is a library.
- **Accounts and secrets.** None in the reader. The CI job's token can only read (`contents: read`), and the checkout does not keep it.

## 5. Code that is not written here

| Component | Pin | Linked into the library | Runs at build or test time |
|---|---|---|---|
| `sha2` 0.11.3, the digest | Exact version, default features off, checksum in `Cargo.lock` | Yes | No build script |
| Below `sha2`: `digest` 0.11.3, `block-buffer` 0.12.2, `crypto-common` 0.2.2, `hybrid-array` 0.4.16, `typenum` 1.20.1, `cfg-if` 1.0.5, `cpufeatures` 0.3.1, and `libc` 0.2.191 on aarch64 only | Checksums in `Cargo.lock` | Yes | `libc` runs a build script |
| For the tests only: `serde_json` 1.0.157, `serde_core` 1.0.230, `itoa` 1.0.19, `memchr` 2.8.4, `zmij` 1.0.23 | Checksums in `Cargo.lock` | No | `serde_json`, `serde_core` and `zmij` run build scripts |
| Rust 1.100.1: the compiler and the standard library | Version in `rust-toolchain.toml` | Yes | Yes |
| Forge: the definition, the vectors, the list of causes, the Python reader | Commit id in `contracts/forge.pin` | No | The Python reader runs in the tests |
| `python3` and `git` of the machine that runs the checks | The runner image, in CI | No | Yes |
| `actions/checkout` and the runner image | A commit id, and the label `ubuntu-24.04` | No | Yes, in CI |

This crate forbids `unsafe` code. Its dependencies do not: a text search finds `unsafe` in `sha2`, `block-buffer`, `cpufeatures`, `hybrid-array` and `libc`. Six more entries of `Cargo.lock` are never compiled for this crate, and on x86-64, where CI runs, neither is `libc`.

## 6. Threats

**How severity is scored.** Each threat has a CVSS 4.0 base score: how bad it is if what stops it fails. The score says nothing about how likely that is. A library has no deployment of its own, so each threat is scored for the worst reasonable use: a caller that takes documents from a network, from a party it has not authenticated. The scores are computed with the `cvss` library, version 3.6, not by hand. The vectors are in the appendix. Every score is rescored when the first caller exists.

**How to read "Held by".** A name such as `tests::vectors::every_boundary_vector` is a test of this crate, and a name that begins `ci:` is a whole line of the CI workflow, in the `agents` job or at the top of the workflow. `G-` is a gap that is open (section 7) and `A-` is an accepted risk (section 8). A test of this crate, `tests::model::the_model_names_only_what_exists`, fails when a test named here is not one the test binary runs, when a line named here is not a line of the workflow, and when a threat is left with nothing. It checks names. It does not show that a named test can fail for the reason given here: whoever reviews a change to this file or to the code checks that.

### C1: a document's bytes reach the reader

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-01 | A document that this reader and Forge's readers answer differently: one reads it and the other refuses it, or both read it and give different canonical bytes, or both refuse it with different causes | 9.2 | The reader is written from the definition, reads once from left to right, and uses no JSON library and no floating point. It is compared with Forge's vectors and with Forge's Python reader on 20,000 generated documents and four other sets | `tests::vectors::every_boundary_vector`, `tests::vectors::every_generated_vector`, `tests::vectors::every_character_in_both_spellings`, `tests::vectors::every_spec_hash_stored_in_forge`, `tests::vectors::the_causes_are_the_governed_list`, `tests::vectors::canonical_bytes_read_again_give_themselves`, `tests::compare::agrees_with_forge_on_every_json_file_in_forge`, `tests::compare::agrees_with_forge_on_every_pair_of_ascii_keys`, `tests::compare::agrees_with_forge_on_every_pair_of_faults`, `tests::compare::agrees_with_forge_on_inputs_written_by_hand`, `tests::compare::agrees_with_forge_on_generated_documents`, `tests::compare::the_sets_reach_every_cause`. That the tests catch a wrong reader: `tests::faults::a_reader_with_one_rule_broken_is_caught`, `tests::faults::a_reader_with_a_limit_moved_is_caught`, `tests::faults::a_writer_broken_in_one_way_is_caught`. Not held: G-05 |
| T-02 | A document that makes the reader panic, so that the caller's process stops | 8.7 | Every index and slice is checked by the language, and `unsafe` is forbidden, so a fault is a panic and never memory corruption. The positions are in bounds by the way the parser moves | `tests::compare::agrees_with_forge_on_generated_documents` and `tests::compare::agrees_with_forge_on_every_pair_of_faults` would fail on a panic, for the documents they hold. For any other bytes: G-01 |
| T-03 | Nesting so deep that the stack overflows, which no caller can catch | 8.7 | Reading and writing keep stacks of their own on the heap and never recurse. More than 32 open containers is refused | `tests::vectors::every_boundary_vector`, `tests::faults::a_reader_with_a_limit_moved_is_caught` |
| T-04 | A document within the limits that costs far more time or memory than its size suggests | 6.9 | The size is checked first, before anything is read. One pass, one sort per object, and a key set whose hash is seeded at random | `tests::vectors::the_limits_are_the_vectors`, `tests::faults::a_reader_with_a_limit_moved_is_caught`. No test measures time or memory: G-01 |

Considered and not listed: the reader discloses nothing, because it holds nothing and a refusal carries a cause and an offset only. It cannot be made to write anywhere, because it opens nothing.

### C2: the answer reaches the caller

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-05 | The answer is taken for more than it is: a caller treats "read" as "verified", or trusts the document's own `integrity` member | 8.9 | The crate has no verifying function and reads no hash method. The spec hash leaves out `integrity` whatever it holds | `tests::model::the_library_offers_only_these_functions`, `tests::vectors::the_library_knows_no_method_name`. The caller's part: G-04 |
| T-06 | Canonical bytes are longer than the caller expects: up to six times the size limit, so that reading them again is refused, or a buffer sized by the limit is too small | 6.3 | Nothing in the reader. It is a property of the form | A-01. The caller's part: G-04 |

### C3 and C4: Forge's files are fetched, and its code is run

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-07 | The files fetched are not those of the pinned commit | 9.2 | The fetch asks for the commit by its id, and git names content by its hash. Before a fetch is moved into place the script checks the commit, that no fetched file changed, that every file the checks read is there, and the number of hashed documents | `ci: python3 -I ../contracts/fetch_forge.py`, `tests::vectors::every_spec_hash_stored_in_forge`. The script has no test of its own: G-02 |
| T-08 | The fetched tree is changed after the fetch, or a file is added to it, by something else on the machine | 5.4 | Nothing between one fetch and the next. CI fetches into a fresh runner every time | G-02 |
| T-09 | The pin is moved to a commit, or to a repository, that holds hostile code, which the tests then run | 7.1 | The pin is one file in git. It moves only at a gate, as its own change, and the owner reads it | A-02 |
| T-10 | Forge, or the pinned commit, cannot be reached, so no check can pass | 5.1 | Nothing. The tests fail and never skip, by design | A-03 |

The tests read Forge's test data with `serde_json` and decode it with code of their own that does not confine a file path or bound a count. That code is not in the library, and only a hostile pinned commit reaches it: it is part of T-09.

### C5 and C6: the crates and the toolchain

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-11 | A crate is replaced at the registry, or a hostile version is published and taken up | 8.9 | `Cargo.lock` is in git with a checksum for every crate, CI refuses to build if it would change, `sha2` is pinned to one exact version with its default features off, and the library links eight crates on x86-64, where CI runs, and nine on aarch64, where `cpufeatures` brings in `libc` | `ci: cargo clippy --all-targets --locked -- -D warnings`, `ci: cargo test --locked`. What the crates hold is not audited: G-03 |
| T-12 | The digest is wrong: a fault in the digest crate, or a hostile one | 8.9 | The digest is tested against published examples of SHA-256, and every vector and every hash stored in Forge is reproduced through it | `tests::vectors::the_digest_is_sha256`, `tests::vectors::every_boundary_vector`, `tests::vectors::every_spec_hash_stored_in_forge` |
| T-13 | The compiler or the standard library is not what the pin names | 9.5 | The version is pinned in git, and `rustup` checks what it downloads | `ci: rustup toolchain install "$channel" --profile minimal --component rustfmt --component clippy`, A-04 |

### C7: code runs in the CI job

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-14 | Code from a pushed commit, or from a fork's pull request, runs on the runner and misuses what the job holds | 6.9 | The job holds nothing worth taking: its token can only read a public repository, the checkout does not keep the token, and the job uses no secret, cache or artifact | `tests::model::the_ci_job_is_as_the_model_says`, `ci: contents: read`, `ci: persist-credentials: false` |
| T-15 | The checkout action or the runner image is replaced upstream | 8.3 | The action is named by a commit id, which a moved tag cannot change. The image is named by a label that GitHub moves | `tests::model::the_ci_job_is_as_the_model_says`, `ci: actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1`, `ci: runs-on: ubuntu-24.04`, A-04. No alert reaches the project if the action is found at fault: G-03 |

Whether a first-time contributor's pull request needs approval before its job runs is a repository setting. It is not in git, so nothing here holds it.

## 7. Gaps

A gap is a threat, or part of one, that nothing holds yet. Each is the owner's to place in the order of work. A gap that is closed keeps its row and holds nothing.

| Id | Gap | Threats | Since | State |
|---|---|---|---|---|
| G-01 | No fuzz target is in the repository, and CI runs none. The runs in section 10 were made once, by hand. [Spec 40, section 9](../../docs/temperOS-design-package/specs/40-security.md#9-secure-development-lifecycle-iec-62443-4-1) asks for fuzzing in CI for parsers | T-02, T-04 | 2026-12-13 | Open |
| G-02 | The tests do not check the fetched tree: they look only for its `.git` folder. The fetch script checks tracked files and ignores files that were added, and it has no test of its own | T-07, T-08 | 2026-12-13 | Open |
| G-03 | Nothing in the repository checks the crates against published advisories. Dependabot alerts do, as a repository setting that is not in git, and they do not cover the checkout action: GitHub raises no alert for an action named by a commit id. There is no record that the crates' code was read. On aarch64, five of the nine crates in the library hold `unsafe` code, and four crates run a build script, three of them used only by the tests. On x86-64, where CI runs, `libc` is not built: four of the eight hold `unsafe` code, and the three build scripts are the tests' | T-11, T-15 | 2026-12-13 | Open |
| G-04 | The reader has no caller. The duties of section 9 are held by nothing until one exists | T-05, T-06 | 2026-12-13 | Open |
| G-05 | Forge's Go reader is not run here. Agreement with it rests on Forge holding both of its readers to the same vectors | T-01 | 2026-12-13 | Open |
| G-06 | Outside this model. `auto-pr.yml` leaves its token in the checkout, and a push to any branch can change a workflow file. If a token with more rights is ever put in the secret that workflow reads, whoever can push can read it | None | 2026-12-13 | Open |
| G-07 | Outside this model. Nothing technical protects `main`: there is no branch protection and no ruleset. That a change reaches `main` only through a pull request the owner has read is a working rule, not a control | None | 2026-12-13 | Open |

## 8. Accepted risks

A risk in this table is accepted by the owner when the owner merges the change that adds it.

| Id | Risk | Why it is accepted | Threats |
|---|---|---|---|
| A-01 | The canonical bytes of a readable document can be up to six times the size limit, and reading them again is then refused as too large | It is a property of the form as Forge defines it, and the reader agrees with Forge's. `tests::vectors::canonical_bytes_read_again_give_themselves` leaves such documents out for that reason | T-06 |
| A-02 | Forge is trusted at the pinned commit. Its Python code runs with the rights of whoever runs the tests | Forge defines the form, so there is nothing more trusted to compare against. The pin moves only at a gate, as its own change | T-09 |
| A-03 | A fetch that fails stops every check | A build that cannot be checked is better than one checked against nothing | T-10 |
| A-04 | The toolchain is pinned by version and not by content, and the runner image is whatever GitHub ships under its label | Pinning either by content is work for the image build in Phase 0, Part B, where the same question is answered for the whole image | T-13, T-15 |

## 9. What a caller must do

The reader cannot do these. Nothing holds them until a caller exists (G-04).

1. **Bound what it reads before it calls.** `read` refuses more than 262,144 bytes, but by then the caller has the bytes in memory.
2. **Not take a read for a verification.** `read` says what the bytes are in canonical form. Whether a recorded hash is the right one, which hash method a document names and who wrote it are a verifier's questions.
3. **Not size anything by the limit.** Canonical bytes can be six times the document: 1,572,824 bytes were measured for a document of 262,144.
4. **Decide what a panic does.** None was found, and none is proven impossible. A panic should stop one request, not the node.
5. **Bound how many documents are read at once.** One read at the size limit held up to 17.2 MB.

## 10. What was observed

These are measurements made once, by hand, on 2026-12-13, in a Linux container on an arm64 machine. They are not tests, and nothing repeats them (G-01).

### Fuzzing

The fuzz target calls `read` on the fuzzer's bytes and asserts five things: the canonical bytes are ASCII, the digest and the spec hash are 64 characters each, the canonical bytes are at most six times the input, canonical bytes within the size limit read again to themselves, and a refusal's offset lies inside the input. A panic, a read of more than 20 seconds or more than 2,048 MB of memory would have stopped a run.

| Run | Inputs | Seeds | Time, on six processes | Reads | Panics, timeouts, memory stops |
|---|---|---|---|---|---|
| Small | Up to 4,096 bytes | 1,144 of Forge's generated documents and boundary vectors | 907 s | 138,277,725 | 0, 0, 0 |
| At the limit | Up to 262,200 bytes | The fourteen documents of the next table | 909 s | 2,396,007 | 0, 0, 0 |

The tools were libFuzzer with the address sanitizer, through `cargo-fuzz` 0.13.2 and `libfuzzer-sys` 0.4.13, on Rust 1.102.0-nightly of 2026-12-12. The reader is pinned to Rust 1.100.1, and a fuzzer needs a nightly compiler, so the runs tested the same source under a newer compiler.

**The target can fail.** Run against a copy of the reader with one bounds check taken out of `hex4`, it found a panic in under a second: the nine bytes `{"a":"\u}`.

### Time and memory at the size limit

Sixteen documents were written to be costly, each as large as the limit allows. Two of them hold an `integrity` member, for which the reader writes the canonical form a second time: the adversarial review of this model found that they read slower than the same shapes without it. The reader was built with Rust 1.100.1 in release mode, and the heap was counted by an allocator that counts. The program takes the best of seven reads. It was run five times, and the time given is the slowest of the five. Other work on the machine was not stopped: in an earlier set of five runs one document's time moved by more than a third. The heap figures are counted, not timed, and were the same in every run.

| Document | Bytes | Answer | Time, ms | Peak heap, bytes | Times the document | Canonical bytes |
|---|---|---|---|---|---|---|
| An object of short distinct keys in shuffled order, with an `integrity` member | 262,137 | read | 7.77 | 5,771,596 | 22.0 | 262,137 |
| An array of nested one-element arrays, 31 deep, with an `integrity` member | 262,138 | read | 7.19 | 17,130,418 | 65.3 | 262,138 |
| An array of nested one-element arrays, 31 deep | 262,143 | read | 5.71 | 17,157,484 | 65.5 | 262,143 |
| An object of short distinct keys | 262,141 | read | 4.50 | 5,509,396 | 21.0 | 262,141 |
| An array of `0` | 262,143 | read | 4.03 | 10,879,204 | 41.5 | 262,143 |
| An array of `0.0001` | 262,143 | read | 3.04 | 5,804,840 | 22.1 | 262,143 |
| An array of `{}` | 262,144 | read | 2.85 | 10,748,136 | 41.0 | 262,144 |
| An array of `[]` | 262,144 | read | 2.67 | 10,748,136 | 41.0 | 262,144 |
| An array of 15-digit decimals | 262,140 | read | 1.45 | 2,009,964 | 7.7 | 262,127 |
| A string of U+007F | 262,144 | read | 1.33 | 2,359,648 | 9.0 | 1,572,824 |
| A string of four-byte characters | 262,144 | read | 0.76 | 1,311,072 | 5.0 | 786,416 |
| A string of `\u0000` | 262,142 | read | 0.34 | 328,040 | 1.3 | 262,142 |
| A string of surrogate pairs | 262,136 | read | 0.30 | 393,576 | 1.5 | 262,136 |
| White space around `{}` | 262,144 | read | 0.10 | 136 | 0.0 | 2 |
| One byte over the limit | 262,145 | `document-too-large` | 0.00 | 0 | 0.0 | none |
| 33 containers deep | 70 | `too-deep` | 0.00 | 3,189 | 45.6 | none |

The worst memory found comes from arrays that hold one value each: two bytes of brackets cost 128 bytes of heap. No shape was found that costs more per byte, and none is proven not to exist.

### Known vulnerabilities in the crates

`cargo audit` 0.23.0 checked the 21 entries of `Cargo.lock` against the 1,641 advisories of the RustSec database on 2026-12-13 and reported none. OpenSSF Scorecard 5.7.0, run on a copy of the tree, reported none either. It is one look on one day (G-03).

## 11. Security issues found while writing this model

1. No vulnerability was found in the reader.
2. Seven gaps were found (section 7). Two are outside this model's scope.
3. One property of the form is written nowhere a caller would read it: canonical bytes can be six times the size limit (A-01, and duty 3 of section 9).

## 12. Changes

- 2026-12-13: version 1. Before it was merged, three adversaries were set on it and on its test. They found no fault in the reader. They found that the test passed for models and workflows it should have refused, that two crate counts were true on aarch64 only, and that the timings matched no kept record. The test was corrected and extended, the counts now name both processor types, and the timings were measured again.
- 2026-12-13: read again, because the CI workflow gained a second job, `machine`, which runs the [test machine](../../tests/machine/README.md). Nothing in this model changed. The `agents` job is as it was. The new job is given no right, no secret and no action but the checkout, and `tests::model::the_ci_job_is_as_the_model_says` holds that for the whole workflow. What the new job runs is modelled [beside it](../../tests/machine/THREAT-MODEL.md). One thing about this model's test did change. The new job holds three lines that the `agents` job also holds, and the test took a named line from either job: with the `agents` job moved off its pinned runner, it still passed. A line this model names is now looked for in the `agents` job and at the top of the workflow only (`tests::model::a_model_broken_in_one_way_is_caught`).
- 2026-12-16: read again, because the CI workflow gained a third job, `art`, which holds the [art index](../../images/temper_images.md#the-index-of-the-pieces) to its laws. Nothing in this model changed. The `agents` job is as it was. The new job is given no right, no secret and no action but the checkout, and `tests::model::the_ci_job_is_as_the_model_says` holds that for the whole workflow. It runs one Python script of this repository with the standard library only, and it reads nothing that the reader or its tests read.

## Appendix: the CVSS 4.0 vectors

An id begins a row only where it is defined, so here the score comes first.

| Score | Threat | Vector |
|---|---|---|
| 9.2 Critical | T-01 | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.7 High | T-02 | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:H/SC:N/SI:N/SA:N` |
| 8.7 High | T-03 | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:H/SC:N/SI:N/SA:N` |
| 6.9 Medium | T-04 | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:L/SC:N/SI:N/SA:N` |
| 8.9 High | T-05 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 6.3 Medium | T-06 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:N/VA:L/SC:N/SI:N/SA:N` |
| 9.2 Critical | T-07 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N` |
| 5.4 Medium | T-08 | `CVSS:4.0/AV:L/AC:L/AT:P/PR:L/UI:P/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N` |
| 7.1 High | T-09 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:H/UI:A/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N` |
| 5.1 Medium | T-10 | `CVSS:4.0/AV:N/AC:L/AT:N/PR:H/UI:N/VC:N/VI:N/VA:L/SC:N/SI:N/SA:N` |
| 8.9 High | T-11 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:A/VC:H/VI:H/VA:H/SC:H/SI:H/SA:H` |
| 8.9 High | T-12 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 9.5 Critical | T-13 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:H/VI:H/VA:H/SC:H/SI:H/SA:H` |
| 6.9 Medium | T-14 | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:L/SC:N/SI:N/SA:N` |
| 8.3 High | T-15 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:L/VI:H/VA:L/SC:N/SI:N/SA:N` |
