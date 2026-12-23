# The test machine

One script builds stand-in images and temperOS's [core image](../../os/core/README.md), signs them with keys made for the run, boots them in a virtual machine with Secure Boot firmware and a software TPM, and judges from outside what they did. It prepares exit criteria 1 to 4 of Phase 0, Part B ([the plan](../../docs/temperOS-design-package/94-phase-0-plan.md), steps S3 and S5). The decision behind it is [ADR-066](../../docs/temperOS-design-package/adr/ADR-066-images-tested-in-a-virtual-machine-first.md), and its threat model is [THREAT-MODEL.md](THREAT-MODEL.md).

**A pass here is preparation.** An exit criterion is met only by a recorded run on the bench. All but one of the checks read stand-ins, which are not temperOS. Every key is made for the run, and the virtual machine stands in for real firmware and a hardware TPM. ADR-066 lists what it cannot show.

## Running it

```sh
tests/machine/run                    # on any machine with Docker and BuildKit
tests/machine/run --require-kvm      # as CI runs it: no hardware virtualisation is a problem
tests/machine/run --out ~/tm-records # keep each scenario's record and the build logs
```

It needs Docker with BuildKit as its builder, which is Docker's `buildx` plugin, and nothing else: the workshop's recipe takes a second folder and fetches an archive that is held to its hash, and Docker's older builder does neither. It ends with 0 only when every check held and every control reported its problem, with 2 for an argument it does not know, and with another number for any problem. Nothing skips: a missing tool, a scenario that did not run and a test that did not run are problems.

A run starts from nothing and keeps nothing: it builds its workshop without a cache, makes a new work folder, and removes both at the end, with what Docker's builder kept of the build. It finds the builder's records by words of its own recipe: the two folders the workshop's steps name, the step that checks the pins, and the address of mkosi's archive with its commit. The builder is shared with every other project on the machine, so a build of another project whose steps name `/opt/workshop/` or `/opt/test-machine` loses its cached steps too. The folder for `--out` is refused inside a git work tree. On an arm64 laptop, where the machine is emulated, a run takes about 17 minutes. On CI, with hardware virtualisation, a run took 6.5 to 9.5 minutes before the core image was added, when the snapshot archive had the packages in its caches. How long it takes there with the core image is known after its first run. On 2026-12-15, when it had none, a run needed more than 50, and the job's limit is 90 for that reason. The difference is the fetching, and the set-up prints how long each of its steps took.

When the archive refuses a fetch or does not answer, the run fails, and one line of its record says so: `PROBLEM the archive did not answer`, with the number of fetches that failed and the first reason. Nothing fetches a second time. Run it again once the archive answers. A job that GitHub cancelled at its limit, with a slow set-up in its record, is run again at once. Either way, say that you did where the run is reported ([threat model](THREAT-MODEL.md), duty 7 of section 9).

**Run it only on code you would run as root on that machine.** The build stage is a root container with the right to mount, because mkosi builds a disk image ([THREAT-MODEL.md](THREAT-MODEL.md), A-03).

The judge's own tests need no container and no machine:

```sh
python3 -I tests/machine/stage.py tests
```

## What a run does

| Stage | Where | What |
|---|---|---|
| The workshop | `docker build` | Ubuntu 26.04 by digest, with every tool from one dated archive snapshot, and mkosi's source at one upstream commit. Every installed version is checked against the snapshot and printed, and the archive of mkosi's source is held to its hash |
| The build stage | A container that may mount, with the network | Makes four throwaway signing keys, builds the small images, the full stand-in and the core image, signs every boot file and module through [tm/sign.py](tm/sign.py), builds the key stores, deletes the private keys and searches everything it leaves for one |
| The boot stage | A container with no privilege, no network and no private key | Runs the judge's own tests, boots 24 scenarios, reads each one's console, key store, boot partition and disk header, and judges 15 checks with their 26 controls |

## The checks

Each check is one function over the runs of named scenarios ([tm/checks.py](tm/checks.py)). Each has at least one control: a run on which it must report one named problem. A control that passes fails the suite.

| Check | Exit criterion | What must hold | Controls |
|---|---|---|---|
| `c1-boot-generic` | 1 | An image signed with our key boots with the generic kernel, Secure Boot enforcing, the firmware out of Setup Mode, and the kernel trusting no key from the firmware but ours | An empty key store; an image that says everything and then resets; one more key in the firmware variable `MokListRT` |
| `c1-boot-realtime` | 1 | The same with the real-time kernel | An empty key store; the generic image offered as the real-time one |
| `c1-refuse-other-key` | 1 | The firmware refuses a loader signed with another key | The same disk with an empty key store, where it boots; an empty disk, which is not found and not refused |
| `c1-refuse-unsigned` | 1 | The firmware refuses an unsigned loader | The same disk with an empty key store; a loader that is signed, by another key |
| `c1-refuse-altered` | 1 | The firmware refuses a loader signed with our key and altered afterwards | The same disk with an empty key store; a loader signed with another key |
| `c1-refuse-kernel-image` | 1 | Our own signed loader refuses a kernel image signed with another key | The same disk with an empty key store; a refusal by the firmware, where the loader never ran |
| `c1-core-boot-generic` | 1 | The core image with the generic kernel, as it is built, boots under our key as the first check requires; the kernel's command line is the one its signed kernel image carries, `/usr` is the dm-verity device whose hash that line names, no unit failed, and one press of the power button ends it | The same image with an empty key store; a stand-in image, which is not the core image |
| `c2-modules-generic` | 2 | The kernel is locked down, loads a module signed with the enrolled key without taint, and refuses an unsigned one and one signed with another key, each because its key was rejected | The same files with an empty key store, where every one loads |
| `c2-modules-realtime` | 2 | The same with the real-time kernel | The same |
| `c3-update-stays` | 3 | An update installed with tries boots, is marked good, passes its health check and stays | An update that crashes; an update that fails its health check |
| `c3-revert-by-boot-counting` | 3 | An update whose boot never completes is started once for each try it was given and is then given up, with no agent involved | A sound update; an update that boots and fails later |
| `c3-revert-by-agent` | 3 | An update that boots and is marked good, then fails its health check, is taken off the boot menu by the agent, and the older version starts next | A sound update; an update the boot counter gives up |
| `c4-disk-bound` | 4 | The data partition's key is sealed to PCR 7 of the TPM, and no key slot opens without it | The same image built with the default binding, which seals to no PCR |
| `c4-unlock-after-update` | 4 | The data partition unlocks with nobody present on every boot before and after an update | The same disk on a new TPM |
| `c4-locked-after-rotation` | 4 | Until step S7: after the signing key is rotated, the data partition stays locked | The same disk before the rotation, where it unlocks |

