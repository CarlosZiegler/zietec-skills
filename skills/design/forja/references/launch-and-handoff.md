# Launch and handoff

Detail of section 10 of `SKILL.md`. It runs after the gates, when the package is already verified.

## 1. Launch page

### App Store screenshots

- 6 artboards of **1290×2796** (iPhone 6.7"/6.9"), `L-01` to `L-06`, in the base language.
- Each one: benefit title on top (at most 2 lines, 80–96 px), the real screen inside an iPhone frame drawn in CSS (outer radius, island, layered shadow), background in the product's art direction.
- Use the real inner HTML of the mobile screen, as in the pitch phones: without `sc-if`, `onClick`, `id`, `for` and `href`.
- Story in order: 1 aha, 2 proof, 3 differentiator, 4 retention, 5 channel/collaboration, 6 price or trust.
- Titles talk about the result, not the feature: "Ready for the audit in 30 minutes", not "Automatic reports".
- No real personal data; fictional `.example` brands.

### Photo of the product on a device (optional)

For the pitch cover, the landing hero and the first store screenshot, a **realiztic photo** of the app on a device (laptop, monitor, tablet, phone), with depth of field, ambient light and a film finish, does more than the CSS frame. The base is the `photographing-software` skill (ibelick/skills, MIT), and the geometry of the devices comes from `device-frames` (same author):
- the capture of the screen is done at the real viewport of the device, at 2×, emulating the device (not just resizing the window);
- the device and the room are rendered in 3D (three.js in a headless browser), and the blur is done by depth;
- the hardware is unbranded and does not imply a partnership.
Only with the user's ok to install three.js in the workspace; without a 3D renderer, the CSS frame stays, and no fake blur over a flat mockup. The result is an image: it goes up as an asset (`/_blob/<id>`), like the Codex ones, and goes into `prompts.json`/`img_blobs.json` with `alt` in the 3 languages.

### Teaser storyboard

- One artboard `L-07` with 6–8 scenes in a grid. Each scene: thumbnail of the screen, narration line (up to 12 words), duration and the action on the screen.
- Total of 15–30 s, 9:16 format, first scene with the hook within 2 s, last one with name + CTA.
- Also write the script as `teaser.json` in the configuration format of the `ads-video` skill (scenes, texts, durations, screens). Generating the video is a separate step, only at the user's request.

### Product video (optional, only on request): ad or film

The storyboard and `teaser.json` always come out. The finished video is another step, and there are two ways to make it; ask which when the user asks for "the video":

| | `ads-video` (zietec-skills) | `filming-software` (ibelick/skills, MIT) |
|---|---|---|
| What comes out | short ad with narration, music and effects | **product film**: the app "filmed" on a real screen through a lens, with camera moves and hard cuts, with no narration |
| Good for | social media ad, 15–30 s, 9:16 | launch video, feature trailer, loop of the landing hero, pitch cover |
| Starts from | `teaser.json` | the same scenes of `L-07` as a shot list, with the real screens of the package |
| Default output | MP4 9:16 | MP4 1920 × 1080 at 30 fps (1080 × 1920 for social; 24 fps for a cinema feel) |

For the film:

- **Preflight**: `ffmpeg_x264` and `chromium` have to be `ok` in `preflight.json`. Without them, the storyboard stays and the delivery says the film was not generated and why.
- **It is third-party code**: only with the user's ok, installed from the official repository (`npx skills add ibelick/skills --skill filming-software`). Without the ok, do not install it or rewrite the skill from memory.
- **The screens are those of the package**: each shot films a real artboard (or the navigable prototype, if it exists), with the text and the data of the single source of truth (`build/scenarios.py`). No screen is redrawn for the film.
- **Unbranded hardware**, as in the photo of the product, and no real person.
- **A short film before the long one**: 3 shots, 6–8 s, at 1280 × 720, for the user to approve rhythm and framing. The final render comes after the ok.
- The result is a file: sent with SendUserFile, with the path in `state/delivery.json`. On the canvas only one frame of the film goes in as an image (asset), with `alt` in the 3 languages.

## 2. Handoff files

Generate them in `build/handoff/` (`DESIGN.md`, `PRD.md`, `LAWS.md`, `LENSES.md`, `CLAUDE.md`) and send them with SendUserFile. They do not go to the canvas.

**Language of the handoff.** The templates below are in English. Write the files in the base language of the product unless the user asks otherwise; commands, ids, file names and glossary terms stay as they are.

**Other coding agents** (since v3.2): `CLAUDE.md` is read by Claude Code. If the one implementing is Codex, Antigravity or another, also write the same content as `AGENTS.md` (and `GEMINI.md` for the Gemini CLI), changing only the skills paths (`.claude/skills/` to `.agents/skills/`). Without knowing which agent will be used, send both: `CLAUDE.md` and `AGENTS.md`.

