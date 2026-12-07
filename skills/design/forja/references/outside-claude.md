# Forja outside Claude: Codex, Antigravity (Gemini), Gemini CLI and others (since v3.2)

It applies when the preflight marks `artifact_design=missing`: the agent does not have Claude's **Design** and **Design System** types. The format of the skill is the same in all of them (a folder with `SKILL.md`, `references/` and `scripts/`), so what changes is not the skill: it is **where the package shows up** and **with which tool each step is done**.

> **What was and what was not proven.** Everything that runs in Python here (gates, options template, picker, guide, `site.py`) was tested. What depends on the tools of each agent was written from the public documentation of December 2026, without running inside Codex or Antigravity. The first run in each one records in `state/forja-log.md` what diverged, and it is with that log that this file gets corrected.

## 1. Installing

Forja lives on a branch (`forja-v4`), not on the default branch of the repository. Clone the branch and point the agent's skills folder to it:

```sh
git clone --depth 1 --branch forja-v4 https://github.com/CarlosZiegler/zietec-skills ~/zietec-skills
```

| Agent | Where it looks for skills | How to call it |
|---|---|---|
| **Claude Code** (CLI) | `.claude/skills/` of the repository and `~/.claude/skills/`; follows symbolic links | `/forja`, or just send the idea |
| **Codex** (CLI, app, extension) | `.agents/skills/` of the repository (from the current folder up to the root) and the user's skills folder; follows symbolic links | `$forja` or `/skills` |
| **Antigravity** (app, CLI, IDE; where Gemini runs) | `<workspace>/.agents/skills/` and `~/.gemini/config/skills/` | `/forja`, or just send the idea |
| **Gemini CLI** | `.gemini/skills/` or `.agents/skills/`; `gemini skills link <folder>` | by the request; `/skills` lists them |
| other (opencode, Cursor…) | its skills folder | read the whole `SKILL.md` |

```sh
mkdir -p .agents/skills && ln -s ~/zietec-skills/skills/design/forja .agents/skills/forja
ln -s ~/zietec-skills/skills/product/right-word .agents/skills/right-word      # feature lenses
ln -s ~/zietec-skills/skills/design/ui-craft .agents/skills/ui-craft           # tokens and visual audit
```

The paths change between versions of the agents: if the skill does not show up in the list, check the agent's documentation and tell the user where it ended up.

## 2. What changes

| In Claude | Outside Claude |
|---|---|
| Publishing to the Claude Design canvas, in batches | Generating the site folder: `python3 scripts/site.py --ws . --title "<Product>"` (section 3) |
| Design System as an artifact, installed in the canvas | The Design System pages that are already part of the canvas and `project/ds/tokens.json`; the separate artifact does not exist |
| `batch.py` and `state/published.json` | `site.py` and `state/site.json`; at each round the site is generated again |
| Image as an asset (`/_blob/<id>` after the upload) | The file stays in `build/img/`; in the artboards use `/_blob/<md5 of the file>` and the same id in `build/blob_files.json`. The gates and `site.py` read from there |
| AskUserQuestion (the single question, the 5 options, the prototype) | One question in text, with the options numbered and the recommended one first. **Once**, with everything together |
| SendUserFile (`out/options.html`, handoff, guide) | Say the path of the file and, if the agent has a browser or panel, open it there |
| SendUserMessage (overview, explained mode) | A normal message in the conversation |
| Subagent to check claims and for the blind evaluation | The agent's own subagent, if there is one (Antigravity has it; in Codex, check). Without it: a new session with only the screenshots and the request of `blind-evaluation.md`; if not even that is possible, the delivery says "evaluated by whoever built it" |
| Mobbin through the user's Chrome | The agent's browser, if the user is logged in on it; otherwise Appllama, sites and stores; or skip it, stated at delivery |
| Images through the Codex CLI | **In Codex**: Codex's own image generation, directly. **In Antigravity and in Gemini**: whatever image generator the agent has; without one, `prompts.json` for the user to run and SVG by the standard of `figures-and-images.md` |
| Memory and old conversations, in the sources and history step | Only what is in the workspace and what the user points to. Ask in the single question: "are there earlier packages or conversations about this product? send the links or the files" |
| `CLAUDE.md` in the handoff | The same content also as `AGENTS.md` (Codex and the other agents that read that file) and, for the Gemini CLI, `GEMINI.md` |

What does **not** change: the order of the stages, the single source of truth, the gates, the taste block, the pieces of the options, the evaluation, the handoff and the rule that 0 FAIL only counts if it measured something.

## 3. The package as a site

Build the artboards exactly as in Claude (`<surface>/project/*.dc.html` + `canvas.json`). After each batch with the gates at 0 FAIL:

```sh
python3 <forja>/scripts/site.py --ws . --title "<Product>" --fonts build/fonts --blobs build/blob_files.json --check
```

`site/` comes out:
- `index.html`: the index of the package;
- one `<canvas>.html` per surface, with every artboard running its logic, the side list per page (Mobile, Desktop, States, Flows, Doc, Pitch), search, back and forward;
- `options.html` (the board with the 5 options), `handoff/` and `guide.html`.

`--check` fails on a broken link or a logic error when opening a screen. `state/site.json` says what was generated; the delivery points to `site/index.html`.

What is lost without the canvas: commenting on an artboard, editing by hand and Export PDF per page (the document and the pitch are exported by printing the page of the viewer or with `screenshots.py`).

## 4. Giving a link

Publishing is the user's decision: ask first, say where it goes and who will be able to open it.

- **Codex**: Sites publishes a folder or a project and returns a link, with the choice of who can visit. Ask: "publish the `site/` folder with Sites, only for whoever I invite". Sites may have a usage quota: check before publishing at every round.
- **Antigravity**: open `site/index.html` in the built-in browser for the user to review. Antigravity's artifacts (plan, walkthrough, browser recording) are material for reviewing the work, not a hosted page: use the walkthrough to show what was done and point to the folder.
- **Any of them**: a static host the user already uses (Vercel, Firebase Hosting, Netlify, GitHub Pages): `site/` goes up as it is.

No real personal data in the artboards (a rule of the skill), which counts double for a public link.

## 5. Preflight outside Claude

```sh
python3 <forja>/scripts/preflight.py --out state/preflight.json --agent artifact_design=alternative:site agent=<claude-code|codex|antigravity|gemini-cli|other> subagents=<ok|missing> browser=<ok|missing> images=<ok|missing>
```

In the single question, say in one line: "here the package comes out as a site (HTML folder), not as a Claude Design canvas".

## 6. One agent builds, another checks

Forja gains when the blind evaluation is done by **another model**. Whoever has more than one agent can build in one and evaluate in the other: the second receives only `out/evaluation-<canvas>/` (the screenshots per flow and `TASK.md`) and returns `EVALUATION.md`. The same holds for checking the claims of the research.