The last check states what is true today. With the key sealed to the literal value of PCR 7, a rotation of the signing key locks the data partition. Step S7 binds the key to a signed policy instead and turns this check around.

## The core image

The build stage builds the core image from [os/core/](../../os/core/) of the repository, with upstream's mkosi at the commit of [workshop.pin](workshop.pin) and from the same archive snapshot as everything else, and signs its boot files with the run's key. Today it builds the `generic` variant. The workshop is given that folder as it stands in the checkout, without what a build in place leaves in it and without a developer's own settings for mkosi ([.dockerignore](../../os/core/.dockerignore)). The build stage leaves the same names out of the copy it hands mkosi.

The image is booted as it is built. Nothing is added to it for the test, and it is told nothing: it has no scenario file and takes no word from the host. A stand-in powers itself off when it has said everything. The core image stays up, as it does on a bench, so the host presses the machine's power button once, when the console first holds the last line of the image's report, and the image powers itself off. A run that needs more than that press to end is a problem.

Before the boot the host reads from the disk who signed each boot file and which command line the unified kernel image carries. The check holds the image's own account against both.

## What an image must say

The judge reads fact lines on the serial console, and nothing else the image prints:

```
REPORT v=1 key=value key=value ...
```

The marker may stand anywhere in a line. A key is written in small letters, a value holds no space, and no key appears twice. A line that holds the marker and does not read this way is a problem. The small images' lines are written by [small/init](small/init), the full stand-in's by the scripts under [standin/mkosi.extra/usr/local/](standin/mkosi.extra/usr/local/), and the core image's by [its own report](../../os/core/mkosi.extra/usr/lib/boot-report/report), which is part of the image.

The judge does not take from the image what the host can know itself: how a run ended, who signed each boot file, which command line a kernel image carries, what the key store and the boot partition hold after the run, and the header of the data partition.

## What is where

| Path | What it is |
|---|---|
| [run](run) | The script. It starts the workshop build and the two stages |
| [workshop.pin](workshop.pin) | The pins: the base image's digest and the snapshot's date, which move together in a change of their own, and the commit of mkosi's source with the hash of its archive |
| [os/core/](../../os/core/) | The core image's definition. It is outside this folder, and the workshop is given a copy |
| [ubuntu.conf](ubuntu.conf) | Every name that is Ubuntu's: the archive, the release, the packages, the firmware's files |
| [workshop/](workshop/) | The recipe of the container both stages run in |
| [stage.py](stage.py), [tm/](tm/) | The stages, in Python with its standard library alone |
| [small/](small/) | The small images' one program: it says what it sees and powers off |
| [standin/](standin/) | The full stand-in: systemd, a boot loader with boot counting, a data partition bound to the TPM, and an agent that reverts a version that fails its health check |
| [tests/](tests/) | The judge's own tests, and under [tests/recorded/](tests/recorded/) one whole run they are held on |

## Changing it

- **A new check** needs a control and a test. Without a control it cannot be written. Every problem it can report must be drawn in [tests/judge.py](tests/judge.py), or the tests fail. A check's id is stored by others and does not change.
- **A new scenario** must be read by a check or a control, or the tests fail.
- **A change to the judge or to an image's fact lines** means recording a run again: `tests/machine/run --out` a folder, then copy its scenario records over [tests/recorded/](tests/recorded/) and read them before they are committed.
- **Signing** happens in [tm/sign.py](tm/sign.py) and nowhere else. The keys of the key ceremony later replace the test keys there.
- **Moving the pins**: change the image and the snapshot together in [workshop.pin](workshop.pin), run the whole suite, read the package lists it prints, and read the threat model again. Its header names the snapshot it was reviewed at, and a test holds that to the pin. A move of the snapshot is also a move of the two kernel packages the core image names ([os/core/](../../os/core/README.md)).
- **Moving mkosi**: change the commit and the sha256 of GitHub's archive of it, in a change of their own, and run the whole suite. Read what changed upstream between the two commits first: mkosi runs as root in the build stage.
- **A change to the core image's definition** is checked by a whole run. A change to its report's lines also means recording a run again.
- **The CI job** is held as text by [tests/ci.py](tests/ci.py), and the threat model is held to the code by [tests/model.py](tests/model.py).
