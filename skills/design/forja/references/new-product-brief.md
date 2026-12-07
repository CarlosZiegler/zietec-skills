# Brief for the subagent: new product

Template of the prompt the orchestrator sends to a subagent to build **one** Forja package. Replace `<…>` and keep the rest. `<WS>` is the work folder of the session (scratchpad); `<forja>` is the folder of this skill.

---

Build and publish the complete Forja package of ONE new idea: Directions (the 5 design options with the chosen one marked + 3 structure directions), Mobile (9 screens), Desktop (9), States, the **full app and the flows** on the surfaces <full app mobile + web | web only | mobile only>, Pitch (14 slides), Product Documentation (A4, 6 sections + appendix Product laws) and Launch, **in EN · PT · DE from the start** (Directions, States, Full app, Flows and Launch only in the base language), with a language switcher, on a new canvas of the Design type. Also generate the handoff files (`DESIGN.md`, `PRD.md`, `LAWS.md`, `CLAUDE.md`). The navigable prototype is **not** yours: it comes at the end, only if the user asks.

## Read first, in this order

1. `<forja>/SKILL.md`, the authoritative skill. Follow it to the letter, especially section 4 (its own art direction), 7 (pitch gate) and 8 (languages).
2. `<forja>/references/build-and-publishing.md`: engine, verification, publishing and lessons learned.
2b. `<forja>/references/states-and-quality.md`, `<forja>/references/launch-and-handoff.md`, `<forja>/references/flows.md`, `<forja>/references/product-laws.md` and `<forja>/references/craft-glossary.md`.
2c. `<WS>/state/preflight.json`: what exists and what the user said to skip. A tool marked `missing` or `skipped` is not used; say at delivery what that took away.
3. `<forja>/scripts/`: reusable tools.
4. Code reference, if it exists in the session: `<WS>/forja/<most-recent-product>/build/`. Reuse the **mechanics** (preview, measurement, pagination, verification, logic, i18n), **not the visuals**.
5. The documentation of the Design type that `quickstart` returns (`format.md`, `print.md`).

## Folder

`<WS>/forja/<slug>/build/` with the engine and `<WS>/forja/<slug>/project/` empty.

- Create `brand.py` with its own tokens and rewrite the components you need.
- At the end, look for leftovers of earlier products (names, fonts, colors) in `build/*.py project/`; the result should come back empty, except for a justified mention.

## The idea

<Full description: reference product (link and facts), proposed version, flow, market, who pays, reference price.>

**Core already communicated to the user (keep it):** <bullets of the overview>

**Corrections already communicated (deepen with research):** <direct competitor, IP, legal rule…>

**Research (2 sources for a legal claim; prices with a source; nothing invented):** <specific list>

**Product brief (stage 0.1, keep it):** <paste `product_brief.py` or the summary: ICP, aha, activation event, price, retention, channel, riskiest hypothesis, verdict>

## Languages and audience

- Screens: base language <EN|DE|PT>, with the other 2 through the switcher. German "<du|Sie>" (consumer: du; B2B: Sie).
- Pitch and doc: base <language>, with the other 2. Pitch audience: <partner or mentor>. Contact only "<User's name>", never an email.

## Screens

<What the 9 mobile screens and the 9 desktop ones must cover in this product, with at least 3 real interactions. If there is 3D or a chart, ask for CSS 3D / SVG, with no CDN.>

## Name

<Name chosen in stage 0.2 and the 2 alternatives.> Use the chosen one everywhere. If there is no name yet, run the `naming` skill in quick mode (or: short, works in EN/DE/PT, conflict check on the App Store and on the web, DPMA/EUIPO [TBD] without a formal search, connotations in the 3 languages) and justify it.

## Art direction (make it excellent)

