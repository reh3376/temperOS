# Threat model: the test machine

| Field | Value |
|---|---|
| Models | The test machine in this folder: the script `run`, the workshop, the build stage, the boot stage with its judge, and the CI job that runs them. From version 5 it covers how the core image of step S5 is built, signed and judged here |
| Model version | 5 |
| Date | 2026-12-17 |
| Written against | Commit `5e2d2e6` of this repository, and the change that adds this version |
| Snapshot reviewed | `20261212T000000Z` |
| Template | [Threat model template](../../docs/security/threat-model-template.md), version 1 |
| Reviewed by | The owner, by merging the change that adds this version |
| Next review | When the test machine, its pins, its inputs or the CI job change, with each further change of step S5 to the core image, and by 2027-12-13 at the latest |

## Conclusions

1. **The threat that matters most is a pass that is not true.** The test machine exists to say "no problems" about an image, and a wrong "no problems" sends a faulty image on towards the bench with a clean record. Every check therefore has a control, a run on which it must report one named problem, and a control that passes fails the suite. The judge's own tests break a recorded run in 122 ways and require the named problem each time, and a test holds that every problem the code can report is drawn at least once.
2. **The machine under test is not trusted, and one limit of that is put to the owner.** The judge takes how a run ended, who signed each boot file, the key store, the boot partition and the disk header from the host, not from the image. What the image saw it says itself, on its console. An image built to deceive could say what a sound image says (accepted risk A-01). From version 5 the core image prints its own fact lines, with code that is part of the image and is reviewed with it (duty 5 of section 9).
3. **The build stage is root with the right to mount.** mkosi needs it. On CI that is GitHub's throwaway runner, also for a pull request from a fork, with a token that can only read. On a developer's machine it is that machine's Docker host (accepted risk A-03, and duty 1 of section 9).
4. **The inputs are pinned and checked after use, and they are not audited.** The base image is named by digest, the archive by a dated snapshot, and mkosi's source by a commit and the hash of its archive. After each build the sources apt read and every package's version are compared with the snapshot and printed. Nothing looks inside the packages (gap G-05, accepted risk A-02). When the archive does not answer, the run fails and one line of its record says so. Nothing fetches a second time, and a person runs the job again. The job's limit leaves room for a run that finds nothing in the archive's caches (T-32, duty 7 of section 9).
5. **Eight gaps are open, one is closed, and four risks are put to the owner for acceptance.** The closed one asked whether the CI job runs at all on GitHub's runner. Its first two runs passed, with hardware virtualisation (section 10).
6. **The core image is judged as it is built, and one check of fifteen reads it.** Nothing is added to the image for the test and nothing is told to it. The host reads from the disk who signed each boot file and which command line the signed kernel image carries, and holds the image's own account against both. Because the image does not stop by itself, the host presses the machine's power button once. That press, the source of mkosi fetched from GitHub, and a definition that lies outside this folder are what version 5 adds to the picture (T-33 to T-36). What the image says of its own command line and of `/usr` has not been seen to fail on a real boot (gap G-08).

## 1. Scope

**In scope:**

- the script that starts everything: [run](run);
- the workshop, the container both stages run in: [workshop/](workshop/), [workshop.pin](workshop.pin) and [ubuntu.conf](ubuntu.conf);
- the build stage, which makes the keys, the images and the key stores: [tm/build.py](tm/build.py), [tm/sign.py](tm/sign.py), [tm/pins.py](tm/pins.py), [small/](small/) and [standin/](standin/);
- the core image's definition, as far as the build stage builds and signs it and the judge reads its report: [os/core/](../../os/core/);
- the boot stage, which starts the machine and judges it: [tm/suite.py](tm/suite.py), [tm/machine.py](tm/machine.py), [tm/report.py](tm/report.py), [tm/judge.py](tm/judge.py), [tm/checks.py](tm/checks.py) and [tm/artefacts.py](tm/artefacts.py);
- the judge's own tests and the run they are held on: [tests/](tests/);
- the `machine` job of the CI workflow: [ci.yml](../../.github/workflows/ci.yml).

**Out of scope:**

- the bench. Real firmware, its key enrolment, a hardware TPM and everything else the virtual machine cannot show are step S11's, and the bench gets its own model ([ADR-066](../../docs/temperOS-design-package/adr/ADR-066-images-tested-in-a-virtual-machine-first.md));
- what the core image is on a node: its services, its accounts, its update path and its data. The core image gets its own model when step S5 is finished. This model was read again for version 5, when that image first ran here, and covers how it is built, signed and judged here. The other images are stand-ins, built only to be judged;
- the signing keys of the key ceremony. The keys here are made for one run and deleted in it;
- the rest of the CI workflow, the workflow that opens pull requests, and the repository's settings. [The reader's model](../../agents/c14n/THREAT-MODEL.md) covers the workflow's rights and records two findings about the rest. One more finding is recorded here as gap G-04.

## 2. What the test machine is for, and what is protected

Phase 0, Part B has exit criteria that an image must meet on real hardware. The test machine shows the same behaviour first in a virtual machine, on stand-in images and, from step S5, on the core image itself: an image boots under our key alone and a wrongly signed one is refused, the kernel loads only modules signed with the enrolled key, an update that fails is reverted, and the data partition is bound to the TPM. Its answer is one of two: no problems, or problems. A pass is preparation for the bench and never an exit criterion met.

The test machine keeps no secret and no state between runs. Its signing keys are made in the build stage, used there and deleted there. The CI job holds no secret. A run's work folder, containers and workshop are removed when it ends.

| Asset | What an attacker wants |
|---|---|
| The verdict: "no problems", and the exit status 0 | A pass for an image that did not do what the checks say |
| The meaning of a pass | A pass in the virtual machine taken for an exit criterion met |
| The machine that runs it: a developer's computer or the CI runner | To run code on it, with the rights the build stage has |
| The inputs: the base image, the packages and mkosi's source | Other software than the pins name, so that a pass is about the wrong thing, or so that code runs in the build |
| The signing path: one function signs boot files and one signs modules | A second path, which the keys of the key ceremony would not replace |
| The repository, which is public | A run's records, or a key, committed to it |

## 3. The picture

```mermaid
flowchart LR
    subgraph OUT["Outside: not trusted"]
        E4["E4 A push, or a pull request from a fork"]
    end
    subgraph UP["Upstream: trusted at a pin, or as given"]
        E1["E1 Docker Hub: the base image"]
        E2["E2 Ubuntu's archive snapshot"]
        E7["E7 GitHub: the archive of mkosi's source"]
        E5["E5 GitHub Actions: runner image, checkout action, Docker, KVM"]
    end
    subgraph HOST["A developer's machine, or the CI runner"]
        D3[("D3 The checkout")]
        P1["P1 run"]
        E6["E6 Whoever reads the verdict"]
        D4[("D4 Records, outside any work tree")]
        subgraph BUILD["Build: root, may mount, network"]
            P2["P2 Workshop build"]
            P3["P3 Build stage"]
        end
        D2[("D2 Work folder: a Docker volume")]
        subgraph BOOT["Boot: no privilege, no network, no key"]
            P4["P4 Boot stage and judge"]
            subgraph VM["Virtual machine: not trusted"]
                P5["P5 The image under test"]
            end
        end
    end
    E1 -- "C1 base image" --> P2
    E2 -- "C2 packages" --> P2
    E2 -- "C2 packages" --> P3
    E7 -- "C9 mkosi's source" --> P2
    E4 -- "C7 the code that runs" --> D3
    E5 -- "C7 what it runs on" --> P1
    D3 --> P1
    P1 --> P2
    P2 --> P3
    P3 -- "C3 images, key stores, certificates" --> D2
    D2 --> P4
    P4 -- "C4 disks, key store, TPM, power" --> P5
    P5 -- "C5 console, disk, key store" --> P4
    P4 -- "C6 verdict" --> E6
    D2 -- "C8 records" --> D4
```

