# Forja: changelog

> From v4.0.0 on, this file is written in English. The entries below v4.0.0 are the history of the Portuguese versions: they were translated, but the file names, flags, keys and gate rule ids they mention are the ones of their time (in Portuguese). The table of what each one is called now is in [MIGRATION-v3-to-v4.md](MIGRATION-v3-to-v4.md).

### v4.1.0 (2026-12-07) — fast mode and the time of each stage
Carlos's request on Dec 7, after a friend's run took very long: "we need a fast mode", "some ideas do not need that much refinement", and, on what it keeps: "1 language, about 15 screens, some basic flows and lenses, 3 directions, doc ok, pitch ok, Mobbin research if it is connected, images if it is connected, verification ok, questions ok". 90 tests, 0 failing (7 new).

Why the full package takes long, from the runs that have a time written down (Lumbo on v2.12: over 1 h for ~400 artboards; Empore on v2.15.2: 1 h 06 until the crash, still unpublished; the round 2 of a large product: 3 days and 796 artboards): the whole app in three languages, every flow step by step, 21 gates plus a blind evaluation with a fix round each, the full research, 10 to 16 generated images, and four or five stops waiting for an answer. Only three runs had any time recorded, so there is no honest average yet; that is what `timing.py` fixes.

- **Fast mode** (`references/fast-mode.md`; "Forja, fast", "quick version", or picked in the single question): one language, about 15 key screens (12 to 18) on the main surface, 2 or 3 basic flows, lenses, 3 directions with one stop (the 5 options are skipped; Forja decides the identity from 3 competitors), the states the lenses ask for, a doc of 1 or 2 pages, a 6-slide pitch, the script gates and at most one question at the start. Mobbin and Codex are used **only if already logged in**: no login step, no question about a missing tool. No blind evaluation, laws, coherence gate, Design System artifact, Launch page or handoff; the delivery lists what was left out.
- **Promoting to full** ("Forja, complete this"): same workspace, same canvas, same link. The research, the brief, the chosen direction, the tokens, the screens and the lenses stay; the 5 options are waived with the reason; everything else is built as in full mode and all the gates come back.
- **Less to read**: `fast-mode.md` §2 lists the sections of `SKILL.md` and the three references a fast run needs, about a third of the 350 KB a full run reads; the account loader says the same.
- **Which mode**: `state/mode.json`. In the single question, fast is the recommended option for a brand-new idea with no client, meeting or history. With nobody to answer the mode stays full, as before. A product with a history, an adjustment and a new version are never fast.
- **`delivery_check.py --mode fast|full`** (default: `state/mode.json`): in fast mode it requires preflight, log, progress, timing, 3 competitors, design brief and lenses, skips the records of the steps fast mode does not run, warns past 20 screens or 60 artboards ("promote it to full"), and in the final phase requires `mode_stated`, `time_stated`, `promote_offer`, `sources_listed` and `saved_at` instead of the handoff.
- **`scripts/timing.py`** (new, both modes): `start <stage>`, `wait <what>`, `end`, `report --md`. It writes `state/timing.json` and separates work from waiting for the user; the delivery states the time per stage. In full mode a missing timing is a warning in the final phase.
- **Not measured yet**: fast mode has not run on a real product. The size (30 to 45 artboards) follows from the list above; the time will come from the first `timing.py` report.

### v4.0.0 (2026-12-07) — everything in English
Carlos's request on Dec 7: "I want READMEs etc. all in English. Main language is English. Here I can talk in Portuguese, but docs and scripts all have to be in English; the artifacts can be created in Portuguese" and, about how deep to go, "build a v4 then, so there is no compatibility problem: everything in English".

- **Docs**: `SKILL.md`, `README.md`, the 27 references, the guide (`GUIDE.md`, `guide.html`, generated from `references/guide.json`) and the docs in `docs/forja/` are in English, in American spelling. That includes the history in this changelog and the round 2 analysis (`round-2-analysis.md`). The skill says at the top that the user can write in any language and that the package comes out in the languages they choose.
- **Scripts and tests**: every message, comment, identifier, gate rule id and JSON key is in English; so are the fixtures. 83 tests, all passing, with the assertions rewritten against the new output.
- **Names**: scripts, references, flags, data attributes and workspace paths were renamed (for example `entrega_check.py` → `delivery_check.py`, `--fase inicio` → `--phase start`, `data-peca` → `data-piece`, `state/publicado.json` → `state/published.json`, `build/cenarios.py` → `build/scenarios.py`). The full tables are in `MIGRATION-v3-to-v4.md`.
- **Branch**: v4 lives on `forja-v4`. `forja-v3` stays as it was, in Portuguese; a v3 workspace does not open as is in v4 (the migration doc says what to rename).
- **Partner skills**: `produto` → `product`, `nome` → `naming`, `simplificar-design` → `simplify-design`; `ui-craft` and `right-word` with scripts, flags and references in English. In `right-word` the trait keywords now cover English, Portuguese and German (the feature text can come in any of the three), and its explainer page and deck are in English. In `ui-craft` the 66 before/after examples have an English interface (`bank.js` fields `before`, `after`, `change`) and the new `scripts/page.py` builds the explainer page from the references.
- **Fixes that came along**: the Mobbin address for the logged-in check and for the flow research (`https://mobbin.com/discover/apps/ios/latest`; the old search address returns 404); the preflight says plainly that the Codex device-code step is a login, not an error; `picker.py` accepts `B` (board) besides `M`; `outside-claude.md` lists Claude Code among the agents.

### v3.2.0 (2026-12-06) — options as real pieces, guide and explained mode, Forja outside Claude
Carlos's requests on Dec 6, right after v3.1: "when showing the elements we should build real elements rich in detail for the person to choose, like the video" (the one of `extract-taste`), "showing components makes it easier to choose", "I need an explanation mode of the steps and what the skill does, something detailed", "in the explanation of the skill list the third-party skills and how each is used, build a phase diagram with our diagram skill", "can you see how Codex and Gemini Neon make artifacts and adjust the skill to be used there, or instruct the agent", and about the component canvas: "the repository part is not needed now, just carry in the handoff the skill, the link and how to use it". 83 tests, 0 failing (10 new).

