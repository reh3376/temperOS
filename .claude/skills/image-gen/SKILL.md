---
name: image-gen
description: "Make, export and record temperOS artwork candidates with the tools in images/tools. Use for any step of images/temper_images.md. Nothing here uses an image model, a network or an account."
---

# image-gen

The roadmap is `images/temper_images.md`. The tools are in `images/tools/`. Candidates go to `images/temp/<step>/`, which git ignores. A step folder is named like `step-0-tooling`.

Run every command as:

```sh
UV_PYTHON_DOWNLOADS=never uv run --offline --project images/tools python images/tools/run.py <command> ...
```

| Command | What it does |
|---|---|
| `register <svg> --item ART-n.n --brief "..."` | Records a hand-built SVG that you wrote into `images/temp/<step>/`. |
| `render <generator> --step S --item ART-n.n --seed N --size WxH --name f.png --brief "..."` | Runs a code-drawn generator from `images/tools/temperart/gen/`. The same seed gives the same bytes. |
| `export <svg> --item ART-n.n --brief "..." --sizes 16,24,32 --ico 16,32,48 --symbolic` | PNGs, an ICO and a one-colour SVG, each with its own record. |
| `sheet <step>` | One PNG that shows every PNG candidate of the step, for review. |
| `check` | Reports every broken rule. Run it before you report. |

Rules:

- Write only under `images/temp/<step>/`. The tools refuse anything else. A change to an image is a new file, never an edit.
- A brief is words only. No personal name, no path, no project name, no credential. The tools refuse private strings.
- Hand-built SVG: a `viewBox`, no letters unless the roadmap item says so, colour set with `fill` and `stroke` attributes (not `style`), no script, no `<image>`, no outside reference.
- Never run `mark` or `approve`. Only the agent that started you runs them, after the owner decides.
- Look at every image yourself before you report: open the PNG, and look at the smallest size too. Give each a verdict (pass, weak or fail) with the reason.
