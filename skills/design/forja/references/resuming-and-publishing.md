# Resuming after a crash and publishing in batches (since v2.17)

A package build takes hours and the session crashes: the server restarts, the account hits its limit, the context fills up. That cannot be avoided; what can be done is make the crash cost minutes. With the state on disk, you resume without redoing anything; after a long time without writing a line, not even the coordinator can say what is already live. There is one rule: **the disk says, at any moment, what is done, what is published and what is missing**, without depending on the memory of the conversation.

## 1. The four records

| Record | When to write | What it holds |
|---|---|---|
| `state/progress.md` | **before** starting each stage, and when closing each step of it | one section per stage: what goes in, **Done** (on disk), **Missing**, the exact next step, how to resume |
| project changelog (`CHANGELOG.md` at the root of the workspace) | right after each publish and at each step that took more than a few minutes | one line with the time: what was done, canvas, published version, gates that passed |
| `state/published.json` | by `batch.py --mark`, at the very moment the publish returns | per canvas: version live and the sha of each file; per batch: canvas, batch, version, time, files, sha |
| `state/forja-log.md` | when a step deviates from what was expected | the process log (section 0.0 of `SKILL.md`) |

The section of the stage in `progress.md` is born **with "Done" empty**. It is what tells whoever resumes that the stage started and what it intended:

```markdown
## Stage 3 · Panel (new canvas) · started 03/12 14:02
Goes in: 30 screens of the plan, 2 languages on the key screens, 4 flows.
### Done (on disk)
- [x] kit and images (build/panel_kit.py, build/images/)
- [x] batch 1: queue and record · published v<version returned>
### Missing
- [ ] batches 2 to 4 (reports, settings, states)
- [ ] full gates and coherence with the other canvases
### Exact next step
python3 scripts/batch.py panel l2 --n 15
### How to resume
Read this section and `python3 scripts/batch.py --status`. Nothing of batch 1 needs to be redone.
```

## 2. Publishing in batches with `batch.py`

```sh
python3 scripts/batch.py app l1 --n 15              # assembles: prints the `files` list and writes tmp/pub/app-l1/
#   … publish with the artifacts tool, as a patch, with the base_version the batch says …
python3 scripts/batch.py app l1 --mark <version>   # writes state/published.json and says the changelog line
```

- **Small batches.** 15 artboards per batch is the default; up to about 45 when the tool accepts it. The list of files is typed in the call: a large batch fails midway and nobody knows what went up.
- **`canvas.json` never points to an artboard that has not been uploaded yet.** The `canvas.json` the build generates lists the whole canvas; publishing it with the first batch leaves dozens of broken artboards live. The script writes a `canvas.json` for the batch with only the artboards already published plus those of the batch, with their notes and pages.
- **Mark right away.** `--mark` runs before assembling the next batch, not after all three. A crash between the publish and the record is the only one that forces you to check the artifact.
- **Build batches upload only what is new** (`--new-only`). Each new batch changes the links of the old artboards; republishing everything at each batch goes past a hundred files per call. The already published ones that changed go up together, in a single batch, at the end of the stage.
- **Long commands, separate.** A ten-minute command that joins four gates loses everything if it crashes on the ninth minute. One gate per command, output to a file (`> tmp/<gate>.log`), and the line in the changelog when it ends.
- **Batch name** says what it is (`l3`, `fix-record`, `deadline-rule`). `--reason` keeps the reason for a fix.

## 3. Resuming

In this order, in no hurry to rebuild:

1. `state/progress.md`, the section of the current stage; then the last lines of the project changelog.
2. `python3 scripts/batch.py --status`: per canvas, the version live, how many artboards, and what is on disk that did not go up.
3. `python3 scripts/batch.py <canvas> --verify`: does the disk match what was published? What changed?
4. Only if the record and the disk disagree (crash between publishing and marking): read the version of the artifact (`get_artifact`, which returns only the version and the title) and compare it with the one in `published.json`. **Do not list the files of the canvas** for this.
5. Logs of the gates that were running (`tmp/*.log`): what finished counts; what did not finish runs again, on its own.
6. Write a resume line in the changelog ("resumed at 9:20 from progress.md; nothing redone") and go on from the "Exact next step".

Never start over from zero with files on disk, and never conclude "nothing was published" because the conversation does not remember: `published.json` answers.

## 4. Fixing an artboard on a canvas already published

1. Copy `project/` first (`cp -r app/project tmp/before-app`).
2. Fix it at the source (single source of truth, kit, generator) and **rebuild only the artboard** (the build accepts a list of artboards).
3. `python3 scripts/batch.py app --verify --copy tmp/before-app`: the difference has to be the artboard you touched, and only it (it is the answer of a `diff -rq`). If others showed up, the build is not stable: ids generated with `hash()` change at every run (use `zlib.crc32`), and a shared piece changed more screens than it seemed.
4. `python3 scripts/batch.py app fix-<what> --ids M-Checkout --reason "…"`: the batch brings the artboard with the path from the record (`project/M-Checkout.dc.html`); `canvas.json` only goes in if it changed.
5. Publish as a patch, with the `base_version` from the record, and `--mark`.

You do not call `list_files` on a large canvas to swap one file: the whole list enters the context and the path is always `project/<file>`. Variants of the same screen (dark theme, another language) are separate artboards: fixing one does not fix the others, and the `--verify` of every canvas at the end of each stage shows the one that was left behind.

## 5. End of each stage

- `batch.py <canvas> --verify` on **all** the canvases, not only the one of the stage (a new coherence rule usually touches a canvas already published).
- The section of the stage closed in `progress.md`: versions live, gates with the counts, what was left open and for whom.
- What left the package on purpose (section cut, screen postponed) in `state/left-out.json`, with the reason and the origin; what the user approved stays in `state/keepers.json`.