| Outside party | Trusted |
|---|---|
| E1 Docker Hub | For the image whose digest is in `workshop.pin`, and for nothing else |
| E2 Ubuntu's archive snapshot service | For what Ubuntu's archive key signs, at the date in `workshop.pin` |
| E4 A push, or a pull request from a fork | No |
| E5 GitHub Actions | As given: the runner image by its label, the checkout action by its commit id |
| E6 Whoever reads the verdict: the owner at a gate, or a reviewer reading CI | Yes |
| E7 GitHub, as the place mkosi's source is fetched from | For the archive whose sha256 is in `workshop.pin`, and for nothing else |

| Process | Runs with |
|---|---|
| P1 `run` | The rights of whoever starts it. It needs Docker with BuildKit as its builder and nothing else |
| P2 Workshop build | Root in a build container, with the network. Package install scripts run here. Docker's builder fetches mkosi's source |
| P3 Build stage | Root in a container with `CAP_SYS_ADMIN`, without seccomp or AppArmor confinement, with the network. It makes the keys, runs the archive's mkosi for the stand-in and upstream's for the core image, and signs |
| P4 Boot stage and judge | Root in a container with no capability, no network and no way to gain a privilege. It holds no private key |
| P5 The image under test | A virtual machine inside P4: QEMU with Secure Boot firmware and a software TPM |

| Data store | Holds |
|---|---|
| D2 The work folder, a Docker volume made for one run | During the build stage, the private test keys. After it: certificates, images, key stores, each scenario's disk, console and TPM state, and the records |
| D3 The checkout | This folder, the core image's definition and the CI workflow. `run` reads them and writes nothing there |
| D4 The records folder, if `--out` names one | Each scenario's record, the verdicts and mkosi's output. Never inside a git work tree |

| Crossing | From and to | What crosses |
|---|---|---|
| C1 | E1 to P2 | The base image, by digest |
| C2 | E2 to P2 and P3 | Packages: the workshop's tools, the guest's kernels, the stand-in's system and the core image's system |
| C3 | P3 to D2 to P4 | Images, key stores and certificates. No private key may cross |
| C4 | P4 to P5 | Disks in their boot order, a key store, a TPM and power, which for the core image includes one press of the power button |
| C5 | P5 to P4 | What the image says on its console, and what it leaves on its disk and in its key store |
| C6 | P4 to E6 | The verdict: what is printed, and the exit status |
| C7 | E4 and E5 to P1 | The code a run executes, and what it executes on |
| C8 | D2 to D4 | The records of a run |
| C9 | E7 to P2 | The archive of mkosi's source at the pinned commit |

## 4. Interfaces

- **Programming interface.** None is offered to other code. The command is `tests/machine/run [--require-kvm] [--out FOLDER]`. It ends with 0 for no problems, 1 for problems and 2 for an argument it does not know. Three things here will be stored by others and carry their version or do not change: the fact line an image prints, `REPORT v=1 key=value ...`; the ids of the checks; and the record written for each scenario.
- **Protocols.** HTTPS to Docker Hub, to GitHub and to the archive snapshot, in P2 and P3 only. Inside P4, QEMU's control protocol and the TPM's, each over a socket in the scenario's folder. On the control protocol the host sends two commands and no other: one to hear the machine's events, and one that presses its power button. The guest has no network device.
- **Files.** `workshop.pin`, `ubuntu.conf`, the core image's definition and the CI workflow are read. Everything a run writes is in D2, or in D4 when asked.
- **Physical ports, debug ports and board connections.** None: the machine is virtual. Its serial port writes to a file and is not read back into it. The host reads that file for one text, the last line of the core image's report, and presses the power button when it is there. The control socket is not reachable from the guest. The bench's ports belong to the bench's model.
- **Accounts and secrets.** None is kept. Four RSA signing keys are made in each run, valid for two days, and deleted before the build stage ends. The CI job's token can only read, and the checkout does not keep it.

## 5. Code that is not written here

Nothing of the test machine ships: it is not part of any image. Everything below runs while it is built or run. The core image's packages are also what that image is made of, and its own model will list them as such.

| Component | Pin | Runs at build or test time |
|---|---|---|
| The base image `ubuntu:26.04` | A digest in `workshop.pin`, covering x86-64 and arm64 | Yes: both stages run in it |
| The workshop's packages, 264 at the reviewed snapshot. Among them QEMU 10.2.1, OVMF 2025.11, swtpm 0.10.1, systemd 259.9 with systemd-repart, ukify and the boot stub, mkosi 26, sbsigntool 0.9.4, virt-firmware 25.12, cryptsetup, mtools and Python 3.14 | The snapshot date in `workshop.pin`. Every version is checked against the snapshot and printed while the workshop is built | Yes, and their install scripts run as root in P2 |
| The guest's packages, six: Ubuntu's generic kernel 7.0.0-48 and real-time kernel 7.0.0-44 with their modules, a static busybox, and systemd's boot loader and stub | The same snapshot, checked and printed the same way | In the virtual machine only |
| The stand-in's system, 102 packages, installed by mkosi | The same snapshot. mkosi's own apt is held to it, and what it fetched and installed is checked and printed after the build | Their install scripts run as root in P3, and the system runs in the virtual machine |
| mkosi 27.1, upstream's source, which builds the core image | A commit and the sha256 of its archive, in `workshop.pin`. Docker's builder refuses another hash, and the pins stage hashes the archive again | Yes, as root in P3 |
| The core image's system, 100 packages, installed by upstream's mkosi | The same snapshot, held and printed as the stand-in's is. The two kernels are named with their versions in the image's definition | Their install scripts run as root in P3, and the system runs in the virtual machine |
| Four packages installed once from the live archive, before the snapshot can be reached over HTTPS: `ca-certificates`, `openssl` and two libraries | Ubuntu's archive key. They are then put at the snapshot's versions, and the check of every installed package covers them | Yes, in P2 |
| Docker on the machine that runs it | None on a developer's machine. On CI, the runner image | Yes |
| `actions/checkout` and the runner image | A commit id, and the label `ubuntu-24.04` | Yes, in CI |

The driver and the judge are written in Python with its standard library alone.

## 6. Threats

Each threat is scored for the test machine's worst reasonable use: the CI job of a public repository that takes pull requests from forks, and a gate that reads its result before an image goes to the bench. A pass that is not true is scored with harm beyond the test machine, because step S11 runs these same checks on the bench: a check that cannot fail here cannot fail there either.

### C1: the base image

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-01 | The base image is replaced under its name, so both stages run in something nobody read | 9.2 Critical | The image is named by digest, never by tag alone | `tests::pins::the_pin_file_names_the_base_image_by_digest_and_one_snapshot_date`, A-02 |

Left out: denial of service. An image that cannot be fetched stops the run with a problem.

### C2: the packages

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-02 | A package comes from somewhere other than the snapshot, or in another version: the live archive, an older snapshot, or an update apt holds back by machine id | 9.2 Critical | One source, the snapshot. Phased updates are always taken. The four packages fetched from the live archive before the snapshot can be read are put at the snapshot's versions, up or down. After each build every index apt read and every package's version and origin are compared with the snapshot, and printed | `tests::pins::what_came_from_the_live_archive_is_put_at_the_snapshots_version_up_or_down`, `tests::pins::every_index_apt_holds_is_the_snapshots`, `tests::pins::a_package_is_the_snapshots_candidate_and_offered_by_it`, `tests::pins::apts_own_account_of_a_package_is_read`, G-06 |
| T-03 | A fetch fails and the build goes on with what it had. mkosi's own `apt-get update` ends with success after a failed fetch | 8.3 High | A failed fetch is an error for apt everywhere, and mkosi's output is read for a failed or foreign fetch after the build | `tests::pins::what_mkosis_apt_fetched_is_read_from_its_output` |
| T-04 | The snapshot date is mistyped or lies in the future. The service serves such a date as today, with no error, so the pin pins nothing | 8.3 High | The date has one form and must be past, checked before anything is fetched | `tests::pins::a_snapshot_date_is_written_one_way_and_lies_in_the_past` |
| T-05 | A package of the snapshot, or the base image, holds hostile code. Install scripts run as root in the build | 9.5 Critical | apt accepts only what Ubuntu's archive key signs. Nothing looks further | A-02, G-05 |
| T-32 | The archive refuses a fetch, does not answer, or answers so slowly that the job meets its limit, and the run reports a problem the change does not have. Whoever learns to run again until it passes also runs away a failed fetch of another kind. From version 5 the build stage fetches for the core image too, into a cache of its own: 136 files in one run on the laptop, beside the stand-ins' 126 | 6.3 Medium | Nothing fetches a second time: the command that failed is run once and the run stops (T-03). apt itself asks once for a file that gets a 5xx answer, whatever its retry setting (section 10). When every fetch that failed was refused that way or never answered, the set-up and the build stage add one line that says so. A file that is not there and a wrong hash get no such line. A person runs the job again (duty 7 of section 9). The job's limit leaves room for a run that finds nothing in the archive's caches (section 10) | `tests::pins::a_fetch_the_archive_did_not_answer_is_said_plainly`, `tests::pins::the_build_stage_says_it_after_a_tool_that_failed`, `ci: timeout-minutes: 90` |

