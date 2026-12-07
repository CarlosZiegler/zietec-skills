# Reusable UI patterns (distilled from reference libraries)

Components and patterns that hold for any Forja product, within the base of `base-style.md`. Each one says **when to use it**, **anatomy** and **rules**. Before inventing a component, look here; before drawing a flow, do the research of `flows.md` §1b.

Sources (patterns, never copied code or visuals): bencho.dev, uiarc.dev, boardui.com, pro.beui.dev, kobra.systems, affectui.com, libraries.dev, ui.watermelon.sh (Nov 2026). For the structure of flows, Mobbin and Appllama.

## 1. Number input

**Selection ruler** (bencho): horizontal strip of ticks with the large value above; drag with the thumb, snap at each step with haptics.
- Use for: a number the person adjusts close to the previous value (load, reps, body weight, minutes, servings, quantity).
- Anatomy: `value` (hero number, tabular) · `unit` · `ruler` (ticks at each step, larger tick every 5/10) · fixed central `marker` · `previous` (tick with a dot for the last value).
- Rules: step of the domain (2.5 kg, 1 rep); tapping the number opens the numeric keyboard (accessibility and far-away values); 44 px `±` at the ends; never the only way of input.

**Stepper** for small integers (1–10) and a **numeric field** for values with many digits.

## 2. Charts (in the style of the base: ink, one accent, grays)

- **Personal baseline** (uiarc): today's series against the person's own average, with a shaded band for "normal" and the label "8% above your normal". Use it for progress in any product (spending, sleep, load, focus time). Better than comparing with others.
- **Activity heatmap** (boardui): grid of days with intensity in 4–5 tones of the ink; Weekly · Monthly · Yearly selector in a segment; summary number above ("22 active days"). Today in the accent.
- **Ring with partials** (boardui, Pumpy): number in the center + 2–3 partials in a legend with a thin bar (e.g. sleep 49/50, energy 29/30; protein/carbs/fat). Radial ticks when the value is "consumption against a target".
- **Bars per period** with a Day/Week segment and the last bar in full ink; the earlier ones in gray.
- **Single stacked bar** (bencho "context"): composition of a total (volume per muscle, spending per category) with legend chips below.
- Rules: a chart tells one thing; the title is the conclusion ("+17.5 kg since protocol 1"), not the name of the metric; minimal axes; tabular numbers; color only for the highlight; the detail comes on tap (tooltip or sheet), not everything on the screen.

## 3. Queues and boards (team panels)

**"Needs you · in progress · done" board** (affectui): three columns or three sections; each card with who, what, how long ago and the next action. "Needs you" always first and with a count. Use it in any operations panel (support, review, approval). Batch action at the top; an open item in a side panel, not on a new page.

**Queued note**: the person leaves an instruction while something is still running (processing, review), and it shows up as pending.

## 4. Waiting and AI states

Waiting states from the AI libraries (libraries.dev, kobra): a discreet **"thinking" orb/ring** instead of a spinner when there is AI or long processing, **text that appears in streaming**, collapsible **reasoning steps** and a **loader that becomes the result** (the image is born from the sketch). In the base: a single color (ink or accent), no neon or rainbow gradient, and always with text of what is happening ("Reading the exam · 3 of 5 markers").

## 5. Micro-interactions by gesture

Use bencho's catalog as a checklist of what each component does on touch: **press** (scale .97), **drag** (follows the finger, releases with a spring), **slide** (ruler, selector), **swipe** (row action with undo), **type** (inline validation), **select** (inset selection), **loading** (skeleton in the shape of the content). Sound off by default.

## 6. Component documentation (kobra)

Each component of the design system (`design-system.md`) has:
- **Anatomy**: the named parts and the `data-slot` of each one (`otp.root`, `otp.group`, `otp.slot`, `otp.separator`), for the code to style by part;
- **Props/states** in a table;
- a short **`prompt.md`** for the coding agent ("use when…, never…, combine with…").
OTP: 6 digits in groups of 3–3 with a separator; pasting fills everything.

## 7. Screen coverage (beUI Pro)

Catalog by category (entry, core, communication, payment, profile and settings, **states**) used as a checklist in the inventory: `flows.md` §1.

## 8. What not to bring

Neon glow and "border beam" as a fixed ornament, gooey, decorative globes and galaxies, 3D mascot avatars, generic template landing (watermelon) and background gradient: all of that goes against `anti-slop.md`. They only come in if the product asks for it and the user approves.

## 9. Roles and settings (a product that serves teams)

- **Roles are sets of permissions, not people**: Owner, Professional A, Professional B, Support, custom. A person can have several roles. When the profession is regulated, the registration (CREF, CRN, CRM…) belongs to the person and it is what unlocks editing what the law reserves.
- **Settings in 3 levels**, explained on the screen itself: the **plan** of the platform unlocks the feature; the **team** turns it on, off and sets values within that; the **end user** adjusts only what is theirs. A feature outside the plan shows up locked with one line of explanation, with no aggressive paywall.
- Every threshold that becomes an alert (pain, deadline, risk) has a documented default value and is adjustable by the team.
- Ask early: is the product for one client or for many? If it can be for many, design multi-tenant and white-label from v1, with the current client as the first tenant.

## 10. AI features (their own page, one row per feature)

Doro's pattern: the AI features sit on a page of their own, one row per feature, each row with the screens of the flow and a sticky with **what it does · where it runs (device or EU cloud) · guard/limit · who approves · at which level it turns on/off**.
Rules: the AI never prescribes (dose, workout, diet, diagnosis); every estimated value is marked ("estimated by AI") and is editable; suggestions only count after human approval; statistics are code, the AI only writes the text; consent for health data; it can be turned off.
A set that usually holds in a tracking app: logging by photo and by voice, summary of the month in cards, preparation for the appointment (agenda before, summary for the professional, agreements become tasks after), draft reply for the team, insights with minimum evidence, reading of documents (exams, labels).
