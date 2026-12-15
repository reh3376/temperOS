# What the cryptographic modules' certificates cover

Version 1, 2026-12-15.

[ADR-060](../temperOS-design-package/adr/ADR-060-cui-on-generic-kernel-fips-when-validated.md) has temperOS's own code use validated cryptographic modules from the first scaffold: Go's cryptographic module in the Go services, and AWS-LC through rustls in the Rust agents. It also has the operating environments of each certificate checked before any claim is made. This page is that check. It records what the certificates and their security policies said on 2026-12-15, beside what temperOS runs: Ubuntu 26.04 on x86-64, with the generic kernel on every node that holds CUI.

**It makes no claim.** temperOS does not say that any node, image or program is FIPS validated, and nothing on this page is a reason to say so. FIPS is promised only once validated modules exist for the base (ADR-060, decision 2).

In short:

1. A certificate stands for the environments its module was tested on. The module's security policy lists them in section 2.2, table 3.
2. A policy may add environments the vendor affirms without testing (table 4), and a user may port a module and affirm it themselves. For both, the programme "makes no statement as to the correct operation of the module" (its manual, section 7.9).
3. Go's module, version 1.26.0 (certificate #5581): Ubuntu 26.04 is vendor-affirmed on x86-64 and on ARM64. It was not tested there. The one Ubuntu release tested is 24.04.
4. Go's module, version 1.0.0 (certificate #5247): Ubuntu 26.04 is not named, and no Ubuntu release was tested. "Linux 7.x" on x86-64 is vendor-affirmed, and Ubuntu 26.04 runs a 7.0 kernel.
5. AWS-LC: none of the four policies read lists Ubuntu 26.04, tested or vendor-affirmed. AWS-LC 4 and AWS-LC 3 were tested on Amazon Linux 2023 only, and no policy affirms any other environment.
6. The Rust crate that carries AWS-LC's FIPS module did not bundle the source its certificate names. On 2026-12-15 it bundled a commit 51 commits later.

Points 5 and 6 are what step S14 of the [Phase 0 plan](../temperOS-design-package/94-phase-0-plan.md) starts from.

## 1. What was read

Everything was read on 2026-12-15, from public pages. Nothing was asked of NIST, a laboratory or a vendor.

