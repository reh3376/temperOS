# ADR-069: CI builds the core image and keeps nothing

| Field | Value |
|---|---|
| Status | Accepted |
| Date | 2026-12-17 |
| Decider | Roger Henley |
| Area | Delivery |
| Amends | [ADR-052](ADR-052-ubuntu-now-debian-fallback.md) |
| Related | [ADR-066](ADR-066-images-tested-in-a-virtual-machine-first.md), [ADR-068](ADR-068-questions-to-canonical-not-sent.md) |

## Decision

1. Point 1 of ADR-052, "development builds use Ubuntu 26.04 LTS packages and do not leave the owner's machines", forbids handing a build to anyone. A development build is not published, uploaded, attached to a release, kept as an artefact, pushed to a registry or given to a third party.
2. A build that is made on a throwaway CI runner, tested there and deleted there before the job ends is not handed to anyone. CI may build the core image this way, as it has built the stand-in images since step S3.
3. The CI job that builds an image keeps nothing of it: no cache, no artefact and no upload. The job's log may hold what the build and the test printed: package names and versions, hashes and the image's console. It never holds the image or a part of one.
4. The owner's own machines may keep a build's records, in a folder outside the repository. The repository holds no image.
5. Unchanged: nothing is redistributed before a release is scoped, and how a release ships is decided then ([ADR-068](ADR-068-questions-to-canonical-not-sent.md)).

## Context

Step S5 of the [Phase 0 work plan](../94-phase-0-plan.md) builds the core image, and its "done when" has the image boot in the test machine. [ADR-066](ADR-066-images-tested-in-a-virtual-machine-first.md) has every image tested in a virtual machine before the bench, by one script that CI runs on every push with hardware virtualisation. Since step S3 that job has built stand-in images from Ubuntu's packages on GitHub's runner, booted them and removed them.

The core image is the first image that is temperOS itself, and point 1 of ADR-052 says development builds "do not leave the owner's machines". Read by its letter, that would keep the core image out of CI, and the image the bench will run would be the one image the test machine never sees on a machine with hardware virtualisation. The developer's laptop is arm64 and emulates x86-64, so CI is also the only place where the image runs at its real speed before the bench.

ADR-052 wrote point 1 because of redistribution: Canonical's policy counts a modified Ubuntu handed to others as a redistribution that needs its approval or a rebuild ([ADR-042](ADR-042-canonical-agreement.md), [ADR-052](ADR-052-ubuntu-now-debian-fallback.md), "Context"). The question it answers is who receives a build. A runner that builds an image, boots it and is destroyed gives the image to nobody.

The owner was asked on 2026-12-17 whether CI may build the core image, and chose: CI builds it and keeps nothing.

Three facts bear on the decision:

- The job already keeps nothing. It uses no cache, no artefact, no secret and no action but the checkout ([ADR-066](ADR-066-images-tested-in-a-virtual-machine-first.md)). The script removes its containers, its work folder and its workshop when it ends, whatever happened.
- The runner is GitHub's machine, and for the length of the job the build's files are on it. The same is already true of the stand-in images, which are Ubuntu's packages put together the same way.
- The job's log is public, because the repository is. It shows which packages and versions an image holds. Those are the names and versions of Ubuntu's public archive at a public date.

## Consequences

- The test machine's build stage builds the core image, on a developer's machine and in CI, and the `machine` job needs no change.
- A change that would make CI keep an image, such as an upload step, a cache of the work folder or a release asset, needs a new decision.
- A run started from a pull request of a fork builds the image on GitHub's runner too. The fork's author gets a log and no image.
- When a release is scoped, how its images are built, signed and handed over is decided then. This record covers development builds only.

## Choices made on mechanics

- ADR-052 keeps its text. Its status line and its row in the index say that this record amends it ([ADR-064](ADR-064-baseline-versions-merges-and-rules.md)).
- Point 3 is held where it can be. The reader's test of the workflow fails on any action but the checkout, and an action is how a cache or an artefact is kept. The test machine's own tests hold that the call of its script is the job's last line, and that the script removes everything a run made. Nothing holds that a line of shell does not upload a file: the person who reviews a change to the workflow is the check on that.
- A build's records, kept with `--out`, are refused inside a git work tree, as before.

## Alternatives considered

| Option | Why it was not chosen |
|---|---|
| Build the core image on the owner's machines only, and let CI test stand-ins | The core image would never run with hardware virtualisation before the bench, and a change that breaks it would pass CI. |
| A runner of the owner's own for the `machine` job | No x86-64 Linux machine is bought or rented before the bench. A self-hosted runner on a public repository also runs a fork's code on the owner's machine. |
| Let CI build the image and keep it as an artefact, for the bench to fetch | That hands a development build to GitHub's storage and to whoever can read the run, which is what point 1 forbids. |

[Back to the ADR index](README.md)