Left out: a snapshot that is withdrawn. The run stops with a problem, and the pins move.

### C3: from the build stage to the boot stage

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-06 | A private test key outlives the build stage: left in the work folder, or written into an image or a log | 2.0 Low | The keys folder is deleted whatever happens. Then every file of the work folder is searched for the marker of a private key, for a line of each key's text and for a run of each key's bytes. The boot stage refuses a work folder that holds a key | `tests::laws::a_private_key_left_in_the_work_folder_is_found`, `tests::laws::the_boot_stage_refuses_a_work_folder_that_holds_a_private_key`, G-02 |
| T-07 | Something else signs: mkosi with a key of its own, or a second call of a signing tool. The keys of the key ceremony would replace one path and leave the other | 4.9 Medium | One function signs boot files and one signs modules, in one module. Both mkosis build unsigned boot files, and no file of the core image's definition names a signing tool or a key | `tests::laws::only_the_signing_module_starts_a_signing_tool`, `tests::core::mkosi_signs_nothing_of_the_core_image` |
| T-08 | The build stage finds images of an earlier run in its work folder and judges those, or builds the core image from another definition than the checkout's | 8.9 High | The build stage refuses a folder that is not empty. `run` makes a new volume for every run and removes it, however the run ended, with the workshop and what Docker's builder kept of its build. The workshop is built from nothing for every run, from this folder and the checkout's own definition of the core image and from no other folder. It is not given what a build in place leaves in the definition's folder, nor a developer's own settings for mkosi, which mkosi would read, and the build stage leaves the same names out of the copy it hands mkosi. On a developer's machine any other file put in that folder is part of what is built. CI's checkout holds what is committed. The cleanup finds the builder's records by words of the recipe and by the address of mkosi's archive with its commit. Another project's build whose steps name `/opt/workshop/` or `/opt/test-machine` loses its cached steps, which costs it time and nothing else | `tests::laws::the_build_stage_starts_from_an_empty_folder`, `tests::core::what_a_build_by_hand_leaves_is_not_the_definition`, `tests::run::nothing_of_a_run_is_kept`, `tests::run::the_script_ends_as_its_stages_did_and_removes_the_run_whatever_happened`, `tests::run::the_workshop_is_built_from_two_folders_and_the_pins` |

Left out: disclosure of the public certificates. They are public.

### C4: what the machine is given

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-09 | The machine is given more than a bench gives: a kernel command line, a firmware table, a credential, a network or a shared folder, or an order on its control socket. A pass then rests on a channel real hardware does not have | 8.9 High | A boot is given disks, a key store, a TPM and power. A stand-in reads its scenario from a file on its own boot partition, and the core image is told nothing. On the control socket the host listens and presses the power button, which a person at a bench has too, and sends nothing else | `tests::machine::a_boot_is_given_disks_a_key_store_a_tpm_and_nothing_else`, `tests::laws::an_image_is_told_its_scenario_on_its_own_boot_partition`, `tests::machine::the_host_asks_two_things_of_the_machine_and_no_other`, `tests::core::the_report_says_what_it_sees_and_writes_nothing` |
| T-10 | The firmware started is not the Secure Boot firmware, or the key store is not what the check takes it for: in Setup Mode, or with one more key | 8.9 High | The firmware and its secure flash are fixed in the driver. Every check that passes requires Secure Boot enforcing, the firmware out of Setup Mode and the three key lists equal to what the host computes, and the host reads the key store again after the run | `tests::machine::secure_boot_firmware_is_what_is_started`, `tests::judge::every_break_draws_its_problem`, `tests::judge::every_control_reports_the_problem_it_names` |
| T-34 | The press of the power button makes a pass of a run that is none: a stand-in is pressed off before it failed, the core image is pressed before it has said everything, or the button is pressed until the machine goes down | 8.9 High | Only the core image's scenarios are given a press. It is one press, sent when the console first holds the last line of the image's report. A machine that does not then power itself off runs to its limit, which is a problem. The press adds nothing to what the image said: the judge still requires every fact line and the machine's own power-off | `tests::machine::the_power_button_is_pressed_once_when_the_console_first_holds_the_text`, `tests::laws::checks_and_scenarios_name_each_other`, G-09 |
| T-11 | A disk in the wrong place: the witness first, or the candidate at another slot than the one the firmware's lines are read for | 8.9 High | The candidate is first in the boot order, at the slot the checks name | `tests::machine::the_candidate_is_first_in_the_boot_order_and_at_the_slot_the_checks_name` |

Left out: tampering with the disks between the stages. Both stages and the volume belong to one run on one machine, and whoever can write the volume can write the verdict.

### C5: what the machine says and leaves

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-12 | A run that did not power itself off counts as a pass. An image that resets, a kernel that crashes and a run that reaches its time limit all leave the emulator ending with 0 | 8.9 High | How a run ended is read from the machine's own shutdown event. Only the guest powering itself off is a power-off, and the judge reads nothing from a run that ended otherwise | `tests::machine::only_the_guest_powering_itself_off_is_a_power_off`, `tests::judge::a_run_that_did_not_power_off_is_never_read`, `tests::judge::a_reset_is_not_a_power_off`, `tests::machine::a_reset_ends_the_run_unless_the_scenario_allows_it` |
| T-13 | The kernel trusts a key beyond ours and the boot still passes. One firmware variable did this with the three key lists unchanged | 8.9 High | The kernel's key ring for firmware keys holds exactly one key, the ring for machine owner keys none, no such variable exists, and the keys beyond those built into the kernel are ours alone. The host reads the whole variable store after the run | `tests::judge::a_third_key_in_the_kernel_is_seen_though_the_hashes_match` |
| T-14 | A refusal counts that was no refusal by signature: the disk was not found, the module file was missing, or Secure Boot was off and the witness booted anyway | 8.9 High | A refusal counts only with its reason: the firmware's or the loader's own line naming the candidate and "Access Denied", no word from the candidate, a witness that booted under our keys after the expected number of boot options, and for a module the kernel's "Key was rejected by service" | `tests::judge::a_module_that_is_missing_is_not_a_refusal`, `tests::judge::every_break_draws_its_problem` |
| T-15 | A candidate is judged as something it is not. The firmware refuses a loader altered after signing exactly as it refuses one signed with another key | 8.9 High | The host says, before the run, who signed each boot file, and each check requires the statement it is for | `tests::judge::an_altered_loader_is_told_from_another_key_by_the_host_alone` |
| T-16 | A fact line is misread: one key twice, a value with a space, another version's marker, bytes that are not text | 8.9 High | A line that holds the marker and does not read as a fact line is kept, and the judge counts it as a problem. A fact wanted once and found twice is a problem | `tests::report::a_line_that_is_not_a_fact_line_is_kept_as_malformed`, `tests::report::a_line_without_the_marker_is_no_fact`, `tests::report::bytes_that_are_not_text_do_not_stop_the_reader`, `tests::judge::every_break_draws_its_problem` |
| T-17 | A revert counts that was not the one checked: the boot counter's rule holds for two tries only, the agent's revert is counted for an entry never marked good, or a disk bound another way counts as bound | 8.9 High | The boot counter's rule is written in the tries the update was given. The agent's revert counts only for an entry marked good first. The disk's binding must be exactly the one declared, with no other token and no key slot outside it | `tests::judge::the_boot_counter_rule_is_written_in_tries`, `tests::judge::an_agent_revert_counts_only_after_the_boot_is_marked_good`, `tests::judge::a_disk_bound_another_way_is_not_bound` |
| T-18 | An image built to deceive prints what a sound image prints | 8.3 High | Nothing, for what the image alone can know. The ending, the signers, the command line a kernel image carries, the key store, the boot partition and the disk header are read by the host | A-01 |
| T-35 | The core image that runs is not the one that was built and signed: its kernel was given more than the signed command line, `/usr` is not the verified device, or it is another variant or version. systemd's boot stub adds kernel arguments from a machine's SMBIOS strings, also under Secure Boot, and has no setting against it | 8.9 High | Before the run the host reads the command line from the signed kernel image on the disk, and the build stage states the hash of `/usr` it made. The check requires the image's hash of its own command line to be the signed line's, `/usr` to be the dm-verity device with the hash that line names and the build made, and the name, version and variant to be the ones built. The test machine itself passes nothing through SMBIOS (T-09) | `tests::judge::the_core_image_is_held_to_what_was_built_and_signed`, `tests::judge::every_break_draws_its_problem`, G-08 |
| T-19 | An image never ends, or fills its console | 6.9 Medium | Every scenario has a time limit, and reaching it is a problem. The console has no size limit | G-03 |
| T-20 | An image breaks out of the virtual machine | 6.3 Medium | It lands in a container with no capability, no network, no private key and one device | `tests::run::the_boot_stage_has_no_privilege_no_network_and_one_device` |

