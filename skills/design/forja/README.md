# Forja (v4.0.0)

> Current version: **v4.0.0** (2026-12-07): the same skill as v3.2.0 with **everything in English**: docs, scripts, messages, flags, file names, JSON keys and data attributes. You can still talk to it in any language, and the packages come out in the languages you choose. What was renamed is in [MIGRATION-v3-to-v4](../../../docs/forja/MIGRATION-v3-to-v4.md); the Portuguese v3 stays on the `forja-v3` branch. v3.2.0 brought the 5 options in real pieces with comparison by piece, the skill's guide with the explain mode, and Forja outside Claude (Codex, Antigravity) with the package as a static site. **To understand the skill before using it: [GUIDE.md](GUIDE.md) or `guide.html`.** v2 started on 2026-11-22 and lives on the `forja-v2` branch. v1 stays frozen in [forja-v1](../forja-v1/) (commit `64941bb`), to compare or go back. Full history: [CHANGELOG](../../../docs/forja/CHANGELOG.md).

**From the idea to the product package, and from one version to the next without losing anything.** An app or micro-SaaS idea goes in (text, the link of a similar product, a PDF or a screenshot). A complete package comes out in Claude Design, ready to show to a partner, investor or client and to hand to Claude Code.

## Two modes

| | Fast (since v4.1) | Full |
|---|---|---|
| For | the first pass of an idea: see it, decide, show it | a product that goes to a client or to code |
| Languages | 1 | EN · PT · DE |
| Screens | about 15 key screens | the whole app, mobile and web |
| Flows | 2 or 3 basic ones, with lenses | every flow, with branches and states |
| Design | 3 directions | 5 options as pieces, then 3 directions |
| Doc and pitch | 1 or 2 pages and 6 slides | ~30 pages and 14 slides per language |
| Mobbin and Codex images | only if already logged in | asked for in the preflight |
| Verification | the script gates | 21 gates, 6 passes and a blind evaluation |
| Questions | 1 at most, plus the choice of direction | the single question, options, directions, laws |

Say "Forja, fast" (or pick it in the first question). "Forja, complete this" promotes the same workspace to the full package, at the same link, reusing what exists. The details are in `references/fast-mode.md`. Fast mode has not been timed on a real product yet: `scripts/timing.py` records each stage from v4.1 on, and the delivery states the time.

## What it delivers (full mode)

