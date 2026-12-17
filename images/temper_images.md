# temperOS Artwork Roadmap

| | |
|---|---|
| Version | 0.7 |
| Date | 2026-12-16 |
| Status | Complete on 2026-12-14. Approved by the owner on 2026-12-12 (version 0.1), with the owner's answers to Q1 to Q8 recorded in version 0.2. Every step is done and every image is approved and filed. Only ART-6.4 (icons for other programs) stays held until those programs exist, and the boot stack and install media are still open. On 2026-12-16 the owner handed the filed art to the image build, and version 0.7 adds [the index of the pieces](#the-index-of-the-pieces). |
| Place | Off the [main roadmap](../docs/temperOS-design-package/90-roadmap.md). The owner asked for it on 2026-12-10 as a separate roadmap. |
| Decisions | [ADR-035](../docs/temperOS-design-package/adr/ADR-035-station-desktops.md), [ADR-042](../docs/temperOS-design-package/adr/ADR-042-canonical-agreement.md), [ADR-045](../docs/temperOS-design-package/adr/ADR-045-name-temperos.md), [ADR-052](../docs/temperOS-design-package/adr/ADR-052-ubuntu-now-debian-fallback.md), [ADR-062](../docs/temperOS-design-package/adr/ADR-062-commercial-decisions-held-open.md) |

## Conclusions first

1. **This roadmap makes every picture temperOS shows or ships.** That is the mark and wordmark, boot and installer art, wallpapers, login and lock backgrounds, the operator kiosk's idle and waiting screens, platform-state glyphs, icons, web and documentation art, and screen savers. It has nine steps, and each ends with the owner's review. Steps carry no dates.

2. **The owner approves every image before it is used.** Candidates wait in `images/temp/<step>/` with a record beside each one. Approval moves the file into the folder for its use. `images/temp/` is ignored by git, so an unapproved image cannot be committed by accident.

3. **The look is chosen by looking.** The style brief below is a draft, written from what temperOS is for. Step 1 puts four candidate looks side by side. The owner picks one, mixes them, or sends them back.

4. **The first art is drawn by hand or by code.** The mark and the icons are hand-built SVG. Wallpapers, boot art and screen savers are drawn by scripts. Neither way needs an image model, a model download or an account. SVG is previewed with tools already on the Mac. The drawing scripts need Python with two small libraries, Pillow and numpy, from PyPI, which the owner approved at Step 0's Gate 1. Pictures from an image model are held out until the owner decides ([Q1](#open-questions)). Hugging Face and paid or hosted image services are not used.

5. **The art has to survive a rename.** The name is pending trademark clearance, with Metallurgy held as the fallback ([ADR-045](../docs/temperOS-design-package/adr/ADR-045-name-temperos.md)). The mark carries no letters. The wordmark is a separate file, set by a script so that it can be set again for another name.

6. **The art keeps clear of Canonical's marks and of anything that could be taken for them.** Canonical's IP policy requires Ubuntu's trademarks to be removed from a modified redistribution unless Canonical approves it ([ADR-042](../docs/temperOS-design-package/adr/ADR-042-canonical-agreement.md), [ADR-052](../docs/temperOS-design-package/adr/ADR-052-ubuntu-now-debian-fallback.md), [specification 50, section 6](../docs/temperOS-design-package/specs/50-lifecycle-build-release.md#6-redistribution-and-branding)). The art also carries no spice or kitchen imagery, because "temperos" means seasonings in Portuguese (risk R3 in the [risk register](../docs/temperOS-design-package/91-risks-and-actions.md)).

