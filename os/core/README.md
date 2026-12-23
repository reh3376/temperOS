# The core image

This folder is the definition of temperOS's core image: the read-only base that every node boots, before any role layer is added ([Spec 50](../../docs/temperOS-design-package/specs/50-lifecycle-build-release.md), section 1). It is step S5 of the [Phase 0 work plan](../../docs/temperOS-design-package/94-phase-0-plan.md), and the step is not finished. The list at the end says what is not here yet.

It is a development build. Its boot files are signed with a key made for one test run and deleted in it, and nothing built from it is handed to anyone ([ADR-052](../../docs/temperOS-design-package/adr/ADR-052-ubuntu-now-debian-fallback.md), [ADR-069](../../docs/temperOS-design-package/adr/ADR-069-ci-builds-the-core-image-and-keeps-nothing.md)).

## What the image is

| Partition | Size | Made | Holds |
|---|---|---|---|
| EFI system partition | 1 GiB | By the build | systemd-boot, its two settings files, and one unified kernel image: the kernel, the initrd and the kernel's command line in one file, which is signed as one. At a boot systemd adds a random seed for the next one |
| `/usr`, slot A, hash tree | 64 MiB | By the build | The dm-verity hash tree of slot A |
| `/usr`, slot A | 4 GiB | By the build | The whole system, read-only, in an erofs file system |
| `/usr`, slot B, hash tree | 64 MiB | By the build, empty | Room for the next version's hash tree |
| `/usr`, slot B | 4 GiB | By the build, empty | Room for the next version |
| Root | The rest of the disk, at least 1 GiB | By the first boot | This node's own files: `/var`, and its own layer of `/etc` |

How the pieces hold together:

- **What is signed carries the hash of what is run.** The build computes the dm-verity hash of `/usr` and puts it in the kernel's command line as `usrhash=`. The command line is part of the unified kernel image, so signing that one file covers the kernel, the initrd, the command line and, through the hash, every file under `/usr`.
- **The disk is larger than the image.** The image ends after slot B. At the first boot systemd-repart, in the initrd, makes the root partition in the space behind it. The same partition table then holds on a 16 GB disk and on a 2 TB one.
- **`/etc` is the image's base configuration with the node's own changes on top.** The build copies the `/etc` it made into `/usr/share/factory/etc`, so it is under dm-verity and follows the slot. The initrd mounts it as the lower layer of an overlay whose upper layer is the root partition's own `/etc` ([sysroot-etc.mount](mkosi.initrd.conf/mkosi.extra/usr/lib/systemd/system/sysroot-etc.mount)). An update replaces the base and leaves the node's layer alone, which is what Spec 50 asks of `/etc` in section 1.
- **What runs is named.** [00-core.preset](mkosi.extra/usr/lib/systemd/system-preset/00-core.preset) enables the units this image means to run and disables every other one. Without its last line systemd would enable every unit that can be, because the image starts with no `/etc` of its own.
- **The image says what it sees.** [The report](mkosi.extra/usr/lib/boot-report/report) prints fact lines to the journal and the serial console at every boot and when the machine goes down: the kernel, Secure Boot's state, the hashes of the firmware's key lists, the keys the kernel trusts, the hash of the kernel's command line, what `/usr` is mounted from and what dm-verity says of it, and which units failed. It writes no file and judges nothing. [The test machine](../../tests/machine/README.md) reads those lines from outside, and the bench will read the same ones ([ADR-066](../../docs/temperOS-design-package/adr/ADR-066-images-tested-in-a-virtual-machine-first.md)).
- **Nobody can log in.** No account has a password, the image holds no login program, and no login prompt is started on a console.
- **The image stays up.** Nothing tells it to stop. One press of the power button ends it, as on a bench, which needs D-Bus for systemd-logind to hear the button.

## How it is built

```sh
mkosi --force --profile=generic --image-id=temperos --image-version=0.0.1 \
      --source-date-epoch=<the archive snapshot's date, in seconds> build
```

mkosi is upstream's, at one commit, and the packages come from Ubuntu's archive snapshot of one date. Both pins are in the test machine's [workshop.pin](../../tests/machine/workshop.pin), because the test machine's build stage is the one builder today ([tm/build.py](../../tests/machine/tm/build.py), `core`). It copies this folder, writes the snapshot as mkosi's only apt source, reads the name and the version from [os-release](mkosi.extra/usr/lib/os-release), runs the command above, checks that every package in the image is the snapshot's, and signs the boot files. A mkosi older than 27.1 stops at the first line of [mkosi.conf](mkosi.conf).