Before sending, the taste block of `DESIGN.md` passes the gate: `python3 <forja>/scripts/taste_check.py build/handoff/DESIGN.md --min 1`.

### `LENSES.md`

Copy of `build/lenses.md`: one section per epic with the traits detected, the lenses, the default decision (adjusted to the product) and the Verify, plus the "Open" items with the default adopted. In the repo, it is the record the coding agent updates when a feature changes: `lenses.py -a <new> --before <previous>`, date, what came in and what went out.

### `DESIGN.md`

```markdown
# DESIGN.md · <Product>

> If this file and the code disagree, the code wins until the owner decides. Note the conflict in Open questions.

## Product
## Audience and voice
## Mood (words + never look like)
## Brand (colors with hex and role, fonts, logo)
## Taste
<the Feels / Rules / Swaps / Avoid block of the chosen option, the same as in build/taste.md: 3 to 6 one-line rules, each with a number, layout in proportion. It is the first thing the coding agent reads before touching UI; the tokens below say the values, the block says what must not drift>
## References (take / avoid)
## Constraints (platforms, WCAG, targets, theme, icons, motion)
## Anti-slop contract (one accent, one family of grays, radius scale, icon set, one label per action, brand exceptions with the reason; slop_check targets)
## Tokens
<colors by role: text, text-muted, surface, fill-1, border, primary, focus, status-*; type scale; spacing; radii; shadows; durations and easing>
## Components and state matrix
## Screen states (from the catalog, per screen, with the glossary term and the Verify of each one)
## Chosen direction (and the discarded ones, with the reason)
## Decisions (date, decision, reason)
## Open questions
```

### `taste/<product>/` in the product repository (optional)

`DESIGN.md` describes the taste in words and numbers. An `extract-taste` canvas shows the same taste **in code that runs**: the values in `:root`, the rules in the header and one template per piece (palette, fonts, type scale, the signature moment, button and two or three more elements with the states side by side, and one application piece). It is what the coding agent consults when it needs a component the package did not draw.

- **Who generates it**: the coding agent, in the product repository, if the owner approves installing the skill (`npx skills add ibelick/skills --skill extract-taste`). The source is **code it has**, not measurement: the tokens of the Design System (`ds/tokens.json`), `DESIGN.md` and the screenshots of the key screens that Forja sends in the handoff.
- **Where it lives**: `taste/<product>/index.html` + `canvas.js`. The `source.*` (the screenshots) is not versioned; the `.gitignore` the skill creates takes care of that.
- **Only the taste of the product itself goes to the repository.** The canvases of the competitors measured in section 4.2 stay in the build, outside the repository and outside the package: they have third-party images, names and brands.
- **The line in `CLAUDE.md`** (it is already in the template below): before touching UI, read the `:root`, the rules of the header and the pieces of the kind the work asks for.

Without the skill, `DESIGN.md` with the taste block and the tokens covers the essentials; `CLAUDE.md` goes without the `taste/` line.

### `PRD.md`

The PRD of the doc in markdown, in the base language: context, core hypothesis, goals (with the activation rate), personas, scope, MoSCoW requirements, NFR, business rules, risks, user stories with acceptance criterion and points, events (activation and upgrade at the limit) and the acceptance criterion of v1. IDs equal to those of the doc.

### `LAWS.md`

Generated, never written by hand: `python3 <forja>/scripts/laws_check.py build/laws.py --ids state/ids.json --md build/handoff/LAWS.md --lang <base> --product "<Name>"` (with 0 FAIL). One section per law: the sentence, authority, domain, what to observe, checkpoint, independent model, stories that matter, the defect the law has to catch, the proof and the status. The opening text tells the coding agent how to use it with TanStack Oracles. Details in `product-laws.md`.

### `CLAUDE.md`

