# Anti-slop: contract, counts and gate

Read it in section 4, when closing the art direction, and in section 9, before the self-review. The default visual base is in `references/base-style.md`; this file says what cannot show up in it. Goal: no screen looks "AI-made" or would serve, without change, for a competitor.

Distilled sources (rules rewritten, nothing copied; consult the original if you need to):

| Source | License | What came into Forja |
|---|---|---|
| uizze `anti-ui-slop` (github.com/uizze/uizze, derived from Impeccable; reread at v14, plugin 1.4.0, on 2026-12-06) | Apache-2.0 | Design contract (with the category default and the predictable opposite), finish counts, the exception rule, critique in another context, craft and audit playbooks |
| ThinkUI `thinkui-anti-slop` (thinkui.xyz/skills) | not declared | Only the idea of the 6-question gate, in our own words |
| Taste Skill (github.com/Leonxlnx/taste-skill) | MIT | List of stock words and phrases, copy rules, "one system", no fade on scroll, no violet |
| Vercel Web Interface Guidelines (vercel-labs/agent-skills) | MIT | Typography, focus, forms, images, animation and interface copy |
| Emil Kowalski (emilkowalski/skills) | MIT | prototype, mobile-native, choreograph, break-ui, learn-taste; **emil-design-eng, apple-design and ui-cheatsheet** distilled in `base-style.md` §3 and §5 |
| Frontier Design Benchmark (contralabs.com/research/frontier-design-benchmark, Contra Labs + BenchFlow, 2026) | research article | The signs of an AI page that 35 designers noticed in 4,311 votes, and the 34-dimension rubric (section 2b) |
| Appllama (github.com/Appllama/appllama-skills) | MIT (name and brand excluded) | Anti-slop and native-fidelity laws, navigation (one-way doors), studying real screens first; optional paid MCP |

**Cautions.** ThinkUI and uizze sell a paid MCP of real references. It is optional and only comes in if the user connects it; without it, say that the evidence stage was left out, never invent a reference. The Taste Skill installs a `Stop` hook in Claude Code and a gate in Node with Chrome: use only the rules distilled here, without installing anything unless the user asks.

---

## 1. Design contract (it goes in `design_brief.py`)

Write, before the first screen, six lines that the rest of the package obeys:

1. **One accent** for the primary action, plus at most **one brand support**. Error and ok are semantic and do not count as an accent.
2. **One family of grays**: warm or cool, never both.
3. **One radius scale** (e.g. 6 fields, 12 cards, 999 pills). A value off the scale is an error.
4. **One icon set** (your own stroke SVG or a named set). An emoji is never an icon.
5. **One label per action**: "Fill in my intake form" is always that text, everywhere. Navigation aside.

6. **The category default and the predictable opposite** (uizze v14): write in one line what the default screen of this category looks like and, in another, its obvious opposite (all dark and dense → light and airy). **Choosing the opposite is still a rail.** The third line says what this product does that neither one shows, and it is what the first screen proves without a click. It comes from the "where there is room" line of the visual references (`design-options.md` §1) and holds for the 5 options.

Exception, which holds for everything in this file: a deliberate brand choice stays, **if someone can explain why the product uses it**. Write the reason in `design_brief.py`; without a reason, it goes.

## 2. What counts as slop

**Visual**
- Wash gradient (purple, indigo, mesh) and glow on a button. Patterns drawn with a gradient, such as a ruler, ruled lines or a mask, do not count.
- Indigo, violet or lavender with no brand reason.
- Glass on a content card, list row or whole background. In Forja's base, glass is **mandatory** on the floating chrome (top buttons, tab bar, bottom bar, sheets, menus) and forbidden on content (`references/base-style.md`).
- Handwritten or script font in any interface text (Caveat and the like): it is hard to read.
- A figure that looks like clipart: triangle house with a chimney, stick figure with a ball head, three-circle cloud, thick dark outline on simple shapes, flat brand color on windows and doors. With Codex reachable, a large figure is a generated image; without it, SVG by the standard of `figures-and-images.md` §3.
- Several accents scattered across the screens.
- Warm and cool grays mixed.
- Random radii.
- A repeated grid of icon + title + text cards, decorative chart with no data, panels inside panels (more than 2 boxes deep).
- A loose serif word in the middle of the title, sparkles and little stars in titles.
- Every section entering the same way; a card appearing on scroll; parallax on text.
- A caption explaining the image.