Left out: disclosure. An image under test holds nothing of the host, and its console holds nothing private.

### C6: the verdict

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-21 | A check that cannot fail, so its pass says nothing | 8.9 High | A check without a control cannot be written. A control must report the one problem it names, and a control that passes fails the suite. Every problem the code can report is drawn by a test | `tests::judge::a_check_without_a_control_is_refused`, `tests::judge::a_control_that_passes_fails_its_check`, `tests::judge::a_control_must_report_its_own_problem_and_not_any`, `tests::judge::every_problem_in_the_code_is_drawn_by_a_test` |
| T-22 | Something is left out and the run still passes: a scenario that did not run, a test that was skipped, a check that reads no run, a stage whose failure the script drops, or an emulated run where hardware virtualisation was required | 8.9 High | There are two results, and nothing skips. The judge's own tests run before anything boots, and fewer of them than the folder holds is a failure. The script ends with its stages' own result, and a build that failed is not booted | `tests::judge::a_scenario_that_did_not_run_is_a_problem`, `tests::run::the_script_ends_as_its_stages_did_and_removes_the_run_whatever_happened`, `tests::laws::no_test_is_skipped`, `tests::laws::a_missing_kvm_is_a_problem_where_it_is_required`, `tests::laws::checks_and_scenarios_name_each_other` |
| T-23 | A pass in the virtual machine is taken for an exit criterion met, or a pass on a stand-in for a pass on temperOS | 2.1 Low | Every run ends by saying what it was shown on and that it is preparation. For each exit criterion it says how many of its checks read the core image, and that the others read stand-ins | `tests::laws::every_run_says_it_is_preparation` |
| T-24 | A check's id changes, and what others stored about it no longer names it | 2.0 Low | The ids are listed in a test | `tests::laws::the_check_ids_are_the_ones_others_store` |

Left out: denying a verdict afterwards. Every run prints its pins and every package version, and CI keeps its output.

### C7: the code a run executes, and what it executes on

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-25 | The CI job is changed so that it passes without the machine: the flag is dropped, the script's failure is let pass, the step or the job gets a condition | 8.9 High | The job's lines are held as text by a test that the job itself runs. Nothing outside the job holds that the job is required | `tests::ci::the_ci_job_calls_the_script_as_the_model_says`, `tests::ci::a_workflow_broken_in_one_way_is_caught`, `ci: tests/machine/run --require-kvm`, G-04 |
| T-26 | A pull request from a fork runs the build stage on the runner: a stranger's code as root, with the right to mount | 6.9 Medium | The runner is GitHub's throwaway machine. The job's token can only read, no secret is in reach, and the checkout does not keep the token | `ci: contents: read`, `ci: persist-credentials: false`, A-03 |
| T-27 | The same code is run on a developer's machine, where the build stage's container can do what root can do on the Docker host | 7.5 High | Nothing here. It is a duty of whoever runs it | A-03 |
| T-28 | The runner image, its Docker or its hardware virtualisation is replaced upstream | 8.3 High | The runner's label is fixed. Nothing checks the image behind it | A-04 |
| T-29 | A run holds the runner for hours | 6.9 Medium | The job has a time limit, and so has every scenario | `ci: timeout-minutes: 90` |
| T-31 | The emulator fails a sound image. The run reports a problem the image does not have, and whoever learns to run again until it passes also runs away a real fault that shows only now and then | 2.1 Low | Where the machine is emulated, one thread runs all of its processors. With a thread for each, 4 of 600 boots of a sound image went wrong and one whole run of five failed. With one thread none of 660 boots did (section 10). CI uses hardware virtualisation and emulates nothing. The judge does not tell an emulator's fault from an image's and does not try: a run is not repeated for the user | `tests::machine::an_emulated_machine_runs_its_processors_on_one_thread`, G-07 |

Left out: a secret taken from the job. It has none.

### C8: the records

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-30 | A run's records, an image or a key are committed to the repository, which is public | 2.1 Low | The work folder is a Docker volume and no container is given a folder of the host. The records folder is refused inside a git work tree, also through a link and before it exists. `.gitignore` names the file types | `tests::run::no_container_is_given_a_folder_of_the_host`, `tests::run::the_records_are_never_left_inside_a_git_work_tree` |

| T-36 | CI keeps the core image, or a part of one, where others can fetch it: an artefact, a cache or a release asset. A development build is handed to nobody ([ADR-069](../../docs/temperOS-design-package/adr/ADR-069-ci-builds-the-core-image-and-keeps-nothing.md)) | 2.1 Low | The call of the script is the job's last line, and the script removes the run's work folder, containers and workshop however it ended. The reader's test of the workflow fails on any action but the checkout. Nothing holds that a line of shell in the workflow uploads no file: the reviewer of a change to the workflow does | `tests::ci::the_ci_job_calls_the_script_as_the_model_says`, `tests::run::nothing_of_a_run_is_kept`, `ci: tests/machine/run --require-kvm` |

Left out: the recorded run under [tests/recorded/](tests/recorded/). It was read before it was committed. It holds consoles of virtual machines, public certificates' ids, and the header of a disk whose key was sealed to a software TPM that no longer exists.

### C9: mkosi's source

| Id | Threat | Score | What stops it | Held by |
|---|---|---|---|---|
| T-33 | The archive of mkosi's source is not the pinned one: another commit, or other bytes under the same address. mkosi runs as root in the build stage and decides what goes into the core image | 9.2 Critical | The commit is part of the address, and the sha256 of its archive is in the pin file. Docker's builder refuses an archive with another hash. The pins stage does not take the builder at its word: it hashes the fetched archive again and requires the program in the folder that carries the commit in its name. A mkosi older than the definition was written for stops at the definition's first setting | `tests::pins::mkosi_is_pinned_to_a_commit_and_its_archive_to_a_hash`, `tests::core::mkosi_signs_nothing_of_the_core_image`, A-02 |

Left out: an archive that GitHub packs anew. GitHub makes the archive of a commit when it is asked for. Should it ever pack it another way, the hash no longer matches and the build stops with a problem, and the pin's hash is made again from a checkout of the same commit. Also left out: GitHub not answering, which stops the run as an archive that does not answer does (T-32).

## 7. Gaps

