# Forja: analysis of round 2 (the basis of v2.17.0)

> Historical record, translated in v4. The script names, flags and rule ids cited are the ones of that time (in Portuguese); the table of what each one is called now is in [MIGRATION-v3-to-v4.md](MIGRATION-v3-to-v4.md).

Source data: the process log of a product with a history redone in six canvases (146 lines, from Dec 4 to Dec 6, 2026, Forja v2.15.3 to v2.16.3), the record of the blind evaluations, the changelog of the build and the local workarounds the project wrote for the scripts of the skill. All read in full. The project shows up only here and in the CHANGELOG, as the origin case; the skill stays generic.

How to read: each line of the log was assigned to **one** cause (the one that explains the cost). Lines 54, 55 and 105 exist twice in the log; here they are 54a/54b, 55a/55b and 105a/105b.

## 1. Causes

| # | Cause | Lines | Which | Cost noted in the log |
|---|---|---|---|---|
| C1 | **Coherence between screens**: the gates measure artboard by artboard; nothing checked the same person, the same role, the same account and the same privacy rule from one screen to the next | 26 | 7, 44, 45, 54a, 54b, 59, 60, 71, 77, 78, 79, 80, 81, 83, 84, 94, 97, 104, 105b, 106, 108, 117, 119, 120, 126, 131 | 6 whole rounds of fixes (one per evaluation); 40 + 25 + 25 min just to bring the numbers to the single source of truth before touching an artboard |
| C4 | **Scripts and passes of the skill**: a bug or rough edge that gave a false finding, a usage error or a wrong measurement | 22 | 9, 20, 28, 29, 36, 42, 47, 49, 55b, 68, 70, 92, 99, 100, 102, 109, 121, 122, 127, 130, 136, 143 | ~1 h 50 in noted minutes and 12 gate rounds; 442 false problems (line 9), 10 false cuts (136), 74 false FAIL (68), 17 (102) |
| C9 | **Sources and legacy**: the cost of reading what already existed (a tool returns too much text, a mixed downloads folder, counts that do not match) | 17 | 2, 3, 15, 16, 17, 19, 21, 22, 23, 24, 25, 27, 33, 34, 66, 89, 116 | in round 1, the wrong scope of the whole package; in round 2, ~45 min and ~50 thousand tokens of tool output |
| C11 | **Bug in the project's build** (not in the skill): blind replacement in a string, unstable `hash()`, a module imported twice, an empty list treated as false | 13 | 26, 40, 41, 61, 62, 64, 69, 82, 96, 111, 114, 133, 134 | ~13 builds or sheets redone |
| C10 | **Images and Codex**: route, login, the generator's filter, an image used without being opened | 12 | 1, 5, 12, 14, 37, 38, 56, 67, 72, 86, 90, 118 | 24 images by hand and 12 regenerated in round 1; ~50 min and 16 generations for 7 figures in round 2 |
| C3 | **Publishing**: batches, `canvas.json` pointing to an artboard that was not uploaded, listing the whole canvas to replace one file, a dark artboard forgotten in a patch | 11 | 31, 32, 43, 65, 73, 87, 103, 105a, 112, 132, 139 | little clock time; a lot of context (60 KB of `list_files` to publish 1 file; 15 thousand tokens in 5 asset calls) |
| C5 | **Order and scope with several canvases**: research and visual references left for the end; whole-product gates running in a stage that has only one canvas; a final gate designed for one canvas | 11 | 18, 35, 48, 51, 52, 53, 75, 76, 128, 129, 142 | the same `referencias-visuais` FAIL in 4 stages in a row; 2,774 and 2,114 FAIL from other surfaces hiding what belonged to the stage |
| C13 | **No cause in the skill**: a step that worked, a recorded decision, a limit of the environment | 9 | 4, 13, 50, 58, 113, 115, 135, 140, 141 | none |
| C2 | **Session crash**: the server restarted four times (plus an account limit and a full context) | 7 | 6, 55a, 57, 88, 95, 123, 137 | 6 h 21 of clock time in round 2 (1 h 12 + 12 min + 29 min + 4 h 25 + 3 min) and ~1 h in round 1; **no file lost** in any of them |
| C8 | **CSS of the kit**: a short class of the screen colliding with the base CSS (`.r`, `.sub`, `.ph`), an inherited color without contrast, an inline style that escapes the dark theme | 7 | 46, 74, 85, 93, 101, 124, 125 | 7 rounds, all caught on the contact sheet or by `auditar.py` |
| C7 | **Fallback font and the jump on load**: swapping the fallback for the downloaded font changes the line breaks | 5 | 39, 63, 98, 110, 138 | ~65 min and 11 rounds of `shift_check` |
| C6 | **Artboard height**: the Design type accepts up to 8,000 px and the landing went over | 3 | 30, 91, 107 | ~35 min in 7 rounds of cutting; content left the page to fit |
| C12 | **Step without a gate** (round 1; fixed in v2.16.0) | 3 | 8, 10, 11 | 1 h of manual review, handoff not sent |
| | **Total** | **146** | | |