Design option chosen by the user (`design-options.md`): <name, family, palette by role with hex, fonts, shape, surface, motion>; `out/options.html` and `build/options.py` are in `<WS>`. The 5 go on the Directions page, with the chosen one marked. References of competitors and of flows already researched by the orchestrator: `build/visual_references.py`, `build/flow_references.py` (Mobbin belongs to the orchestrator; you do not have the user's Chrome). You may refine, but:

- avoid the "set to avoid": read the `brand.py` of every earlier product and do not repeat font + palette + archetype;
- measure the contrast by script; targets ≥ 44 px (≥ 48–56 px when the hand is busy or the audience is children); no emoji and no background gradient.

## Directions

<"Stop at the directions": build the 3 directions of the key screen (SKILL.md 4.5), return `directions.html` and the table of axes and wait for the choice. Or: "Follow the recommended one" (batch or user absent).>

## States, onboarding and upgrade

- Mark the state catalog per screen and draw the States page, with the worst case of the list.
- Screen 6 = active onboarding up to the activation event; screen 7 = upgrade at the limit with the 3 plans.

## Images and figures

Codex: <ok · route | missing: alternative chosen>. With Codex ok, the large figures are **generated images** (`figures-and-images.md`): landing hero, welcome, empty state, central object of the product as a hybrid figure, pitch cover and store backgrounds, 10 to 16 in total. No figure that looks like clipart. Gate `images_check.py` with 0 FAIL.

## Product laws

`build/laws.py` with the laws (approved: <list> · proposed: <list>), in `product-laws.md`. Appendix "Product laws" in the doc, in the 3 languages; the law that holds at a flow step shows up on its sticky; `LAWS.md` generated by `laws_check.py --md`.

## Single source of truth and coherence (mandatory, before the first screen)

`build/scenarios.py` with `PEOPLE`, `FACTS` and `FLOWS` (and `MATRIX` and `SENSITIVE` if there is more than one role), in `coherence.md`. The screens read from there. At each batch, `python3 scripts/coherence_check.py --ws . --project <folders> --json state/coherence.json` with 0 FAIL.

## Progress, publishing and log (mandatory)

- **Before starting**, write the section of this stage in `state/progress.md` (what goes in, Done, Missing, exact next step). Update it at each step.
- Publish in batches with `python3 scripts/batch.py <canvas> <batch>`; right after each publish, `batch.py … --mark <version>` and a line with the time in the project's `CHANGELOG.md`. Detail in `resuming-and-publishing.md`. If you are interrupted, whoever resumes starts from those files.
- **The log is yours too**: each deviation from what the skill says (script that gave a false finding, step that did not fit, tool that was missing) becomes a numbered line in `state/forja-log.md`, right then, with the excerpt of the script when that is the case. Continue the numbering that is there.

## Gates (mandatory)

- Render and **look at** the 42 slides: matrix with no "?", 8 risks visible, visual Gantt, next step with a date after today, no empty middle or clipped text.
- Doc: every page with `main.scrollHeight ≤ 948` in the 3 languages.
- Screens: `checklogic.js` passes on all of them, links and switcher correct, no overflow; `shift_check.py` (shifts), `translation_check.py` (nothing of another language, `--keep state/do_not_translate.txt`) and `laws_check.py` with 0 FAIL. Report how many artboards, passages and laws each one measured.
- Quality passes done, in this order: simplify, gridlines, worst case, anti-slop (the skill's `scripts/slop_check.py`, with no copy in `build/`, until the FAILs are zero + the 6 questions of `references/anti-slop.md` in `build/anti_slop.md`), self-review. Keep what changed.
- Anti-slop contract in `design_brief.py` before the first screen.
- Launch: 6 screenshots 1290×2796 and the storyboard; `teaser.json` in the format of `ads-video`.
- Handoff: `DESIGN.md`, `PRD.md`, `LAWS.md`, `CLAUDE.md` in `build/handoff/`. The blind evaluator (SKILL.md §9, pass 6) belongs to the orchestrator: leave the material ready with `screenshots.py <canvas>=<folder> --flows build/scenarios.py --out out/evaluation[-<canvas>]` (`blind-evaluation.md`).

## Publishing

1. `Artifact action=quickstart intent=design design_systems=false` → `type_url`.
2. Publish with `type_url`, `title` = "<Name> · <short description in the base language>" and `auto_open: "after_first_write"`. Follow the instructions of the type.
3. `project/canvas.json` with 11 pages: directions, mobile, desktop, states, pitch, pitch-en, pitch-de, doc, doc-en, doc-de and launch.
4. Publish with the `url` of the artifact, `root` = `<WS>/forja/<slug>` and keys `"project/..."` (in two calls if the type asks for `canvas.json` + `Main` first).
5. `action=list scope=files` to confirm. Do not verify visually after publishing.

## Reply (short, in English; the orchestrator answers the user in their language)

- URL of the artifact.
- Name and why.
- Art direction in 2 lines (hex, fonts, archetype, motion) and the structure direction chosen.
- What the quality passes changed and the open states.
- Paths of the handoff files and of `teaser.json`.
- 3–5 hypotheses.
- Factual corrections in relation to the idea.
- Counts per language (screens, slides, doc pages), full app (screens, flows, steps), laws (total, approved, proposed), counts measured by the gates and known problems.
- Sources (URLs).
- **1-line description of the product** for the list of apps.