The options as real pieces (`references/pecas-das-opcoes.md`):
- **A sheet of pieces per option, not a single screen.** Default set: key screen, palette with the share of each color, fonts and type scale, buttons, fields, selection, list, hero-number card, navigation and signature moment (required), plus sheet, feedback and application; with web in scope, the screen at 1440. Each piece carries `data-peca` and a name "Type · what it shows"; the states sit side by side with `data-estado`. Same pieces, same order and same data in all 5. It comes from the canvas of `extract-taste` (named pieces, states side by side, signature, application), from the finish rules of Stageshow and from the gesture catalog of bencho.dev; nothing was copied.
- **Mold** (`scripts/opcoes_molde.py`): the content of the pieces written once, the 5 options as tokens per role plus the structural CSS of each one. Run directly, it generates the 5 options of a fictional product (Vaso), which serve as the yardstick for finish and as a test product.
- **Gate** (`scripts/pecas_check.py`): required piece missing, different sets between options, piece with no name or empty, too few states, a control that is not a control, generic text ("Button", "Label"), fallback image, animation without `prefers-reduced-motion`; it warns when the same piece has different texts between options. `entrega_check.py` requires `state/pecas.json` in the first stage (product started earlier: `{"dispensado": "reason"}`).
- **Compare by piece in `seletor.py`**: the board got a pill on top, with "All" and one button per piece. Choosing "Buttons" crops each option to its buttons and puts the five side by side; `[` and `]` switch pieces; a double click opens the option alone, already scrolled to the piece. The width of each option on the board now grows to fit the content. Why: a single screen hides almost everything that sets one style apart from another.

Guide and explained mode:
- **`GUIA.md` and `guia.html`**, generated by `scripts/guia.py` from `references/guia.json` and from `terceiros.json`: what goes in and what comes out, the seven stages (what each one does, why it exists, what it asks of you, what comes out, what it proves, what it uses from outside), the proof cycle, how to ask, the table of third-party skills with license and use, and the first sentence of each script. `guia.py --check` fails when the saved guide is behind the data.
- **Two diagrams in the method of `diagram-design`** (cathrynlavery/diagram-design, MIT): the seven stages in the Steps type, with stage 3 as the only focal one, and the proof cycle in the Loop type, with the build records in the center. Its own color roles (cool paper, dark green ink, one cobalt blue), 4 px grid, Tabler icons; both pass the `self_check.py` and the `verify_geometry.py` of the skill. In the guide, the same roles are CSS variables, for the dark theme.
- **In `SKILL.md`**: "Forja, explain" shows the guide and the path of the request, without building; "Forja, explained mode" opens each stage with three lines (what I am going to do, why, what comes out) and closes with what the gates measured.

Outside Claude (`references/fora-do-claude.md`, `scripts/site.py`):
- **The package as a static site**: `site.py` builds `site/` with an index, one viewer per canvas (made by `prototipo.py`: all the artboards with their logic, a sidebar per page, search), the board of the options, the handoff and the guide, and writes `state/site.json`. `--check` re-runs the navigation check.
- **What changes at each step** in Codex, in Antigravity (where Gemini 4 Neon runs), in Gemini CLI and in others: where to install, a text question in place of the question with options, the agent's own subagent for the blind evaluation, images by the agent's generator, `/_blob/<md5>` for images without an upload, and how to give a link (Sites in Codex; static hosting in any of them), always with the user's ok.
- `artifact_design` stopped being essential in the preflight: without the Design types, Forja goes on in site mode and says so in the single question.
- Handoff: `AGENTS.md` with the same content as `CLAUDE.md` (and `GEMINI.md` for Gemini CLI).
- **It was not proven inside Codex or Antigravity**: what depends on their tools was written from the public documentation of December 2026. The first run in each one corrects this file from the log.

Handoff:
- **Component canvas**: the reference to the boilerplate is gone. The section of `CLAUDE.md` carries the link of the `component-canvas` skill, how to install it and the four steps of use.

Third-party registry: `cathrynlavery/diagram-design` came in (commit `d493a68`); `ibelick/skills` and Stageshow got the new files under "where". 18 sources.

### v3.1.0 (2026-12-06) — taste block, board of the options, 1:1 comparison, product film, third-party registry
Carlos's request on Dec 6, after seeing ibelick's `extract-taste`: "I saw that this skill helps a lot", "I want to be able to have filming-software as an option", "the component-canvas goes to my boilerplate as a reference in the handoff", "can't we adopt create-canvas to give a better view of the options?" and "we have to check in Forja and update the third-party skills used". v2.15.3 already cited `extract-taste` to measure competitors; this version brings its method into the flow. 73 tests, 0 failing (16 new).

`extract-taste` deeper (ibelick/skills, MIT; nothing from there was copied):
- **Taste block per option, with a gate** (`scripts/gosto_check.py`, `references/opcoes-de-design.md` §1, §2 and §5). Each measured competitor and each of the 5 options closes in a Feels / Rules / Swaps / Avoid block: 3 to 6 rules, one line each, all with a number, layout as a proportion. The gate fails on a rule without a number, a long rule, a coordinate, a block without Swaps or Avoid and two options with the same rules; a rule repeated in all 5 becomes a warning. The block of the chosen one goes to `design_brief.py` and to `DESIGN.md`, and `entrega_check.py` requires `build/gosto.md` as a step of the first stage (product started before v3.1: the block of the chosen option is enough). Why: the table of the 5 described the option in words, and nothing stopped the option from drifting to the house base during construction.
- **The owner's own packages get measured** (`opcoes-de-design.md` §1): the ones he praised go into `referencias_visuais.py` with the values read from the code (`brand.py`, tokens), and the house option starts from them. The primary and the small mark still do not repeat.
- **1:1 comparison in parity** (`references/versoes-e-paridade.md` §3, `parity_check.py --comparadas`, `atualizar-produto.md`). Having a destination does not prove the artboard is still good. Old and new screenshot side by side, first difference in a fixed order (largest text, line height and tracking, ink, rules and radii, spacing, states and timings), and each difference with an owner: requested, improvement or loss fixed. The gate requires the `comparada` field of every kept artboard; "outside the sample" is accepted and counted. It is the answer to "every time a new version is created something gets lost" for the case where the screen does not disappear, it only gets worse.
- **`taste/<product>/` in the product repository** (`lancamento-e-handoff.md`): optional, generated by the coding agent from the tokens and the screenshots of the handoff, with the line in `CLAUDE.md`. The canvases of the competitors stay out of the repository.
- **Preflight** (`preflight.py`): `extract_taste_site` (Node 18+ and Chromium for site mode) and the agent key `extract_taste`.

Seeing the options:
- **Board in `seletor.py`**: the 5 options (or the 3 directions) side by side, with zoom, pan, a clickable name that copies and a height that grows to fit the content. A double click or the number key opens the option alone, at real size and with the motion; `Esc` or `M` goes back, `0` frames. `--abrir sozinha` keeps the old behavior; `--largura`, `--altura`, `--colunas`. The interaction follows the conventions of `create-canvas`; the code is our own. The `canvas.js` of `extract-taste` was not used: it builds each piece from a `<template>` inside the page, and Forja's options are whole HTML pages.
- Fix: the internal markers of the picker (`__R__`, `__C__`) inside the HTML of a variant were replaced along with the rest. The variants now go in last.