Three readings of the table:

1. **The most expensive cause is not the one with the most minutes noted.** C1 adds up to a few hours in the log and cost six rounds of fixes, because it only shows up when someone from outside looks.
2. **C2 shows what works.** The two crashes with the record up to date (88 and 123) cost 12 and 29 minutes; the one that caught 40 minutes of work with no line in the changelog and no section in the progress file (137) is the one that left the coordinator not knowing what was published.
3. **C4 and C5 are noise that trains people to ignore the gate.** A FAIL that shows up the same in four stages stops being read.

## 2. What the gates did not catch and the evaluation did

Six blind evaluations, one per canvas of screens and one in round 1; all the per-artboard gates were at 0 FAIL before each one.

| Evaluation | Findings | P0 | P1 | P2 | P3 | What it was |
|---|---|---|---|---|---|---|
| Package of round 1 | 44 | 8 | 24 | 12 | — | different data between screens (there was no single source of sample data) |
| App | 72 | 4 | 27 | 41 | — | privacy stated in three ways, consent turned off with the data in use, a flow with the screenshots cut |
| Platform | 79 | 2 | 11 | 44 | 22 | 12 of 13 flows did not close: another person in the final screenshot, the wrong role at the top, a sent item that disappears from the queue; a role seeing data the matrix denies; monthly aggregates that do not add up |
| Site and checkout | 45 | 0 | 9 | 19 | 17 | recurring fee outside the price, two currencies in the same charge, an installment that does not match the total, an expired session with data behind the notice |
| Owner's app | 37 | 0 | 9 | 20 | 8 | counters on the same screen that contradict each other, publishing with no confirmation or undo, name and health data in the lock-screen notification |
| Ambassadors | 28 | 0 | 2 | 17 | 9 | a deadline rule stated in two ways, a list of rules with a different count on each screen |
| **Total** | **305** | **14** | **82** | **153** | **56** | |

The evaluation of the Product canvas (doc, pitch and flows) was left with the material ready, with no report recorded in `state/avaliacao.md` by the end of the log.

When the error families became rules in the project's gate and ran against the 117 **already published** artboards of one canvas, 182 FAIL came out: flow continuity 48, role × place 45, aggregates 51 (43 + 8 of the month), calendar 19, between canvases 6, role × data 5, arithmetic 4, others 4. In the following stages, the rules written before the screens caught 13, 11 and 27 FAIL in the first round, before publishing, and the evaluation of those canvases had no P0.

The three families that failed the most, and which the skill now names:

- **Flow continuity**: the person, the role and the device change midway; the state does not follow from the click; the screen after an action is missing.
- **Aggregates that do not close**: a total that is not the sum of the parts, a filter counter different from the rows, installment × n different from the total, two counters on the same screen that contradict each other.
- **Role × data**: a screen of one role shows a name next to data that the who-sees-what matrix denies; a notification, lock screen or widget with a name and sensitive data.

## 3. Decision per item

Legend: **script** = a fix in a script that exists · **new** = a new script · **rule** = text in `SKILL.md` or in a reference · **nothing** = it does not go in, with the reason.

### 3.1 The eight items requested

