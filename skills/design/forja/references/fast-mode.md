# Fast mode: the first pass of an idea

Since v4.1. The full package treats every idea as a product that goes to a client: the whole app in three languages, every flow, 21 gates and a blind evaluation. Most ideas need less than that the first time: enough to see the product, decide whether it is worth going on and show it to someone. Fast mode is that first pass, and the same workspace becomes a full package later, without redoing what exists (§6).

**When to use it.** The user says "Forja, fast", "fast mode", "quick version", "just a first version", "do not spend long on this" (in any language), or picks it in the single question of section 0.0. For a brand-new idea in one or two sentences, with no client, no meeting and no history, fast is the **recommended option** in that question. A product with a history (`references/sources-and-legacy.md`), an adjustment to a published package and a request for a new version never run in fast mode.

**With nobody to answer** the mode stays full, as before v4.1, unless the request said fast.

## 1. What comes out

| Part | Fast | Full |
|---|---|---|
| Languages | **1**: the base language of the interface; no switcher (`data-one-language` on the root) | EN · PT · DE |
| Screens | **about 15** (12 to 18) key screens of the app on the main surface: mobile at 390 px by default; desktop at 1440 px when the product is web only | every v1 screen, mobile and web |
| Flows | **2 or 3 basic flows**: the main path of the core job, of the entry and of the payment or upgrade, one page per flow with the steps that already exist as screens; no branches page, no alternatives | every flow, with branches and states |
| Lenses | **yes**: `lenses.py` on each epic, gathered in `build/lenses.md`; the decisions go into the flow notes and the short PRD | yes |
| Design | **3 directions** of the key screen, with the picker and one stop for the choice; the identity (primary, type, radius) is decided by Forja from the 3 competitors and `docs/forja/used-palettes.md`, said in the overview | 5 options as pieces, then 3 directions |
| States | the states the lenses ask for, on the screens where they happen (empty first use, loading, error, pending); no States page | catalog per screen and worst case |
| Doc | **1 or 2 A4 pages**: vision board and short PRD (problem, who, the 5 to 8 requirements of v1, lenses decisions, what is a hypothesis, open questions) | 6 sections, ~30 pages per language |
| Pitch | **6 slides**: problem, solution with the key screen, how it works (3 screens), who pays and how much, why now and why us, the ask | 14 slides per language |
| Research | product verdict and name in quick mode; **3 competitors** with URL in `build/visual_references.py`; **Mobbin only if it is already logged in**: 1 or 2 real flows for the core job | full research, check by another agent, 3 to 5 flows per flow |
| Images | **Codex only if it is already logged in**: the hero of the pitch cover and up to 3 more; otherwise SVG at the minimum standard, said at delivery | 10 to 16 generated images |
| Verification | the script gates of §4; no blind evaluation, no simplify or gridlines pass | 21 gates, 6 passes, blind evaluation |
| Questions | **at most one** at the start, plus the stop at the 3 directions | the single question, 5 options, 3 directions, laws |

Size check: a fast package has **30 to 45 artboards**. `delivery_check.py` warns past 20 screens or 60 artboards: that is a full package without its gates, and the answer is to promote it (§6), not to keep adding.

## 2. What to read

Reading the whole skill is part of why a full run is slow (about 350 KB of text). In fast mode read only this, about a third of it:

- `SKILL.md`: from the top to the table of references, then sections 0.0 to 0.2 (tools, product, name), 1 (research), "Feature lenses" in section 2, 3 (canvas), 4.1, 4.3, 4.4 and 4.5 (identity, minimum quality, motion, the 3 directions), 5 up to the standard set (screens), "Pitch gate" in section 7 and the list of gates in section 9. Skip 4.2, 4.6 unless Codex is logged in, 6, 8, 10 and 12.
- `references/base-style.md` (the visual base) and `references/build-and-publishing.md` (the local engine and publishing).
- `references/resuming-and-publishing.md` only if the session drops; `references/codex-images.md` only if Codex is logged in; `references/flows.md` §1 for the page of a flow.

Everything else in `references/` belongs to full mode and is read when the package is promoted.

## 3. How it runs

Record the mode first: `state/mode.json` with `{"mode": "fast", "since": "<date>"}`. `delivery_check.py` and `timing.py` read it.

