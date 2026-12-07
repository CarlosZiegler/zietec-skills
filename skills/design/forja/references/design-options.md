# 5 design options (since Forja v2.15.3; taste block, own packages measured and board since v3.1)

Detail of section 4.2 of `SKILL.md`. It replaces the choice between 4 palettes applied to a mini screen (v2.10). The user chooses between **5 complete design options**: style and color, not only the accent. Two are more vivid, two more elegant and one is the house base in the colors of the product. All are refined. "Vivid" does not mean loud, and "elegant" does not mean dull.

It runs after the research (section 1) and the design brief (4.1), before the structure directions (4.5) and any screen.

## 1. Look at the competitors first

Before drawing, look at the visual language of 3 to 5 competitors and of 1 or 2 quality references outside the category. Sources:
- Mobbin, if it is `ok` in the preflight;
- the sites and the screenshots of the App Store and of Google Play;
- review videos.

Note in `build/visual_references.py`, per competitor:
- dominant palette;
- font family;
- shape (radii, outline or fill);
- density;
- surface treatment (glass, solid, shadow);
- mood;
- what to take and what to avoid.

Close with two lines:
- **What the category repeats**: for example, "all in navy with white cards", or "all in lime green with a rounded font";
- **Where there is room**: what none of them does and that fits the product.

No copying of a competitor's palette, logo or layout: the note is for positioning, not for imitating.

