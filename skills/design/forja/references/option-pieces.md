# The options in real pieces (since Forja v3.2)

Detail of section 4.2 of `SKILL.md`, after `design-options.md`. It holds for the 5 design options and, in the chosen style, for the 3 structure directions.

**Nobody chooses a style by looking at a palette.** They choose by seeing the components of their own product in that style: the button they will press every day, the field with an error, the list row, the large number. A single screen hides almost all of that. That is why each option is shown as a **sheet of pieces**: the key screen and, next to it, the real elements, rich in detail, with the states side by side, in the manner of an `extract-taste` canvas (ibelick/skills, MIT).

Three sources, distilled here (nothing copied):
- **`extract-taste`**: a piece named "Kind · what it shows", states side by side, value in a caption only in the palette and the type, one signature moment and one application piece;
- **Stageshow** (`showcase-stageshow.md`): it looks like a real product, simplified to what the viewer needs; 3 to 7 real words per piece where the eye lands; one large number; icons from a single set; no invented logo or system chrome from memory;
- **component libraries** (`ui-patterns.md`; bencho.dev as a gesture checklist): each piece responds to its gesture (press, drag, type, select, loading).

## 1. The standard set

One `<section data-piece="<id>" data-piece-name="Kind · what it shows">` per piece, in this order. The first ten are mandatory in a mobile app; with web in scope, `web` too.

| id | Piece | What it shows | Minimum |
|---|---|---|---|
| `screen` | Key screen | the screen that sells the product most, at 390, with the data of the single source of truth and the motion | the whole screen, with no drawn status bar |
| `palette` | Palette | a strip with each color at the width of the share it takes on the key screen; below, hex, role and share | every color the screen uses, none extra |
| `type` | Fonts and scale | one "Aa" per family, with what it is for; then each text style in use, from largest to smallest, on a line of real text, with `role · weight · size/line · tracking` | every style of the key screen |
| `actions` | Buttons | the primary and the secondary action of the product, with the real label, at rest, pressed, focus and loading or disabled; plus the quiet action and the destructive one | 4 states (`data-state`), a real `<button>` |
| `fields` | Fields | one empty field, one in focus and filled, one with an error and the message, search and select | 3 states, a real `<input>` or `<select>` |
| `selection` | Selection | segmented control, chips, and the toggle with the text that explains it | 2 states |
| `list` | List | the row of the product at rest, selected, done (with Undo) and the empty state | 2 states |
| `card` | Data card | the hero number of the product and a datum with a small chart | the number is the one of the key screen |
| `navigation` | Navigation | top and tab bar (mobile); side and top (web) | `<a>` or `<button>`, the current item marked |
| `signature` | Signature moment | the movement that belongs to this option, in a calm loop with a pause between rounds and a Pause button | `prefers-reduced-motion` shows the end, still |
| `sheet` | Sheet or dialog | the confirmation of the main action | recommended |
| `feedback` | Feedback | toast with Undo, notice (offline), skeleton in the shape of the content, progress | recommended |
| `application` | Application | the option on something the key screen does not have: notification, widget, email, empty state | recommended |
| `web` | Web screen | the same screen at 1440, real size | mandatory with web in scope |

An extra piece is welcome when the product asks for it (a map, a player, a queue chart: `chart`, `empty`), as long as it is in all 5.

**Web only**: `screen` is the screen at 1440; `navigation` is the side and the top; add a table piece if the product lives in tables, and the screen at 390 goes in as an extra piece.

## 2. What makes the piece real

- **Content of the product.** People, values and labels come from `build/scenarios.py`. The label of an action is the same in every piece ("one label per action"). No "Button", "Label", "Lorem ipsum" or "Title".
- **The same data in all 5.** Same order, same text, same number. With different data, you compare the content, not the style.
- **Real elements.** `<button>`, `<input>`, `<select>`, `<a>`: hover, pressed and focus really work. The states that cannot be seen without interacting also show up still, side by side, each with `data-state` and a small caption.
- **Rich, not full.** Each piece shows one thing. 3 to 7 real words where the eye lands; one large number per piece; the rest is support.
- **Value in a caption only in the palette and the type.** The other pieces show the thing itself: never "opacity 0 → 1" or "#0A0A0A" in place of the content.
- **No gray box.** A figure is a generated image (`codex-images.md`), a drawing by the standard of `figures-and-images.md`, or it does not exist. Skeleton only in the `feedback` piece, in the shape of the content.
- **The option changes the form, not only the color.** Radius, density, surface, font pair, how the card separates from the background (border, shadow, hairline or nothing). The taste block (`taste_check.py`) says what changes; the pieces show it.
- **Size of use.** Pieces from 320 to 720 px wide; `screen` at 390; `web` at 1440. Nothing shrunk to fit.
- **House floor** in all of them: measured contrast, 44 px touch target, visible focus, `tabular-nums`, one set of stroke icons, no emoji.

## 3. How to build without redoing it five times

The template is in `scripts/options_template.py`. Copy it to `build/options/pieces.py`:

1. Write the **content of the pieces once**, with the product's data.
2. Write the **5 options** as tokens by role (colors, fonts, radii, spacing unit, curve and duration) plus the structure CSS of each one (what it does differently in the card, in the list, in the bar).
3. Generate the 5 HTML files and join them in the picker.

```sh
python3 build/options/pieces.py build/options
python3 <forja>/scripts/pieces_check.py build/options/*.html            # with web in scope: --web
python3 <forja>/scripts/taste_check.py build/taste.md --min 5
python3 <forja>/scripts/picker.py out/options.html build/options/1-….html:"Name · family" … --recommended 3 --width 1380
```

Run directly, the template generates the 5 options of a fictional product (Vaso, plant watering), which serve as the yardstick for finish. **Do not copy its colors, fonts or content.**

## 4. How the person sees and chooses

`picker.py` opens on the board with the 5 sheets side by side. At the top, a pill with **All** and one button per piece:

- choosing **Buttons** crops each option to its buttons and puts the five side by side. This is where the choice happens: the same component, five styles, same data;
- `[` and `]` move to the previous and the next piece; `0` fits everything;
- clicking the name of an option copies the name ("2 · Two tones"), for the mix ("the buttons of 2 with the typography of 4");
- a double click opens the option on its own, already scrolled to the piece that was in focus.

In the question (AskUserQuestion), invite them to look piece by piece before choosing, and accept a mix **by piece**: the sixth sheet joins the chosen pieces, the taste block is rewritten and the two gates run again.

## 5. The gate

`scripts/pieces_check.py` reads the HTML files (with no browser) and fails with: mandatory piece missing, options with different sets or orders, piece without a name in the format, empty piece, too few states, control that is not a control, generic text, placeholder image, and animation without `prefers-reduced-motion`. It warns when the same piece has different texts across options.

`delivery_check.py` requires `state/pieces.json` (the `--json` output of the gate, with 0 FAIL) as a step of the first stage.

## 6. After the choice

The pieces of the chosen option are the start of the Design System (`design-system.md`): each one becomes a component with anatomy and a state matrix. Those of the discarded ones stay in `build/options/`, and the **Directions** page of the canvas keeps the sheet of the chosen one and a row with the other four.