| Id | Gap | Leaves open | Since | State |
|---|---|---|---|---|
| G-01 | The CI job has not run. Three things are not known before its first run: whether `/dev/kvm` can be opened inside a container on GitHub's runner, whether the build stage's rights are enough under the runner's AppArmor, and how long a run takes there. On x86-64 only part of the path was rehearsed (section 10): mkosi's build and the boot stage were not | Part of T-22 | 2026-12-13 | Closed 2026-12-14, commit `1adf3df`: the job's first run answered all three (section 10) |
| G-02 | The search for a private key reads files as they are. A key inside a compressed or encrypted part of an image would not be found. No code here copies a key into an image | Part of T-06 | 2026-12-13 | Open |
| G-03 | A console has no size limit. An image that writes without end for its whole time limit fills the work folder | T-19 | 2026-12-13 | Open |
| G-04 | Whether a pull request can be merged while the `machine` check fails or is absent is a setting of the repository, which this model does not read. A change that removes the job removes the test that guards it | Part of T-25 | 2026-12-13 | Open |
| G-05 | Nothing audits the packages of the snapshot or checks them against known vulnerabilities | T-05 | 2026-12-13 | Open |
| G-06 | The functions that ask apt what is installed, and the host's readers of a disk and a key store, run in every build and every boot and stop it on a problem. No test of their own breaks them. The pins were broken by hand (section 10), and the build stage draws each of the four answers of the reader of signatures on every run | Part of T-02 | 2026-12-13 | Open |
| G-08 | What the core image says of its own command line and of `/usr` was never seen to fail on a real boot. No run gives the machine SMBIOS strings, so the check that holds the kernel's command line to the signed one is drawn only by breaking a record. No run alters `/usr` on the disk to show that dm-verity refuses it. Both facts are the image's own word (A-01) | Part of T-35 | 2026-12-17 | Open |
| G-09 | The `machine` job has not run since the core image was added. Four things are not known before its first run: whether the runner's Docker builds the workshop's recipe with its fetched archive and its second folder, whether mkosi builds the core image on the runner's own architecture, whether the core image powers itself off on the press of the button when the machine runs at its real speed, and how long a run takes there. On the laptop the workshop is arm64, so mkosi builds the x86-64 image across architectures, and the machine is emulated (section 10). Two of the four were read in source before the first run and not run: the recipe against the Docker the runner's image lists, and the press against systemd's logind (section 10) | Part of T-22 and of T-34 | 2026-12-17 | Open |
| G-07 | How often an emulated boot goes wrong for the emulator's own reasons is known only as a limit: none of 660 single-threaded boots of one small image did, which still allows about 1 boot in 220. The full stand-in was booted far fewer times, and hardware virtualisation was not measured at all. A problem that is gone on a second run is recorded nowhere but by the person who saw it (duty 6 of section 9) | Part of T-31 | 2026-12-14 | Open |

## 8. Accepted risks

Put to the owner, who accepts them by merging this version.

| Id | Risk | Why it is accepted | Answers |
|---|---|---|---|
| A-01 | An image built to deceive the judge can print the console of a sound image | The images judged here are built from this repository, by code that is reviewed. The test machine is evidence about an honest image, not a defence against a hostile one, and the bench decides | T-18 |
| A-02 | The base image, the packages and mkosi's source are pinned and printed, and read by the owner. They are not audited. The packages' install scripts and mkosi run as root in the build | The same trust temperOS places in Ubuntu's archive for the system itself, and in systemd's project for mkosi, which Spec 50 names as the image builder. An audit of either is not this step's | T-01, T-05, T-33 |
| A-03 | The build stage is root with the right to mount, outside seccomp and AppArmor confinement, because mkosi builds a disk image. From version 5 the core image's definition, with the one script of it that runs at build time, runs there too. On CI a fork's code gets this on a throwaway runner with a token that can only read. On a developer's machine it gets the Docker host | mkosi was tried in a container without that right and did not build. ADR-066 keeps the right away from the code that boots an image: that code runs in a second container with none. Duty 1 of section 9 is the answer on a developer's machine | T-26, T-27 |
| A-04 | GitHub's runner image, its Docker and its hardware virtualisation are trusted as given | The same trust the `agents` job places in the runner | T-28 |

## 9. What a user of the test machine must do

1. Run `tests/machine/run` only on a checkout whose code you would run as root on that machine. On a branch from someone else, read the change first.
2. Do not record a pass as an exit criterion met. The bench decides (ADR-066).
3. Keep a run's records out of the repository, and read them before they are shown to anyone: a console holds whatever the image printed.
4. Move the image's pin and the snapshot's together, read what the next run prints about the packages, and read this model again. Move mkosi's pin in a change of its own, and read what changed upstream between the two commits first: mkosi runs as root in the build stage.
5. Treat the code that prints the core image's fact lines, [its report](../../os/core/mkosi.extra/usr/lib/boot-report/report), as part of what is reviewed: the judge believes what it says about what the image saw (A-01).
6. Read the record of a run that reports a problem before running it again. The record names the scenario and holds its console. A problem that is gone on the second run is a finding about the test machine: say so where the run is reported (G-07).
7. When a run's record says that the archive did not answer, run the job again once the archive answers. When GitHub cancelled the job at its limit and the times of the set-up's steps show a slow archive, run it again at once: part of what the first run fetched is then in the archive's caches (section 10). Either way, say where the run is reported that it was run again and why. Nothing fetches a second time for you. The line stands only when every fetch that failed was refused or never answered. A fetch of mkosi's archive from GitHub that fails gets no such line: the workshop's build stops with the builder's own words. Any other problem is read as duty 6 says (T-32).

Duties 1 to 4, 6 and 7 are held by nothing but this list. Duty 5 is held in part: `tests::core::the_report_says_what_it_sees_and_writes_nothing` holds that the report writes no file and starts nothing. That its lines are true is read by the reviewer.

## 10. What was observed

These were seen by hand from 2026-12-13 to 2026-12-17, on an arm64 laptop where the virtual machine is emulated, and in the runs of the CI job. They are not tests.

### A whole run

`tests/machine/run --out` a folder outside the repository, from nothing, ended with 0 after 16 minutes: the workshop in under 4 minutes, the build stage in about 3 and the boot stage in about 8.5. All 22 scenarios ran. The 14 checks held, and each of the 24 controls reported the problem it names. The longest scenario, an update that crashes on each of its three tries, took 6 minutes. The five runs before it, emulated with a thread for each processor, took 11 minutes each, and the last of them failed for a reason that was not the image's (the emulator, below). Afterwards no container, volume or image of the run was left in Docker, and the folder held the 22 records, the verdicts and the two build logs.

### The x86-64 path, rehearsed

CI's runner is x86-64 and the laptop is arm64, so the workshop was also built for x86-64, under emulation. That found one fault before the first CI run: apt names a package of the machine's own architecture without `:amd64`, and the search for the guest's kernel packages required the suffix. It is corrected, and `tests::pins::the_guests_kernel_packages_are_found_on_either_architecture` holds it. After that the x86-64 workshop was built and held to the snapshot, the judge's own tests passed in it, and the build stage made its keys, the nine small images and the key stores there. mkosi's build of the full stand-in could not be rehearsed, because the emulator does not implement a mount call that mkosi makes. The boot stage was not rehearsed for x86-64. Both ran for the first time on CI (below).

### The first two runs on CI

Both were on 2026-12-14, on GitHub's `ubuntu-24.04` runner, which is x86-64. The first was the push of the change that added this folder (run 49323901058, commit `1adf3df`). The second was the merge of that change into `main` (run 49338681144, commit `d792720`).

| | First run | Second run |
|---|---|---|
| Result | No problems: 22 scenarios ran, 14 checks held, 24 controls reported | The same |
| Hardware virtualisation | `/dev/kvm` opened inside the container, and the boot stage used it | The same |
| The workshop's set-up from the snapshot | 20.5 minutes | 2 minutes |
| The build stage, with mkosi's build | 4.6 minutes | 2.6 minutes |
| The boot stage | 2.4 minutes | 2.7 minutes |
| The whole job | 27 minutes 55 seconds | 7 minutes 46 seconds |

These runs answer the three questions of gap G-01, which is closed. The device opens inside the container. The build stage's rights are enough on the runner. A run took 8 minutes and 28 minutes of the 45 the job then had. mkosi's build and the boot stage, which could not be rehearsed for x86-64 on the laptop, ran there.

The two runs differ in one place, which is the time the set-up took to fetch from the snapshot archive. The first run's log did not say which step was slow, because the set-up printed nothing while it worked. It now prints how long each step took, and `tests::pins::the_set_up_says_how_long_each_of_its_steps_took` holds that.

### The archive, when it does not answer

