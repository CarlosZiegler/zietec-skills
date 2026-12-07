# Forja's base style: native minimal with glass

**It is the default of every package.** Read it before the art direction (section 4). The product only leaves this base if the user asks for another style in words ("I want editorial", "I want retro"). The variation between products happens **within** the base (section 9).

The user's references (Nov 2026):
- **New Claude app** (iOS/Android, Nov 2026): almost empty, greeting in serif in the center, one small colored mark, glass controls floating over the content, tab bar in a pill, sheets with large corners, lists without cards.
- **Revolut**: large number at the top, actions in circles with the label below, grouped cards with a large radius, a background that breathes.
- **Flighty**: data first, large tabular numbers, status with color + text, timeline, density without clutter.
- **iOS 26 (Liquid Glass)**: glass only on the chrome that floats over the content.

Do not copy screens, brands or icons from these references. Take the **discipline**: few things on the screen, a clear hierarchy, glass in the right place.

This base is the **direction**. The **discipline** of finish, with numbers and verification (hierarchy, spacing scale, type scale, color in OKLCH with tinted grays, shadows in two levels, components, dark), is in the ui-craft skill (`skills/design/ui-craft/references/rules.md`). In a conflict, this base holds for the style and ui-craft for the measurements.

## 1. Color

| Role | Light | Dark |
|---|---|---|
| Background | `#F2F3F5` (cool gray, almost white) | `#0B0C0E` |
| Surface (card, solid sheet) | `#FFFFFF` | `#16171A` |
| Text | `#0F1115` | `#F4F5F7` |
| Secondary text | `#5F6570` (≥ 4.5:1 on the background) | `#A1A6AF` |
| Line | `rgba(15,17,21,.08)` | `rgba(255,255,255,.08)` |
| Primary action | **the product's own color** (chosen by the user, see §9.0); ink `#0F1115` only if they choose black and no other product already uses it | white (contrast ≥ 4.5:1) |
| **Product accent** | **one**, chosen per product (section 6) | the same, adjusted |

- The accent shows up little: the product's mark, the active state, the hero number, an indicator. Never in large background blocks.
- Status (error, alert, ok) always with shape + text, never color alone.
- One family of grays (cool). No beige, cream or paper in this base.

## 2. Typography (legibility first)

- **Sans for the whole interface**: Inter (default) or Geist, from Google Fonts. Body 16 px on mobile (minimum 15), 15–16 px on desktop, line height 1.4–1.5, weight 400/500/600.
- **One serif only for display moments**: greeting, title of an empty screen, pitch cover. Options: Newsreader, Source Serif 4 or Fraunces (low opsz). Never in a button, label, table or long interface paragraph.
- **Numbers**: sans 600–700, `tabular-nums`, slightly negative tracking on the large ones (Flighty/Revolut style). One hero number per screen, at most.
- **Forbidden**: handwritten or script font (Caveat, Kalam, Pacifico, Dancing Script, Indie Flower, Permanent Marker, Shadows Into Light…), condensed in the body, monospace outside a dev product, long uppercase with wide tracking.
- Titles with `text-wrap: balance`; no text below 12 px (captions 12–13 px with contrast ≥ 4.5:1).
- **Fallback font with matched metrics, in the kit.** While the downloaded font has not arrived, the text shows in the fallback; if it is wider, the line breaks differently and the screen jumps on load. The kit declares, for **each family** it uses, a local fallback face with a measured `size-adjust` (`@font-face{font-family:"<family>-fb";src:local("Arial"),local("Liberation Sans");size-adjust:<n>%}`, one per weight when the difference changes) and puts it right after the family in `font-family`. A fallback matched for the sans does not serve the serif: measure each one. A title at the limit of the width, which breaks into one or two lines depending on the font, is solved by shortening the title. Gate: `shift_check.py`.

## 3. Glass (a rule, not decoration)

**Where glass is mandatory** (chrome that floats over content):
- circular top buttons (menu, profile, close, actions): 40–44 px;
- **floating tab bar** in a pill (4–5 icons, the active one with a solid pill behind it);
- floating input or CTA bar at the bottom;
- **bottom sheets** and modals (radius 28–32 px, drag handle, header with X in a circle + title + action);
- menus, popovers and the desktop toolbar.

