# Updating a package already published

It holds for adjustments to the idea, pivots, new features, fixes, new links and references, and language retrofit. The golden rule is **same artifact, same link**: the user has already shared or saved the URL.

## 0b. An adjustment does not create a new version (since v2.15.3)

The user's request: "adjustments do not create a new version of the product". In a real product, each round of change became a version (5 versions in 10 days, 21 canvases, 4 design systems) and screens were lost along the way. Now:

- **Every change request edits what exists**: adjustment, fix, new feature, pivot, new reference, change of color. Same artifacts, same link, `publish_files` in patch mode. The version history of the artifact itself keeps the before.
- **No "V2", "V3", "v1.1" in the title** or in new artifacts because of an adjustment. A new feature comes in as a "<Feature> (to approve)" page on the same canvas (`flows.md` §5) and then becomes part of the normal pages.
- **No screen is lost**: before touching anything, copy `project/` to `state/before-<date>/` and, afterward, run `python3 scripts/parity_check.py --old state/before-<date> --new project --map state/parity-<date>.json` with 0 problems (the status table is in `versions-and-parity.md` §3). A screen removed only with "discontinued" and the reason given by the user. **A screen that stayed is also checked** (since v3.1): each artboard touched in the adjustment is compared 1:1 with the screenshot from before, in the order of `versions-and-parity.md` §3, and every difference has an owner (requested, improvement or loss fixed); run the gate with `--compared`.
- **A new version only on explicit request** ("make a V3", "new version", "freeze this one and start another"). Even so, confirm once with AskUserQuestion: **Adjust at the same link (recommended)** or **New version** (new artifacts, the current ones frozen). Only then follow `versions-and-parity.md`.
- **Large round** (many screens changing): say beforehand, in one line, what will change and what stays ("12 screens and 2 flows change; the rest stays the same"). It is the "budget" of the round, and the delivery is checked against it.

## 0. Always before changing

1. `Artifact action=list scope=files url=<URL>` and `action=read path=project/canvas.json`. Start from **that** version.
2. Compare the sizes of the published `.dc.html` files with the local ones. If the user edited a file, preserve the edit (apply it in the generator or do not regenerate that file) and say so in the reply.
3. The editor re-saves `canvas.json`: it reorders keys, puts `w: 240` on the titles and removes `fill`. That is not an edit by the user.
4. If the local build no longer exists (new session), download the published files and edit the `.dc.html` files carefully, or rebuild the generator from them.
5. Make a backup copy of `build/` and `project/` before starting.

## 0c. A product that already exists in code (e.g. Vilonio)

When the package is for a product that already has code live, Forja's screens have to start from what exists, not from an imagined app:
- Read the `DESIGN.md` of the repository, if there is one. If there is not, the `create-design-md` skill (ibelick/skills, MIT) rebuilds one from the repository or from the public site. The tokens it records become the starting point of `brand.py`; in that case, the 5 options are variations on the existing brand, unless the user asks for a redesign.
- To list what is broken before redesigning, `improve-ui` (same author) audits a surface against its own design and only accepts findings with contract, runtime path and fix proven. The findings come in as requests in the Feature map, with the origin "audit".
- Both only run with the user's ok, in their repository; neither touches production code.

## 1. Adjustment to the idea + "reference the links I sent you"

Real example: the user sent a competitor (site) and their own old repository.

- Read both (WebFetch; private repository → `gh api` or the user's browser).
- Answer first in the chat with a comparison (table) and a positioning recommendation.
- In the package, when they ask:
  - **Vision Board**: keep the matrix and the real competitor; add a block "Neighbors, not competitors" when the product mentioned is complementary.
  - **PRD**: a new fact in the context (with a source); adjust an existing risk (keep 8).
  - **ARD**: align the stack with what already exists (e.g. the repository becomes the technical base) and add an ADR ("Start from X instead of starting from zero"). Update asserts and texts that cite counts ("Seven decisions" → "Eight").
  - **Timeline**: sprint 1 now "inherits X"; slack marked as a hypothesis, with no invented number.
  - **New final section "References and links"** (PT "Referências e links", DE "Referenzen und Links"), with an entry in the table of contents: the user's links highlighted, with 1 line of description each, then the sources already cited. Use `<a href>` with the URL visible (for printing) and never invent a URL; a source without a URL in the build is cited by name.
  - **Pitch**: the competition slide and the plan slide get the new block; the risks slide stays aligned with the PRD.
- New translations in the 3 languages. In translation tables keyed by a hash of the base-language text, every new or changed base text needs an entry in each other language.

## 2. Pivot ("no, what I wanted was…")

Real example: a B2B 3D manual (for brands) became B2C ("the user photographs the manual and the AI creates the guide").

- Confirm in the chat, in 1–3 lines, the new understanding and the cautions that come into the product (e.g. private guide because of copyright; honest 3D with a confidence level and the original photo when the AI is not sure).
- **Resume the same subagent** (`SendMessage`), because it has the build. Keep the art direction if it still fits.
- Redo research, business model, screens (swap the ones that no longer fit), doc and pitch in the 3 languages.
- Remove the files that are no longer used with `null` in the publish.
- Update the title of the artifact if the publish allows it; otherwise, tell the user they can rename it from the menu.
- Repeat **all** the gates, including looking at the 42 slides.

## 3. Language retrofit (old package in only 1 language)

The mechanism is **static variants**: each artboard has its own state, so the switcher is a set of links, not a toggle.

- **Names**: the base language keeps the current names (do not rename). The other languages carry a suffix before `.dc.html`: `Main-EN`, `M-Today-DE`, `Pitch-EN-01`, `Doc-DE-01`. The page count of the doc may differ per language.
- **Switcher**: a single component, in the order EN · PT · DE. The current language is `<span aria-current="true">`; the others are `<a href hreflang lang title="English|Português|Deutsch">`, inside `<nav aria-label="Language · Idioma · Sprache">`. Height of 32–36 px.
- **Position**: landing in the nav; app in the top bar or on a row above the large title; desktop at the top of the main; pitch in the top frame; doc in the header, compact, leading to the **start of the same section** in the other language.
- **Translation**: PT-BR with "você"; natural EN with American spelling; DE with "Sie" for B2B and "du" for consumers. Legal terms stay in the original, explained at the 1st occurrence. Use numbers, dates and currency in the format of the language, but the currency stays that of the market. Keep personas, numbers and counts equal. `[TBD]` becomes `[A DEFINIR]` and `[offen]`.
- **Canvas**:
  - `mobile` with 3 rows, one per language, with a `title1` above each row;
  - `desktop` with 3 stacked blocks (gap ≥ 600 px);
  - `pitch`/`pitch-en`/`pitch-de` and `doc`/`doc-en`/`doc-de`, for Export PDF to generate one PDF per language;
  - `is_interactive: true` on every artboard with the switcher.
- **Pitch**: the phones of the product slide show the screens in the language of the pitch, with no `href` inside.
- **Extra verification**:
  - links: every `href="*.dc.html"` exists, and the switcher points to the right equivalent;
  - language: leftovers of the wrong language in each set (`scripts/check_links.py`);
  - German ~30% longer: look at the DE screens.

## 4. Publishing an update

- One call with `url` = the same one, `root` = the parent folder of `project/` and `files` with only the new or regenerated files + `canvas.json`. Orphans leave with `null`. No `icon`. Never `force`.
- If there is a conflict, the answer brings the current version: merge `canvas.json` and publish again.
- Then, `action=list scope=files`.
- Reply: what changed per section, the counts (before → now), where the new links are and the known problems. Update the product's line in the list of all the apps.
