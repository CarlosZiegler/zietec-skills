---
name: ui-craft
description: "Makes interfaces look like they were made by a good product designer, not by AI: rules for hierarchy, space, typography, color, depth, components and dark mode, each with a number and a check; generates the tokens from the brand color (OKLCH scales, tinted grays, type, spacing, radius, shadows, light and dark, DESIGN.md) and audits the page in the browser with the id of the rule that broke. It brings an MIT catalog of palettes per product type, font pairs, UX rules, styles and landing patterns. Use when creating or refining screens, a landing page, a dashboard or a form, when building a design system or DESIGN.md, when reviewing a UI, and when something \"looks ugly\", \"amateur\", \"generic\" or \"AI-made\". The user may write in any language."
---

# ui-craft

A good-looking interface is, for the most part, discipline: few choices made beforehand and always repeated. This skill has four parts:

- **Rules** (`references/rules.md`): 66 rules in 10 blocks, plus the table of typical AI mistakes (block K), each with an id, a number and a check.
- **Tokens** (`scripts/tokens.py`): generates from the brand color everything that is chosen only once (color scales, grays, type, spacing, radius, shadows, light and dark) and checks the contrast.
- **Audit** (`scripts/audit.py`): opens the page, measures the measurable rules and returns the id of the rule that broke, the evidence and the fix.
- **Catalog** (`scripts/search.py`, `references/data/`, MIT): palettes per product type, font pairs, UX rules with Do / Don't, styles, landing, charts and motion.

Answer in the user's language; the files and the output of the scripts are in English.

## Files

| File | When to read |
|---|---|
| `references/rules.md` | only the block of the task: A before drawing, B hierarchy, C space, D text, E color, F depth, G finish, H images, I components, J dark, K AI mistakes |
| `references/symptoms.md` | when someone says "it looks odd", "amateur", "cramped", "bland", "it looks like AI": symptom → rules |
| `references/tokens.md` | when building or reviewing tokens: what the generator does and how to adjust |
| `references/data/README.md` | before using the catalog: what is in each CSV |
| `assets/examples/bank.js` | before and after of each rule in a fictional banking app, with what changed in numbers; use it to explain a fix |
| `scripts/page.py <folder>` | builds the explainer page of the skill (live tokens, the 66 rules with before and after, symptoms) from the references |
| `references/web-guide/rules.md` | details of web interface engineering (focus, forms, URL, performance); MIT |

## Mode 1: create (screen, landing, app)

1. **Tokens first.** Run:

   ```sh
   python3 scripts/tokens.py --brand "<hex>" --personality formal|neutral|friendly
   ```

   If there is no brand, look for a palette by product type with `python3 scripts/search.py palette "<product type>"` and use its primary color. For the font pair, `search.py font "<tone>"`.
2. **Feature before the shell** (A1). Start with the screen that does the main job.
3. **First in gray** (A2). Solve the hierarchy with size, weight, space and contrast only. Color comes in later.
4. **Compose only with the tokens.** No loose value (A5), spacing from the scale (C2), 5–6 font sizes (D1) and one primary per action area (I1).
5. **States and dark.** Draw empty, loading, error and disabled (G5, I8), and check the dark theme (J).
6. **Audit before showing.** Run `python3 scripts/audit.py <url or file> [--mobile] [--theme dark]` until the FAILs are zero. Review the WARNs that make sense.

## Mode 2: refine what exists

1. **Audit** in the three scenarios: desktop, `--mobile` and `--theme dark`.
2. **Fix in order of impact:**
   - contrast (E6) and labels (I3);
   - hierarchy (B1–B8);
   - space (C);
   - typography (D);
   - color (E);
   - depth and finish (F, G).
3. **Swap loose values for the tokens.** If the project has no tokens, generate them with `tokens.py` from the dominant color of the screen.
4. **Show before and after** with the id of the rules applied (e.g. "D1: 9 → 5 sizes; C2: 56 spacings off the scale → 0").

## Mode 3: diagnose "it is ugly"

Read `references/symptoms.md`, find the symptom and apply the rules listed. Name the rule by its id and show the change in numbers: "D4: line-height 1.1 → 1.5". Do not answer just "I adjusted the spacing".

## Mode 4: design system and DESIGN.md

`tokens.py --format designmd --name "<Product>"` generates a DESIGN.md with the tokens in YAML at the top and the sections Overview, Colors, Typography, Layout, Elevation & Depth, Shapes, Components and Do's and Don'ts. Coding agents read this format directly. Complete the Overview (personality) and the Do's and Don'ts of the product.

Other output formats:

- `--format tailwind`: `@theme` block of Tailwind v4;
- `--format css`: variables with the light and dark themes;
- `--html preview.html`: page with the swatches and the contrast table.

## Rules of this skill

- **A number, not an adjective.** "More space" becomes "gap 16 → 32 between sections (C1)".
- **Every visual choice comes from a token.** If the token does not exist, create it in `tokens.py` or in the project's tokens. Never in the component.
- **The audit does not replace the eye.** It measures contrast, scale, spacing, tracking, targets and repetition. Hierarchy, personality and overlap (B1, A4, F5) are a matter of judgment: review with the block of the rule open.
- **The catalog is a starting point.** The suggested palette and font pair go through `tokens.py` and the audit like any other choice.
- **Dark and phone always.** A screen is only done when it passes the three scenarios of the audit.

## Along with other skills

- **Forja:** Forja's `base-style.md` and `anti-slop.md` point to these rules. `brand.py` can start from `tokens.py`. The visual review (§9) uses `audit.py`.
- **right-word:** its "layout" trait pulls visual hierarchy, whitespace, 8-point grid and type scale, which here become rules B, C and D with numbers. right-word's `audit.py` measures behavior and performance (CLS, LCP, debounce). This skill's measures the appearance. Use both.