To the afternoon of 2026-12-15 the `machine` job ran on 12 pushes. On nine it took between 6.5 and 9.5 minutes. On the other three the archive slowed it or failed it. The first run took 28 minutes (above). The push of commit `df31970` on 2026-12-15 failed (run 49491401437). The merge of that change into `main` (commit `d69d7c0`, run 49540809333) was cancelled at the job's limit, then 45 minutes, the limit T-29 names: its set-up took 31 minutes, 19 of them for the tools, and the build stage then printed nothing for 14 minutes, where it builds the stand-in with mkosi in about one. A run that is stopped from outside prints no line of its own. A slow archive is told by the times of the set-up's steps. The same afternoon a whole run on the laptop, on another network, took 49.5 minutes where it takes 16: its set-up took 31 minutes and mkosi's fetch 10.5, and it found no problems.

The run that failed was of a change to documents. Its set-up took 16 minutes, of which 381 s went to one package from the live archive and 450 s to the tools from the snapshot. In the build stage Ubuntu's snapshot service then answered `503 Service Unavailable` to 11 of mkosi's package fetches and `502 Bad Gateway` to 2. mkosi ended with an error and the run with a problem after 27 minutes, as ADR-066 requires of a failed fetch. The failed job was started again 7 minutes later and passed in 17.5 minutes.

apt was then measured against an archive made to fail on purpose, in two versions: apt 3.2.1 of the pinned base image, which the set-up's first steps use, and apt 3.2.2 of the reviewed snapshot (`3.2.2ubuntu0.1`), which the rest of the set-up and mkosi use. Both gave the same.

| The archive's answer for a package | Requests apt made | What apt did |
|---|---|---|
| 503 every time, with apt's own settings | 1 | Failed at once |
| 503 twice, then the file | 1 | Failed at once |
| 503 every time, with `Acquire::Retries` set to 9 | 1 | Failed at once |
| 503 with a `Retry-After` header of 2 s | 1 | Failed at once |
| 502 every time | 1 | Failed at once |
| The connection dropped twice, then the file | 3 | Fetched the file after 1 s |
| 503 for an index, on `apt-get update` | 1 for each form of the index | Failed |

apt's retry setting covers a connection that drops. It does not cover a 5xx answer. A second try for such an answer would have to run the whole apt command again, in the set-up and around mkosi, and ADR-066's rule would then be that a fetch is an error only after it failed several times. The owner chose on 2026-12-15 to build no retry and to record the fault. The rule stands as written.

What is built is one line. apt's wording was collected for eleven kinds of failed fetch. Seven are an archive that did not answer: the 503 and the 502 of the failed run, 500, 504, a connection that is dropped or stalls past apt's time limit (`Connection failed`), a port nothing listens on (`Unable to connect to`) and a name that cannot be looked up for want of a network (`Temporary failure resolving`). Four are not, and do not pass by waiting: a file that is not there (404), a wrong hash, a name that does not exist (`Could not resolve`) and a certificate apt does not trust. When every fetch a command failed on is of the first kind, the set-up and the build stage print one line after the command's last lines. From the output of the failed run itself, the build stage's function made this one:

```
PROBLEM the archive did not answer. Fetches that failed: 13. The first: 503 Service Unavailable. Run again once it answers
```

The set-up's functions and the build stage's were then run on both versions of apt in the pinned base image, against the archive made to fail. Both printed the line for a 503 and a 502 on a package, for a connection dropped every time and for a 503 on an index. Neither printed it for a 404 or for a wrong hash, and both stopped with their own problem all the same. With a sound archive neither printed anything. The workshop was also built from a copy of this folder whose archive answered 503 to everything: the set-up stopped at its second step with apt's last lines, the line and its own problem, and the build failed.

A wording that was not seen gets no line, and the run then fails as it did before. `tests::pins::a_fetch_the_archive_did_not_answer_is_said_plainly` and `tests::pins::the_build_stage_says_it_after_a_tool_that_failed` hold the wordings, the two kinds, and that a command that failed is run once. The run depends on Ubuntu's snapshot service until the project's own mirror exists and the pin file names it (ADR-066).

### The archive's caches, and the job's limit

Later on 2026-12-15 the push of the change that wrote the paragraphs above (commit `5326321`, run 49567071812) was cancelled at the limit as well. Its set-up took 33 minutes, and the build stage then printed nothing for 12. No fetch failed in it, or in the run cancelled before it, so neither printed the line.

The snapshot service's own answers say where the time goes. Every file it serves carries a header, `x-cache-status`, which reads `HIT` or `MISS` and names one of three caches. That afternoon eight misses took 2.3 to 3.6 s to their first byte, and one hit took 0.5 s. Fourteen more fetches, timed without reading the header, fell into the same two groups: nine took 3.4 to 5.9 s and five about half a second. One file asked for three times was a hit from one cache and a miss from the two others. Six files that the cancelled run had fetched an hour before were all misses.

apt keeps one queue for an archive, so the files of a run are asked for one after the other, and there are several hundred: the workshop holds 264 packages, the stand-in 102 and the core image 100.

| The `machine` job on 2026-12-15, by its start (UTC) | The tools, in the set-up | The job |
|---|---|---|
| 07:49, the push of `df31970` | 450 s | Failed after 27.5 minutes, with 13 fetches refused |
| 08:23, that job again | 338 s | No problems, in 17.5 minutes |
| 12:32, the merge `d69d7c0` | 1138 s | Cancelled at 45 minutes |
| 14:46, the push of `5326321` | 1269 s | Cancelled at 45 minutes |
| 16:38, that job again | 210 s | No problems, in 18 minutes |
| 16:58, the job of `d69d7c0` again | 177 s | No problems, in 17 minutes |
| 17:29, the merge `ca24dfb` | 87 s | No problems, in 11.5 minutes |

On 2026-12-14 the tools took 57 s, and the job between 6.5 and 9.5 minutes.

A run that came shortly after another was faster, and the two that came after a quiet spell were cancelled. That is not the whole of it. The run at 16:38 was fast though the six files had been misses a quarter of an hour before, and the run at 14:46 was slow two hours after the one at 12:32. How long a cache keeps a file is not known, and what a miss costs changed within the afternoon. Neither is in this project's hands until its own mirror exists (ADR-066).

The limit decided the two cancelled runs, and not the image. With nothing cached, a run spent 31 to 33 minutes in the set-up and more than 14 in mkosi's fetch, which those two runs did not finish, and the boot stage takes 2.5 more. That is more than 50 minutes, against a limit of 45. The limit is now 90 minutes, twice the old one, which leaves room above what was seen. It still bounds a run that hangs (T-29). If a run needs longer, the times of its steps say so, and the limit is set again from them.

A slow run was seen to its end on CI the same evening: the push of the change that raised the limit (commit `c55e9c8`, run 49628210310) found no problems in 41 minutes 41 seconds. Its set-up took 552 s for the tools and 853 s for the guest's packages, and mkosi's build of the stand-in took 839 s where it takes about 60. No run that needed more than the old limit of 45 minutes has been seen to pass.

### The core image, built and booted here

Before the definition was written into the repository it was tried on 2026-12-16 and 2026-12-17 in a container made from the workshop's own recipe, on the laptop. Four things seen there shaped what this folder now does:

| What was seen | What follows here |
|---|---|
| An image put on a disk of its own size did not boot: the first boot found no room for the root partition, waited 90 s for it and stopped in emergency mode | The boot stage puts the core image on a disk of 12 GiB, larger than the image, as a node's disk is |
| An image without D-Bus did not hear the power button: nothing happened in 480 s after the press | Such a run ends at its limit, which is a problem, as T-34 requires. The image now carries D-Bus, and it powered itself off about 5 s after one press |
| A builder without udev's own tool left the hardware database out of the image, and the first boot then wrote 14 MB of it into the node's own `/etc` | The workshop holds `udev` by name |
| The archive's mkosi is version 26, and the definition is written for 27.1 | The workshop holds upstream's source at a pinned commit beside it, and the definition stops an older mkosi |

Then the code of this folder was run there: the whole build stage, and the boot stage's own functions on the core image's two scenarios and one stand-in.

