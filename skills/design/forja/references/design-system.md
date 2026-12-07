# Design system (craft-system, from diego3g/craft, MIT)

Every Forja package comes out with **a real design system**, not just screens that look alike. It is born right after the art direction (section 4) and before the 9 screens, and every screen uses its pieces.

Origin: `craft-system`, `craft-setup` and `craft-sync` from diego3g/craft (MIT), distilled here. Do not install the plugin (it puts a hook in every session).

## 1. Layers, in this order (craft-system · create)

1. **Foundations**:
   - colors **by role**, never only by value: `bg`, `surface`, `text`, `text-muted`, `border`, `border-hover`, `fill-1`, `primary`, `primary-pressed`, `accent`, `accent-soft`, `focus`, `success`/`warning`/`danger` with `-bg`, and the glass (`glass-bg`, `glass-edge`, `glass-shadow`), in light and dark;
   - type scale named by use (`caption` → `display`), with tracking and line height;
   - spacing in 4 px;
   - radii (the scale of the anti-slop contract);
   - **at most two shadows**, only for things that float;
   - layout widths;
   - motion durations and curves;
   - a "how we write" block (voice, verb + object, numbers).
2. **Interaction rules, once only**, for three families:
   - **with a border**: on hover, only the border darkens;
   - **without a border**: translucent tone;
   - **primary action**: its own ladder.

   For each one: hover, pressed, focus (keyboard only), disabled, loading (keeps the exact size) and selected (stronger than hover and without changing the font weight).
3. **Components, one at a time, in the order the screens need them**. Each with:
   - anatomy: caption with the rule and the reason, and examples;
   - **state matrix**: variants × normal, hover, pressed, focus, disabled, loading, selected;
   - a row in the **component index** (name, variants, screens that use it).

   Minimum for a Forja app: Button (primary, secondary, text, danger, icon only), Circular glass button, Text field, Code field, Chip/filter, Segmented control, List row, Selection group (radio/check), Card, Hero number, Progress bar/ring, Status chip, Avatar, Tab bar, CTA bar, Sheet, Toast, Dialog, Side navigation item and Table row.

With nobody to approve, go straight ahead and leave "to approve" in the delivery. With the user present and in no hurry, show the foundations before the components.

## 2. Firm rules (craft)

| Rule | Why |
|---|---|
| Every color is a token; no loose hex on the screens | A loose value becomes a near-duplicate that nobody changes in one go |
| One icon set | Mixed sets look like mixed products |
| Every interactive piece has a state matrix | A state drawn on the screen never agrees with that of another screen |
| Changed a shared piece: list the affected screens first | Otherwise a "small" change redesigns twenty screens |
| One primary action per screen | Two primaries = the screen did not decide |
| Stacked list and menu items with breathing room, never touching | The highlights merge into a single block |

## 3. Where it lives

1. **Artifact of the Design System type** ("<Product> · Design System"), created with `create_from_type` (type "Design System"):
   - `project/README.md` (the brand book), `project/tokens.json` (lists, in the format of the type), `components/<Comp>/README.md` (with the **anatomy**: named parts and the `data-slot` of each one, as in Kobra) and `preview.html` with each state matrix, `components/bundle.css` with the classes, and the cover (`components/Cover/preview.html`);
   - follow the instructions `create_from_type` returns.
2. **Installed in the canvas** of the package, as the Design type requires (step 4):
   - `project/ds/<folder>/tokens.json` copied from the system;
   - an entry in `designSystems` in `canvas.json`.

   The Theme menu of the canvas then shows the tokens.
3. **"Design system" pages on the canvas**: Foundations, Interaction rules, Components (matrices) and Index, drawn with the pieces themselves.
4. **In the code of the screens**: the colors and measures come from `var(--token)`, generated from `tokens.json`. The audit pass (section 4) counts the loose hex values.
5. **In the handoff**:
   - `DESIGN.md` with the link of the system and the component index;
   - `tokens.json` alongside, for Claude Code to generate the tokens of the app (craft-sync: the code becomes the source after the implementation).

## 4. Audit (craft-system · audit), before delivery

Report by severity:
- loose hex values outside `tokens.json`;
- near-duplicates (`#f3f3f6` × `#f2f2f5`);
- radii and spacings off the scale;
- pieces without a state matrix;
- screens using a local variation instead of a variant.

In Forja, the builder is the agent itself, so fix everything that is mechanical and report the rest. In a package of the user's that already exists, only report and wait for them to choose what to fix.

## 5. Lesson from a real product

In the matrix, a glass piece **needs real content behind it**: a photo of the product cropped in the cell. Loose shapes (colored dot + gray bars) look like a defect, and text behind it becomes noise. In the Design System artifact, upload the photo as an asset and use the `/_blob/` URL in the previews.