- **mkosi signs nothing.** It builds unsigned boot files. Whoever holds the key signs them: today the test machine's [signing module](../../tests/machine/tm/sign.py) with a key made for the run, later the keys of the key ceremony.
- **The kernel variant is a profile.** `--profile=generic` or `--profile=rt`. [mkosi.finalize](mkosi.finalize) writes it into os-release as `VARIANT_ID`, and stops a build that was given no profile, two, or another name or version than os-release holds.
- **What a build in place leaves is not the definition.** Run in this folder, the command above writes `out/` and `pkgcache/` here. git ignores them, as it does a `mkosi.local.conf` or a `mkosi.local/` of your own, which mkosi reads when it finds one. The test machine's workshop is not given any of them ([.dockerignore](.dockerignore)), and its build stage leaves them out of the copy it hands mkosi. Any other file put in this folder is part of the definition for a run on that machine.
- **The same inputs are meant to give the same image.** Every partition's identifier is derived from the `Seed=` of mkosi.conf, and every file's time is the snapshot's date. In the lab, three builds of one definition on one machine gave the same `/usr` hash, the same disk and the same kernel image, byte for byte. No test holds that yet.

## What is where

| Path | What it is |
|---|---|
| [mkosi.conf](mkosi.conf) | What the image is, with nothing of Ubuntu's own in it |
| [mkosi.conf.d/ubuntu/](mkosi.conf.d/ubuntu/) | Everything that is Ubuntu's: the release, the package names, and the kernel package of each variant. To move to another base, this folder is replaced ([ADR-052](../../docs/temperOS-design-package/adr/ADR-052-ubuntu-now-debian-fallback.md), point 4) |
| [mkosi.repart/](mkosi.repart/) | The partitions the build makes |
| [mkosi.extra/](mkosi.extra/) | The files temperOS adds to the image: os-release, the report and its unit, the preset, and the root partition's definition for the first boot |
| [mkosi.initrd.conf/](mkosi.initrd.conf/) | What is added to mkosi's own initrd: the mount that puts `/etc` together |
| [mkosi.finalize](mkosi.finalize) | Run by mkosi when the image's files are complete: the variant, the partition definitions for the first boot, and the base of `/etc` |
| [mkosi.sandbox/](mkosi.sandbox/) | Settings for the apt that mkosi runs: a failed fetch is an error |

## Choices made here

These are choices on mechanics, made while building. Each can change until the bench's first install.

1. **`/etc` is an overlay, and writable.** The layout is the one Flatcar uses. Who may write the node's layer is the governance agent's work, in a later phase.
2. **The kernels are named with their versions**, `linux-image-7.0.0-48-generic` and `linux-image-7.0.0-44-realtime`. Ubuntu's metapackages would bring all of `linux-firmware`, which made the kernel image 460 MB where it is 80 MB now. A move of the snapshot is then also a move of these two names.
3. **No `linux-firmware` at all, and both vendors' microcode.** The bench's hardware decides which firmware files the image needs.
4. **The sizes** of the table above. Slot B is as large as slot A.
5. **`console=ttyS0` is in the signed command line**, as it is in the stand-in image, because the report is read from the serial console.
6. **The image's name is in one file**, os-release, and no other file of this folder holds it. `ID_LIKE` is left out on purpose: layers match the host on temperOS's own `ID` and `SYSEXT_LEVEL` and not on the base distribution's name.
7. **The version is `0.0.1`** until a release is scoped.
8. **No network is configured.** Nothing in this step needs one.
9. **The kernel's command line is held to the signed one.** systemd's boot stub adds kernel arguments from a machine's SMBIOS strings, also under Secure Boot, and has no setting that turns this off. The image does not rely on that channel and does not accept it silently: the report gives the hash of the command line the kernel got, and the test machine's check fails when it is not the signed one. Refusing such arguments outright belongs with the disk's binding to the TPM in step S7, because the stub measures them into a PCR of their own.
10. **No terminal is started, and the boot partition holds what the boot loader reads.** `systemd.getty_auto=no` is in the signed command line, so no login prompt appears on a console where nobody can log in. Ubuntu's kernel package leaves a bare kernel, its symbol table and its configuration in `/boot`. The build removes them, because the unified kernel image is the one kernel this image boots.

## What is not here yet

- The test machine builds and boots the `generic` variant only. The `rt` profile is defined and was booted in the lab. Its check, and the module trial of exit criterion 2 on this image, are the next change.
- No test holds that two builds give the same hashes.
- No SBOM, and no install media.
- No check alters `/usr` to show that dm-verity refuses it.
- The update path: nothing writes slot B, and systemd rebuilds `/etc`'s caches only when `/usr` is newer than `/etc`, which two images from one snapshot are not. Step S8 settles both.
- The data partition and its binding to the TPM, which is step S7.
- A threat model of its own. [The test machine's](../../tests/machine/THREAT-MODEL.md) covers how the image is built and judged there.

## Changing it

- A name of Ubuntu's goes into [mkosi.conf.d/ubuntu/](mkosi.conf.d/ubuntu/) and nowhere else, and the image's name stays in os-release alone. The test machine's own tests hold both ([tests/core.py](../../tests/machine/tests/core.py)).
- A change to the report's lines means recording a run of the test machine again, as its [README](../../tests/machine/README.md) says under "Changing it".
- A change to what the image is built from is checked by a whole run of `tests/machine/run`.