Launch and handoff (`references/lancamento-e-handoff.md`, SKILL.md §10):
- **Product film as an option** (`filming-software`, ibelick/skills): the app "filmed" on a screen through a lens, with camera and hard cuts. Next to `ads-video`, only on request, with the user's ok to install, screens from the package itself and a 3-shot test before the final render. The preflight got `ffmpeg_x264`.
- **Component canvas in `CLAUDE.md`** (`component-canvas`): the canvas of the owner's boilerplate is the reference; a finished component shows there all the states of the matrix of `DESIGN.md`. The repository and the route of the boilerplate stay as `[confirmar no setup]`.
- `DESIGN.md` with the **Taste** section; recommended skills with `extract-taste`, `component-canvas`, `create-canvas` and `npx impeccable detect src/`.

Third-party sources:
- **Registry and check** (`references/terceiros.json`, `scripts/terceiros_check.py`): 17 sources with a verified commit, license, what came in and where. The quick mode says who moved; `--fundo` says whether the paths Forja uses changed and shows the commits; `--marcar <id>` records the check; `--tabela` prints the registry. In the preflight it becomes one **warning** line, which is never a question to the user (`--sem-terceiros` skips it). Before, only the glossary had the source commit written down. The skills cited only by a link from ui-skills.com and skills.sh and the sites are listed as "no version recorded".
- **Glossary** (`references/glossario/`): copy of commit `c2de6c2` (it was `271e8b3`). From about 110 to 185 terms; 4 new files (interface copy, visual consistency and density, verification and quality, product judgment) and new terms in 11. The files on games, graphics and netcode are left out. `glossario-craft.md` got the new routes. 37 terms of `forja-extra.md` now also exist in the glossary: the glossary entry wins; removing the repeated ones belongs to `right-word`.
- **`anti-ui-slop` v14** (uizze; `references/anti-slop.md`): the contract got the line of the category default and the predictable opposite; two more counts (inert control, data views with the three states); critique of the key screen in another context, one difference at a time, at most three rounds, keeping the best candidate. Not included: generating the interface as an image before implementing.
- **Impeccable** (`anti-slop.md`, `references/avaliacao-as-cegas.md`): from the craft floor, what was missing (modal by reflex, mono as a costume, system font as display, glyph in place of an icon, halo with no offset, gray on color, limits of tracking and of measure, loaded symbol forbidden). From the critique rubric: one finding per defect, the next point of each score and the "since the last round" check, which never changes the scores of the new evaluation. The detector command in `CLAUDE.md` became `npx impeccable detect src/`.
- No change that affects Forja: `emilkowalski/skills`, `craft`, `gridlines`, Stageshow, TanStack Oracles, Appllama, Vercel's `agent-skills`, `interface-skills`, `solid-glass`, `revenue-centric-design` and `ibelick/skills` (up to date); `MengTo/skills` and `taste-skill` (they moved outside what we use).

What was left out, on purpose: `session-reels` and `ui-skills-root` (no place in Forja); a mode to run outside Claude, without the Claude Design canvas (still to decide); the cleanup of `forja-extra.md` (it belongs to `right-word`).

### v3.0.0 (2026-12-06) — the v2.17.1 line with a new name and branch
Same content as v2.17.1, with no different rule, script or test (57 tests, 0 failing). What changes is the address.

- **Branch `forja-v3`**: it is what the account loader now clones (`docs/forja/skill-da-conta/SKILL.md`). The `forja-v2` branch stays where it was (v2.15.2), to compare or to go back.
- **Why become v3**: since v2.15, sources and legacy before the build, the delivery gate, the single source of truth, coherence between screens as a gate, the blind evaluation with a mold, publishing in batches with a record and the skill without a client name all came in. It is another way of working, not an adjustment.
- **To use it in the account**: the SKILL.md saved in the account has to point to `forja-v3` (one line).

### v2.17.1 (2026-12-06) — skill without a client name
The skill has to serve any product. The files from before v2.17 still cited the project in which each rule was born.

- **Client name out of the skill** (30 passages in `SKILL.md`, `README.md`, 8 references and 10 scripts): each lesson is still there, with the number and the reason, but as "origin case" or "in a real product". The examples of `fontes-e-legado.md` use a fictional product (Acme).
- **Author credit out of the glossary**: "Nielsen's three limits" became "Three limits". The names of laws that are the technical term itself (Hick, Fitts, Jakob, Postel, Hyrum, Goodhart, Little, Doherty) stay: the glossary is consulted by those names.
- **What did not change**: no rule, script or test (57 tests, 0 failing). The history per project stays in this changelog and in `docs/forja/paletas-usadas.md`, which are a record, not an instruction.

### v2.17.0 (2026-12-06) — coherence between screens as a gate, fonts verified, resuming with a record
It was born from the second big run with the skill: a product with a history redone in six canvases, with a process log (146 lines), six blind evaluations (305 findings, 14 severe, all with the per-artboard gates at 0 FAIL) and four server crashes. The analysis, with the table of causes and the decision per item, is in `docs/forja/round-2-analysis.md`. Origin case of all the items: Salles Platform, round 2 (the lines cited are from the log of that build).

What the per-artboard gates did not see:
- **Coherence between screens becomes a gate of the skill** (`scripts/coerencia_check.py`, `references/coerencia.md`). The project declares in `build/cenarios.py` the people, the facts and the **flows** (person, role, artboards in order, expected state at each step) and, if there is more than one role, the role × data matrix. The gate checks what is generic: every artboard of a flow exists; the person, the role and the device do not change midway; the state follows from the click and the last step says what is seen after the action; every amount of money and every date of a person exist in that person's facts; installment × n = total on the screen; percentage × base = amount; weekday × date; counters and sums on the same screen; a notification, lock screen or widget with a name next to sensitive data; name + sensitive data on a screen of a role the matrix denies. Domain rules stay in `build/gates/coerencia_regras.py`. Why: the evaluations found what no gate measures (a flow that ends on another person's record, a total that does not add up, a role seeing what it should not). Origin: lines 54, 77, 78 and 80; the project's gate had 64 rules, of which these generalize.
- **The evaluation screenshots come from the same list of flows** (`prints.py --fluxos`): one folder per flow, all the steps, `TAREFA.md`; the evaluator's report is not erased when redoing. Why: a separate list of screenshots hid steps (fixed cut at 10) and a script erased the folder with the report. Origin: lines 54, 62 and 79.
- **Blind evaluation with a mold** (`references/avaliacao-as-cegas.md`): the request for screens (what the evaluator receives, what they do not open, how to walk through, what to check), the request for doc and pitch (reading questions in one file, answer key in another), P0 to P3, the ten heuristics with a score and the **fix rule**: single source of truth, then the gate (the family of the error), then the artboards; what the new rule catches in another canvas gets fixed there too; screenshots redone; finding by finding in `state/avaliacao.md`. Why: the skill asked for the evaluation and each stage improvised the request. Origin: lines 76, 105 and 119.

