# temperOS Glossary

| Term | Meaning in this package |
|---|---|
| A/B image | Two copies of the core image and its kernel. Updates write the inactive copy and switch to it. A boot that does not complete is reverted by boot counting, and a failed health check after boot by the node's own agent. Data is not rolled back. |
| Acquisition mode | How a driver obtained a value: poll, subscription or report-by-exception. Part of temporal fidelity. |
| As-of query | A query that returns data as the system knew it at a given record time. |
| Bitemporal | Storing two times per record: valid time (when it happened) and record time (when the system learned it). |
| Boundary clock | A PTP clock that receives time from upstream and serves it downstream. Area servers play this role. |
| Boundary contract | The FxTS contract every external integration profile must pass. |
| Break-glass | A signed, time-limited, recorded override of a governance refusal. |
| CIP | Common Industrial Protocol, carried by EtherNet/IP. |
| CMMC | Cybersecurity Maturity Model Certification, the US Department of Defense program built on NIST SP 800-171. |
| Commit acknowledgement | Confirmation from the upstream store that a value is committed, stating how many nodes hold it. The only signal that releases a value from an edge log, and only when it meets the level the tier requires. |
| Conformance suite | Automated tests that any implementation of an FxTS contract must pass. |
| Core agents | The four agents in every core image: time authority, data plane agent, governance agent, identity and trust. |
| CRA | The EU Cyber Resilience Act. |
| CUI | Controlled unclassified information, as defined by the US government. |
| Data class | A spec-defined classification that sets retention, handling and enclave rules for data. |
| dm-verity | Linux kernel feature that verifies a read-only filesystem against a hash tree. |
| Durability level | How many nodes hold a value durably when its commit is confirmed. A spec sets the level each tier requires: one at an area server, two of three at the plant. |
| Durable-log contract | The contract the edge store meets: append, sync before acknowledging, hold seven days, replay in order, release on a confirmed commit. It answers no history queries. |
| FIPS 140-3 | US standard for validated cryptographic modules. |
| FSMTS | Forge's single FxTS framework for machine state and process state. It replaced the working names FmsTS and FpsTS. It is designed and not yet built. |
| FxTS | Forge's spec-first framework for contracts, specs and conformance tests. |
| gPTP (IEEE 802.1AS) | The PTP profile used by TSN. |
| Grandmaster | The reference clock of a PTP domain. In temperOS it is locked to GNSS. |
| Holdover | A clock running on its own oscillator after losing its reference. |
| IEC 62443 | The international series of standards for industrial automation and control system security. 4-1 covers product development; 4-2 covers component requirements. |
| ISA-88 | Standard for batch control: recipes, procedures, unit procedures, operations, phases. |
| ISA-95 | Standard for enterprise and control system integration, including the equipment hierarchy. |
| JetStream | The persistence layer of NATS. |
| Last-known-good | The most recent state of a node that passed governance. Refused changes leave the node here. |
| Leaf node | A NATS server that connects to a larger NATS system and can serve local clients. |
| MTConnect | Standard for reading data from machine tools and CNCs. |
| OPC UA | Industrial interoperability standard with information models, status codes and source timestamps. |
| PackML | ISA-TR88.00.02, a standard state model for machines. |
| Payload digest | A digest of a value's payload (value, unit and quality), carried beside `value_id`. |
| PREEMPT_RT | The Linux real-time preemption model, now in the mainline kernel. |
| PTP (IEEE 1588) | Precision Time Protocol. |
| Qbv (IEEE 802.1Qbv) | TSN scheduled traffic: time-aware gates on network queues. |
| Record time | When a store committed a record (`t_record`). Each tier's store stamps its own. |
| Recorded conflict | A second, different payload that arrives under an existing `value_id`. It is stored beside the first, once per distinct digest, and raises a health signal. |
| Role layer | A signed systemd-sysext image that gives a node its role or adds a platform service. The approach is on proof in Phase 0. |
| SBOM | Software bill of materials. |
| Shim | A small boot loader, signed by Microsoft, that most distributions use to start under Secure Boot. temperOS does not use one. |
| Signal class | A spec-defined type of signal, including its data type, unit, quality rules and timestamp authority. |
| Signal key | The permanent key of a signal (`signal_id`), assigned when the signal is first defined. A rename changes the signal's ISA-95 path and not its key. |
| Spec registry | The signed, Git-backed store of FxTS specs. It depends on FxTS work that is not built yet. |
| sysext | systemd-sysext, which overlays extension images onto `/usr` and `/opt`. |
| TAI | International Atomic Time. Continuous, with no leap seconds. temperOS stores all timestamps in TAI. |
| TSN | Time-Sensitive Networking, a set of IEEE 802.1 standards for time sync and deterministic traffic. |
| UCUM | Unified Code for Units of Measure. |
| UKI | Unified kernel image: kernel, initrd and command line in one signed EFI binary. |
| Valid time | When the event a record describes happened (`t_valid`). |
| `value_id` | The deterministic identity of a value, used as its idempotency key at every hop: a scheme version, then a hash of the signal key, the authoritative event time and the version. |

## Changes since version 0.2

- 2026-12-14: the second tier is the area server, and the line store is the area store; the "line or cell server" wording is replaced ([ADR-066](adr/ADR-066-area-server-replaces-line-or-cell-server.md)). No requirement changes.