**Measure instead of looking: `extract-taste`** (ibelick/skills, MIT). The skill turns a site, image or video into a canvas of its "taste", with measured numbers:
- values by role (`--taste-ground`, `--taste-ink`, `--taste-accent`, `--taste-sans`, `--taste-radius`, `--taste-ease`);
- 3 to 6 one-line rules with a number ("titles 500 at 44/46, tracking −0.025em");
- palette with the share of each color;
- fonts and type scale;
- the "signature moment".
Use it on the 2 or 3 competitors that weigh most and on one quality reference, and take the values and the rules to `visual_references.py`. The 5 options position themselves against numbers, not impressions ("they all use ink #0B1B2B and radius 6; option 2 escapes with…").
- **Who runs it**: it is third-party code. Only with the user's ok, installed from the official repository (`npx skills add ibelick/skills --skill extract-taste`), preferably on their computer (site mode needs Node, Chrome and access to the sites; in the cloud the shell does not reach the sites). In the session, use the skill's own "Without Chrome" path: the screenshots of the competitors (the user's Chrome, Mobbin, App Store) read as images and the public CSS read through WebFetch, with the values measured by eye marked with `≈`.
- **Fonts**: a paid font of the source becomes the closest open one, noted in "Swaps". The competitor's font files are never copied.
- **Images of the competitor**: they show up only on the reference canvas (the `source.<ext>`, which does not go to the repository or to the package). No piece of the package uses their name, logo, text or photo.

**What was measured becomes a taste block per reference** (since v3.1). In `build/visual_references.py`, each measured competitor and each quality reference carries, besides the fields above, the block in the format of the header of an `extract-taste` canvas:

```
Feels:  dense and technical; dark background, almost no color; motion you barely notice
Rules:  - Ink #ededed / #a1a1a1 / #6e6e6e on #0b0b0c; never pure white text
        - Titles 500 at 44/46, tracking -0.025em; body 15/24 at 400
        - One text column ≈ 45% of the width, on the left; sections 3× the inner space
Swaps:  none
Avoid:  saturated accent outside status, shadow on a dark background, weight above 500
```

- 3 to 6 rules, **one line each** (up to 130 characters), **each with a number**.
- A rule only goes in if a capable model, hearing "make it look like this", would get it wrong without it: an odd weight, a tracking, a tinted gray in place of pure gray.
- Exact numbers for type, color, border and time. **Layout in proportion and relation** ("column ≈ 45% of the width", "the image bleeds off the right edge"), never in coordinates: the rule has to fit a page the reference never had.
- A value read by eye carries `≈`.

**Your own packages are measured too** (since v3.1). Before the table of the 5, read the earlier packages of the same owner that they praised (`state/keepers.json`, when the product has a history, and what they said in the conversations: "this one is an 8", "I liked this screen"):

- the values come **from the code, not from the screenshot**: the `brand.py` and the `tokens.json` of the package say the ink, the type scale, the radii, the shadows and the curves. Code you have is worth more than any measurement;
- write a taste block for each praised package in `visual_references.py`, with `origin: "own"`, and what the owner said about it in one line;
- use: the **house** option starts from those numbers (what they already approved in type, density, radius and motion) and swaps what belongs to the product (primary, small mark, figure). The other four say in `position` how they move away from it;
- what is **not** repeated still holds: the primary and the small mark of an earlier package do not come back (`docs/forja/used-palettes.md`).

Without an earlier praised package, the house option starts from `base-style.md`, as before.

## 2. The table of the 5 (before drawing)

Write in `build/options.py` one row per option:

| Field | What goes in |
|---|---|
| name | descriptive and short ("Coral and ink", "Night editorial"), never "A/B/C" |
| family | `vivid`, `elegant` or `house` |
| mood | 2 to 3 words + "never look like" |
| position | how it places itself against the competitors (follows the category, escapes it, takes the empty space) |
| palette | background, surface, text, secondary text, primary, accent, success, error; light and, if it makes sense, dark |
| fonts | interface + display (serif, grotesque, mono) |
| shape | radius scale, outline or fill, stroke thickness of the icons |
| surface | glass (where), solid, shadow; never glass on content |
| density | airy, medium or dense |
| motion | the signature (e.g. "number that counts", "sheet with a short spring", "hard cut") |
| cost/risk | what it requires or risks (e.g. "a strong photo to work", "contrast of the coral on white") |
| taste | the **Feels / Rules / Swaps / Avoid** block of the option (format of section 1), in `build/taste.md`: a title `## <n> · <name>` and the block below |

Rules of the mix:
- **2 vivid**: saturated color as identity, in blocks, in the hero number, on whole surfaces, in duotones. Never in a wash gradient, glow or gradient text. Examples of direction (not of value): strong primary color with dark ink; two complementary tones in blocks; colored background with white cards.
- **2 elegant**: restraint. Deep or warm neutrals, a discreet accent (metal, wine, petrol, olive), editorial serif in the display, more breathing room, thin lines. Examples: light editorial; truly dark (nocturnal, premium); monochrome with one accent.
- **1 house**: the base of `base-style.md` (native minimal with glass, Inter/Geist, cool gray, in the style of Claude, Revolut and Flighty) with the product's own primary.
- **Real difference**: each pair of options differs on at least 3 of these axes: color family, font pair, shape, density, surface and mode (light or dark). Two options that only swap the color are a single option.
- **No repeating earlier products**: the primary and the small mark do not repeat the recent packages (`docs/forja/used-palettes.md` and the `brand.py` of the local builds).
- **The user's request rules**: if they said "bright colors connected to the church" or "something premium", the 5 are still different, but all of them answer the request; say how each one answers it.

**The taste block is the contract of the option** (since v3.1). The table describes; the block is what the builder obeys, and it is what keeps the option from drifting to the house base on the tenth screen. Write the 5 in `build/taste.md` **before** drawing and check:

```sh
python3 <forja>/scripts/taste_check.py build/taste.md --min 5
```

The gate fails on a rule without a number, a rule of more than one line, a coordinate in place of a proportion, fewer than 3 or more than 6 rules, a block without `Swaps` or without `Avoid`, and two options with the same rules (they are a single option). A rule that shows up in all 5 is the house floor (section 3), not what differentiates: the gate warns and it leaves the block. Each key screen is built **from the block**, not the other way around; if the screen asks for something the block forbids, change the block and say why. `delivery_check.py` requires `build/taste.md` as a step of the first stage.

## 3. The refinement floor (it holds for all 5)

- Measured contrast (`scripts/contrast.py`): text ≥ 4.5:1, large text and UI ≥ 3:1, in each palette. A light brand color never becomes text on white; create the dark variant.
- Legibility of the base: body ≥ 15 px (16–17 on mobile), nothing handwritten, `tabular-nums`, no uppercase label.
- Anti-slop contract (`anti-slop.md`): one accent per screen, one family of grays, radius scale, one set of stroke icons, no emoji, no eyebrow, no italic word in the title, no arrow at the end of a link.
- Details of `base-style.md` §5 (the ones that separate an 8 from a 10) in all of them, not only in the house one.
- A well-made vivid one uses color with intention: one field of color, one number, one surface; the rest holds back. A well-made elegant one has hierarchy by size and weight, not by color.

## 4. Building and showing

- **One sheet of pieces per option, not a single screen** (since v3.2; `option-pieces.md`): the key screen (the one that sells the product most: first value or overview), at real size and with motion, and next to it the real components of the product in that style, with the states side by side: palette with the share of each color, fonts and type scale, buttons, fields, selection, list, hero-number card, navigation and the signature moment (plus sheet, feedback and application; with web in scope, the same screen at 1440). Same pieces, same order and same data in all 5. The template is `scripts/options_template.py` and the gate, `scripts/pieces_check.py`.
- One self-contained HTML per option (`build/options/<n>-<name>.html`), joined with the picker:
  ```sh
  python3 <forja>/scripts/picker.py out/options.html build/options/1-coral.html:"Coral and ink · vivid" … --title "<Product> · 5 options" --recommended 3
  ```
- **The file opens on the board** (since v3.1): the 5 side by side, each with the name on top, with zoom (⌘/Ctrl + scroll or pinch) and pan (drag or scroll). It is where you compare and mix: clicking the name copies "2 · Two tones" to paste in the answer. A double click on an option, or the number key, opens it **on its own**, at real size and with the motion; `Esc` or `B` goes back to the board, `0` fits everything. The board is for comparing; **the choice is confirmed by looking at the option on its own**, because nobody judges type or motion when it is shrunk.
  - `--width` and `--height` give the size of each option on the board (default 1280 × 860; the height grows to the content). Mobile only: `--width 520`.
  - **By piece** (since v3.2): the pill at the top has "All" and one button per piece. Choosing "Buttons" crops each option to its buttons and puts the five side by side; `[` and `]` switch pieces. Invite the person to look piece by piece before answering, and accept the mix by piece ("the buttons of 2 with the typography of 4").
  - `--open single` goes back to the old behavior (one at a time). The 3 structure directions (4.5) use the same picker.
- Run `slop_check.py` and `contrast.py` on the 5 before showing, `taste_check.py` on `build/taste.md` and `pieces_check.py build/options/*.html --json state/pieces.json`.
- **Stop** (user present): send `out/options.html` with SendUserFile (`display: render`) and ask with AskUserQuestion. The recommended one goes first, with the reason in 1 line. They can mix ("palette of 2 with the font of 4"): apply the mix on a sixth screen and confirm before going on.
- **Rejected all 5**: ask what bothered them, rewrite the table with the reason and diverge again. Do not adjust the same ones.
- **Nobody to answer** or a batch: follow the recommended one and say so at delivery.

## 5. After the choice

- The tokens of the chosen option become `brand.py` (colors by role, fonts, radii, shadows, motion) and the Design System (`design-system.md`).
- The **taste block** of the chosen one goes to `design_brief.py` and, in the handoff, to the "Taste" section of `DESIGN.md` (`launch-and-handoff.md`). In a mix ("palette of 2 with the font of 4"), rewrite the block of the sixth screen and run `taste_check.py` again. The blocks of the discarded ones stay in `build/taste.md`, with the reason in Decisions.
- Record in `design_brief.py` → Decisions ("Option 3 · Coral and ink, chosen on <date>; discarded: …, because …") and add the primary to `docs/forja/used-palettes.md`.
- On the canvas, the **Directions** page keeps the 5 options on one row (the chosen one marked in the caption) and, below, the 3 structure directions (4.5).
- The 3 structure directions are made already in the chosen style. If the user asks for fewer stops ("build it directly"), skip the stop at the directions and follow the recommended structure; the 5 options are never skipped with the user present.
