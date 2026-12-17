# Contributing

Issues and security reports are welcome. Code and documents from outside are not accepted yet. The reason is the licence, and it is temporary.

## What is welcome now

- **An issue** about a fault in a document, a question about the design, a mistake in the code, or a document that the reader answers differently from Forge.
- **A security report, in private.** See the [security policy](SECURITY.md). A vulnerability never goes into an issue.

## What is not accepted yet

Pull requests from outside. The line between what is open and what is not is still an open decision ([ADR-062](docs/temperOS-design-package/adr/ADR-062-commercial-decisions-held-open.md)), and until it is made, the terms under which outside work would be taken are not settled. A pull request from outside is closed by the maintainer with a pointer to this page, whatever its merit. An issue that describes the change is welcome in its place.

This page changes when the licence line is decided.

## How to write an issue that can be acted on

1. One fault or one question for each issue.
2. Say where: the document and section, or the file and line, and the commit.
3. For the reader, give the document's bytes as a file or in base64, the answer you got, the answer you expected, and why: the section of [Forge's definition](https://github.com/reh3376/forge/blob/main/forge-core/docs/fxts/sha256-c14n-v1.md), or the answer of Forge's own reader.
4. Say what you would change, if you know.

## How work is done here

One person maintains the project, and reads and merges every change. Much of the code and text is written by coding agents under that review, and each commit names the model in a `Co-Authored-By` line. The working rules are in [CLAUDE.md](CLAUDE.md): two points at which work stops for the maintainer's word, once before building and once before pushing.

Every change passes these checks, which CI runs on every push ([ci.yml](.github/workflows/ci.yml)). They are run in `agents/`:

```sh
python3 -I ../contracts/fetch_forge.py
cargo fmt --all --check
cargo clippy --all-targets --locked -- -D warnings
cargo test --locked
```

CI also runs the test machine, which builds the core image and stand-in images, boots them in a virtual machine and needs Docker ([tests/machine](tests/machine/README.md)). Run it only on code you would run as root on your machine:

```sh
tests/machine/run
```

A change to the reader, to what it reads, to what it is built from or to the Forge pin also means reading its [threat model](agents/c14n/THREAT-MODEL.md) again, by the [template](docs/security/threat-model-template.md)'s rules. The same holds for the test machine, its pins, its CI job and the core image's definition in [os/core](os/core/README.md), and [its threat model](tests/machine/THREAT-MODEL.md). A change to the CI workflow means reading both.

## Conduct

The [code of conduct](CODE_OF_CONDUCT.md) applies to every issue, review and report.