| Source | Version or date | Used for |
|---|---|---|
| The programme's certificate pages for [#5247](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5247), [#5581](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5581), [#5596](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5596), [#5595](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5595), [#5314](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/5314) and [#4816](https://csrc.nist.gov/projects/cryptographic-module-validation-program/certificate/4816) | As served | Vendor, laboratory, level, status, dates, caveat. The pages did not show the tested environments |
| Go's security policies: [140sp5247](https://csrc.nist.gov/CSRC/media/projects/cryptographic-module-validation-program/documents/security-policies/140sp5247.pdf) and [140sp5581](https://csrc.nist.gov/CSRC/media/projects/cryptographic-module-validation-program/documents/security-policies/140sp5581.pdf) | 12 June 2026 and 29 October 2026 | Tables 3 and 4, sections 6 and 11.1 |
| AWS-LC's security policies: [140sp5596](https://csrc.nist.gov/CSRC/media/projects/cryptographic-module-validation-program/documents/security-policies/140sp5596.pdf), [140sp5595](https://csrc.nist.gov/CSRC/media/projects/cryptographic-module-validation-program/documents/security-policies/140sp5595.pdf), [140sp5314](https://csrc.nist.gov/CSRC/media/projects/cryptographic-module-validation-program/documents/security-policies/140sp5314.pdf) and [140sp4816](https://csrc.nist.gov/CSRC/media/projects/cryptographic-module-validation-program/documents/security-policies/140sp4816.pdf) | Document versions 1.6, 1.5 and 1.2; the last carries no date and its file is of September 2024 | Tables 3 and 4, sections 6 and 11.1 |
| [FIPS 140-3 CMVP Management Manual](https://csrc.nist.gov/csrc/media/Projects/cryptographic-module-validation-program/documents/fips%20140-3/FIPS-140-3-CMVP%20Management%20Manual.pdf) | Version 2.8, 20 November 2026 | Sections 4.7, 7.1 and 7.9: what holds for an environment that is not on a certificate |
| [Implementation Guidance for FIPS 140-3](https://csrc.nist.gov/csrc/media/Projects/cryptographic-module-validation-program/documents/fips%20140-3/FIPS%20140-3%20IG.pdf) | Last update 3 December 2026 | Guidance 2.3.A: what an environment consists of |
| [Go's page on FIPS 140-3](https://go.dev/doc/security/fips140), and [the digests in Go's source tree](https://github.com/golang/go/blob/master/lib/fips140/fips140.sum) | As served | Which Go release carries which module version |
| AWS-LC's [FIPS.md](https://github.com/aws/aws-lc/blob/main/crypto/fipsmodule/FIPS.md), the READMEs of [aws-lc-rs](https://github.com/aws/aws-lc-rs/blob/main/aws-lc-rs/README.md) and [aws-lc-fips-sys](https://github.com/aws/aws-lc-rs/blob/main/aws-lc-fips-sys/README.md), and the two repositories' commits | Main branches, as served | Which module version carries which certificate, and what the Rust crate builds |
| [rustls's manual, "FIPS"](https://docs.rs/rustls/latest/rustls/manual/_06_fips/index.html) | rustls 0.23.49 | Which certificate rustls names |

Each policy was identified by its own title page. The validation dates of #5595 and #5596 come from a summarised reading of the end of their pages. Their sunset dates were read directly and agree with them.

## 2. The programme's rule

The rule is in section 7.9 of the manual. The tested module version and the environments it was tested on are the benchmark for a compliant configuration. For a software module an environment is an operating system, a platform and a processor, and a hypervisor where one was used (guidance 2.3.A). There are four cases.

| Case | What the manual says | Who stands behind it |
|---|---|---|
| Tested | The environment is in table 3 of the policy | The laboratory and the programme |
| Vendor-affirmed | The vendor recompiles the unmodified source for another environment and lists it in table 4. At environment level 1 that may be any general-purpose platform that supports the listed operating system "or another compatible operating system" (7.9.1) | The vendor, who "bears all responsibility". The user takes it at their own risk. The programme makes no statement |
| User-affirmed | A user may port a module and affirm it, on the same condition. A user may recompile only where the source is unmodified and the policy gives specific guidance on how, followed without modification (7.9.2) | The user. The programme makes no statement |
| Source changed | It is no longer the validated module. Any user modification invalidates the validation (7.9.2). A vendor goes back to a laboratory (7.9.1, item 2) | Nobody, until it is revalidated |

Three more points bear on temperOS.

- The manual does not define "compatible". Its one footnote gives two examples: how the module is compiled, and operating systems of the same family.
- An environment joins table 3 only by testing in a laboratory (section 7.1.7). Affirming one does not move the sunset date.
- A validation becomes historical when its sunset date is reached (section 4.7). All six here are set five years after validation.

Every module on this page is at level 1 overall and at level 1 for its operational environment.

## 3. Go's cryptographic module

The vendor is Geomys LLC and the laboratory is Lightship Security. Both certificates are active.

| | Versions 1.0.0 and 1.0.1 | Version 1.26.0 |
|---|---|---|
| Certificate | #5247 | #5581 |
| Validated | 2026-04-27, updated 2026-07-07 | 2026-11-13, updated 2026-11-20 |
| Sunset | 2031-04-26 | 2031-11-12 |
| Tested (table 3) | 48 rows. Red Hat Enterprise Linux 9, Oracle Linux 9, SUSE Linux Enterprise Server 15 SP6, Amazon Linux 2023, Alpine Linux 3.20 in containers, Google Prodimage, Linux 5.4 on two Marvell processors, FreeBSD 14, macOS 15, Windows 11 and Windows Server 2022. Four rows are WebAssembly engines, for 1.0.1 only | 52 rows. Red Hat Enterprise Linux 9 and 10, Oracle Linux 9, SUSE Linux Enterprise Server 16.0, Ubuntu 24.04, VMware Photon OS 5.0, Amazon Linux 2023, Alpine Linux 3.22 in containers, Google Prodimage, OpenWrt 21.02, FreeBSD 14, macOS 15, Windows 11 and Windows Server 2022 |
| Ubuntu among the tested | None | Ubuntu 24.04 under ESXi 9.0 on a Dell PowerEdge R660 with an Intel Xeon Silver 4410Y, with and without processor acceleration |
| Vendor-affirmed (table 4) that bears on Ubuntu 26.04 | Linux 7.x on x86-64, ARMv8, ARMv9 and ARMv7. Ubuntu 22.04 and 24.04 on AMD64 and ARM64. Ubuntu 26.04 is not named | Linux 7.x on the same four. Ubuntu 24.04 and Ubuntu 26.04, each on a "Generic ARM64 / AMD64 platform" |
| Go releases that carry it | From Go 1.24.8, 1.25.2 and 1.26 | From Go 1.26.12, 1.27.5 and 1.28. Earlier 1.26 and 1.27 releases carry an earlier iteration |

Both policies end table 4 with the programme's sentence: it makes no statement about correct operation, or about the strength of generated keys, on an environment that is not on the certificate.

Section 11.1 says how the module is built. It is compiled into each program from one archive of source in Go's own tree, which "shall be used unmodified". A build selects it with `GOFIPS140=v1.26.0` (or `v1.0.0`), and `go version -m` on the program then shows a line `build GOFIPS140=v1.26.0-cd900eea`. The digests the policies give for the 1.0.0 and 1.26.0 archives are the digests in Go's source tree. The 1.0.1 archive, which adds WebAssembly, was not in the tree's main branch.

Go's page says that an older module version is removed once a newer one holds a certificate. Version 1.26.0 holds one since November 2026. The page does not say when version 1.0.0 goes.

## 4. AWS-LC

The vendor is Amazon Web Services and the laboratory is atsec. All four certificates are active.

| Certificate | Module | Validated; sunset | Tested (table 3) | Vendor-affirmed (table 4) |
|---|---|---|---|---|
| #5596 | AWS-LC 4, static. Its version is AWS-LC FIPS 4.0.0 | 2026-11-19; 2031-11-18 | 6 rows. Amazon Linux 2023 on three Amazon EC2 bare-metal machines, with an Intel Xeon Platinum 8375C, a Graviton4 and a fourth-generation AMD EPYC, each with and without processor acceleration | None: "N/A for this module" |
| #5595 | AWS-LC 4, dynamic. AWS-LC FIPS 4.0.0 | 2026-11-19; 2031-11-18 | The same 6 rows | None |
| #5314 | AWS-LC 3, static. AWS-LC FIPS 3.1.0 | 2026-06-05; 2031-06-04 | 4 rows. Amazon Linux 2023 with a Graviton4 and with an Intel Xeon Platinum 8375C, each with and without acceleration | None |
| #4816 | AWS-LC, static. AWS-LC FIPS 2.0.0 | 2024-10-01; 2029-09-30 | 6 rows. Amazon Linux 2, Amazon Linux 2023 and Ubuntu 22.04, each with an Intel Xeon Platinum 8275CL and with a Graviton3, with acceleration | None |

Section 11.1 of each policy names one source: a tagged archive for versions 2.0.0 and 3.1.0, and commit [`1276fc7`](https://github.com/aws/aws-lc/commit/1276fc7d9cd0f509000294e9657914c3a23e65d2) of 8 December 2025 for version 4.0.0, each with its digest. It allows no addition, deletion or alteration of that source. It gives build steps only for the systems the module was tested on. For AWS-LC 4 that is Amazon Linux 2023 alone, with `cmake3 -DFIPS=1 -DCMAKE_BUILD_TYPE=RelWithDebInfo`.

The certificates of AWS-LC 3 and AWS-LC 4 carry a caveat: the module is validated when it is installed, initialised and configured as section 11.1 says. Their policies add that a module not installed by those instructions is not considered validated.

Section 6.2 of each policy rules out tracing in the environment: the ptrace system call, gdb, strace, ftrace, systemtap and live patching in user space. Using one means the module runs in an environment that is not validated.

AWS-LC's FIPS.md lists AWS-LC 5, static and dynamic, as submitted and not yet certified.

### The Rust crates

- rustls's manual names certificate #4816, the static module of version 2.0.0. It warns that later releases of the crate beneath it may be covered by a later certificate or be pending one.
- The README of aws-lc-rs says its `fips` feature uses the crate aws-lc-fips-sys, which binds to AWS-LC-FIPS 4.x. It maps 2.0.x to aws-lc-rs below 1.12.0 and 3.0.x to below 1.18.0. It names no certificate.
- The README of aws-lc-fips-sys says the crate binds to AWS-LC-FIPS 3.0.x. The two READMEs disagree.
- On 2026-12-15 the main branch of aws-lc-fips-sys, at version 0.14.5, bundled AWS-LC commit [`7b79468`](https://github.com/aws/aws-lc/commit/7b7946806835dd6cff5039c55bc5dd0fcd92efbe) of 4 December 2026. That is 51 commits after the commit certificate #5596 names. Twelve files under `crypto/fipsmodule/` differ, two of them tests.
- The crate's bundled source changed twelve times between 8 January and 11 December 2026. None of the twelve is the certificate's commit.

## 5. Where that leaves temperOS

temperOS's base is Ubuntu 26.04 ([ADR-005](../temperOS-design-package/adr/ADR-005-ubuntu-2604-and-kernel-variants.md)). Its generic kernel is of the 7.0 line: 7.0.0-48 in the archive snapshot the [test machine](../../tests/machine/THREAT-MODEL.md) is pinned to. The bench and the first images are x86-64, and ARM64 follows in Phase 4 ([ADR-063](../temperOS-design-package/adr/ADR-063-lab-bench-first.md)).

| | Go services | Rust agents |
|---|---|---|
| Newest module that holds a certificate | Go's module 1.26.0, #5581 | AWS-LC FIPS 4.0.0 static, #5596 |
| Ubuntu 26.04 on x86-64 | Vendor-affirmed. Not tested | Not listed |
| Who would affirm it | The vendor has, in the policy | temperOS, as a user under section 7.9.2, if its conditions hold |
| The programme's statement | None | None |
| What a build has to do | Compile the unmodified archive, selected with `GOFIPS140`, and check the program's build line | Compile the commit the policy names, by the policy's method |

The record says temperOS's own code uses "validated cryptographic modules". Read with this page, that means modules that hold a certificate. It does not mean that Ubuntu 26.04 is among the environments the certificate was tested on, for either module.

Step S14 has four things to settle. This page settles none of them.

1. Which Go release the services are built with, so that the module compiled in is the certified archive and not an earlier iteration.
2. Which release of aws-lc-fips-sys, if any, bundles the commit certificate #5596 names. The crate's README also describes linking against a module that was built outside it.
3. Whether a build on Ubuntu 26.04 follows section 11.1 of AWS-LC's policy, whose steps are written for Amazon Linux 2023.
4. How the agents are traced and debugged without the tools section 6.2 rules out.

## 6. What could not be established

- Whether Ubuntu 26.04 is a "compatible operating system" to Amazon Linux 2023 in the manual's sense. The manual gives examples and no rule.
- Whether an assessor accepts a vendor-affirmed or a user-affirmed environment for a node that holds CUI. No public document answers that. It is a question for the assessor of a site.
- What holds for the strength of generated keys on Ubuntu 26.04. The manual has a policy say "no assurance" for untested platforms where an entropy validation applies. Neither Go policy carries that sentence.
- Whether a real-time kernel is within "Linux 7.x" or "Ubuntu 26.04" in Go's table 4. Neither policy speaks of kernel variants.
- The environments of AWS-LC 5, which holds no certificate yet.
- The policies of AWS-LC's other four certificates were not read: #4631 for version 1.0, and #5146, #5298 and #5429 for dynamic modules.

## 7. When this page is read again

- Before step S14 chooses a Go release or a crate version.
- When a new version of either module is certified, or one of these certificates is updated. AWS-LC 5 is in process.
- When the base's release or kernel line changes.
- Before temperOS says anything about FIPS or CUI to anyone.

## Changes

- 2026-12-15: version 1.