**Impeccable's catalog** (impeccable.style/slop, 62 checks; pbakaus/impeccable, Apache-2.0), what was not already above:
- A label or "pill" above the title (eyebrow, "New", "Introducing"): forbidden; the title carries its own weight. Section numbers (01, 02) only when the sequence matters.
- A card with a thin border **and** a wide shadow ("ghost card"): declare the elevation once, border **or** shadow.
- A colored bar on one side only of a rounded card; a hard offset shadow with no blur; gradient text; gradient stripes; decorative background grid.
- The "hero metric" template (large number, small label, stats and accent) as the structure of a page; grid of identical cards; card inside a card.
- Beige/cream palette by reflex; "AI" purple and cyan; radial halo and spotlight behind the content; dark mode with neon glow.
- A dot pulsing with nothing having changed; decorative blinking cursor; marquee scrolling without a pause; spring/overshoot on a routine action.
- A single word alone on the last line; title with a short tail; more space below the title than above; justified paragraph; text glued to the edge.
- A dash in almost every sentence; the slogan "it is not X, it is Y"; generic superlative; the same text repeated inside a card.
- Browser surfaces with no theme: `::selection`, `caret-color`, `accent-color`, scrollbar and focus ring left at the browser default. Give them the product's color.
- Scribbled SVG illustration imitating a drawing; geometric mask pretending to be a photo cutout.
- Choosing light or dark by the category: choose by the scene of use (who, where, in what light).