Measuring with the right font:
- **Fonts in the layout gates** (`preview.py`, `_common.py`, `overlap_check.py`, `shift_check.py`, `prints.py`, `entrega_check.py --render`): the path of `--fonts` becomes absolute; the folder, the `local.css` and each declared file are checked before measuring; after loading, `document.fonts` says whether a face failed or a family in use was left without a face. Any gap **stops the gate** with `FONTES` lines and code 2. Why: with a relative path `localize` built `url(file://build/fonts/…)`, no font loaded and `bars_check`, `trunc_check` and `overlap_check` measured with the fallback font, silently (`shift_check` embeds the fonts and was not affected; it got the same check). Origin: line 136 (10 false cuts) and, by the same defect, line 109 (4 rounds on a footer).
- `shift_check.py`: `data-shift="intencional"` also holds for the jump on load. Origin: line 138.
- A fallback font with matched metrics goes into the kit (`estilo-base.md` §2). Origin: lines 39, 63, 98 and 110.

Not losing the work in a crash:
- **Resuming and publishing in batches** (`scripts/lote.py`, `references/retomada-e-publicacao.md`): a section for the stage in `progresso.md` before starting; small batches with a `canvas.json` that never points to an artboard that was not uploaded; `state/publicado.json` (canvas, batch, version, files, sha) written right after each publication; a line with the time in the project changelog; `--conferir` against what is published and against the previous copy; fixing one artboard without listing the canvas. Why: the server went down four times; with the record up to date resuming cost minutes, without it the coordinator concluded that nothing was published. Origin: lines 57, 88, 103, 105, 123, 132 and 137; the project's five batch scripts repeated the same pattern.