```markdown
# <Product>

Before touching UI, read DESIGN.md, starting with the Taste block. Before touching scope, read PRD.md.
<if the repository has taste/<product>/: Before touching UI, also read the canvas in taste/<product>: the values of :root, the rules of the header and the pieces of the kind the work asks for.>

## Stack
<web: TanStack Start + React + TS, PostgreSQL + Drizzle, queue in Postgres>
<or app: Expo + Expo UI, same backend>

## Commands
<dev, test, lint, typecheck, e2e>

## Rules
- Tokens only by role; no loose hex in a component.
- The anti-slop contract of DESIGN.md holds in the code: no wash gradient, emoji as an icon, radius off the scale, slop word or new label for an existing action.
- Every screen with the states of DESIGN.md.
- Interface in EN · PT · DE; no fixed text outside the translation files.
- Changed something shared: list the affected screens first.
- Fail loudly: "done" only with the verification below passing.

## Proving it works
- **Product laws** (`LAWS.md`): for each law with proof `oracle`, use TanStack Oracles (`@tanstack/oracles`; skill `oracles-design`, which starts from these approved laws; for code that already exists, `oracles-explore`). An `approved` law is not asked about again; a `proposed` law needs the owner's ok. If the code and the law disagree, the law holds until the owner decides: never adjust the model to match production. "Fixed" only with a mutant (the original defect) that the oracle catches.
- `e2e` and `real-app-only` laws: they become an end-to-end test or a verification task on the device, listed in the PR.
- Flows: implement flow by flow (F1…Fn); each one is done when the e2e walks the main path and the branches.
- States: each term cited in DESIGN.md (Optimiztic UI, Skeleton screen, Undo…) has its Verify tested (slow network, duplicate submission, offline, server rejection).
- Polish, in this order, before saying done (Emil Kowalski's skills, `npx skills@latest add emilkowalski/skills`): `break-ui` (realiztic worst case) → `fix-layout-shift` (slow network, cold cache, 390 and 1440) → `mobile-native` (stuck hover, 100dvh, input zoom, safe area; on a real device) → `review-animations` → `emil-design-eng`. At the end of each session, `learn-taste` records the owner's corrections in DESIGN.md.
- "0 failures" only counts with the count of what was measured (tests that ran, screens, laws): zero tests run is not a pass.

## Component canvas
- Skill: `component-canvas` (ibelick/skills, MIT) · https://github.com/ibelick/skills/blob/main/skills/component-canvas/SKILL.md
- Install, with the owner's ok: `npx skills add ibelick/skills --skill component-canvas`
- Ask: "use component-canvas to build the canvas of the components in <components folder>". It creates a route (or page) just for that, with the real components side by side, zoom and pan.
- How to use it here:
  1. Start with one group and one component, confirm the route opens, and only then add the others.
  2. Show only the variants that exist in the public API of the component; compare one property at a time (same text, same data, same theme).
  3. Test data, with no real call; the canvas wraps the components and never changes their code.
  4. A new or changed component is done when the canvas shows every state of the matrix in DESIGN.md (rest, hover, pressed, focus, disabled, loading, selected) and they match the Design System of the package.
- A difference between the canvas and the Design System is a defect of the code, not of the design, until the owner decides otherwise.

## Lenses (right-word)
- The skill is in `.claude/skills/right-word` (installed with `install.py`). The record per feature is `LENSES.md`.
- New feature or change of flow: `python3 .claude/skills/right-word/scripts/lenses.py -a <spec>` (change: `--before <previous version>`). Apply the default decisions without asking; "Open" is the owner's decision, already with the default.
- Changed a decision: update the ADR, `LENSES.md` and the flow note; run the Verify of the lenses that stay.
- UI live: `python3 .claude/skills/right-word/scripts/audit.py <url> --mobile` before Emil's polish.

## Verifying your own work
- e2e test of the activation flow (from first access to the activation event).
- Screenshot before and after on every UI change.
- Interface review with Vercel's `web-design-guidelines` (focus, labels, `alt`, `transition: all`, `…`, tabular-nums) before saying done.
- Items only a real device confirms (stuck hover, keyboard, safe area): list them in the PR.

## Recommended skills
- web: emil-design-eng, fix-layout-shift, break-ui, gridlines, simplify-design; ui-sdk.dev for accessible behaviors (popup, selection, focus, typeahead); from ibelick/skills: `fixing-accessibility`, `fixing-motion-performance`, `fixing-metadata` (titles, canonical, Open Graph and cards of the landing) and, if the project uses Tailwind, `baseline-ui`
- taste and components (ibelick/skills): `extract-taste` for the canvas in `taste/<product>/`; `component-canvas` for the component canvas; `create-canvas` to compare variations of a screen side by side before choosing
- anti-slop in the code: `npx impeccable detect src/` in CI (rules: `npx impeccable detect --list-rules`); in a native app, the playbooks for controls, state and performance and native verification of `anti-ui-slop` v14 (uizze)
- a product that already exists: `improve-ui` (ibelick/skills) audits the surface against its own design and writes fix plans without touching the code
- app: expo/skills, animate-expo, mobile-native, gestures
- verification: @tanstack/oracles (laws), create-verification-skill, security-audit-skill
```

After creating the product repo, install right-word in it: `python3 <zietec-skills>/skills/product/right-word/scripts/install.py <repo>`. It copies the skill to `.claude/skills/right-word` and keeps (without duplicating) the lenses block in `CLAUDE.md`. If the repo does not exist yet, leave the line in `CLAUDE.md` as the first step of the setup.

Adjust `CLAUDE.md` to the stack chosen in the ARD. Do not invent commands: if the project does not exist yet, write the default commands of the stack and mark them `[confirm at setup]`.