**From Impeccable's craft floor, reread on 2026-12-06** (what was not already above; they are category defaults, which the brief can justify, except where it says forbidden):
- Modal by reflex: a modal only for a task that asks for interruption or protected focus. The rest is a screen, a sheet or in-place editing.
- Monospace as a "technical" costume: mono is for code, data and measurement.
- A system font (Impact, Arial Black, the platform's sans) as the display voice of a product that claims its own identity: choose and host a font; "the closest one that was installed" is a failure.
- A Unicode glyph in place of an icon (✓, →, ★, ⚙): same treatment as emoji. An icon comes from a set or from your own SVG, in a single stroke.
- A colored halo with no offset around a card or button: a shadow has offset and blur; a halo is decoration.
- Gray secondary text on a colored surface: tint it from the color of the background or of the text, never pure gray.
- A background with stripes or a two-axis grid when there is not, in the product, a screen, map, floor plan or ruler that explains them.
- Tracking below −0.04em in any title (−0.02 to −0.03em usually reads better); display above 6rem; body outside 65–75 characters per line.
- Card radius outside 12–16 px when the rest of the screen uses pills and small fields: too rounded is the new AI default.
- More than one "authorial moment" of motion per page: one movement that belongs to the product, not effects scattered around or the same entrance on every section.
- **Forbidden**, with no brand exception: a loaded symbol as ornament (emblems tied to militarism, supremacy or hate movements, and stylized variations of them). Use neutral shapes.
- The floor is mechanics, not direction: with everything green, the page still needs the world the chosen option promised. Between refined and committed to the direction, go with committed.

Where Forja diverges from Impeccable, on purpose: **Inter/Geist** remain the default because the user chose the look of the Claude app, but the interface font can vary per product along with the palette (§9 of the base style); **card radius** stays at 20–24 px on mobile (native iOS) and 16 px on desktop; the **hero number** only counts when it is the real main datum of the product (money, days, load), never as a template.

**Content**
- Generic name, invented round number ("10,000 users"), invented testimonial or client.
- Slop words: in EN *seamless, unlock, elevate, empower, cutting-edge, game-changer, revolutionary, robust, leverage*; in PT *revolucionário, potencialize, desbloqueie, inovador, sem complicação, solução completa, tudo em um só lugar*; in DE *nahtlos, innovativ, maßgeschneidert, ganzheitlich, aufs nächste Level, spielend leicht*. Full list in `scripts/slop_check.py`.
- Phrases that fit any business: "it is not just an app", "say goodbye to", "in the palm of your hand", "imagine a world", "nicht nur ein".
- Residue: lorem ipsum, `[YOUR NAME]`, TODO.

**Behavior**
- Only the success state built. A button that does nothing. A form with no error. An empty screen with no explanation. Loading with a layout different from the final one.

## 2b. What Contra's benchmark showed (Dec 2026)

Professional designers compared sites and apps made by models with those of human designers who had made 3 moodboard directions and iterated with feedback. Three lessons for Forja:

- **An execution error drops the score more than taste.** The rubric (34 dimensions, correlated with preference) punishes a button with a low-contrast label, a clipped wordmark and a section that does not render whole. The gates for contrast, truncation, bars and overlap exist for that reason.
- **The AI tics that designers recognize** (all with a rule in `slop_check.py`):
  - `eyebrow`: the small label, in uppercase or spaced out, above the title. It showed up on 93% of the AI pages used in training and on 11% of the human ones;
  - `italic-in-title`: one word in italics in the title;
  - `numbered-section` (WARN, only on landing and pitch): "01 · Problem, 02 · Solution". The doc may number the sections; the showcase may not;
  - `arrow-in-link`: an arrow at the end of the label of a link or button ("See more →"). It is a tic of the Claude models;
  - content stacked inside cards, which `card-inside-card` and the rule of lists without cards already cover.
- **The process of the human references is that of the 5 options**: complete brief (brand, audience, constraints), moodboard in directions, build, iterate with the owner. A one-line request gives generic design; that is why Forja researches, writes the brief and shows options before building.

## 3. Copy rules (every screen, slide and the doc)

- The h1 of the landing says **the category and for whom** ("Online women's training coaching"), with **one concrete fact** on the first screen.
- Every title has a noun; every button is **verb + object** ("Send check-in", not "Continue").
- An error message says what to do next.
- Active voice, second person, numbers in digits ("8 business days").
- `…` and not `...`; "Loading…"; typographic quotes (“ ” in PT/EN, „ “ in DE).
- Read it out loud: if the sentence fits the competitor without changing anything, rewrite it with a fact from the brief.
- **A backstage sentence on the screen counts as a draft.** "Sample value", "to be confirmed with legal", "the site does not publish this yet" are messages from whoever built it to whoever approves; whoever uses the product does not read them. The sample value shows on the screen as a value, and the notice goes in the note of the artboard, off the screen (`delivery_check.py` reports it as `draft-on-screen`).

## 4. Interface rules (Vercel, adapted to `.dc.html`)

- `<button>` for an action, `<a href>` for navigation; never `onclick` on a `div`/`span`.
- Icon-only button with `aria-label`; decorative icon with `aria-hidden="true"`.
- Every field with a `<label>` (or `aria-label`), the right `type` and `inputmode`, a meaningful `autocomplete`.
- Visible focus with `:focus-visible`; never `outline: none` without a replacement.
- `<img>` with `alt` in the language of the file and `width`/`height` (or `aspect-ratio`).
- Animation only on `transform`/`opacity`, never `transition: all`, `prefers-reduced-motion` respected, interruptible animation.
- Numbers in tables and comparisons with `font-variant-numeric: tabular-nums`; titles with `text-wrap: balance`.
- Long text does not break the layout: `min-width: 0` on flex children, `overflow-wrap`, `line-clamp` where it fits.
- A destructive action asks for confirmation or offers undo.
- Date, currency and number in the format of the locale (it is what Forja's `i18n` already does).
- No blocking zoom (`user-scalable=no`).

## 5. The pass (section 9, after the worst case and before the self-review)

0. **Visual audit of ui-craft** on the rendered key screens: `python3 <zietec-skills>/skills/design/ui-craft/scripts/audit.py <html> --mobile` and `--theme dark`. The symptoms of the "AI look" are in block K of `ui-craft/references/rules.md`.
1. **Counts**:

   ```bash
   python3 scripts/slop_check.py project --radii <scale of the contract> [--allow-gradient <file>] [--base-css build/kit_base.css]
   ```

   Run the **skill's** script, never a copy in `build/`: the copy goes stale and brings back, artboard by artboard, the warning the skill already joins into one (the gradient of the kit's CSS comes out as one `gradient-in-kit`). With `--base-css`, the CSS of an artboard that reuses a class name of the kit comes out as `class-collides-with-kit`.

   Targets: saturated hues ≤ 4 (accent + support + error + ok), **0** radius off the scale, **0** emoji in navigation, button or title, **0** wash gradient without a written reason, **0** slop word or phrase, **0** interface FAIL. Two more counts (uizze v14), done by hand on the key screens: **0** inert control (button, link or tab that leads nowhere and changes nothing; when the navigable prototype exists, `prototype.py` lists the error on tap and the screen with no exit) and **every** data view with loading, empty and error on the States page. A count that fails is a fix, not a matter of opinion. Fix every FAIL. For each WARN, fix it or write the reason in `design_brief.py`. The INFO lines about different labels for the same destination you check by hand: the navigation may have a short name, the primary action cannot change its name.

2. **6-question gate**, one line of answer each, recorded in `build/anti_slop.md`:
   - **Specific**: would this screen work without change for a competitor? If so, what changes in it?
   - **Evidence**: which decision was settled by a real reference (product, research, photo of the user's reality) and what did it change?
   - **States**: were empty, loading, error and worst case seen with real content?
   - **Content**: is there a sample name, an invented round number or text nobody at the product would say left over?
   - **Hierarchy**: what is the dominant element of each key screen, and would a stranger point to the same one?
   - **Honest limits**: what was not rendered, tested or fixed?

   A "no" is work that is missing, not a reason to lower the bar.

   **Critique with a rubric** (from Impeccable's `critique`), recorded in the same file for the key screens:
   - **Cognitive load**, 8 items: single focus, groups of ≤ 4, visible grouping, hierarchy, one decision at a time, ≤ 4 visible options at a decision point, nothing to memorize from one screen to the next, progressive disclosure. 0–1 failure = ok; 2–3 = fix; 4+ = critical.
   - **The ten usability heuristics** from 0 to 4 each (4 is truly excellent; list in `blind-evaluation.md` §5), and each problem with severity **P0–P3** (P0 blocks the task).
   - **Motion review** (Emil, `review-animations`): list each animation with its cause; approve or block; what does not help understanding goes (`remove-animations`); 60 fps; overshoot only in celebration.
   - **Originality** (MengTo, `audit-reference-originality`): compare the screens with the Mobbin/Appllama references used; if any screen looks like a copy of a reference (same layout, text and order), redo it.

3. **Close the loop**: fix in a batch, render again the affected screens and sizes (390 and 1440, DE included), look at the captures and run `slop_check.py` once more. Stop when it passes; do not invent work. If something cannot be solved within scope, it goes to "known problems" of the delivery.

4. **On the key screen, the critique comes from another context and has an end** (uizze v14): whoever drew it does not score their own screenshot. A subagent (or a second model) receives the contract, the taste block, the screenshot and the comparison reference, and names **one** difference, the one with the greatest effect. Fix only it, render again, at most **three rounds**, and keep the **best** candidate, which is not always the last one: keep the screenshot of each round. It is the same principle as the blind evaluation (`blind-evaluation.md`), applied early and to one screen; the full evaluation still happens at the end of each canvas.

**What from v14 did not come in, and why.** "Image first, then implement" (generating the target of the interface with an image model and copying it 1:1): in Forja the target is the chosen design option, drawn in HTML with the real data; a generated image is for photo, scene and object (`codex-images.md`), never for a screen. The verification receipt with hashes: the `state/published.json` of `batch.py` already keeps the version and sha of each file published.

## 6. At delivery and in the handoff

- The delivery cites: the final counts of `slop_check.py`, the WARNs kept with the reason, and the 6 answers.
- The `DESIGN.md` of the handoff carries the contract of section 1 and the targets of section 5, for Claude Code to keep the same rules in the implementation (and run Vercel's `web-design-guidelines` on the React/Expo code).