**Where glass is forbidden**: content cards, list rows, charts, tables, full-screen background. Content is solid or has no container.

**Recipe** (light). The glass has to *look like a material*: translucent, with an edge of light on top, and with content visible behind it. White at 90% with a shadow is a white card, not glass.

```css
.glass {
  background: rgba(250,250,252,.55);
  backdrop-filter: blur(28px) saturate(190%);
  -webkit-backdrop-filter: blur(28px) saturate(190%);
  box-shadow:
    inset 0 1px 0 rgba(255,255,255,.85),   /* light hitting the top edge */
    inset 0 0 0 .5px rgba(255,255,255,.5),  /* light inner rim */
    0 0 0 .5px rgba(15,17,21,.10),          /* thin outer outline */
    0 10px 30px rgba(15,17,21,.12);         /* separates it from the content */
}
```

**Thickness and a single state** (from Solid Glass, deeplethe/solid-glass, MIT):
- **Depth is thickness**, in 3 levels: thin *panel* (top button, pill, floating chip ≈ 45% opacity), *bar/card* (tab bar, bottom bar ≈ 55–60%), thick *sheet* (sheet, menu, popover, dialog ≈ 82–96%). The more text the glass carries, the thicker.
- The finish lives **at the edge**: rim of light on top, light inner line, outline of 0.5–1 px, small contact shadow and a long shadow only for sheets.
- **Dark:** `blur(26–28px)` **without** `saturate` (it does not inflate the colors) and a much more discreet rim (≈ 16% white).
- **A single state:** hover, selected and open wear the same little panel of light glass (or the same subtle tint); no three styles for three states.