1. **Prepare** (`timing.py start prepare`). `preflight.py` as usual, but **nothing is asked about a missing tool**: fast mode uses what is connected and logged in, and says at delivery what it did not use. No Codex device-code login, no request to log in to Mobbin. The single question only goes out if the idea, the market or the surface cannot be read from the request; with the mode in it when the request did not say.
2. **Product and research** (`start research`). `product` and `naming` in quick mode; 3 competitors; Mobbin if logged in. A short overview goes to the user (`SendUserMessage`) and the build goes on without waiting.
3. **Lenses and content** (`start content`). The short PRD as Python data, `lenses.py` per epic into `build/lenses.md`, the list of the ~15 screens and of the 2 or 3 flows.
4. **Directions** (`start directions`, then `wait directions` while the picker is with the user). Tokens from `ui-craft`'s `tokens.py`, 3 directions of the key screen, `picker.py`. With nobody to answer in 2 minutes of a live session, or in a session with nobody there: the recommended direction, said at delivery.
5. **Screens and flows** (`start screens`). One subagent or the orchestrator itself; one story for all the screens (`data-scenario` on each), published in batches with `batch.py`.
6. **Doc and pitch** (`start documents`).
7. **Gates and delivery** (`start gates`, `start delivery`, `end`).

`state/forja-log.md` and `state/progress.md` are kept as in full mode: a session that drops resumes from them.

## 4. Gates of fast mode

All of them are scripts and take seconds on 40 artboards:

- `holes_check.py`, `checklogic.js`, `check_links.py project --langs <the one language>`, `contrast.py`;
- `overlap_check.py`, `bars_check.py`, `trunc_check.py` (with `--fonts`);
- `slop_check.py` (0 FAIL; the WARNs kept, with the reason);
- `deck_check.py` on the 6 slides;
- `ui-craft`'s `audit.py` on the key screen, mobile and dark;
- `delivery_check.py --ws . --phase start`, then `--project project`, then `--phase final` (it reads the mode from `state/mode.json`).

"0 FAIL" only counts if it measured something, as in full mode.

## 5. What fast mode leaves out (say it at delivery)

The delivery message lists this, in the user's language, so nobody takes a fast package for a full one:

- the other languages; the screens beyond the ~15 and the second surface;
- the full flows with branches and states, and the States page;
- the 5 design options as pieces and the taste block;
- the product laws, the single source of truth with the coherence gate, and the blind evaluation;
- the full doc (flows, stories, ARD, timeline) and the 14-slide pitch;
- the Design System artifact, the Launch page and the handoff files for code;
- images, when Codex was not logged in; Mobbin, when it was not logged in.

Nothing here is a defect of the package: it is what "promote to full" adds.

## 6. Promoting to full

"Forja, complete this", "now the full package", "take it to full" (in any language): **same workspace, same canvas, same link**; no new version.

1. `timing.py start promote`; change `state/mode.json` to `{"mode": "full", "promoted_from": "fast", "since": "<date>"}`.
2. Now the preflight asks what fast mode did not: the missing tools (give access, use something else, skip), the languages and the surfaces.
3. What stays as it is: the research, the brief, the chosen direction and its tokens, the ~15 screens (they become the first screens of the app inventory), the lenses.
4. What the direction replaces: the 5 options are waived, because the choice was already made: `state/pieces.json` with `{"waived": "promoted from fast: direction <name> chosen on <date>"}` and the taste block of the chosen identity in `build/taste.md`.
5. Everything else is built as in full mode, in this order: single source of truth (`build/scenarios.py`, from the story the screens already tell), product laws, the rest of the app and the flows, States, the full doc and pitch, the other languages, Design System, Launch, handoff; then all the gates and the blind evaluation.
6. `delivery_check.py --phase start` has to pass before the first new screen: it now checks the full list.

## 7. Delivery in fast mode

Short, in the user's language:

- the product verdict in 1 line and the name;
- what is on the canvas (how many screens, which flows) and where to press Play;
- the direction chosen or assumed, and the identity in 1 line;
- **that this is a fast package and what it left out** (§5), with what was not used because it was not connected;
- **the time**: `python3 scripts/timing.py --ws . report --md` (work, waiting for the user and total, per stage);
- what is a hypothesis and the open questions;
- **the offer**: "say “complete this” and it becomes the full package at the same link";
- Sources, and where the build was saved.

Record in `state/delivery.json`: `mode_stated`, `time_stated`, `promote_offer`, `sources_listed`, `saved_at`. Fast mode sends no handoff files and does not ask about the navigable prototype.