| Item | Lines | Decision | What goes in |
|---|---|---|---|
| 1. Fonts in the layout gates | 136, 109 | **script** | `preview.localize` resolves the absolute path; the folder, the `local.css` and each declared file are checked before measuring; after loading, `document.fonts` says whether any declared face failed or a family in use was left without a face. It holds for `bars_check`, `trunc_check`, `overlap_check`, `shift_check`, `prints` and the `--render` of `entrega_check`. Test with a relative path, an absolute one, a folder that does not exist and a corrupted file |
| 2. Coherence as a gate | all of C1 | **new** + **rule** | `scripts/coerencia_check.py`, `references/coerencia.md`, `prints.py --fluxos` (the evaluation reads the same list as the gate) |
| 3. Blind evaluation with a mold | 7, 54a, 54b, 62, 76, 77, 105b, 135 | **rule** | `references/avaliacao-as-cegas.md`: request for screens, request for doc and pitch (questions in one file, answer key in another), P0 to P3, ten heuristics with a score, fix rule |
| 4. Resuming after a crash | C2 and C3 | **new** + **rule** | `scripts/lote.py` (the project's five batch scripts repeat the same pattern), `references/retomada-e-publicacao.md`, a short rule in `SKILL.md` |
| 5. Order with several canvases | C5 | **script** + **rule** | `entrega_check.py --fase inicio` before the first canvas of screens; `--canvas` for the evaluation of each one; `fontes_check.py --superficie` for the stage |
| 6. Small fixes | C4, C6, C8 | **script** + **rule** | see 3.2 |
| 7. Content rules | evaluations | **rule** | seven lines, each in the reference of its subject |
| 8. Log | 105a and the form of the log itself | **rule** | numbered, written by whoever runs the stage (subagent included), with what the orchestrator checked |

### 3.2 Scripts, line by line

| Line | Script | Finding | Decision |
|---|---|---|---|
| 136 | `preview.py` | `url(file://build/fonts/…)` with a relative path: the fonts do not load and nobody warns | **script** (item 1) |
| 109 | `bars_check.py` | "cut at the bottom" only in Spanish, 4 rounds; "the gate measures before the fonts settle" | **script**: it is the same defect as 136. The project's measurement used an absolute path (fonts loaded) and the gate a relative one (fallback font). In the proof (section 5), that same artboard has 2 more lines of text and 73 px more height with the fallback font |
| 99 | `trunc_check.py` | text only for screen readers (a 1 px box with `clip`) flagged as a cut | **script**: a visually hidden ancestor is left out |
| 70 | `check_links.py` | the `D-` prefix is read as a screen with all the languages, without a warning | **script** + **rule**: the message says that `Main`, `M-` and `D-` are reserved; `data-um-idioma` on the root takes the artboard out of the requirement; the prefixes go into `build-e-publicacao.md` |
| 130 | `check_links.py` | summary "with switcher 3" in a canvas with 12 files with a switcher | **script**: the summary separates "in the naming convention" from "with a switcher"; an artboard outside the convention that has a switcher now has the switcher checked (it was not before) |
| 28, 121 | `check_links.py` | a single-language package required a switcher | **nothing**: fixed in v2.16.2 and confirmed on line 121 |
| 100 | `entrega_check.py` | `--secoes` with no value gives a usage error | **script**: no value = default list; the help says what each form does |
| 42 | `entrega_check.py`, `imagens_check.py` | the `Main` of an index treated as a landing | **nothing**: fixed in v2.16.2 (`data-indice`) |
| 51 | `entrega_check.py` | `preflight-r2.json` is not found | **nothing**: a single case (the name with a suffix was the project's choice) |
| 142 | `entrega_check.py` | the final gate assumes one canvas and SendUserFile | **script**: the message accepts the confirmed copy to the user's folder; the final phase stays one per workspace, and the reference says so |
| 122 | `prints.py`, `_common.py` and the gates | the scripts folder goes to the front of `sys.path`; the `i18n.py` of the skill (a mold) shadows the project's | **script**: the scripts import their siblings and return the folder to the end of the path; a rule in `build-e-publicacao.md` for a project script |
| 29, 143 | `slop_check.py` | one gradient WARN per artboard | **rule**: the aggregate exists since v2.16.0; the project ran an old copy in `build/` because the skill said `python3 build/slop_check.py`. The text now says to run the skill's, never a copy |
| 143 | `slop_check.py` | ~13 s per long artboard | **script**: the `hifen-em-titulo` rule swept the whole HTML with an expression of quadratic cost; it now reads only the CSS |
| 68 | `imagens_check.py` | 74 `figura-sem-prancha` FAIL because the inventory is of the package and only one canvas was passed | **script**: a single finding, saying to pass the folders of all the canvases |
| 102 | `fontes_check.py` | `guardados.json` with two meanings | **script** + **rule**: `guardados.json` = what the user approved; `ficou-de-fora.json` = what left on purpose, with reason and origin |
| 52, 129 | `fontes_check.py` | 2,774 FAIL of the whole product in a stage of one canvas | **script**: `--superficie` counts as FAIL only what belongs to the stage and sums up the rest in one line |
| 20 | `fontes_check.py` | proof with the path of the old workspace | **rule**: `state/`, `contexto/` and the proofs travel together when changing workspace (`fontes-e-legado.md`) |
| 23 | `fontes_check.py` | ignores uploaded images | **nothing**: a single case; the index of screenshots as a source is already possible by listing the index file |
| 92 | `overlap_check.py`, `bars_check.py` | they measure the content of a closed `<details>` | **script**: the content of a closed `details` is left out in both |
| 47 | `shift_check.py` | parallel slices in the same temporary | **script**: already fixed in v2.16.2; the same care goes into `_common.py`, `overlap_check.py` and `prints.py`, which had the same fixed name |
| 138 | `shift_check.py` | `data-shift="intencional"` does not hold on load | **script**: the declared exception now also holds for the jump on load (the marked element leaves the sum) |
| 39, 63, 98, 110 | kit | fallback without matched metrics | **rule**: a fallback with `size-adjust` matched per family goes into `estilo-base.md` as part of the kit; a title at the limit of the width is fixed by shortening it |
| 49 | gridlines | the probe merges nested cards | **rule**: the measurement per box (column of the screen and center of the rows) holds as the criterion, with the ink deviations justified per category |
| 127 | `trunc_check.py` | flagged the cut link, rightly | **nothing**: the gate worked |
| 9, 36, 55b | `check_links.py`, `gen_images.py` | fixed languages, a prompt that asked to save, standard input open | **nothing**: fixed in v2.16.0, v2.16.2 and v2.16.3 |
| 30, 91, 107 | height | landing above 8,000 px, shrunk in 7 rounds | **script** + **rule**: `entrega_check.py` fails an artboard above the limit; the rule is to split it into two artboards with the seam stated, not to cut content |
| 93, 124, 125 | CSS | `.sub`, `.r` and `.ph` of the screen colliding with the kit | **rule** + **script**: its own prefix per canvas; `slop_check.py --base-css` warns when the CSS of the screen reuses a name of the kit (only with the option; measuring without it gave a warning on every artboard) |
| 46, 74, 85, 101 | CSS | contrast of an inherited color and of an inline style | **nothing**: the `auditar.py` of ui-craft caught all four before publishing |

### 3.3 What else goes in (it was not on the list)

| Lines | Decision | What goes in |
|---|---|---|
| 62 | **new** | `prints.py --fluxos` only redoes the flow folders; the evaluator's report stays where it is |
| 54b | **new** | all the steps of each flow become a screenshot; there is no cut by quantity |
| 131 | **new** | the coherence gate reads block by block (a negated sentence does not count as data on the screen) |
| 80, 97 | **rule** | a new coherence rule runs first against what is already published and the false positives are settled before touching an artboard |
| 132 | **new** | `lote.py --conferir` compares the disk with what was published, in every canvas, at the end of each stage |
| 105a, 112 | **rule** | the fix of one artboard uses the path from `publicado.json`; the whole canvas is not listed |
| 73 | **rule** | a new batch uploads only what is new; what changed because of the links goes up at once at the end of the stage |
| 118, 125 | **rule** | open every image before using it, even the ones of the kit; the index looked at in reading size |
| 15, 66, 89, 116 | **rule** | legacy: one folder per artifact, never `list_files` on a large canvas, index in `state/legado/` |
| 21 | **rule** | a page assembled in the browser: read the bundle the page serves or open it in the browser |
| 34 | **rule** | the legacy inventory marks `variante_de` (theme, language, color) so the reader knows what can be skipped |

### 3.4 What does not go in, and why

| Lines | Reason |
|---|---|
| All of C11 (26, 40, 41, 61, 62, 64, 69, 82, 96, 111, 114, 133, 134) | bugs of the project's engine; two general lessons come out of it as one line in `build-e-publicacao.md` (stable id with `zlib.crc32`, new CSS at the end of the block and never by blind replacement), the rest is a single case |
| 13, 113 | limits of the environment (interruption, `rm` with a wildcard) |
| 140 | the Hub is the output of another skill; a `hub.json` written by Forja stays as an open proposal |
| 141 | a PRD without sprint and points was a request of this client; the mold stays |
| 139 | sprite sheets to upload fewer assets: a good idea, a single case, and it depends on the limit of a tool that may change |
| 17, 19 | reading docs by tab and an XML converter: they depend on an outside tool; the line "tab → node → disk" stays in `fontes-e-legado.md`, without a script |
| 27 | `telas-plano.json` with its own gate: it worked in one project; it stays as an open proposal |
| 22, 24, 25, 33, 44, 45, 59, 60, 106 | facts of the client's domain |
| 37 | a clock in the environment that only advances with a command running |
| 56 | the image generator's filter on a body figure: no general rule that would hold for another product |
| 72 | a map from open geographic data: it uses a third-party package, and the skill does not gain a new dependency; one line stays in `figuras-e-imagens.md` saying the path, without code |

## 4. What changes in the skill (summary)

- **New scripts**: `coerencia_check.py`, `lote.py`.
- **Fixed scripts**: `preview.py`, `_common.py`, `overlap_check.py`, `bars_check.py`, `trunc_check.py`, `shift_check.py`, `prints.py`, `check_links.py`, `entrega_check.py`, `slop_check.py`, `imagens_check.py`, `fontes_check.py`.
- **New references**: `coerencia.md`, `avaliacao-as-cegas.md`, `retomada-e-publicacao.md`.
- **Rules**: `SKILL.md` (0.0 log, 3 publishing, 5 single source of truth, 9 gates and evaluation, 11 delivery) and one line in each reference of a subject.

## 5. Result (after the changes)

### 5.1 Tests of the skill

`python3 skills/design/forja/tests/rodar.py`: **57 tests, 0 failing** (there were 18, with 1 failing since v2.16.0: the test of `imagens_check` without the user's choice in the preflight, fixed). The 39 new ones:

| Theme | Tests | What they prove |
|---|---|---|
| Fonts | 14 | relative and absolute path give the same result in `bars_check`, `trunc_check`, `overlap_check`, `shift_check` and `prints`; a folder that does not exist, a declared file that is missing and a corrupted file stop the gate (code 2, `FONTES` lines); without `--fonts` the gate warns and measures |
| Gate fixes | 15 | text only for screen readers and a closed `<details>` are not a cut, and the real cut is still caught; `data-shift` on load; `check_links` (reserved prefix, one declared language, switcher outside the convention); `slop_check` on a 4,000-row table in under 10 s and `--base-css`; `imagens_check` with one canvas and with all; `fontes_check` (keeper with two meanings, left out without a reason, `--superficie`); `entrega_check` (`--fase inicio`, `--secoes` in three ways, tall artboard, backstage sentence) |
| Coherence | 4 | a coherent mini-product (2 canvases, 2 flows, role × data matrix, product rule) passes with 0 FAIL and 64 facts measured; the same with a planted error of each family gives 30 FAIL in 18 rules, with 21 findings checked one by one; without `cenarios.py` it is a failure; `entrega_check` reads the result |
| Screenshots per flow | 2 | one folder per flow with all the steps and `TAREFA.md`; the evaluator's report and the previous screenshots (`--antes`) stay |
| Batches | 4 | the `canvas.json` of the batch only lists what goes up in it (artboards, pages and notes); `--marcar` records version and sha; the second batch closes the canvas; the fix of one artboard uploads 1 file, without the `canvas.json` |

### 5.2 Proof with real artboards (copies; the project was not changed)

Ten artboards copied from the project to a temporary folder, with the copy of the fonts: two from the App, two from the owner's, one from the Platform, three from the Site (among them the Spanish landing of line 109) and two from Product (a doc page and a parity page). Measurements: faces of the folder loaded, sum of the widths of the text lines, number of lines and baseline of the last text.

| | Relative path | Absolute path |
|---|---|---|
| **Before** (scripts of v2.16.3) | 0 faces loaded in the 10 artboards (44 with a load error); geometry **different from the absolute one in all 10** | 43 faces loaded |
| **After** (v2.17.0) | 41 faces loaded; geometry **equal to the absolute one in all 10** | 42 faces loaded; geometry equal to the one before with an absolute path |

(The count of faces varies by one or two per run, depending on the moment the browser marks a symbols face as loaded; width, lines and height are identical.)

With the fallback font, the Spanish landing had 217 lines of text instead of 215 and ended 73 px lower; a screen of the Platform, 131 lines instead of 130 and 16 px more. That is the size of error that makes a footer "cut" only in the gate.

The four fixed gates, on the same ten artboards, with `--fonts build/fonts` and with the absolute path: `bars_check` 0 failures and 0 failures; `trunc_check` 0 cuts and 0 cuts; `overlap_check` 0 and 0; `shift_check` 0 FAIL and 0 FAIL; in all of them, "loaded in the 10 artboards that use them".

`shift_check` did not have the path defect (it embeds the fonts in the page), contrary to what line 136 assumed; it got the same check of folder and of load.

### 5.3 The same gates on all the artboards (copies of the six canvases, 796 artboards, relative path)

| Gate | Before (v2.16.3) | After (v2.17.0) |
|---|---|---|
| `bars_check` | 0 failures, measuring with the fallback font | 0 failures, fonts loaded in all 796 |
| `trunc_check` | 0 cuts, same | 0 cuts, fonts loaded in all 796 |
| `overlap_check` | (not run before) | 0 FAIL, fonts loaded in all 796 |

No good artboard started to fail, and no stop for fonts showed up where the fonts exist. Today's result is the same on both paths because the artboards were hardened during the round (breathing room in the footer, cells in a system font); what changed is that now the 0 was measured with the right font.

### 5.4 Other checks on the real project (read only)

- `slop_check.py`: output identical to the previous one in two canvases (171 artboards); the canvas of 117 artboards with the parity tables runs in 1.4 s (the log noted ~20 min).
- `check_links.py`: in the canvas with 4 screens in 3 languages outside the naming convention, the summary goes from "with switcher 3" to "in the convention 3 · outside the convention with a switcher 9", with the 9 switchers now checked and 0 problems.
- `imagens_check.py`: with one canvas, 1 finding (`figura-de-outro-canvas`, 211 of 227 artboards of the inventory) in place of 74; with the five, 0 FAIL.
- `fontes_check.py`: same result as before without the new option; with `--superficie` and one canvas, 0 FAIL and one line of pending items in place of 2,431 FAIL.
- `entrega_check.py`: the backstage sentence does not flag any of the 679 screen artboards; it flags 5 internal pages of the Product canvas (decisions, conflicts and three flows with a note), which now carry `data-interno`.
- `coerencia_check.py` at volume: 679 artboards, 37 flows and 176 steps in 7 s, read through a temporary adapter (the project's `cenarios.py` is not in the generic contract). The rules that do not depend on the declaration of facts gave 0 in flow continuity, installment, percentage and weekday, and 4 `fluxo-sem-depois` (four flows whose last step does not declare the final state). A false positive of percentage showed up here and was fixed (two neighboring elements read as a single number). The findings of amount and date outside the facts in this test come from the adapter, which does not declare the facts of all the people, and say nothing about the project.

## 6. Open

- **The origin project is not yet in the v2.17 contract**: its `cenarios.py` uses other names (`CEN`, steps with `id` and `aluna`) and its own gate of 64 rules. Migrating is the project's work: declare `PESSOAS`, `FATOS` and `FLUXOS` in the contract and take the domain rules to `coerencia_regras.py`.
- **Old mentions of the project and credits to authors** in files of the skill written before this version (origin cases inside `SKILL.md` and the headers of scripts; license credits to third-party skills) were not touched. What came in with v2.17 cites no project, book or author.
- **`telas-plano.json` with its own gate** (line 27), **`hub.json` for the Hub** (line 140) and **sprite sheets for assets** (line 139): good ideas with a single case; they stay as proposals.
- **Class collision** still depends on the project writing the base CSS of the kit to a file and passing `--base-css`; without that there is no warning.
- **Evaluation of the Product canvas** (doc and pitch) of the round: material ready, no report in the record. The new mold asks for questions and answer key in separate files; the material of that round has both in the same `README.md`.
- **The loader in `docs/forja/skill-da-conta/SKILL.md`** clones the `forja-v2` branch; v2.17.0 is on the working branch `forja-v2.15.3` until the merge.