**Glass as a material** (Mihir Modi's glass-package, MIT; it complements the recipe above):
- **The blur grows with the uncertainty about what is behind**, not with importance: a glass pocket over cards that must be recognized ≈ 8 px; fixed chrome over any content (tab bar, top) ≈ 20 px; a floating panel that has to be read over anything (menu, popover, sheet) ≈ 24 px with an almost opaque tint (≈ 97%).
- **`saturate()` is not optional in light**: the blur pulls the colors toward gray; without `saturate(1.4–1.9)` the glass looks dirty. In dark, still without saturate (above).
- Six properties together make the material: blur, saturate, tint (legibility), thin rim (where the surface ends), layered shadow (it is above something) and continuous corners. Removing any one stops it from convincing.
- Menu and popover almost always ask for the defensive tint of the panel: a fourth "lighter" level for a menu usually becomes dead CSS.

**Glass tab bar (iOS 26 / Claude app / Lightyear pattern)**:
- floating capsule 8–12 px from the bottom edge, height 60–64, 3–5 items;
- active item = **light, subtle pill** (`rgba(15,17,21,.07)`, or lighter glass) with the icon in ink or accent, **never a solid black block**; inactive ones in gray `#5F6570`;
- 10–11 px labels under the icons when there are 4+ tabs (Apple: a specific name, not "Home");
- **always** with content scrolling behind it on the artboard (photo, card, list), and a soft fade (scroll edge) between the content and the bar.

**Floating CTA**: the solid button floats **alone** (pill in ink, soft shadow `0 8px 24px rgba(15,17,21,.18)`), with a fade of the background underneath. **Never** put a solid button inside another glass capsule or with a gray rim (it becomes a "double border"). Apple: never stack one translucent surface on another.

Dark: `rgba(28,29,33,.62)` with border `rgba(255,255,255,.08)`. Glass needs something behind it to show: let the content scroll under the tab bar and the top buttons; on static artboards, show content passing behind. If the browser does not support `backdrop-filter`, the fallback is the solid surface at 94%.

## 4. Layout and components

- **Breathing room**: side margin 20 px on mobile; 4/8 px grid; one primary action per screen.
- **Lists as in the Claude app**: simple rows with a stroke icon on the left, text, discreet metadata on the right; small gray section header; no card per row.
- **Cards only for grouping** (Revolut style): radius 20–24 px, white surface, no heavy border, almost no shadow; at most 2 levels of box.
- **Top**: large title on the left (34 px, 700) or centered serif on an empty screen; circular glass buttons in the corners.
- **Quick actions** (Revolut style): 52–56 px circles with an icon and a 12–13 px label below.
- **Data** (Flighty style): large number + small unit, vertical timeline, status chip with a colored dot + text, "before → now" comparison.
- **Empty state**: almost nothing on the screen, one sentence in serif, the small mark, the action in the bottom bar.
- **Icons**: one set with a 1.5–1.75 px stroke (Lucide style), in inline SVG. No emoji.
- **Radii**: 12 (fields and chips), 20–24 (cards), 28–32 (sheets), 999 (pills and circles).
- **Pitch and doc**: the same base. Slides and pages in white or cool gray, Inter in the text, the display serif in the large titles, one hero number per slide, Codex photos in cards with a 20–24 radius. No handwritten font or paper texture.
- **Desktop**: same base; light, quiet sidebar (list as on mobile), content with a maximum width, glass toolbar and dialogs, dense tables with `tabular-nums`.

## 5. Details that separate an 8 from a 10 (Emil Kowalski, Apple, Appllama)

Apply them on every screen before looking at the final capture:

- **Concentric radius**: an element inside another rounded one uses `inner radius = outer radius − spacing`. Card 24 with 6 of breathing room → selected row 18. No selection touching the edge of the card.
- **Selection in a list (plans, options)**: the selected row sits *inset* (6 px margin inside the card), with a subtle background (`rgba(15,17,21,.04)`) **or** a 1.5 px ring in ink/accent, never both heavy together. Marker = filled circle in the accent with a white check (iOS style), not a thick "donut". Thin separators (0.5 px) between unselected rows, indented on the text side.
- **A single border**: no gray border around a solid button, card with border + strong shadow, or outline inside an outline.
- **Grays**: gray fills only as a subtle layer (≤ 6% ink) or surface #F2F3F5; a flat medium-gray block looks disabled.
- **Pressing**: `scale(.97)` on `:active` in 100–160 ms; list rows get a background (not scale).
- **Easing**: `cubic-bezier(.23,1,.32,1)` to enter, `cubic-bezier(.32,.72,0,1)` for sheets; never `ease-in`; nothing is born from `scale(0)` (use .95 + opacity); a popover grows from the trigger.
- **Type**: large titles with tracking `-0.02em` and line height 1.05–1.15; body with line height 1.45 and at most ~65 characters; emphasis by the weight of the same family (do not mix serif inside a sans title).
- **Numbers**: `tabular-nums` on everything that counts; "R$ 799" with the cents/suffix smaller when it is a hero number (Revolut style `$19.98`).
- **Avatar and icon** with `flex-shrink: 0`; nothing squashed.
- **Dates**: relative up to 7 days, then absolute.
- **The right plural** ("1 student", "2 students").
- **Touch**: targets ≥ 44 px; destructive actions far from the main action.
- **Button label centered and on a single line** (a rule, not taste): `.btn`, `.btn2`, pills and chips have `text-align:center; white-space:nowrap`. If two buttons side by side do not fit with the whole text, **stack them** (full-width column) or shorten the label; never let it break into two lines or align left. It holds in the 3 languages: German is the worst case.
- **Constancy of markers**: a single way of saying "done" in the whole product: a circle in the product's primary color with a white check, on a set, exercise, step, list item and confirmation. Green (`success`) is for status **with text** (pill "Sent", message "Right code"), never for the done circle. Selection (radio, plan) is something else and has its own marker, also the same everywhere. Before delivering, look for two different forms for the same meaning (green check here, black there; pill in one place, text in another) and unify.

### 5b. Finish that holds on every screen, mobile and web (from Stageshow, `craft.md`)

Stageshow's framing is only for the showcase (`showcase-stageshow.md`); the finish holds in the whole app:
- **Text never touches:** ≥ 12 px of breathing room from any edge of a card, row or panel (8 px in a dense list); neighbors with a fixed `gap` of 8–12 px, never the leftover of `space-between`.
- **Nothing almost touching:** edges 1–3 px from each other look like an accident; align exactly or move ≥ 8 px apart. And nothing ends "almost" at the edge: either full breathing room, or it leaves it on purpose.
- **Title and subtitle are one item** (4–6 px between them); the breathing room comes from the padding of the row. More space above a title than below.
- **Label centered on the letter, not on the box:** `text-box: trim-both cap alphabetic` on a pill, button with an icon, initial in the avatar and field.
- **Nested shapes with equal padding** and outer radius = inner radius + padding (it is already the concentric rule).
- **A control hugs the content** (no `flex: 1` with the content at one end); icon and chip with `flex: none`.
- **Aligned columns:** rows of a list share the same grid; a value on the right changes against the right edge.
- **One large number per screen;** the others are lines. A centered value centers the digits, with the currency symbol hanging.
- **Icons from a single set, one stroke, one size;** small ones (≤ 14 px) filled; no hand-drawn glyph; an emoji is not an icon.
- **AI without sparkles, wand, star or purple;** show what it does. **No invented logo** (a letter in a colored square).
- **Dot, badge and ring stay inside the edge** of the content, never cut.
- **A filled button keeps its color on hover** (one step of its own color, it never turns gray).
- **A list is made of a single standard row;** a hand-assembled row is where the padding goes wrong.
- **Every change moves** (a number rolls, the button label changes on the button itself, typed text becomes a chip in place) and the result shows up full, never an empty surface for a quarter of a second.
- **Simplify before polishing:** the smallest number of surfaces and texts that explain the screen; border and badge only when they earn their place.

## 6. Entry flows (sign-in and sign-up)

Study 10–20 real screens first (section 8). The pattern that works (Revolut, Lightyear, the Claude app):
1. **Welcome**: 2–3 short slides (large title + 1 line + image), progress indicator in segments at the top, and **two stacked full-width buttons**: primary "Create account" and secondary "Sign in".
2. **Sign in**: Apple / Google first (full-width buttons with the icon of the provider's brand), then email; or only phone/email with a **magic link or 6-digit code** (separate fields, pasting fills everything, resend with a countdown).
3. **Code**: numeric keyboard, automatic focus, inline error ("Wrong code. 2 attempts left"), with no "Continue" button when the 6th digit already submits.
4. **Permissions** (notifications, photos) requested **at the moment of use**, with a pre-request screen explaining the gain.
5. Navigation: sign-in is a one-way door (back does not go back to sign-in); a sign-in requested by an action opens as a modal and completes the action.
Every package has this flow on mobile (inside screen 6, Active onboarding, or as screens 6a–6c) and a simple sign-in on desktop when there is a panel.

## 7. Motion (with Emil's skills)

- Sheets rise with a short spring (`cubic-bezier(.32,.72,0,1)`, 380–450 ms), background darkens 20%.
- Buttons: scale 0.97 on touch, 120 ms. Tab bar: the pill of the active one slides between icons.
- Numbers change with rolling digits; no fade-in on each card on scroll.
- `prefers-reduced-motion` respected in everything.
- **Ladder of durations by the area that changes** (glass-package, MIT), not by importance: press and focus 0 ms; link hover 100 ms; state (color, background, icon swap) 150 ms; popover and chevron 200 ms; overlay and collapsing region 300 ms; **page switch 260 ms** (on the critical path to the content; it is the shortest crossfade that does not look like a blink); whole theme 400 ms. A piece seen few times in the session (opening, a photo that is the subject) can have its own timing. One house curve for everything makes different elements look like one system.

## 8. Reference research before the key screen

Before the directions (§4.5 of the skill), study real screens of the same kind:
- **Mobbin**, if the preflight marked `mobbin=ok` (`preflight-and-scope.md`; otherwise, the alternative the user chose): search for the reference app (Revolut, Lightyear, Flighty…) and the kind of screen/flow (Onboarding, Logging in, Paywall, Home). Note the *pattern* (skeleton, hierarchy, where the CTA is, how it shows progress), never copy pixels or brands.
- **Appllama** (paid MCP, optional; MIT skills at github.com/Appllama/appllama-skills): 20–30 screens of the category when the MCP is connected.
- Record in `design_brief.py` → References: "take: …; avoid: …" with the app and the screen.
- For the **flows** (full app), the research is per flow and mandatory: `flows.md` §1b.

## 9. What varies from product to product

**9.0 Five design options, chosen by the user** (since v2.15.3; before, it was 4 palettes on a mini screen). The product gets its own style and color from 5 complete options: 2 vivid, 2 elegant and 1 house (this base with the product's primary). The step by step is in `design-options.md`. What holds here:
- `docs/forja/used-palettes.md`: no new product repeats the primary of another;
- the chosen one goes to `design_brief.py`, `tokens.json` and a new line of `used-palettes.md`;
- in the options outside the house one, background, fonts, radii and surface can leave this base (colored background, truly dark, editorial serif, outline in place of shadow), but this file still holds as the **floor**: legibility (§2), glass only on the chrome and never on content (§3), details (§5 and 5b), entry flow (§6), motion (§7) and the checklist (§10).

Within the chosen option, record in `design_brief.py`:
1. **Accent** (one), with measured contrast; different from the last packages of the set to avoid.
2. **Small mark**: its own symbol, monogram or glyph, used like Claude's "spark", small and rare.
3. **Display serif** or none.
4. **Photography** from Codex: light and treatment consistent with the product, always cropped in cards with a 20–24 radius or bleeding under the glass.
5. **Hero number and data vocabulary** of the product.
6. **Mode**: light by default in the house one; dark when the use is at night or "cockpit"-like (e.g. travel, focus, monitoring), or when the chosen option is dark.

The Directions page keeps the 5 options and, below, the 3 structure directions in the chosen style: they vary in structure (what the hero of the screen is, where the action is, density), not in aesthetics.

## 10. Checklist of the base (it goes into the anti-slop pass)

- [ ] Every large figure is a generated image (Codex ok) or SVG by the minimum standard of `figures-and-images.md` §3; no clipart (triangle house with a chimney, stick figure with a ball head, thick outline on a simple shape)
- [ ] Legend of a figure or chart in a grid or on a single line, with no orphan item on the second line
- [ ] Title without automatic hyphenation (`hyphens: auto` only in long body text)

- [ ] Cool gray background, almost white (or dark), and white surfaces; no cream or paper.
- [ ] Inter/Geist in the whole interface; serif only in display; no handwritten font.
- [ ] Body ≥ 15 px on mobile; measured contrast.
- [ ] Glass on all floating chrome (top, tab bar, bottom bar, sheets, menus) and on no content.
- [ ] The product's own primary (chosen, not repeated from another product) and one accent used little.
- [ ] Lists with no card per row; cards only for grouping.
- [ ] One hero number per screen, at most.
- [ ] Real glass tab bar (translucent, rim of light, content behind, active one in a light pill, not a black block).
- [ ] Solid CTA floating alone, with no capsule/rim around it.
- [ ] Inset selections with a concentric radius; no selection touching the edge.
- [ ] Entry flow (welcome → sign in → code) drawn.
- [ ] Details of §5 checked on the capture at 2× (zoom), not only at normal size.
- [ ] No button label breaking the line or overflowing (gate in the browser: `scrollWidth > clientWidth` on `.btn,.btn2,.gpill,.chip,.pill`, ignoring badges and `::after`), in the 3 languages.
- [ ] A single "done" marker (primary + white check); status green is not confused with the primary.

## 11. Component patterns and flow research

- Showcase (pitch, landing, bento, cards, teaser): `showcase-stageshow.md`.

- Reusable components (numeric ruler, charts with a baseline, heatmap, ring with partials, queue board, AI states, component anatomy): `ui-patterns.md`.
- Structure of each flow researched on Mobbin and Appllama before drawing: `flows.md` §1b. The visuals are already decided here; the research is for steps, branches, error and undo.