Order and noise:
- **What holds for the whole product comes first** (`SKILL.md` 0.0 item 0c, `entrega_check.py --fase inicio`): research, visual references, brief, laws and single source of truth before the first canvas of screens; the following canvases read the workspace. `--canvas` finds the evaluation of each canvas. Origin: lines 35, 51, 75 and 128 (the same FAIL in four stages).
- `fontes_check.py --superficie`: the stage of a canvas answers only for its own features. Origin: lines 52 and 129 (2,774 and 2,114 FAIL from other surfaces).
- `fontes_check.py`: `guardados.json` (what the user approved) separated from `ficou-de-fora.json` (what left on purpose, with reason and origin). Origin: line 102.
- `imagens_check.py`: an inventory of the package's figures run with a single canvas becomes one finding that says to pass all the folders. Origin: line 68.
- `check_links.py`: the message says that `Main`, `M-` and `D-` are reserved prefixes; `data-um-idioma` on the root; an artboard outside the convention that has a switcher now has the switcher checked; the summary separates "in the convention", "outside the convention with a switcher" and "one language only". Origin: lines 70 and 130.
- `entrega_check.py`: `--secoes` with no value uses the default list; an artboard above 8,000 px is a failure, with the rule to split it in two; a backstage sentence on the screen counts as a draft; it requires `state/coerencia.json` and `state/progresso.md`; the confirmed copy to the user's folder counts as handoff sent. Origin: lines 91, 100, 107 and 142.
- `trunc_check.py`: text only for screen readers is not a cut; a closed `<details>` is left out in `trunc_check`, `bars_check` and `overlap_check`. Origin: lines 92 and 99.
- `slop_check.py`: the `hifen-em-titulo` rule reads only the CSS (a 100-row table took ~13 s per artboard); `--base-css` warns about a class of the screen that repeats a name of the kit. The text of the skill now says to run the script of the skill, not the copy in `build/`, which was the cause of the gradient WARN per artboard. Origin: lines 29, 93, 124, 125 and 143.
- The scripts do not leave the skill folder at the front of the import path (the `i18n.py` mold shadowed the project's) and use one temporary per process. Origin: lines 47 and 122.

Content rules (one line each, in the reference of the subject): recurring cost and fees next to the price, with the total for the period; a single currency per charge; a backstage sentence on the screen counts as a draft; expired session and a notice over data get a neutral background; an action that publishes to the customer has a confirmation (what goes out, to whom, when) and an undo; the index looked at in reading size; a generated image does not carry a caption that claims authenticity. Origin: evaluations of the Site (P-01, P-03, P-09), of the owner (D-02) and lines 118 and 125.

**Process log**: numbered, written by whoever runs each stage (subagent included), and the orchestrator records what it checked itself. Origin: the log itself (three repeated numbers, line 105).

Tests: 57 (39 new), with one coherent mini-product and another with a planted error of each family. Proof with 10 real artboards: before, relative and absolute path gave different geometry in all 10 (no font loaded with the relative one); now they give the same.

### v2.16.3 (2026-12-05) — single source of truth before the screens
From the blind evaluation of the student app (Salles): 4 severe findings, all about coherence between screens. New rule in section 5: sample data and privacy rules in one file each, with a product coherence gate before the evaluation. `entrega_check.py` gets `rascunho-na-tela` ("[A DEFINIR]", "preço a confirmar", TODO in the visible text). `gen_images.py` runs with standard input closed (without a terminal Codex waited until the timeout).

### v2.16.2 (2026-12-05) — what the build of the student app (Salles) found
- `gen_images.py`: the prompt no longer asks to save the file (Codex called another tool and waited for approval until the 420 s timeout); it accepts `ref` (reference images) per item.
- `shift_check.py`: one temporary file per process; the slices of `--parte` running in parallel wrote to the same one.
- `check_links.py`: a package in a single language does not require a switcher.
- An index is not a landing: `Main` with `data-indice` stays out of `entrega_check.py` and `imagens_check.py`.

### v2.16.1 (2026-12-05) — process log
Carlos's request: "make a changelog of what is happening in the process of using Forja, because I want this data so we can analyze and fix the skill". Every run keeps `state/forja-log.md` (when, stage, expected, happened, cost, cause, fix), required by `entrega_check.py`. With a history, the Parity and Feature map pages of the last package are read first. `fontes_check.py` resolves the `prova` relative to the build folder.

### v2.16.0 (2026-12-05) — sources and legacy, workflow gate, figures without a drawn body
It was born from the review of Salles Platform (the first big run with v2.15.3) and from what Carlos said on Dec 5: "every time a new version is created something gets lost, a good screen, a nice photo, a flow", "list for me the documents, files and conversations you are going to analyze", "images of bodies have to have quality", "why don't you have access to my Codex?". All the per-artboard gates gave 0 FAIL and the package had 5 audios and 4 PDFs unread, shrunken features, skipped steps and half of the landing.

Losing nothing:
- **Sources and legacy** (`references/fontes-e-legado.md`, `scripts/fontes_check.py`): step 0 of section 0.0. A product with a history (any artifact, conversation or previous build, under any name) is not a new product. Every source goes into `state/fontes.json`, read with proof; the list goes to the user and the build waits for the "ok". Each old artboard gets a destination, the feature map becomes the scope (a v1 feature with no screen or flow is a failure; a feature that shrank asks for a reason) and what the user praises goes into `guardados.json`.
- **Large package in several canvases**: above 150 artboards, one canvas per surface plus Product, Design System and index.
- **Where the build lives**: kept outside the session at the end of each round, with the place stated in the delivery.

Proving the steps happened:
- **Workflow gate** (`scripts/entrega_check.py`): each step leaves a file (visual references with 3 outside competitors, simplify with counts, gridlines closed, anti-slop, blind evaluation). It also checks the landing by `data-sec` and the menu without a section, the app sample with a single story (`data-cenario`), a nearly empty doc page, a half-filled slide and, in the final phase, handoff sent, list of products, Sources, the prototype question and where the build stayed.

Figures and Codex:
- **Cloud route before giving up** (`preflight.py`: `codex_nuvem`): the bridge not reaching the Mac is not "Codex inaccessible". The login by code really runs in the background. Switching routes is the user's choice (`codex_escolha`); without it, `imagens_check.py` fails.
- **No drawn body** (`imagens_check.py`: `figura-desenhada`): a body or a person in SVG on any artboard. Anatomy with the group highlighted at measured points and an inventory of figures with the verdict of whoever looked (`--figuras`).

Gates fixed:
- `check_links.py`: any set of languages (`--langs`, `--screen-base`, `--doc-base`); a doc with a different count per language asks for `--doc-pages` in a single failure; it says how many artboards exist in one language only. Before, it was fixed at EN · PT · DE (442 false problems in Salles).
- `overlap_check.py`: `moldura-sobre-texto` (a phone or mockup screen covering a title or footer).
- `shift_check.py`: `--parte i/n` to run in parallel slices; a sample is not a gate.
- `slop_check.py`: the same gradient on more than half of the artboards becomes a single warning (`gradiente-no-kit`).

### v2.15.3 (2026-12-04) — preflight, 5 options, adjustment without a version, product laws, prototype at the end
It was born from the analysis of Empore (the first run with v2.15.2) and from Carlos's requests of Dec 4: "adjustments do not create a new version", "5 design options, vibrant and elegant", "check that everything is there before starting (a friend may not have Mobbin)", "the whole app, mobile and web, clearing up the doubts first" and "an HTML faithful to the screens to check the navigation, only at the end".

Flow:
- **Preflight and scope** (`references/preflight-e-escopo.md`, `scripts/preflight.py`): before anything, check the machine and the tools (artifact types, subagents, Chrome + Mobbin, Appllama, Codex on the user's computer) and ask **one** question. It covers the surfaces (full app mobile + web by default, web only, mobile only) and, for each missing tool, give access, use something else or skip.
- **5 design options** (`references/opcoes-de-design.md`, `scripts/seletor.py`): in place of the 4 palettes. They are 2 vibrant, 2 elegant and 1 of the house, from the competitors, with the real key screen and a floor of refinement. The 3 structure directions come afterward, in the chosen style.
- **An adjustment does not create a new version** (`atualizar-produto.md` §0b): same artifact, same link, copy of `project/` before and parity before → after. A new version only on an explicit, confirmed request.
- **Navigable prototype at the end, only if asked** (`references/prototipo-navegavel.md`, `scripts/prototipo.py`, `scripts/forja_runtime.js`): HTML faithful to the screens, with the logic of each artboard. The check reports a broken link and an error on tap (FAIL) and unreachable or dead-end screens (list).

Proving it works:
- **Product laws** (`references/leis-do-produto.md`, `scripts/leis_check.py`): the business rules become laws about the whole domain, with authority in the PRD, observation, checkpoint, independent model and the defect to catch. `LEIS.md` is the input of TanStack Oracles (`oracles-design`), and `CLAUDE.md` gets the "Proving it works" section.
- **Craft glossary** (`references/glossario/`, MIT copy of the software-craft-glossary; `references/glossario-craft.md`): term and verification in states, flow notes, laws and handoff.
- **Blind evaluator** (§9, pass 6): a subagent that did not build walks the flows through the screenshots and classifies the findings as P0–P3.

Fixes from Empore:
- **Session crash** (1h06 of build, 3 files published): publishing in batches and `state/progresso.md` at each stage, with resuming from it (`fluxo-de-trabalho.md` §3b, `build-e-publicacao.md`).
- **Parity items in German in the EN and PT doc**: new gate `traducao_check.py`.
- **Price with tax next to prices without**: each price records with or without tax, the period and the plan, and the matrix uses a single basis.
- **Mobbin not researched** (the subagent does not have Chrome): the research now belongs to the orchestrator, before delegating.
- **Screens, doc and flows without a human-like review**: the blind evaluator comes in.
- **Images as placeholders**: the routes now go through the preflight (`device_bash` on the user's computer, ChatGPT in their Chrome, or skip).
- **Old copy of the skill in the account**: loader in `docs/forja/skill-da-conta/SKILL.md`, which clones the branch and follows the full `SKILL.md`.

Visual finish (new skill `ui-craft`, same day):
- The art direction can start from the `tokens.py` of ui-craft (OKLCH scales, tinted grays, type, spacing, radius, shadows, light and dark, checked contrast).
- §9 and the anti-slop pass run the `auditar.py` of ui-craft on the key screens (desktop, mobile and dark), with the rule id in each finding.

Automatic lenses (right-word v2, same day):
- After the PRD, each epic goes through the `lentes.py` of right-word: traits of the feature (payment, booking, offline, list, deletion, collaboration, integration, job, rule…) → lenses with a default decision and a Verify. No round of questions; only "Open" goes to the owner, already with the default.
- The decisions feed the dev notes of the flows, the states, the ADRs of the ARD and the acceptance criteria; the handoff gets `LENTES.md` and the instruction to install right-word in the product repo (`instalar.py`), with the "Lenses" block in `CLAUDE.md`.

Vocabulary (it came in on the same day, with the new skill `right-word`):
- `references/glossario/forja-extra.md`: 54 terms the glossary did not have, from the list of 57 words of @chenchengpro and the two series of dumb→smart cards of @vineerpasam (code and UI) (idempotency, invariant, tracer bullet, blast radius, response time limits, undo over confirm, tabular numerals, time to value…). Each term brings a Prompt, a Verify and where it comes into Forja. `leis_check` accepts the terms in the laws.
- The file is generated by `right-word` (`scripts/gerar.py --forja`), which is the single source.

ibelick/skills (MIT, came in on the same day):
- `extract-taste` in the 5 options: the competitors become measured values (palette with shares, fonts, type scale, rules with a number), not impressions. Without it, screenshots and CSS read by eye with `≈`.
- `photographing-software` + `device-frames`: the realistic photo of the product on a device, optional, for the pitch cover, the landing hero and the store.
- `create-design-md` and `improve-ui`: a product that already exists in code (e.g. Vilonio) starts from the real design and from an audit with proof (`atualizar-produto.md` §0c).
- `fixing-accessibility`, `fixing-motion-performance`, `fixing-metadata` and `baseline-ui`: they go into the recommended skills of `CLAUDE.md`.
- Third-party code: it only runs with the user's ok. The new geometry of the devices (iPhone 17/18 at 402×874) did **not** change the default of 390×844; it is left for Carlos to decide.

Images and figures (Carlos's request after Heimo, which came out with 0 images and CSS figures that looked like clipart; the Codex login was asked for only at the end of the build):
- **Codex by default** (`references/figuras-e-imagens.md`): with Codex logged in, every large figure is a generated image (hero, welcome, empty state, central object as a hybrid figure, pitch cover, store backgrounds; 10 to 16 per package). Without Codex, SVG at the minimum standard; never clipart.
- **Hybrid figure**: the image is the background, and the states are HTML buttons at measured points (`pontos.json`).
- **Login at the start**: the preflight only marks as `ok` a service that is logged in and responding (`codex login status`, Mobbin opening the search, Chrome responding); the Codex login in the cloud happens in the preflight and the images are generated right after the option is chosen.
- `imagens_check.py`: required surfaces without a generated image = FAIL with Codex ok (in Heimo, 6 FAIL); `slop_check.py`: `hifen-em-titulo` ("1º an-dar") and clipart in the anti-slop catalog.

Gates and scripts:
- `shift_check.py` (base: `fix-layout-shift`, Emil Kowalski): CLS on load and, after each tap, a control that changes size or moves, and content above that shifts. It runs the artboards with their logic.
- `slop_check.py`, rules from the Frontier Design Benchmark (Contra Labs): `eyebrow`, `italico-no-titulo`, `secao-numerada` (landing and pitch) and `seta-em-link`.
- `checklogic.js`: the handlers receive a fake event (`target.value`, `preventDefault`), and `onInput`/`onChange` stop giving a false error.
- `estilo-base.md`: glass as a material (blur by the uncertainty of the background, `saturate` required in light) and the ladder of durations (150/200/300 ms, page 260 ms), from the glass-package (MIT).
- **Tests**: `tests/fixture.py` (test product with planted defects) and `tests/rodar.py` (15 tests; each new gate catches its defect, the good screens pass and the old gates keep running).

### v2.15.2 (2026-11-27)
- `prints.py` accepts `uid` with and without `.png` in the old index, so as not to change the ids of screenshots already used in the deck. Found in Salles V5.1.

### v2.15.1 (2026-11-27)
- Fix: the `CTX_JS` of `overlap_check.py` read `process.argv[1]` (the script itself) instead of `process.argv[2]` (the artboard). Because of that, the state of `renderVals()` never came in, and the overlap, bars and truncation gates measured the screens without state. Found in Salles V5.

### v2.15 (2026-11-27) — versions without losing content, bars and fold, deck from the screenshots
It was born in Salles Club. There were 4 versions in 5 days, more than 500 artboards and a 73-slide deck for a meeting with the client. The user's complaints became rules: "I don't want to lose content with every version", "I want the artifacts organized", "phone images piled on each other, screens getting cut" and "ugly diagrams".
- New `references/versoes-e-paridade.md`, which covers:
  - aligning what is going to be delivered before starting;
  - inventory of the previous versions and Feature map (a feature asked for in a meeting with no screen = failure);
  - a new version in new artifacts, with titles `<Product> · V<n> · <surface>`, pages in a fixed order and a "Delivery index" artifact;
  - parity with closed statuses;
  - fixed bars taking up space in the flow and the fit of the fold;
  - screenshots with a stable id and the deck built from them (key → screenshot id, box in the proportion of the screenshot, nothing piled up);
  - measured diagrams (grid, nodes with automatic height, orthogonal connectors with a limited radius);
  - a brand with a real person (frames only);
  - theme per plan.
- New scripts:
  - `bars_check.py`: bars and fold; in Salles there were 323 findings → 0;
  - `trunc_check.py`: truncation; 27 → 0;
  - `parity_check.py`: draft and validation of the parity map;
  - `prints.py`: 2x screenshots with a stable `index.json` and long versions;
  - `deck_check.py`: safe area, cover that crops, cropped image, phones piled up;
  - `_common.py`: common base.
- SKILL.md: the description covers "new version"; §9 gets the bars, truncation, parity and deck gates; table of references and of scripts updated.
- README rewritten: what the skill delivers, how it runs, a table of all the scripts and a v1 × v2 comparison.

### v2.14 (2026-11-24) — overlap becomes a gate
- Found in Corner: the "Who sees what" table used `class="tbl pm"`; `.pm` is the global progress marker (absolute, with translateX), and the table covered the sidebar. No gate saw it, because overflow and buttons measure edges, not layers.
- New `scripts/overlap_check.py`: it renders with the preview (holes escaped) and flags text over text (visible text boxes that cross, outside common parents, 2 px tolerance), control over text and an absolute/fixed element with a table or list covering outside text. It ignores badge, knob, the phone of the pitch, layers (dialog, sheet, menu, toast, dock, tabs, side panel) and measures only the visible part of text cut by overflow.
- SKILL.md §9: the gate goes into the checks, with the rule of class names prefixed with the screen.
- Run on Corner (0 FAIL after renaming `pm`, `kv`, `wk`, `.d`, `h2`, `.msgb` and a segment label), Lumbo and Mossy (0 FAIL) and Salles (3 real FAIL: a deadline pill over the trainer's name in Swap requests; not fixed, only reported).

### v2.13 (2026-11-24) — a hole is text, and the frozen language
- Found in Mossy: the `<svg>` of the icon went in as the value of a hole (`{{ x.i }}`); the runtime escapes it and the code showed on the screen. The local preview did not escape, so no gate saw it.
- `preview.py`: escapes every hole, like the runtime.
- New `scripts/holes_check.py`: a text hole whose value in the logic block is HTML → FAIL. An icon per item goes in the template, chosen by class (`ic-{{ x.c }}`) or `sc-if`.
- New `scripts/i18n_check.py`: a list with `T()` at the top of the module freezes the language of the import (EN/DE came out in PT). Use a function or a `lambda`.
- SKILL.md §9: the two gates go into the checks.

### v2.12 (2026-11-24) — Stageshow finish on every screen
- `estilo-base.md` §5b: the Stageshow finish (breathing room ≥ 12 px, nothing at 1–3 px, title+subtitle as one item, label centered on the letter, a control that hugs its content, aligned columns, one big number, one set of icons, AI without sparkles, every change moves) holds in the whole app, mobile and web. The framing stays only in the showcase.

### v2.11 (2026-11-24) — Stageshow, Impeccable, Solid Glass and other sources
- New `references/vitrine-stageshow.md` (Stageshow, Benji Taylor, MIT): framing of mock UI for pitch, landing, bento, cards and teaser; 3–7 real words; a hero leaving through the edge with satellites; bento rules; a 10–16 s loop with a poster.
- `anti-slop.md`: catalog from Impeccable (eyebrow forbidden, ghost card, side stripe, hard shadow, gradient text, beige by reflex, pulsing dot, spring in routine, too many em dashes, the "not X, Y" slogan, themed browser surfaces) and where Forja diverges; critique with a rubric (cognitive load, Nielsen 0–4, P0–P3), motion review and originality check.
- `estilo-base.md`: glass with thickness in 3 levels and a single state (Solid Glass); dark without saturate.
- `slop_check.py`: texto-gradiente, sombra-dura, faixa-lateral, mola-overshoot, travessao-demais, contraste-forcado, cartao-dentro-de-cartao.
- SKILL.md: pitch and landing use the showcase; external sources listed (aiforui.dev, MengTo/skills, Open Design).

### v2.10 (2026-11-24) — its own primary color per product
- Black became the identity of Salles Squad; Carlos asked for new colors for Mossy. Now each product has its own primary, chosen by the user among 4 palettes applied to a mini screen, without repeating earlier products (`docs/forja/paletas-usadas.md`).
- `estilo-base.md`: table of the base, §9.0, the rule of the "done" marker and the checklist updated.

### v2.9 (2026-11-23) — roles, settings in 3 levels and an AI page
- `padroes-ui.md` §9: roles as sets of permissions (one person, several roles; a professional registration unlocks what the law reserves); settings in 3 levels (plan → team → user) with adjustable thresholds; ask early whether the product is for one client or for many (multi-tenant from v1).
- `padroes-ui.md` §10: AI features on a page of their own, one line per feature, with where it runs, the guard, who approves and where it turns on/off; rules (it never prescribes, an estimate is marked and editable, human approval, statistics in code).

### v2.8 (2026-11-23) — the patterns of the libraries in the skill, and flow research
- New `references/padroes-ui.md`: numeric ruler, stepper; charts (personal baseline, heatmap with Weekly/Monthly/Yearly, ring with partials, bars per period, stacked bar); the "needs you · in progress · done" board; waiting and AI states; microinteractions per gesture; anatomy of a component with `data-slot` and `prompt.md`; what not to bring.
- `flows.md` §1: coverage checklist per category (entry, core, communication, payment, profile, states). New required §1b: before each flow, 3–5 real flows on Mobbin (the user's Chrome, flow search URL) and on Appllama; notes in `build/referencias_flows.py`; "References" sticky on the page; compare steps and branches. Without copying screens.
- SKILL.md: 4b and the table of references point to both.

### v2.7 (2026-11-23) — UI constancy and reference libraries
- User feedback in Salles Squad: button labels breaking onto two lines and left-aligned; green check in the exercise list and black in the sets.
- `estilo-base.md` §5: button label centered and on one line (stack or shorten when it does not fit, check in German); a single "done" marker (ink + white check), green only in a status with text. Checklist with the button gate in the browser.
- New §11: what to take from libraries.dev, pro.beui.dev, uiarc.dev, bencho.dev, boardui.com, affectui.com, kobra.systems and ui.watermelon.sh.
- `design-system.md`: component README with anatomy (named parts and `data-slot`).

### v2.6 (2026-11-23) — design system with craft
- New `references/design-system.md` (craft-system/setup/sync from diego3g/craft, MIT): foundations per role, single interaction rules, components with a state matrix and an index; an artifact of the Design System type + installed in the canvas (`project/ds/…`, `designSystems`) + "Design system" pages + `var(--token)` in the screens + an audit of loose hex values.
- SKILL.md: deliverable 1b.

### v2.5 (2026-11-23) — full app and flows
- New `references/flows.md`: inventory of screens from the PRD (`build/inventario.py`), a page of the full app (mobile and desktop), one page per flow in the AutoFolio pattern (rows: main path, branches/states, alternatives; a whole screen per step with the target marked; a sticky with action → result, rule and failure; prototype links; questions at the end) and a flow map. A new feature = a "<Feature> (approve)" page.
- SKILL.md: deliverable 4b; full app and flows only in the base language.
- The visual standard of Salles Squad v3 (v2.3–v2.4) stays as the standard of Forja v2.

### v2.4 (2026-11-23) — details (Emil/Apple/Appllama), real glass, login
- User feedback in Salles Squad v3 (score 8): a black CTA inside a capsule with a gray ring, the plan selection touching the edge and flat gray, a tab bar that was "white" and not glass.
- `estilo-base.md`: glass recipe with a rim of light and content behind; iOS 26 tab bar (active in a light pill, labels); a solid CTA floating on its own; new §5 "Details" (concentric radius, inset selection, a single border, press, easing, type, numbers, plural, dates); new §6 entry flow (welcome → sign in → code); new §8 research on Mobbin/Appllama before the key screen; extended checklist.
- SKILL.md: screen 6 now includes the entry flow (6a–6c); §4.5 asks for research before and details after.
- Sources: emilkowalski/skills (emil-design-eng, apple-design, ui-cheatsheet; MIT), Appllama skills (MIT), Mobbin (patterns from Revolut and Lightyear, without copying).

### v2.3 (2026-11-23) — default visual base: native minimal with glass
- New `references/estilo-base.md`: the default of every package, in the line of Claude's new app (Nov 2026), Revolut, Flighty and iOS 26. Cool gray, almost white background, Inter/Geist in the interface, serif only in display, glass required in the floating chrome (top, tab bar, bottom bar, sheets, menus) and forbidden in the content, lists without a card per row, a hero number per screen, primary action in ink.
- Section 4 rewritten: the variation between products happens inside the base (accent, small mark, display serif, photography, hero number, mode). A style outside the base only on the user's request.
- Handwritten fonts forbidden (Caveat and the like): the user found the handwritten note of Salles Squad v2 unreadable. `slop_check.py` gives FAIL on them and warns about glass in content or navigation without glass.

### v2.2 (2026-11-22) — anti-slop pass
- `references/anti-slop.md`: design contract (one accent, one family of grays, a scale of radii, one set of icons, one label per action, an exception only with a reason), catalog of what slop is, rules of copy and of interface, targets and a gate of 6 questions.
- `scripts/slop_check.py`: objective counts in the `.dc.html` files (hues, violet, wash gradient, glass, radii, emoji, labels, `...`, quotes, `transition: all`, focus, zoom, `img`, icon button, field without a label, `onclick` on a div, fade on scroll, slop words and phrases in EN/PT/DE, residue).
- Section 9 gets pass 4 (anti-slop) between worst case and self-review; the contract in `design_brief.py`; the `DESIGN.md`/`CLAUDE.md` of the handoff carry the contract and the Vercel review for the code.
- Sources: uizze anti-ui-slop (Apache-2.0), ThinkUI (only the idea, rewritten), Taste Skill (MIT), Vercel Web Interface Guidelines (MIT), Emil Kowalski (MIT, already integrated).
- Tested on Salles Squad v2: 193 artboards, 1 real FAIL ("Unlocks" in the EN doc), fixed; 7 legitimate WARN (the shimmer of loading and the backgrounds of the store screenshots).

### v2.1.1 (2026-11-22) — learned in Salles Squad v2
- Codex images published as assets of the canvas (`/_blob/<id>`), with the map in `build/img_blobs.json`. A loose image in `project/img/` does not show up.
- Names of the artifact tools of the `claude-artifacts` server (`create_from_type`, `publish_files` in patch mode, `upload_asset`).
- The Codex on the user's Mac is always authorized. The remote `device_bash` is a Linux VM and does not reach it: use device-auth in the cloud.
- Layout note: labels with `nowrap` in 390 px tables.

## v2.1 (2026-11-22)

- **Images with the Codex CLI** (section 4.6): photos, scenes and 3D models generated with the image generation of the user's Codex, in place of silhouettes and placeholders. Script `scripts/gen_images.py` and `references/imagens-codex.md` with routes (Mac, cloud with `codex login --device-auth`, placeholder), prompts and rules.

## v2 (2026-11-22)

v2 starts from v1 and adds stages before the screens (product and name), during (directions and states) and after (quality, launch and handoff). Nothing from v1 was removed.

**Before the screens**

- **0.1 Product**: the `produto` skill in quick mode. Pain with evidence, ICP, aha and activation event, price, retention, channel, riskiest hypothesis and the verdict Build, Adjust or Stop.
- **0.2 Name**: the `nome` skill in quick mode. Tournament, check in PT/DE/EN and availability signal; top 3 in the overview.
- **Check by another agent**: a subagent verifies each research claim at the source before the content.

**Design**

- `design_brief.py` (the DESIGN.md format of craft) together with the art direction.
- **4.5 Three directions of the key screen** on axes of structure, with a prototype and a picker (Emil Kowalski's prototype) and a stop for the choice.
- Motion choreography: roles, a stagger that shrinks, one entrance per container, shorter exits.
- Mobile-native base in the CSS kit.

**Screens**

- Screen 6 becomes **active onboarding** and screen 7 becomes **upgrade at the limit**.
- **States page** with a catalog per screen and the **worst case** of the list.

**Content**

- Activation rate in the goals of the PRD; main channel and first 10 paying customers in the PRD and on slide 8.
- Stack option Expo + Expo UI for a mobile-first consumer app.
- Activation and upgrade events in the ARD.

**Verification**

- Passes in order: simplify, gridlines, worst case, self-review by groups.

**After the gates**

- **Launch page**: 6 App Store screenshots and the storyboard of the teaser (`teaser.json` for the `ads-video` skill).
- **Handoff**: `DESIGN.md`, `PRD.md` and `CLAUDE.md` for Claude Code.
- New rules from the user's corrections, proposed as an edit of the skill.

**New files**: `references/estados-e-qualidade.md`, `references/lancamento-e-handoff.md`.

**Sources**: [craft](https://github.com/diego3g/craft), [emilkowalski/skills](https://github.com/emilkowalski/skills), [gridlines](https://github.com/pritamux/gridlines), [impeccable](https://github.com/pbakaus/impeccable), [revenue-centric-design](https://github.com/heliocosta-dev/revenue-centric-design) and the [survey of the X bookmarks](../referencias/2026-11-skills-salvas-no-x.md) (in Portuguese).

## v1 (2026-10-20)

The Forja that generated more than 30 packages: research, 9 + 9 screens with motion, A4 doc in 6 sections, 14-slide pitch, EN · PT · DE, its own art direction per product, a subagent per product, the pitch gate and updating at the same link. Frozen in `skills/design/forja-v1/` (in Portuguese) and at commit `64941bb`.

## Snapshot from claude.ai

The copy of Forja that was saved in the claude.ai account before v2 (simpler than the v1 of the repository, with the edits of Nov 22 coming from craft, emilkowalski/skills and gridlines) is in [`snapshots/forja-claude-ai-2026-11-22.SKILL.md`](./snapshots/forja-claude-ai-2026-11-22.SKILL.md) (in Portuguese, kept as it was).

## How to go back to v1

- **In the chat**: say "use Forja v1". The `forja-v1` skill exists next to `forja`.
- **On claude.ai**: the `forja-v1` skill stays saved in your account next to `forja`. To go back for good, replace the content of `forja` with the SKILL.md of `skills/design/forja-v1/`.
- **In the repository**: `git checkout 64941bb -- skills/design/forja` restores the v1 folder in place of v2. To have a tag: `git tag forja-v1.0 64941bb && git push origin forja-v1.0`.
- **Install via skills.sh**: `npx skills@latest add CarlosZiegler/zietec-skills --skill forja-v1`.