- The build stage ended with no problem in 291 s. mkosi built the core image in about two minutes, its 100 packages were held to the snapshot, and its three boot files were signed.
- With Secure Boot enforcing the image said what the check requires, and its hash of its own command line was the hash of the line the host had read from the signed kernel image. The host pressed the button at 99 s and the machine powered itself off 2 s later. With an empty key store the same image booted with Secure Boot off and the kernel not locked down, and the check reported `setup-mode`, as its first control must. Given a stand-in in place of the image, it reported `no-report`.
- One fault of the definition was found by the build stage itself. A change that left the kernel image off the boot partition was stopped with `only ['/EFI/BOOT/BOOTX64.EFI', '/EFI/systemd/systemd-bootx64.efi'] to sign on the boot partition`, before anything was booted.

A whole run of the script followed on the laptop, from nothing. It found no problems in 17 minutes 23 seconds: 310 s in the build stage, 129 s of them mkosi's build of the core image, and 575 s in the boot stage. The core image powered itself off 2 s after the press at 99 s, and under the empty key store 6 s after the press at 134 s. The image built in that run's new workshop had the same hash of `/usr` and the same command line as the one the lab's container had built shortly before. Nothing of the run was left in Docker: no container, no volume, no image, and no record of the builder's that the run had made. Its records are the recorded run under [tests/recorded/](tests/recorded/). The tests and documents of this version were finished after it, and the run on the finished change is named in the change's own message.

One thing in that run was not as "from nothing" says. Docker's builder did not fetch mkosi's archive. It held the file from a build made by hand earlier that day, and `--no-cache` does not make it fetch again a file whose hash it is given and already holds. The pins stage hashed the archive inside the workshop all the same, and the run's cleanup removed the builder's record of it. A CI runner starts with a builder that holds nothing.

What was not seen is gap G-09: the job on CI, where the machine runs at its real speed.

### The pins, broken by hand

The workshop was built three times with its pins broken. Each build failed.

| What was broken | What happened |
|---|---|
| The snapshot date set to 1 January 2027 | Refused before anything was fetched: `the snapshot date 20270101T000000Z is not in the past` |
| The date written as `latest` | Refused the same way: `the snapshot date 'latest' is not written as 20261212T000000Z` |
| The snapshot set to 1 November 2026, six weeks older than the base image | apt could not install the tools, because the base image's own apt is newer than the one that snapshot offers. The two pins move together |

The same build showed what happens when the live archive is ahead of the snapshot, as it will be once Ubuntu publishes an update after the pinned date. The four packages fetched from the live archive were newer than that snapshot's, and the step meant to put them back did nothing: apt does not name an older version as its candidate. The check of the pins would then have failed every build until the pins were moved. The step now gives the snapshot a priority above what is installed, for its two commands only. With the same older snapshot, apt then put all four back (`openssl` from `3.5.5-1ubuntu3.8` to `3.5.5-1ubuntu3.7`, `ca-certificates` from `20261130` to `20260816`).

### The judge's own tests, broken by hand

A copy of this folder was broken in 69 ways, one at a time, and the judge's own tests were run on each copy: a second place that signs, a boot stage with the network, a reset read as a power-off, a control taken off a check, a pin with no digest, a skipped test, a model that names a test that is not there, and so on through the laws of ADR-066. The first pass found three faults in the tests, and no fault in what they test. Two breaks were not caught: a cleanup that ends the script with 0 after a stage failed, and a boot stage started after a failed build. One test now runs the script with a stand-in for Docker and holds both. One break made the tests wait without end where they should fail, because a refusal that is gone let the boot stage go on to run the tests inside themselves. Those tests now fail at once. After that, and after the three corrections below, each of the 69 breaks failed the tests. On 2026-12-15 fifteen breaks were added for the archive that does not answer: a file that is not there said to be such an archive, a line made though another fetch failed too, a failed command run a second time, a run that goes on after the line, and so on. Two more break the job's limit in the workflow. Each of the 86 fails the tests. The script that does this is not in the repository.

For version 5 the copy also holds the core image's definition, and 67 breaks were added for the new code: a press given to a stand-in, a press repeated, another order sent on the control socket, a command line or a hash of `/usr` that is not held, mkosi fetched without a hash or from a branch, a third folder given to the workshop, a word added to the image's command line, a report that writes a file, and so on. The first pass did not catch seven of them. Four were in the step that hands a scenario to the machine: a disk as small as the image, a boot without the button, and a judge given neither the build's statement nor the signed command line. A whole run fails on each of the four, and no test did. One test now runs that step with its tools replaced and holds all four. The other three were a control taken off a check that has two, the builder's record of mkosi's archive left behind by the cleanup, and a definition read from another place than the workshop's copy. The law of the check ids now holds every check's controls, and the tests of the script hold the other two. After that each of the 153 breaks failed the tests. Twelve more came with the corrections of the next section: a word of the cleanup that is only the beginning of a folder's name, a word that takes any archive of mkosi, a commit taken as it is written, a definition copied with what a build by hand left, a developer's own settings handed to mkosi, a list of what the workshop is not given that is shorter or gone, and so on. Each of the 165 failed the tests.

### What the change did elsewhere

Before the push the change was read for what it breaks outside this folder. Three things were found, each was shown by a run, and each is corrected in the same change.

1. **The reader's model test.** The new job holds three lines the `agents` job also holds. The reader's test took a line its model names from either job, so with the `agents` job moved off its pinned runner the test still passed. Both models' tests now look in the component's own job and at the top of the workflow only.
2. **Docker's build cache.** A build with `--no-cache` reads no cache and still writes one. Each run left about 2 GB of it on the machine, which the script's cleanup did not name. The script now removes those records, found by the words of the workshop's own steps, and a test holds that every step of the recipe carries one of those words.
3. **The live archive.** It is the paragraph above, under the pins.

The change of version 5 was read the same way, by three readers apart from its author. Five things were found. Each was shown by a run or read in the source of the version in use, and each is corrected in the same change or written down here.

1. **The cleanup's words.** The word for the definition's copy, `/opt/core`, was only the beginning of a folder's name, and the word for mkosi's archive named no commit. A throwaway build whose one step made `/opt/coreprobe-blast` was found by the run's own filter. The builder's source confirms it: a word finds a record wherever it stands in a description. The copy is now under `/opt/workshop/`, the archive's word carries its commit, which the script takes only as hex, and a test holds the words and seven descriptions another project could have left. The folders `/opt/workshop/` and `/opt/test-machine` were words before this version and still are (T-08).
2. **A build by hand in the definition's folder.** The workshop was given the folder as it stood. The build stage's own copy, run on a folder that held what a build in place leaves, handed mkosi a `mkosi.local.conf`, which the pinned mkosi reads beside the definition, and the earlier build's outputs, among them a disk image of 9 GB. The folder now has a `.dockerignore`, the build stage leaves the same names out of its copy, and a test holds both (T-08).
3. **What a run needs.** The recipe's second folder and its fetched archive need BuildKit. The documents said Docker and nothing else.
4. **A count that was stored.** The evidence index said six gaps of this model are open. With G-08 and G-09 it is eight.
5. **More fetches.** The core image's build fetches about as many files again as the stand-ins' does, and any of them can be refused (T-32). Nothing was changed for it: each build's log shows where every one of its packages came from, and a shared cache would end that.

Two things of gap G-09 were read and not run. The runner's image lists Docker 28.0.4, which carries BuildKit 0.20.2, and Buildx 0.39.1. In the source of BuildKit 0.20.0 `ADD --checksum` takes a build argument. The second folder is a flag of Buildx, and was not read at that version. For the press, systemd 259's source was read, not Ubuntu's patches to it. The report runs after `multi-user.target`, which waits for logind, and logind says it is ready only after it has found the buttons. Near start-up logind holds back the lid switch and not the power key. What reading cannot rule out is a press that comes before udev has named the button to logind. Such a run would end at its limit of 900 s as a problem, never as a pass.

### The emulator, booted many times

The fifth whole run ended with a problem in one check. A control that must boot, the altered disk with an empty key store, did not: its kernel stopped 1.3 s into the boot with `Oops: int3` and a panic, on a disk that had booted in the four runs before. The judge read the run as a reset and not as a boot, as T-12 requires, and the suite failed. The image was sound.

One small image was then booted many times in each of the two ways QEMU can emulate several processors, on the same laptop.