7. **On a plant screen, colour is a signal.** Art for the operator kiosk is calm and neutral, and red, amber and green are never used as decoration. This is a rule for temperOS's own screens, following ISA-101 practice. temperOS is not part of Forge: this roadmap builds nothing for Forge, changes nothing in it and waits on nothing from it. Finished files may be shared with forge-display if Forge's owners want them ([Q2](#open-questions)).

8. **Approved art goes into this public repository.** The name is not yet cleared and Canonical's terms are open, so the owner decides at each approval whether a file, the wordmark in particular, waits ([Q5](#open-questions)).

## The steps at a glance

| Step | Goal | First needed | Status |
|---|---|---|---|
| 0 Workspace and tools | The folders, the record, the scripts and the agent exist, and a test image of each kind has gone from `temp/` to approved | Before Step 1 | Done |
| 1 Direction | The owner chooses the look | Before Step 2 | Done |
| 2 Identity | The mark, wordmark, palette and type that every later step uses | Before Steps 3 to 8 | Done: mark, palette and type notes approved or recorded 2026-12-13; the wordmark and lockups were redrawn as lettering and re-approved 2026-12-14 |
| 3 Boot and install | What shows from power-on to the first screen | Phase 0, Part B, as a placeholder for the boot proofs | Done: splash, boot progress and installer art approved (the boot stack and install media are still open) |
| 4 Engineering station | Wallpapers, login and lock backgrounds | Phase 4 (engineering stations) | Done: wallpapers (two designs) and login backgrounds approved 2026-12-13 |
| 5 Operator kiosk | Idle and waiting screens, platform-state glyphs | Phase 2 (read-only operator kiosk) | Done: idle, waiting and 15 state glyphs approved 2026-12-13; the three durability glyphs were replaced by the ten ISA-95 hierarchy glyphs on 2026-12-14 |
| 6 Icons | Distributor logo, tier icons, core-agent icons, application icons | With the first station that shows them | Done: distributor logo, six tier icons and four core-agent icons approved 2026-12-13 and revised and re-approved 2026-12-14; the Forge program icon (ART-6.6) approved 2026-12-14 (other application icons held) |
| 7 Web and docs | Favicon set, social card, repository banner, diagram colours | Public launch, after trademark clearance | Done: favicon set, social card, banner and Mermaid theme approved 2026-12-13; the social card and banner were rebuilt with the new lettering and re-approved 2026-12-14 (not to be published before trademark clearance) |
| 8 Screen savers | A small set of calm stills for engineering stations ([Q4](#open-questions)) | After Step 4 | Done: three idle stills approved 2026-12-13 |
| 9 Additions | Timed screen savers, progress bars, generic application icons, more wallpapers | The owner asked for them on 2026-12-13 | Done: all options approved 2026-12-13 |

Status values are Planned, In progress, In review, Approved, Rejected, Held (waiting on a decision) and Done. The agent that closes a step updates this table and the step's own table in the same commit as the approved files.

```mermaid
flowchart LR
    S0["0 Workspace and tools"] --> S1["1 Direction"]
    S1 --> S2["2 Identity"]
    S2 --> S3["3 Boot and install"]
    S2 --> S4["4 Engineering station"]
    S2 --> S5["5 Operator kiosk"]
    S2 --> S6["6 Icons"]
    S2 --> S7["7 Web and docs"]
    S2 --> S8["8 Screen savers"]
```

Direction comes before Identity because a mark drawn before the look is chosen gets redrawn. Identity comes before the rest because every later image uses its mark, palette and type. After Step 2 the owner can take Steps 3 to 7 in any order.

## How an image gets approved

```mermaid
flowchart LR
    G["Gate 1: the owner says go for the step"] --> M["Candidates made in images/temp/step"]
    M --> R["The owner reviews each image"]
    R -->|approve| A["File and record move to the folder for its use"]
    R -->|change| M
    R -->|reject| X["Stays in temp, marked rejected"]
    A --> C["Committed on claude_dev01, Gate 2 before any push"]
```

1. **A step opens at Gate 1**, like any other roadmap item ([CLAUDE.md](../CLAUDE.md), [gates](../.claude/skills/gates/SKILL.md)). The brief says what the step makes, how, and what the owner will see.
2. **The image-generator agent makes the candidates** and looks at each one before it reports. It writes only under `images/temp/<step>/`. It never moves a file out of `temp/`, never opens a gate and never pushes ([CLAUDE.md](../CLAUDE.md), rule 9).
3. **The report for the step** lists each candidate with its path, how it was made, and the agent's own verdict (pass, weak or fail, with the reason). The owner reviews the files themselves.
4. **For each image the owner answers** approve, change (with what to change) or reject.
5. **Approved files move.** The agent that started the work, not the image-generator, moves the image and its record into the folder for its use and marks the record approved, with the date and the owner's note. An approved file is not edited in place: a change is a new file, and git keeps the old one. A new piece is then added to the list of the pieces, and the index is written again ([the index of the pieces](#the-index-of-the-pieces)).
6. **The owner closes the step.** Only then does the next step open.

## Where things live

```
images/
  temper_images.md   this roadmap; its status columns are kept current
  pieces.json        the list of the pieces, kept by hand
  index.json         the index of every filed file, written by a script
  tools/             scripts that draw, export and file images (no art in here)
  temp/              candidates waiting for review, one folder per step; ignored by git
  brand/             approved: mark, wordmark, lockups, palette, type notes
  boot/              approved: boot splash, installer art
  desktop/           approved: wallpapers, login and lock backgrounds
  kiosk/             approved: idle and waiting screens
  icons/             approved: distributor logo, tier, agent, application and state icons
  web/               approved: favicon set, social card, banner, diagram colours
  screensaver/       approved: screen savers (stills)
```

- Folders for approved art are created when their first image is approved, not before.
- Everything for image generation lives under `images/`. The one exception is the `image-generator` agent and the `image-gen` skill: Claude Code reads agents and skills from `.claude` folders, so those two small files sit outside `images/` and point back into it ([Q8](#open-questions)).
- Records and files use paths relative to `images/`. No absolute path, personal name or credential goes into a committed file, because the repository is public ([CLAUDE.md](../CLAUDE.md), rule 10).

## How images get made

| Method | Used for | Notes |
|---|---|---|
| Hand-built SVG | Mark, icons, glyphs, diagrams | Human-authored. The SVG is the source of truth, and the PNG, ICO and one-colour symbolic versions are exported from it by script. |
| Code-drawn | Backgrounds, boot art, social card, screen savers | A script and a seed give the same image every time, at any size. Scripts live in `images/tools/`. |
| Image model | Held ([Q1](#open-questions)) | If the owner chooses it: Ollama on the owner's Mac, with models from Ollama's own registry, after a read-only look at what it can do. Never for the final mark or an icon, and never for text. Each such image is marked AI-generated in its record. |

The `image-generator` agent writes SVG as text, previews it, and checks it at small sizes. It runs the drawing scripts. It installs nothing and sends nothing off the machine. Anything to install is asked about at a gate.

## The record beside each image

Every candidate has a `.json` file of the same name next to it, written by a script in `images/tools/` and not by hand. It holds:

- the roadmap item (`ART-n.n`) and the step folder;
- how the image was made (hand-built SVG, script, or model), with the script's name and the commit it was run at, or the model and its settings, and the seed;
- the brief in words only, with no names or paths;
- the size, the SHA-256 of the file and the creation date;
- whether any part is AI-generated;
- any third-party element (a font or a texture) with its source and licence;
- the review: pending, approved or rejected, with the date and the owner's note.

## The index of the pieces

The filed art is hundreds of files and far fewer pieces: `python3 -I images/tools/build_index.py check` prints both numbers. A piece is what someone chooses: the boot splash, one wallpaper, one icon. Its files are that piece in its themes, sizes and formats. Two files say what there is, so that nobody has to open the images again to choose one.

| File | Kept by | Holds |
|---|---|---|
| `images/pieces.json` | Hand | One entry for each piece: its `name`, its `type`, a `description` of what it shows, the `use` it is meant for, the `set` it belongs to when several pieces serve one use, and a `note` |
| `images/index.json` | `images/tools/build_index.py` | Every piece with its files. For each file: its theme, variant and shape, its size in pixels, its bytes, whether it is a master or an export and from which master, whether it is animated, the colour of its top-left pixel, and where it is `in_use` |

No fact is typed twice. A name and a description come from the list. A size comes from the record beside the file. The corner colour and the animation come from the file. Where a file is in use comes from the files that use it. The list holds no size and no format, because a typed size goes out of date. The index holds no total, because git merges two changes that each raise a total by one into a total that is one short, and reports no conflict.

**How to read it.** `grep -v '^        {' images/index.json` prints the pieces without their files, about a fifth of the whole. Each file is one line, so `grep boot-splash images/index.json` prints the files of one piece.

**How a piece claims its files.** A piece has a folder (`dir`) and a `stem`. Its files are those in that folder named by the stem alone, or by the stem and then any of: a theme (`dark`, `light`), a shape (`16x9`, `16x10`, `5x4`), a size (`256`, `1920x1080`) and the words `mono`, `symbolic`, `still`, `loop`, `banner`, `welcome`, `installing`, `done` and `error`. Dark is made for a dark screen and light for a light one. A new word is added to the script on purpose. A name with any other word belongs to no piece, and the check says so.

**When a file is in use.** A file is in use when a file that git tracks outside `images/` names its path, and only then. So whatever puts an image into the distribution names it by its whole path from the repository's root, for example `images/boot/boot-splash-1920x1080.png`, and not by a folder or a pattern. The path may follow `../`, or a variable that holds the root, as in `$ROOT/images/boot/boot-splash-1920x1080.png`. `in_use` then lists the file that named it. A file that names a folder of filed art, or a path under one that is not filed, puts nothing in use, and the script prints a note that says so. A path put together from parts is not seen. A file that git does not track is not read, so the index is the same on every machine and never holds the name of a file that is not committed with it.

**The laws the check holds:**

1. Every file in a folder for approved art belongs to exactly one piece.
2. Every piece has a file.
3. Every image has a record that says approved, and the file's bytes are the bytes the record names. An image changed after its approval fails here.
4. A size or a shape in a file's name is the size or shape in its record, and a PNG's own size is the size in its record.
5. An export's master is a file of the same piece. An export left behind when its master was redrawn fails here.
6. The list and the index hold no path of a person's machine and no word of the private word list, where that list exists. The list does not hold the distribution's name, so it survives a rename.
7. The committed index is the file the script writes.

**How it is kept.** After a change to the list, to the filed art or to a file that uses an image, run `python3 -I images/tools/build_index.py write` and commit the index with the change. A new file is staged with `git add` first, because the script reads only what git tracks. `python3 -I images/tools/tests/test_index.py` runs the proofs of these laws and then holds this repository to them. It runs before every push ([CLAUDE.md](../CLAUDE.md), rule 3) and in CI's `art` job, with the standard library only.

**What the index does not say.** It does not say that a piece looks right: that is the owner's approval, and the record holds it. It does not look inside an ICO, and it reads the corner of a PNG only. An option number in a file's name is the piece's number: the brief in a record may still carry the number the candidate had in its review round.

## Style brief (draft for the owner to correct)

### What the art has to say

temperOS puts reliable, temporally correct data on every tier of a plant ([executive summary](../docs/temperOS-design-package/00-executive-summary.md)). The name joins tempered steel with temporal correctness ([ADR-045](../docs/temperOS-design-package/adr/ADR-045-name-temperos.md)). The art should read as trustworthy, precise and calm: infrastructure that is maintained, not a product trying to be noticed. It stays away from neon, glowing circuitry and other "cyber" clichés.

### Who sees it

| Who | Where | What they need from the art |
|---|---|---|
| Operators | The operator kiosk ([ADR-035](../docs/temperOS-design-package/adr/ADR-035-station-desktops.md)), for a whole shift | Nothing that competes with the process screen: no motion, and no decoration in alarm colours |
| Engineers | The engineering desktop and its terminal ([ADR-035](../docs/temperOS-design-package/adr/ADR-035-station-desktops.md), [ADR-036](../docs/temperOS-design-package/adr/ADR-036-default-terminal-velocitty.md)) | A calm desktop to work in for hours, in light and dark, with icons that read at small sizes |
| Integrators and plant IT | Boot, installer and documentation | Proof that the system is serious and maintained |
| Buyers and auditors | Web and documents | A look that belongs to infrastructure |

### Motifs to test in Step 1

| Motif | Where it comes from |
|---|---|
| The tempering colours | The name. Steel takes colour as it is tempered, from pale straw through bronze and purple to blue. |
| Two offset time traces | Two timestamps on every value: when it happened, and when the system knew ([executive summary](../docs/temperOS-design-package/00-executive-summary.md), conclusion 3). |
| Layers on a core | A read-only core image with signed role layers ([ADR-002](../docs/temperOS-design-package/adr/ADR-002-core-plus-role-layers.md)). |
| Two slots | The A/B images that update and roll back ([specification 50](../docs/temperOS-design-package/specs/50-lifecycle-build-release.md)). |

**Colour (draft).** A neutral field and at most one accent per image. The kiosk gets the cool end of the tempering colours, blue and grey. The warm end, straw and bronze, stays with boot, documents and the web.

## Step 0: Workspace and tools

**Goal:** the folders, the record, the scripts and the agent exist, and one test image of each kind has gone the whole way from `temp/` to approved.

| ID | Item | Files | How made | Status |
|---|---|---|---|---|
| ART-0.1 | This roadmap, and the `.gitignore` line for `images/temp/` | `images/temper_images.md`, `.gitignore` | By hand | Done (this change) |
| ART-0.2 | The record format and the script that writes it | `images/tools/` | Script | In review |
| ART-0.3 | SVG preview and export, with the renderers already on the Mac: PNG at the standard sizes, ICO, and a one-colour version | `images/tools/` | Script | In review |
| ART-0.4 | A seeded runner for code-drawn images, on Python with Pillow and numpy pinned in a lockfile (`images/tools/uv.lock`) and fetched from PyPI by uv (approved by the owner at this step's Gate 1) | `images/tools/` | Script | In review |
| ART-0.5 | The approval mover: image and record move together, and the record is marked approved | `images/tools/` | Script | In review |
| ART-0.6 | The `image-generator` agent and the `image-gen` skill, cut down to a few lines that point at `images/` | `.claude/agents` and `.claude/skills` in this repository ([Q8](#open-questions)) | By hand | In review. The old copies in the owner's home folder are removed after the owner has seen the path work. |
| ART-0.7 | Test images: one hand-built SVG and one code-drawn image, taken through review and approval, then removed once the owner has seen the path work | `images/temp/step-0-tooling/` | Each | In review |

**Review:** the owner sees the two test images and their records and confirms the path works.

## Step 1: Direction

**Goal:** the owner chooses the look.

| ID | Item | Files | How made | Status |
|---|---|---|---|---|
| ART-1.1 | Four style boards, one per candidate direction. Each sheet shows a palette, a background study, three sample icons, a type sample and a pair of state glyphs. They show palette, texture and weight, not finished art. | Four PNG sheets at 3840 by 2160, with their SVG sources | SVG and code | Done: the owner reviewed them on 2026-12-13. The files stay in temp and are not committed. |
| ART-1.2 | The owner's choice, written into the style brief of this file (version 0.2), with the rejected directions noted | This file | By hand | Done |

The directions are starting points. The owner may add, drop or combine them.

| Direction | Idea | Mood |
|---|---|---|
| A Tempered steel | Cool grey steel with one tempering gradient as the accent | Industrial and quiet |
| B Two traces | A near-black field with two thin, offset time traces and one cool accent | Technical and precise |
| C Strata | Horizontal bands of muted neutrals, a thick core under thinner layers | Structured and calm |
| D Slate | Light neutral grey, one cool blue and large quiet shapes; the closest to an ISA-101 screen | Plain and legible |

**Review:** the owner picks a direction or a mix, and says what to change.

**Chosen on 2026-12-13:** direction A, Tempered steel, for dark mode, and direction C, Strata, for light mode. Directions B and D are not used. Step 2 turns this into one palette with a dark and a light set, with A's tempering gradient as the dark accent and C's bronze as the light accent.

## Step 2: Identity

**Goal:** the mark, wordmark, palette and type that every later step uses.

| ID | Item | Files | How made | Status |
|---|---|---|---|---|
| ART-2.1 | The mark: three candidates, then one. Drawn on a 64-unit grid and checked at 16 px, in one colour, and on light and dark. No letters. | `brand/mark.svg` and PNG sizes | Hand-built SVG | Done: candidate 4 (simplified offset traces), approved 2026-12-13, filed in `brand/mark/`. Not committed yet. |
| ART-2.2 | The wordmark: the name set in an open-licence typeface and converted to outlines, with a script that sets it again for another name (the rename kit) | `brand/wordmark.svg` | Script | Done: drawn monoline lettering with the owner's chosen spacing, approved 2026-12-14, filed in `brand/`. The first set (Inter SemiBold) was rejected. The letters are in `images/tools/temperart/gen/letters.py`; another name needs its letters drawn first. |
| ART-2.3 | Lockups: the mark beside the wordmark, and above it, with clear space and a smallest size | `brand/` | SVG | Done: horizontal and stacked lockups, approved 2026-12-13, filed in `brand/`. |
| ART-2.4 | The colour set: names, values and uses, in light and dark, with the tempering gradient defined as data and every pair checked for contrast | `brand/palette.json` and a table | By hand | Done: `brand/palette.json`, contrast checked, one gap noted in the file. |
| ART-2.5 | One-colour versions: black, white and a single brand colour | `brand/` | Script, from the SVG | Done: one-colour lockups and mark, filed in `brand/`. |
| ART-2.6 | The typeface chosen for brand use, with its licence noted. Open licences only. | `brand/type-notes.md` | By hand | Done: `brand/type-notes.md`. |

**Review:** the owner approves the mark and wordmark as shown at 16 px, in one colour, and on light and dark. The wordmark is also shown once re-set as Metallurgy, to prove the rename kit; that test image is not kept.

## Step 3: Boot and install

**Goal:** what shows from power-on to the first screen, on every kind of node.

How the art is shown depends on the boot stack (a splash in the unified kernel image, or a Plymouth theme) and on whether install media exists. Both are decided in step S5 of the [Phase 0 work plan](../docs/temperOS-design-package/94-phase-0-plan.md), because key enrolment runs from the installer ([ADR-053](../docs/temperOS-design-package/adr/ADR-053-secure-boot-own-keys.md)). This step delivers the art and names where each file is used. Wiring it into the image is the image build's work.

| ID | Item | Files | How made | Status |
|---|---|---|---|---|
| ART-3.1 | Boot splash: the mark centred on a flat field, light on dark, built to fit any screen shape. PNG masters; the format the boot stack needs is exported when S5 decides. | `boot/` at 1920 by 1080 and 1024 by 768 | Code | Done: approved 2026-12-13, filed in `boot/`. |
| ART-3.2 | Boot progress: a still, and an optional short loop | `boot/` | Code | Done: four options (`boot-progress-1` to `-4`), each with a loop and stills at 1920x1080, 1280x720 and 1024x768, dark and light, all approved 2026-12-14 (the owner kept all four; none is chosen over the others). The boot stack is still not decided, so whether it can play an animated file is open. |
| ART-3.3 | Installer art: a banner and slides, only if install media exists | `boot/` | Code and SVG | Done: four options (`installer-1` to `-4`), each a banner and welcome, installing, done and error slides with no words, dark and light, all approved 2026-12-14. Whether install media exists is still open (S5). |

**Review:** the owner sees the splash on a dark and a light display model (simulated), and at the smallest size.

## Step 4: Engineering station

**Goal:** a desktop an engineer can work in for hours ([ADR-035](../docs/temperOS-design-package/adr/ADR-035-station-desktops.md)).

| ID | Item | Files | How made | Status |
|---|---|---|---|---|
| ART-4.1 | Wallpapers: three, each with a dark variant. Master at 3840 by 2160, exported at the common shapes (16:9, 16:10 and 5:4) and sizes ([Q7](#open-questions)). | `desktop/` | Code | Done: steel and strata, dark and light, three shapes, approved 2026-12-13 (traces not approved). Filed in `desktop/wallpapers/`. |
| ART-4.2 | Login and lock backgrounds: a calm, centred composition that survives the desktop's blur | `desktop/` | Code | Done: approved 2026-12-13, filed in `desktop/login/`. |

**Review:** the owner sees each wallpaper full size, in light and dark, and with icons and windows laid over it.

## Step 5: Operator kiosk

**Goal:** the screens a kiosk shows when forge-display is not on top, and the glyphs for the platform's own states.

The kiosk runs forge-display full-screen ([ADR-035](../docs/temperOS-design-package/adr/ADR-035-station-desktops.md)). Process screens, widgets and alarm indicators are forge-display's own. This roadmap makes nothing for them and changes nothing in Forge ([Q2](#open-questions)).

| ID | Item | Files | How made | Status |
|---|---|---|---|---|
| ART-5.1 | Idle and lock screen: neutral, low in luminance, with no motion, in a light and a dark version | `kiosk/` | Code | Done: approved 2026-12-13, filed in `kiosk/`. |
| ART-5.2 | Waiting screen, shown while the run client connects to its area server. No text in the image. | `kiosk/` | Code | Done: approved 2026-12-13, filed in `kiosk/`. |
| ART-5.3 | Platform-state glyphs: 18 in six groups, single colour, each state shown by shape and not by colour, at 16, 24 and 32 px with a symbolic version. The proposed groups: time (locked, holdover, lost); durability (held on the node, confirmed by the line, confirmed by the plant); update (slot A active, slot B active, update pending, rolled back); governance (conformant, refused, break-glass active); link (connected, buffering, cut off); identity (enrolled, not enrolled). The list is confirmed against the specifications at this step's Gate 1 ([ADR-037](../docs/temperOS-design-package/adr/ADR-037-health-as-governed-data.md), [ADR-056](../docs/temperOS-design-package/adr/ADR-056-confirmed-commit-durability-level.md)). | `icons/state/` | Hand-built SVG | Done: 18 glyphs approved 2026-12-13, filed in `icons/state/`. Durability and link groups need 24 px or larger. |

**Review:** the owner sees each screen and each glyph at its real size, in one colour and in greyscale.

## Step 6: Icons

**Goal:** the icons temperOS draws itself. The base icon theme stays for everything else.

| ID | Item | Files | How made | Status |
|---|---|---|---|---|
| ART-6.1 | The distributor logo: the mark as the icon that os-release names, with a symbolic version, shown on About screens | `icons/distributor/` | Hand-built SVG | Done: approved 2026-12-13, filed in `icons/distributor/`. |
| ART-6.2 | Tier icons (6): edge gateway, area server, plant cluster (site, as a hub and spokes), operator station, engineering station, enterprise (with tOS). There is no cell server ([executive summary](../docs/temperOS-design-package/00-executive-summary.md)) | `icons/tiers/` | Hand-built SVG | Done: approved 2026-12-14 after review, filed in `icons/tiers/`. |
| ART-6.3 | Core-agent icons (4): time authority, data plane, governance, identity ([ADR-004](../docs/temperOS-design-package/adr/ADR-004-core-agent-scope.md)) | `icons/agents/` | Hand-built SVG | Done: approved 2026-12-14 after review (check mark added to governance, id added to identity), filed in `icons/agents/`. |
| ART-6.4 | Application icons for temperOS's own graphical programs | `icons/apps/` | Hand-built SVG | Held, except the Forge program icon (ART-6.6): none other is named in the design, and forge-display and Velocitty bring their own ([Q3](#open-questions)) |
| ART-6.5 | The export set for every icon: SVG, PNG at 16, 24, 32, 48, 64, 128, 256 and 512, and a one-colour symbolic SVG | Next to each icon | Script | Done: SVG, eight PNG sizes and a symbolic SVG for each icon, approved 2026-12-13. Six icons now stop at 256 pixels ([open items](#open-items)). |
| ART-6.6 | The Forge program icon: an anvil in a fine outline with the trace of a process variable settling onto the anvil's mid-line after a disturbance. The owner's exception to Q2 and Q3, made on 2026-12-14 | `icons/apps/forge/` | Code (`gen/forgeicon.py`) | Done: candidate FG-01 of round 5, approved 2026-12-14 after five review rounds, filed in `icons/apps/forge/` (SVG dark, light and one-colour, PNG at 16 to 256). It is temperOS's own drawing for the Forge program, not Forge's mark. |

**Review:** the owner sees every icon at 16 px and at full size, in light and dark, next to the base theme's icons.

## Step 7: Web and docs

**Goal:** the art for the registered domains, the repository and the documents. Nothing here is published until [Q5](#open-questions) is answered.

| ID | Item | Files | How made | Status |
|---|---|---|---|---|
| ART-7.1 | Favicon set: an SVG, an ICO at 16, 32 and 48, an Apple touch icon at 180, and icons at 192 and 512 for web applications | `web/` | Hand-built SVG, exported | Done: approved 2026-12-13, filed in `web/`. |
| ART-7.2 | Social card at 1200 by 630 | `web/` | Code and SVG | Done: approved 2026-12-13, filed in `web/`. |
| ART-7.3 | Repository banner at 1280 by 640, the size GitHub shows as the social preview | `web/` | Code and SVG | Done: approved 2026-12-13, filed in `web/`. |
| ART-7.4 | Diagram colours: the palette as a Mermaid theme snippet, so the design package's diagrams can match. Existing diagrams are restyled only if the owner asks. | `web/` | By hand | Done: `web/mermaid-theme.md`, light and dark. |

**Review:** the owner sees each file at its real size, and the favicon at 16 px in a tab.

## Step 8: Screen savers

**Goal:** a small set of calm stills, shown when an engineering station is idle. The owner chose stills ([Q4](#open-questions)). Moving loops are not made. Nothing ever covers a kiosk's live process screen, and kiosks keep only their idle screen (ART-5.1).

Whether the desktop can show a still is for the image build to settle. This step makes the pictures only.

| ID | Item | Files | How made | Status |
|---|---|---|---|---|
| ART-8.1 | Idle stills for engineering stations: three, each with a dark variant, at 16:9, 16:10 and 5:4. Calm, low in luminance, and no red, amber or green. | `screensaver/` | Code | Done: bands, drift and rings, dark and light, three shapes, approved 2026-12-13, filed in `screensaver/`. |

**Review:** the owner sees each still full size, in light and dark, and at the three shapes.

## Step 9: Additions (version 0.3)

**Goal:** four further sets the owner asked for on 2026-12-13, reviewed on one page where every option has an ID (SS, PB, AI, WP) and the owner answered by ID. Colour is greys and one cool blue, with no red, amber or green as decoration. Animated pieces are SVG with SMIL, because the Mac has no video encoder; whether the desktop can play them is for the image build to settle.

| ID | Item | Files | How made | Status |
|---|---|---|---|---|
| ART-9.1 | Timed screen savers SS-01 to SS-04: a feed tank, pump and heat exchanger into a fermenter; a clean-in-place circuit; a transfer and overflow circuit; a bottle filling line. Each draws itself, runs its process as scripted, then clears and redraws. Dark and light, with a still from mid-process. | `screensaver/saver-<scene>-<mode>.svg` and `-still` | Code (`scenes2.py`) | Done: approved 2026-12-13. |
| ART-9.2 | Progress bars PB-01 to PB-04 for boot, loading and saving: standard, traces, tempering and strata. PB-01 and PB-03 show the whole job above and the current file below; PB-04 is six bars, bar n filling in 2 to the n seconds. | `desktop/progress/` | Code (`progress.py`) | Done: approved 2026-12-13. |
| ART-9.3 | Generic application icons AI-01 to AI-12 for small programs with no icon of their own. Program-specific icons still wait. | `icons/apps/generic/` | Code (`appicons.py`) | Done: approved 2026-12-13. |
| ART-9.4 | Wallpapers WP-03 to WP-08, from simple and blocky to intricate: blocks, pipe run, tanks, skyline, P&ID sheet and batch timeline. Three shapes, dark and light. | `desktop/wallpapers/` | Code (`wall2.py`) | Done: approved 2026-12-13. |
| ART-9.5 | The review page: every option with its ID, controls, notes and a Keep, Change or Drop choice. | `tools/build_review.py` | Code | Done. The page is private to the owner and not filed. |

**Review:** the owner marked each option by ID; changes asked for AI-09, WP-03, WP-05, SS-01 to SS-04, PB-01, PB-03 and PB-04 were made and the second round was approved as it stood.

## What every review checks

| Check | Applies to | Why |
|---|---|---|
| Reads at 16 px | Marks, icons, glyphs | They are shown that small in menus and title bars |
| Works in one colour, and on light and dark | Marks, icons | One-colour use, symbolic icons and both themes |
| Text contrast at least 4.5 to 1, and glyphs and icon strokes at least 3 to 1, against their background | All | WCAG 2.1, success criteria 1.4.3 and 1.4.11 |
| A state is never shown by colour alone | Glyphs, kiosk art | Colour-blind users and monochrome panels |
| No red, amber or green as decoration | Kiosk and plant-facing art | Colour is a signal there (ISA-101) |
| No Canonical or Ubuntu marks, and nothing that could be taken for them | All | [ADR-042](../docs/temperOS-design-package/adr/ADR-042-canonical-agreement.md), [ADR-052](../docs/temperOS-design-package/adr/ADR-052-ubuntu-now-debian-fallback.md) |
| No spice, kitchen or food imagery | All | Risk R3 |
| No photographs of real people, plants, equipment or customers | All | The repository is public |
| No text drawn by an image model | All | Image models render text badly. Type is set from a font and outlined. |
| Fonts and any third-party element have an open licence, recorded | All | Licence terms ([Q6](#open-questions)) |
| The record is present, the hash matches, and no personal name or local path is in it | All | The record is committed to a public repository |

## Not in this roadmap

- A full replacement icon theme. The base theme stays for everything temperOS does not draw itself.
- Anything for Forge: forge-display's process screens, widgets and alarm indicators are Forge's, and nothing here builds or changes them ([Q2](#open-questions)).
- Wiring the art into the image: the boot stack, the desktop settings and os-release. That belongs to the image build in the [main roadmap](../docs/temperOS-design-package/90-roadmap.md). This roadmap delivers the files and says where each is used.
- Photography, print, packaging, merchandise and video.
- Legal text for the art's licence and a trademark policy. Those are for counsel ([Q6](#open-questions)).

## Open questions

All eight questions were answered by the owner on 2026-12-12. The answers are in the last column.

| ID | Question | Owner's answer |
|---|---|---|
| Q1 | Should an image model be used at all? Proposal: Ollama on the owner's Mac, with models from Ollama's own registry, after a read-only look at what it can do. Not Hugging Face. | No image model for now. Every step runs on SVG and code. |
| Q2 | Does temperOS art appear on forge-display screens, or only around them (boot, idle, waiting)? Forge's design tokens are not started. | Out of scope. temperOS is a Linux distro and is not part of Forge. This roadmap builds nothing for Forge and does not affect its function. The images may be shared with forge-display. Amended 2026-12-14: the owner asked for one icon for the Forge program itself (ART-6.6), as an exception. |
| Q3 | Which of temperOS's own graphical programs need icons? | None for now. ART-6.4 stays held. Amended 2026-12-14: the Forge program icon (ART-6.6) is made, as the owner's exception. |
| Q4 | What is a screen saver here: a still, a moving picture, or nothing on kiosks? | Stills, plus slow redraws of industrial scenes (Step 9), for engineering stations. Nothing covers a kiosk's live process screen. |
| Q5 | May approved art, the wordmark in particular, be committed to this public repository before trademark clearance ([ADR-045](../docs/temperOS-design-package/adr/ADR-045-name-temperos.md)) and before Canonical's terms are settled? | The owner decides at each approval whether a file is committed. |
| Q6 | What licence covers the art files? The code is Apache 2.0, which grants no trademark rights, and the licence line is held open for counsel ([ADR-043](../docs/temperOS-design-package/adr/ADR-043-open-core-licensing.md), [ADR-062](../docs/temperOS-design-package/adr/ADR-062-commercial-decisions-held-open.md)). | Counsel decides. Until then nothing is said about the art beyond the repository's licence file. |
| Q7 | Which display shapes and sizes must the art fit: kiosk panels and engineering monitors? | 16:9, 16:10 and 5:4 only, at the common sizes, adjusted when the hardware profiles ([ADR-040](../docs/temperOS-design-package/adr/ADR-040-hardware-profiles.md)) name displays. |
| Q8 | Where do the `image-generator` agent and the `image-gen` skill live: in the owner's own `.claude` folder, or in this repository's? | This repository's `.claude` folder, on `claude_dev02`. The old copies in the owner's home folder are removed once the repository's work. |

## Open items

State on 2026-12-14, when the program was complete. None of these blocks the art that is filed.

| Item | State | Who settles it |
|---|---|---|
| Boot stack | Not decided (step S5 of the [Phase 0 work plan](../docs/temperOS-design-package/94-phase-0-plan.md)). Boot progress has loops and stills; if the stack cannot play an animated file, only the stills are used, and the splash format is exported when S5 decides. | The image build |
| Install media | Not decided (S5). Installer art (ART-3.3) is made and filed in case it exists. | The image build |
| ART-6.4, icons for other programs | Held until those programs exist. The Forge program icon (ART-6.6) is the one exception ([Q3](#open-questions)). | The owner, when a program is named |
| Durability glyphs | The three durability glyphs (held on the node, confirmed by the line, confirmed by the plant) were replaced by the ten ISA-95 hierarchy glyphs on 2026-12-14. The owner has not said whether they should come back. | The owner |
| Options not chosen | The boot progress and installer options that were not shown to the owner (three candidates made nine of each) were never filed. Their generators are kept in `images/tools/temperart/gen/` (`boot_1.py` to `boot_3.py`, `inst_1.py` to `inst_3.py`), so they can be made again. The local `images/temp/` folder was cleared on 2026-12-14. | None needed |
| Publishing the art | Not before trademark clearance, and the owner decides at each approval whether a file is committed ([Q5](#open-questions)). | The owner |
| Licence for the art files | Held open for counsel ([Q6](#open-questions)). | Counsel |
| Lettering | The drawn lettering holds only the letters t, e, m, p, r, O, S, i and d. A different name needs its letters drawn first. | Whoever renames |
| The 512 pixel PNGs of four icons | Removed on 2026-12-16, on the owner's word. The governance and identity agent icons and the enterprise and plant cluster tier icons were redrawn on 2026-12-14. Their PNGs from 16 to 256 pixels were made again and their 512 pixel PNGs were not, so those eight files still showed the earlier drawing. The check of [the index](#the-index-of-the-pieces) found them. These four icons, the area server icon and the Forge icon now have PNGs up to 256 pixels, and the SVG covers any larger size. | None needed |