| Part | What it is |
|---|---|
| **Preflight and scope** | Before anything else: it checks the tools (Mobbin, Codex, Chrome, subagents) and clears the scope doubts (mobile + web, web only, mobile only) in a single question; what is missing becomes the user's choice (give access, use something else, skip). |
| **Product verdict** | Before any screen: is it worth building? ICP, activation, price and channel (skill `product`). |
| **Name** | Name tournament, with a connotation check in PT, DE and EN (skill `naming`). |
| **Research** | Market, competitors, prices and real flows (Mobbin, Appllama), always with a source. |
| **Sources and legacy** | Product with a history: every source read with proof, each old artboard with a destination, feature map as the scope, what the user approved kept and what left on purpose recorded. |
| **Single source of truth and coherence** | People, facts and example flows in a single file, before the screens, and a gate that checks the screens against it: flow continuity, aggregates that add up, role × data. |
| **Blind evaluation** | Someone who did not build it walks the flows through the screenshots (the same flows as the gate), with a ready-made request, P0 to P3, ten heuristics and a fixing order. |
| **5 design options** | 2 vivid, 2 elegant and 1 house option, from the competitors (measured with `extract-taste`, if approved) and from the earlier packages the owner praised. Each option has a **taste block** (Feels / Rules / Swaps / Avoid, with a gate) and is shown as a **sheet of real pieces** (key screen, palette, type, buttons, fields, list, card, navigation, signature moment). The picker opens on a **board** with the 5 side by side and compares **by piece**; the user chooses or mixes. |
| **Directions** | Design brief and 3 structure directions for the key screen in the chosen style, with the chosen one marked. |
| **Design system** | Artifact of the Design System type with tokens, components, state matrix and audit, installed in the canvas. |
| **Screens** | 9 mobile screens (390) and 9 desktop ones (1440) with motion. The roles are fixed: active onboarding, upgrade at the limit and so on. |
| **States** | Catalog per screen (empty, loading, error, offline, no permission, worst case) on its own page. |
| **Full app and flows** | Every v1 screen from the PRD and one page per flow, step by step, with branches and states, as in a Figma file. |
| **Documentation** | Paginated A4 in 6 sections: Vision Board, PRD, User Flows, User Stories, ARD and Timeline. |
| **Pitch** | 14 slides 1920×1080, with a script per audience and a mandatory gate. |
| **Launch** | App Store screenshots and the script of the video teaser. The finished video is optional and only on request: narrated ad (`ads-video`) or product film (`filming-software`). |
| **Product laws** | Each business rule becomes a law about the whole domain, with authority in the PRD, an independent model and the defect to catch; `LAWS.md` is the input of TanStack Oracles in the coding agent. |
| **Handoff** | `DESIGN.md` (with the taste block), `PRD.md`, `LAWS.md` and `CLAUDE.md` (with "Proving it works": Oracles, e2e and Emil's polish sequence; the link and the use of `component-canvas`; optional `taste/<product>/`), plus the copy `AGENTS.md` for other coding agents. |
| **Navigable prototype** | At the end and only if asked: an HTML faithful to the screens, with the logic of each artboard, links between screens and the navigation check. |
| **Guide and explain mode** | `GUIDE.md` and `guide.html`, generated from the data: the seven stages with what each one does, asks, delivers and proves, the diagram of the stages and that of the proof cycle, the third-party skills and the scripts. "Forja, explain" shows the path without building; "explained mode" opens each stage with three lines. |
| **Outside Claude** | In Codex, Antigravity (Gemini), Claude Code and others, the same artboards come out as a static site (`scripts/site.py`), with the tool swaps in `references/outside-claude.md`. |
| **Languages** | Everything in **EN · PT · DE** by default (the user chooses), with a language switcher on every screen, slide and page. |
| **Adjustments and versions** | An adjustment edits the same package, at the same link, with no new version and with before → after parity. A new version (V3, V4…) only on explicit request: inventory and parity with 1:1 comparison of the screenshots, organized artifacts with an index, screenshots with a stable id and a deck generated from them. |

Each product has its **own art direction**: style and color chosen among 5 options, without repeating earlier products. The default visual base is native minimal with glass. Forja has been used on more than 30 products.

## How it runs

0. **Preflight**: tools and scope in a single question.
1. **Overview before building**, with the corrections the research brought. If the user asks, the session stops here until the "ok".
2. **One subagent per product**. In a batch, Forja does the first one, waits for approval and only then replicates.
3. **Local gates before publishing**: everything is measured in Chromium. Nothing is verified after it is published.
3b. **Progress and resuming**: the section of each stage in `state/progress.md` before starting, publishing in small batches with `batch.py` and `state/published.json` at each one; a session crash resumes from the disk.
3c. **What holds for the whole product comes first**: research, references, laws and single source of truth before the first canvas of screens (`delivery_check.py --phase start`).
4. **Update at the same link** for an adjustment, pivot or new feature, with no new version. A **new version** only on explicit request: it opens new artifacts, and the old versions stay frozen.
4b. **Navigable prototype** last, only if the user asks.
5. **Delivery** with the list of all the links, grouped by version.

## Structure

```
forja/
├── SKILL.md                         # what comes out and the rules (content, canvas, art direction, screens, doc, pitch, languages, verification, delivery)
├── GUIDE.md / guide.html            # generated guide to the seven stages (scripts/guide.py)
├── references/
│   ├── preflight-and-scope.md       # tools (Mobbin, Codex…) and scope in a single question, before anything else
│   ├── design-options.md            # 5 design options (2 vivid, 2 elegant, 1 house) from the competitors
│   ├── option-pieces.md             # the options as sheets of real pieces, the template and the gate
│   ├── product-laws.md              # laws that prove each feature works; LAWS.md for TanStack Oracles
│   ├── craft-glossary.md            # how to use the glossary in states, flows, laws and handoff
│   ├── glossary/                    # copy of the software-craft-glossary (MIT)
│   ├── figures-and-images.md        # Codex by default, hybrid figure, minimum quality standard, mandatory surfaces
│   ├── navigable-prototype.md       # navigable HTML prototype, last step, only if asked
│   ├── sources-and-legacy.md        # inventory of sources, destination of each old artboard, feature map, keepers × left out
│   ├── coherence.md                 # the single source of truth (scenarios.py), what each artboard declares and the coherence gate
│   ├── blind-evaluation.md          # ready-made requests (screens; doc and pitch), P0 to P3, ten heuristics, fixing rule
│   ├── resuming-and-publishing.md   # the four records, batch.py, resuming after a crash, fixing a published artboard
│   ├── fast-mode.md                 # fast mode: what comes out, how it runs, gates, what it leaves out, promoting to full
│   ├── workflow.md                  # how the session goes: idea → overview → subagent → gates → delivery
│   ├── new-product-brief.md         # prompt template for the subagent that builds a product
│   ├── updating-a-product.md        # adjustment, pivot, links/references, language retrofit (same link)
│   ├── versions-and-parity.md       # new version (V3, V4…) without losing screens, organized artifacts, screenshots, deck, diagrams
│   ├── build-and-publishing.md      # local engine, counts, build order, publishing, lessons learned
│   ├── base-style.md                # default visual base: native minimal with glass, legibility, components, what varies
│   ├── design-system.md             # craft-system: foundations, rules, components with a state matrix, audit
│   ├── states-and-quality.md        # state catalog, worst case, mobile-native, choreography, gridlines, self-review
│   ├── flows.md                     # inventory of the app, page per flow, research on Mobbin/Appllama
│   ├── ui-patterns.md               # ruler, charts, queue board, AI states, roles, settings, AI page
│   ├── anti-slop.md                 # design contract, Impeccable catalog, counts and the 6 questions
│   ├── showcase-stageshow.md        # framing of UI for pitch, landing, bento, store and teaser
│   ├── codex-images.md              # images generated with the user's Codex CLI
│   ├── launch-and-handoff.md        # store screenshots, teaser storyboard, DESIGN.md/PRD.md/LAWS.md/CLAUDE.md
│   ├── outside-claude.md            # Codex, Antigravity, Gemini CLI, Claude Code: install, tool swaps, package as a site
│   ├── guide.json / third-party.json  # data of the guide and registry of the outside sources
├── scripts/                         # see the table below
└── tests/                           # fixtures (test products with planted defects) and run.py (90 tests)
```

## Scripts

The gates exit with code 1 when there is a failure, and with code 2 and `FONTS` lines when they cannot measure with the product's fonts. The delivery only goes out with all of them at zero. Always run the scripts of this folder; a copy in `build/` goes stale. The first sentence of each script's header is also in [GUIDE.md](GUIDE.md), generated.

| Script | What it does |
|---|---|
| `preflight.py` | What the build machine has (Python, Chromium, Node, git, network, Codex) and what the agent saw (Mobbin, remote Codex, subagents), in `state/preflight.json`. |
| `sources_check.py` | Gate: every source read with proof, each old artboard with a destination, each feature with a screen and a flow, keepers in the package, `left-out.json` with reasons; `--surface` for the stage of one canvas. |
| `delivery_check.py` | Workflow gate: each step left its file; complete landing, sample with a single story, doc and pitch filled, artboard above 8,000 px, backstage sentence on the screen; `--phase start` and `--phase final`. |
| `coherence_check.py` | Coherence gate across screens against `build/scenarios.py`: flow continuity, value and date outside the person's facts, installment × total, percent × base, weekday, counters and sums, indiscreet notice, role × data; it loads the product rules from `build/gates/coherence_rules.py`. |
| `batch.py` | Publishing in batches: it assembles each batch with a `canvas.json` that only points to what has already gone up, writes `state/published.json` (version and sha per file), and checks the disk against what was published and against the previous copy. |
| `timing.py` | How long each stage took and how long the run waited for the user: `start <stage>`, `wait <what>`, `end`, `report --md`; writes `state/timing.json`. The delivery states the time. |
| `fetch_fonts.py` | Downloads the fonts from Google Fonts as woff2 and generates a `local.css`, to measure and shoot without network. |
| `preview.py` | Minimal renderer of `.dc.html`: it fills holes (escaped, as in the runtime), `sc-for` and `sc-if`, and measures in Playwright, with the fonts checked on each artboard. |
| `verify_pages.py` | Overflow of the fixed-size pages (A4 doc and pitch), with screenshots. |
| `checklogic.js` | Runs each `class Component` in Node: JSON of `data-props`, holes of the template against `renderVals()` and every handler. |
| `check_links.py` | Links between files, language switcher (any set, `--langs`), `<html lang>`, loose `{{` and leftovers of the wrong language; reserved prefixes and `data-single-language`. |
| `contrast.py` | WCAG contrast of the color pairs declared in `brand.py`. |
| `i18n.py` | `T(pt, en, de)`, file names per language and formats for number, date and currency. |
| `i18n_check.py` | Gate: `T()` at the top of the module freezes the language (EN/DE came out in PT). |
| `holes_check.py` | Gate: a hole with HTML in the value (an icon `<svg>`) shows up as code on the screen. |
| `overlap_check.py` | Gate: text over text, control over text, absolute element with a list covering the screen, mockup frame over text. |
| `bars_check.py` | Gate: content behind the tab bar, dock, composer, fixed CTA or home indicator, and an element cut by the fold or by the side. |
| `trunc_check.py` | Gate: text clipped by width, by ellipsis or by the crop of a card, pill or node. |
| `shift_check.py` | Gate: layout shift on load (CLS) and after each tap (control that changes size or moves, content above that moves). Base: Emil's `fix-layout-shift`. |
| `translation_check.py` | Gate: a passage of another language in the EN · PT · DE versions. |
| `laws_check.py` | Gate of the product laws (law that is an example, rule without a law, authority, fields) and generator of `LAWS.md`. |
| `images_check.py` | Gate: landing, welcome, empty state, pitch cover and store with a generated image (`/_blob/`) when Codex was ok in the preflight; no local path; no body drawn in SVG; figure inventory. |
| `parity_check.py` | Gate between versions: each old artboard has a destination (kept, equivalent, discontinued with a reason…), zero "missing"; `--compared` for the 1:1 comparison. |
| `taste_check.py` | Gate of the taste block (Feels / Rules / Swaps / Avoid): rules with numbers, one line each, proportion instead of coordinates, options that differ. |
| `pieces_check.py` | Gate of the option sheets: mandatory pieces, same set and order in the 5, real controls, states, no generic text. |
| `options_template.py` | Template of the 5 option sheets (fictional product), to copy to `build/options/pieces.py`. |
| `picker.py` | Joins N variants (5 options, 3 directions) into one HTML with the board, the comparison by piece and the switch pill. |
| `screenshots.py` | 2x screenshots of every artboard with a stable id in `index.json`, a long version of the screens that scroll, and `--flows build/scenarios.py` for the blind-evaluation material. |
| `deck_check.py` | Gate of the deck (Slides type): safe area, `object-fit: cover` that crops the screen, clipped image, overlapping phones. It writes one PNG per slide. |
| `slop_check.py` | Anti-slop pass: objective counts of gradient, shadow, card inside a card, dashes, eyebrow, italics in the title, numbered sections, arrow in a link; `--base-css` warns about a screen class that repeats a kit name. |
| `forja_runtime.js` | Minimal runtime of the artboards outside the canvas (holes, `sc-for`, `sc-if`, events, `setState`, `<dc-import>`, links). Base of the prototype and of `shift_check`. |
| `prototype.py` | Navigable prototype in a single HTML and the navigation check (broken links, errors on tap, unreachable screens). |
| `site.py` | The package as a static site (outside Claude): index, one viewer per canvas, options, handoff and guide. |
| `guide.py` | Generates `GUIDE.md` and `guide.html` from `references/guide.json`, `third-party.json` and the script headers. |
| `third_party_check.py` | For whoever maintains the skill: says which outside source moved since the checked commit. |
| `gen_images.py` | Generates the images of the package with the user's Codex CLI. |
| `_common.py` | Base of the per-artboard gates: preview, local fonts (checked), `/_blob/<id>` swapped for the local file. |

Requirements: Python 3.11+, Playwright with Chromium and Node 18+ (for `checklogic.js` and for the hole context of the gates).

## Quick use

```sh
python3 scripts/fetch_fonts.py "family=Space+Grotesk:wght@400..700&family=Martian+Mono:wght@400..600" build/fonts
node scripts/checklogic.js project build/logic_tests.js
python3 scripts/check_links.py project --screen-base de --doc-pages build/doc_pages.json
cd build && python3 ../scripts/verify_pages.py ../project "Pitch-*" all && cd ..
python3 scripts/contrast.py build
FORJA_FONTS=build/fonts python3 scripts/overlap_check.py project/*.dc.html
python3 scripts/bars_check.py project --fonts build/fonts --blobs build/blobmap.json
python3 scripts/trunc_check.py project --fonts build/fonts
python3 scripts/shift_check.py project --fonts build/fonts
python3 scripts/coherence_check.py --ws . --project project --json state/coherence.json
python3 scripts/translation_check.py project --screen-base de --doc-base de --keep state/do_not_translate.txt
python3 scripts/laws_check.py build/laws.py --ids state/ids.json --md build/handoff/LAWS.md --lang de --product "Name"

# workflow gate: before the screens, before publishing, before the delivery message
python3 scripts/delivery_check.py --ws . --phase start
python3 scripts/delivery_check.py --ws . --project project --render
python3 scripts/delivery_check.py --ws . --project project --phase final

# publishing in batches and the blind-evaluation material
python3 scripts/batch.py app l1 --n 15            # after publishing: batch.py app l1 --mark <version>
python3 scripts/batch.py --status
python3 scripts/screenshots.py app=app/project --flows build/scenarios.py --out out/evaluation-app --fonts build/fonts

# before anything else, and at the end (only if asked)
python3 scripts/preflight.py --out state/preflight.json --agent mobbin=ok codex=missing
python3 scripts/prototype.py app/project --out out/prototype.html --lang de --check --clicks

# tests of the scripts
python3 tests/run.py

# new version of a package
python3 scripts/parity_check.py --old ../v3/app/project --new app/project --map state/parity.json
python3 scripts/screenshots.py app=app/project panel=panel/project --out screenshots --fonts build/fonts
python3 scripts/deck_check.py deck --blobs deck/blobs_local.json --shots /tmp/deck
```

## Installing

- **Claude (claude.ai)**: the copy of the skill saved in the account is the loader in `docs/forja/account-skill/SKILL.md`, which clones the `forja-v4` branch and follows the full `SKILL.md`.
- **Claude Code, Codex, Antigravity, Gemini CLI**: clone the branch and link the folder into the agent's skills folder (`references/outside-claude.md` §1). Without the Design types, the package comes out as a static site.

```sh
git clone --depth 1 --branch forja-v4 https://github.com/CarlosZiegler/zietec-skills ~/zietec-skills
mkdir -p ~/.claude/skills && ln -s ~/zietec-skills/skills/design/forja ~/.claude/skills/forja
```

## v1 × v2+: what changed

| | v1 (2026-10-20, frozen) | v2 (2026-11-22) → v4 |
|---|---|---|
| **Before the screens** | Research and screens | Product verdict, name, research, brief, **5 design options** and **3 directions** for the key screen |
| **Visuals** | Art direction per product, free | Native minimal base with glass, its own primary, taste block and anti-slop contract |
| **Design system** | Implicit in the CSS | Design System artifact with tokens, components, state matrix and audit |
| **Screens** | 9 mobile + 9 desktop | The same 9 + 9, with active onboarding and upgrade at the limit, **States page**, worst case, **full app and flows** step by step |
| **Doc and pitch** | 6 A4 sections and 14 slides | The same, plus activation, channel, first 10 paying customers, roles, settings in 3 levels and AI page |
| **After the pitch** | — | **Launch** (store and teaser) and **handoff** (`DESIGN.md`, `PRD.md`, `LAWS.md`, `CLAUDE.md`) |
| **Verification** | Overflow, logic, links, contrast | That and more: simplify, gridlines, worst case, anti-slop, holes, frozen language, overlap, bars and fold, truncation, shifts, coherence, parity, deck, blind evaluation |
| **Scripts** | 7 | 36, with 90 tests |
| **Versions** | Update at the same link | That and more: **new version without losing content** (parity), organized artifacts with an index, screenshots with a stable id, deck from the screenshots, measured diagrams |
| **Images** | Generated in the flow | The user's Codex CLI, as `/_blob/` assets; a real person only in a frame |

Summary by version:
- **2.1–2.4**: images with Codex, anti-slop pass, native visual base with glass.
- **2.5–2.6**: full app and flows, design system with craft.
- **2.7–2.9**: UI constancy, reference libraries, roles, settings and AI page.
- **2.10–2.12**: its own color per product, Stageshow, Impeccable, Solid Glass.
- **2.13–2.14**: gates for holes, language and overlap.
- **2.15**: versions, parity, bars and fold, truncation, screenshots and deck.
- **2.15.3**: preflight and scope, 5 design options, adjustment with no new version, product laws (TanStack Oracles), craft glossary, layout shifts, translation, rules from Contra's benchmark, blind evaluator, progress and resuming, navigable prototype at the end, tests of the gates.
- **2.16**: sources and legacy with proof of reading, workflow gate, figures with no drawn person, process log, single source of truth before the screens.
- **2.17**: fonts checked in the layout gates, coherence across screens as a gate, templates of the blind evaluation, resuming and publishing in batches with a record, order in a package with several canvases.
- **3.1**: taste block with a gate, board of the 5 options, 1:1 comparison in the parity, product film as an option, registry of third-party sources.
- **3.2**: options in real pieces with comparison by piece, the guide and the explain mode, Forja outside Claude as a static site.
- **4.0**: everything in English (docs, scripts, flags, file names, data).

## Going back to v1

- **In the chat**: say "use Forja v1". The `forja-v1` skill exists next to `forja`.
- **In the repository**: `git checkout 64941bb -- skills/design/forja`.
- **Via skills.sh**: `npx skills@latest add CarlosZiegler/zietec-skills --skill forja-v1`.

## Environment requirements

- **Artifact** tool with the **Design**, **Design System** and **Slides** types (without them: `references/outside-claude.md`).
- Agent tool, to delegate each product to a subagent. It is recommended, but it can run without.
- WebSearch/WebFetch for the research. Optional: the user's Chrome (Mobbin) and the Codex CLI (images). The preflight checks both and asks what to do if they are missing.

[Têmpera](../tempera/) starts from Forja and adds an evidence record, traceability and flow replication. The two exist side by side to compare.