| How the processors are emulated | Boots of the one image | Went wrong | Whole runs | Failed with a sound image |
|---|---|---|---|---|
| A thread for each, which is QEMU's default and what the suite used | 600 | 4. One crashed with `Oops: int3`. Three did not power off in 180 s, and the one whose console was kept stopped where the firmware starts the boot file | 5 | 1, with `Oops: int3` |
| One thread for all | 660 | 0 | 2 | 0 |

If the way of emulating made no difference, the four of the first row landing on one side would happen about 1 time in 20. The kernel's mailing list holds the same crash from July 2023, under the subject "qemu-x86_64 booting with 8.0.0 stil see int3": only where QEMU emulates, only with several processors, gone when QEMU is built without a thread for each, and seen once in hundreds or thousands of boots. Both crashes here were a breakpoint taken at an instruction the kernel rewrites while it runs, which is where that report looks for its cause.

The suite now emulates with one thread, and the image still sees the same number of processors. Where there is hardware virtualisation, as on CI, nothing changed. What is not known stays with gap G-07.

### The design's adversarial review

Before the laws of ADR-066 were written, three adversaries were set on the design and on a prototype. Each of their fifteen findings was reproduced, and they came down to nine causes. Seven are now held by a test of section 6: an ending read from the emulator's exit status (T-12), a third key the three hashes do not show (T-13), a refusal counted without its reason (T-14), a candidate told apart by nothing (T-15), a rollback rule written for two tries (T-17), a disk binding read loosely (T-17), and a scenario passed through a firmware table (T-09). The other two, mkosi's apt going on after a failed fetch and four packages outside the pin, are T-03 and T-02.

### The scores and the picture

The scores of the appendix were computed with the `cvss` library, version 3.6. The four threats of version 5 were given vectors the appendix already held, with the scores computed for them: T-33 as T-01, T-34 and T-35 as T-12, and T-36 as T-30. The picture of section 3 was parsed with Mermaid 11.17.2, and a copy broken on purpose was refused.

## 11. Security issues found while writing this model

1. No vulnerability was found in a component of temperOS. The test machine ships in none.
2. Nine gaps were found (section 7), and the first is closed. One, G-04, is about the repository's settings and is the owner's.
3. One fact about Ubuntu's kernel was found during the design and matters beyond this folder: under Secure Boot it trusts five keys of its own, whatever is enrolled in the firmware. "Only our key" can therefore mean the keys taken from the firmware and never every key the kernel holds. ADR-066 records it, and step S5 inherits it: the core image's check is written the same way.
4. One fact about systemd's boot stub matters beyond this folder: under Secure Boot it still adds kernel arguments from a machine's SMBIOS strings, and nothing in the stub turns that off. The core image's report gives the hash of the command line its kernel got, and the check here holds it to the signed one (T-35). Whether the disk's key is also bound to the PCR the stub measures such arguments into is step S7's to decide.

## 12. Changes

- 2026-12-13: version 1.
- 2026-12-14: version 2. The CI job ran for the first time, on the push of version 1 and on its merge, and passed both times with hardware virtualisation (section 10). Gap G-01 is closed. The workshop's set-up now prints how long each of its steps took, because the first run spent 20 minutes there and its log did not say where. No threat, score or accepted risk changed.
- 2026-12-15: version 3. Ubuntu's snapshot service refused 13 fetches and a run failed on a change to documents, and the next run was cancelled at the job's limit while the archive was slow (section 10). apt was measured: it asks once for a file that gets a 5xx answer, whatever its retry setting. The owner chose to build no retry. The set-up and the build stage now say in one line that the archive did not answer, and two tests hold the line and that a failed command is run once. Threat T-32 and duty 7 are new. No other threat, score or accepted risk changed.
- 2026-12-15: version 4. Two runs were cancelled at the job's limit of 45 minutes with no failed fetch. The snapshot service's answers show why: a file that is not in its caches costs seconds, and a run with nothing cached needed more than 50 minutes (section 10). The job's limit is now 90 minutes. T-32 names a run that meets the limit, and duty 7 a job that was cancelled there. The note that left a slow archive out of C2 is gone. No score or accepted risk changed.
- 2026-12-17: version 5. Step S5 gives the test machine its first image that is temperOS. The build stage builds the generic variant of the core image from `os/core/` with upstream's mkosi at a pinned commit and signs it, and the boot stage boots it as it is built: one more check, `c1-core-boot-generic`, with two controls. The host presses the power button once to end such a run. New are the outside party E7 and the crossing C9, threats T-33 to T-36, and gaps G-08 and G-09. T-07, T-08, T-09, T-18 and T-23 say more, and their scores did not change. A-02 also answers T-33, and A-03 names the definition. Duty 5 has its code, and duty 4 names mkosi's pin. The words on mkosi's slow fetch are brought up to date with the slow run that was seen to its end (section 10). Every scenario's record gains one field, when the power button was pressed. The records of the core image's two scenarios carry two more: what the build stage says it built, and the command line of each kernel image on the disk. No field is lost. The workshop gains `udev` and `erofs-utils` by name. Before the push the change was read for what it breaks elsewhere (section 10): the cleanup's words were narrowed, what a build by hand leaves in the definition's folder no longer reaches mkosi, P1 names the builder a run needs, G-09 names the build on the runner's own architecture, and duty 7 names a failed fetch of mkosi's archive.

## Appendix: the CVSS 4.0 vectors

An id begins a row only where it is defined, so here the score comes first.

| Score | Threat | Vector |
|---|---|---|
| 9.2 Critical | T-01 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N` |
| 9.2 Critical | T-02 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N` |
| 8.3 High | T-03 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:L/VI:H/VA:L/SC:N/SI:N/SA:N` |
| 8.3 High | T-04 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:L/VI:H/VA:L/SC:N/SI:N/SA:N` |
| 9.5 Critical | T-05 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:H/VI:H/VA:H/SC:H/SI:H/SA:H` |
| 2.0 Low | T-06 | `CVSS:4.0/AV:L/AC:L/AT:P/PR:L/UI:N/VC:L/VI:N/VA:N/SC:N/SI:N/SA:N` |
| 4.9 Medium | T-07 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:L/UI:N/VC:N/VI:L/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-08 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-09 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-10 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-11 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-12 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-13 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-14 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-15 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-16 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-17 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.3 High | T-18 | `CVSS:4.0/AV:N/AC:L/AT:N/PR:L/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 6.9 Medium | T-19 | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:L/SC:N/SI:N/SA:N` |
| 6.3 Medium | T-20 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:L/VI:L/VA:L/SC:N/SI:N/SA:N` |
| 8.9 High | T-21 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-22 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 2.1 Low | T-23 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:A/VC:N/VI:L/VA:N/SC:N/SI:L/SA:N` |
| 2.0 Low | T-24 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:L/UI:A/VC:N/VI:L/VA:N/SC:N/SI:N/SA:N` |
| 8.9 High | T-25 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 6.9 Medium | T-26 | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:L/SC:N/SI:N/SA:N` |
| 7.5 High | T-27 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:A/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N` |
| 8.3 High | T-28 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:L/VI:H/VA:L/SC:N/SI:N/SA:N` |
| 6.9 Medium | T-29 | `CVSS:4.0/AV:N/AC:L/AT:N/PR:N/UI:N/VC:N/VI:N/VA:L/SC:N/SI:N/SA:N` |
| 2.1 Low | T-30 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:A/VC:L/VI:N/VA:N/SC:N/SI:N/SA:N` |
| 2.1 Low | T-31 | `CVSS:4.0/AV:L/AC:H/AT:P/PR:N/UI:N/VC:N/VI:L/VA:L/SC:N/SI:N/SA:N` |
| 6.3 Medium | T-32 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:L/VA:L/SC:N/SI:N/SA:N` |
| 9.2 Critical | T-33 | `CVSS:4.0/AV:N/AC:H/AT:P/PR:N/UI:N/VC:H/VI:H/VA:H/SC:N/SI:N/SA:N` |
| 8.9 High | T-34 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 8.9 High | T-35 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:N/VC:N/VI:H/VA:N/SC:N/SI:H/SA:N` |
| 2.1 Low | T-36 | `CVSS:4.0/AV:N/AC:L/AT:P/PR:N/UI:A/VC:L/VI:N/VA:N/SC:N/SI:N/SA:N` |
