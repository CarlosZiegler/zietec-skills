# ui-craft rules

Each rule has an id (to cite in a review and a PR), what to do, the number and how to check. "auto" at the end means `scripts/audit.py` measures it by itself.

Read only the block the task asks for. The order of the blocks is the order in which the decisions come up in a project.

---

## A. Before drawing

**A1 · Feature before the shell.** Draw first the screen that does the main job (the booking form, the list of orders), not the navigation, the header or the overall layout. The shell only shows up when there are already 3 real screens for it to serve.
Check: the first screen produced solves a task of the user.

**A2 · Low fidelity first.** First pass in shades of gray, with no color or shadow. The hierarchy has to work with size, weight, space and contrast only. Color comes in later, to reinforce.
Check: screenshot in grayscale; the main thing is still seen first.

**A3 · Small, real scope.** Draw the version that can be delivered and mark what is "later". One screen that works is worth more than five with states missing.
Check: each screen drawn has its states (D. States).

**A4 · Personality decided.** Choose three signals beforehand: font (serif = serious and editorial, geometric = friendly, grotesque = neutral and technical), radius (0–2 px formal, 6–8 px neutral, 12–16 px friendly) and dominant color. Keep the three everywhere.
Check: a single base radius per app (plus the pill, if there is one) and at most 2 font families.

**A5 · Limited choices.** Never invent a value on the spot. Size, space, color, shadow, radius and weight come from scales defined beforehand (`references/tokens.md`, `scripts/tokens.py`).
Check: no value outside the tokens in the code (grep for loose hex and px). auto (space and type)

---

## B. Hierarchy

**B1 · Not everything is equal.** On each screen there is one primary element, a few secondary ones and the rest is tertiary. Write down which they are before styling.
Check: you can point to the primary one in 1 second (blur test).

**B2 · Size is not the only lever.** Use weight (400 and 600–700; avoid 300 in UI text) and color (3 levels of text) before increasing the font. A large thin title loses to a medium strong one.
Check: at most 3 text colors per screen: primary, secondary and tertiary.

**B3 · Emphasis by stepping back.** When something does not stand out, make the neighbors quieter instead of shouting louder. E.g. inactive menu items in the secondary color, not the active one in a loud color.
Check: the active element is the only one with the highlight color in the group.

**B4 · No gray text on a colored background.** Gray on color looks faded and dirty. Use the color of the background in another tone (lighter or darker, same hue) or white/black with transparency only over a photo.
Check: secondary text on a colored background uses the hue of the background. auto (contrast)

**B5 · A label is the last resort.** "Email: ana@x.com" becomes just "ana@x.com"; the format already says what it is. When you need one, join label and value ("12 open orders") instead of "Open orders: 12". In dashboards where the user looks for the label, make the label small and the value strong.
Check: no "Label: value" pair where the value explains itself.

**B6 · Visual hierarchy ≠ document hierarchy.** Use h1/h2 by semantics and style by role. The title of a section of a dashboard should often be small, not large.
Check: the semantic tag is right and the visual size follows the role, not the tag.

**B7 · Weight and contrast balance each other.** A solid icon weighs more than text: put the icon in a softer color. A thin border disappears: compensate with more width (2 px) instead of a darker color.
Check: icons next to text do not steal attention from the text.

**B8 · Action by importance, not by semantics.** A secondary "Delete" on a page is not a solid red button. Solid red only in the confirmation, when deleting is the main action there.
Check: a single primary (solid) button per action area. auto

---

## C. Space and layout

**C1 · Start with too much space.** First pass with generous space; then tighten until it is right. Tightening is easier than opening up space.
Check: between sections there is at least 2× the space there is inside a card.

**C2 · Non-linear spacing scale.** The values near zero are close together and the large ones are spread out, with jumps of ~25% or more: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128. Nothing off the scale.
Check: ≥ 90% of the spacings are from the scale. auto

**C3 · Group by space.** The space between elements of a group is much smaller than the space between groups (at least 2×). A form label sits closer to its field than to the field above.
Check: no ambiguous space (the same value within and between groups).

**C4 · You do not have to fill the screen.** If the content asks for 600 px, use 600 px. Forms and texts have their own maximum width; do not stretch to 1440.
Check: form ≤ 560 px, running text ≤ 75 characters.

**C5 · The grid is not law.** Sidebars and cards have a fixed width that makes sense (sidebar 240–280 px), and the flexible content takes the rest. Do not force everything into percentages of 12 columns.
Check: the sidebar does not change width between 1280 and 1920.

**C6 · Relative size does not scale.** Titles do not shrink in the same proportion as the body on small screens: a 48 px h1 becomes 28–32 px on the phone, while the body stays at 16 px. Button padding is not proportional to the font: large buttons get more horizontal than vertical padding.
Check: h1 on mobile between 1.6× and 2× the body.

**C7 · Proximity shows belonging.** More space above a section title and less below, so it connects to the content it introduces.
Check: margin above the title ≥ 2× the margin below.

---

## D. Text

**D1 · Closed type scale.** 5 to 7 sizes for the whole app, hand-picked to give whole numbers: 12, 14, 16, 18, 20, 24, 30, 36, 48 (choose a subset). Never nested `em`.
Check: ≤ 6 distinct sizes per screen, all from the scale. auto

**D2 · Good, tested fonts.** For UI, a sans with at least 5 weights and a generous x-height (Inter, Geist, IBM Plex Sans, Manrope, DM Sans, Figtree, Public Sans). In doubt, a single family. Avoid display fonts in interface text.
Check: body in a family with ≥ 400 and 600 available.

**D3 · Line width.** Running text between 45 and 75 characters per line (`max-width: 65ch` is a good default).
Check: no paragraph with more than 80 characters per line. auto

**D4 · Proportional line height.** Body 1.5–1.6; small text (≤ 14 px) up to 1.6; large titles 1.1–1.25 (the larger the font, the smaller the line height). A long line asks for more line height.
Check: line-height ÷ font-size within the range of the size. auto

**D5 · Baseline, not center.** When texts of different sizes sit side by side (title and "See all" link), align by the baseline (`align-items: baseline`).
Check: in headers with two sizes, `align-items: baseline`.

**D6 · Not every link needs color.** In lists and navigation where almost everything is clickable, use weight or a darker color and underline on hover. Link color is for links inside running text.
Check: a list of links does not turn all blue.

**D7 · Alignment by reading.** Text on the left (in LTR); center only short blocks of up to 2–3 lines. Numbers in a table on the right and with `tabular-nums`. Never justified without hyphenation.
Check: no centered paragraph with more than 3 lines. auto (numbers)

**D8 · Letter spacing.** Large titles with negative tracking: −0.01em from 24 px, −0.02em from 36 px and up to −0.04em in display (≥ 60 px). Small UPPERCASE text with positive tracking (+0.05 to +0.12em) and weight ≥ 500; never uppercase in long sentences. Body at the font's default.
Check: every `text-transform: uppercase` has letter-spacing ≥ 0.05em. auto

**D9 · Weights with intention.** Two weights in normal text (400 and 600), a third (700) only for titles. Nothing below 400 at UI sizes.
Check: no text < 16 px with weight < 400.

---

## E. Color

**E1 · Think in hue, saturation and lightness.** Adjust color in HSL or OKLCH, never "by eye" in hex. To generate perceptually uniform tones, prefer OKLCH (`scripts/tokens.py`).
Check: the palette comes from a generator or from tokens, not from hex values chosen one by one.

**E2 · More colors than it seems, all defined beforehand.** Grays: 9–11 tones. Primary: 9–11 tones. State colors (success, warning, danger, info): 5–9 tones each. Never `lighten()` or `darken()` on the spot.
Check: every color used is in the tokens; ≤ 3 hues besides the grays. auto (count)

**E3 · Build the tones from the ends.** Choose the base tone (good as a button background), the darkest (good for text) and the lightest (good for an alert background), and fill in the middle. Adjust by eye afterward; the numbers are a starting point.
Check: tone 50 works as an alert background and 900 works as text on it, with contrast ≥ 7:1.

**E4 · Lightness kills saturation.** Very light and very dark tones lose color: increase the saturation (or the chroma) at the ends. To darken, shift the hue a little toward red or dark blue; to lighten, toward yellow. It comes out richer than only changing the lightness.
Check: tone 900 still looks like the same family, not brown or gray.

**E5 · Grays with temperature.** Pure gray looks dead. Give it 2–10% saturation toward the brand color (blue = cool, yellow/orange = warm) and keep the same temperature in every tone.
Check: grays with chroma > 0 and the same hue across the scale.

**E6 · Contrast with good taste.** Normal text ≥ 4.5:1 and large text (≥ 24 px, or ≥ 18.66 px in bold) ≥ 3:1. In APCA (a design guide, not a standard), aim for Lc 75 for body (ideally 90), Lc 60 for secondary content text, Lc 45 only for large titles and never below Lc 30. Interface elements that are not text (input border, action icon) ≥ 3:1. When white text on a colored background does not pass, invert: light background of the hue and dark text of the hue.
Check: every visible text passes the contrast. auto

**E7 · Color never alone.** Status, error, positive/negative and chart series also speak with an icon, text or shape. Colors that have to be told apart also differ in lightness.
Check: each status badge has text; each error has a message.

**E8 · One highlight color per area.** The primary color marks actions and the active state; if it is on everything, nothing stands out. A colored section background counts as a highlight.
Check: the primary color covers < 10% of the area of the screen (photos aside).

---

## F. Depth

**F1 · One light source.** The light comes from above. Raised elements get a lighter border/shadow on top (1 px inset with white at 10–20%) and a darker shadow below. Sunken elements (inputs, tracks) invert it.
Check: every shadow is offset downward (offset-y > 0), never to the side.

**F2 · Shadow shows elevation.** Shadow tinted with the hue of the brand (not pure black) and low opacity (0.04–0.14). Define 5 levels and use them by the height of the element: 1 button/card at rest, 2 dropdown, 3 sticky popover, 4 modal, 5 toast above everything. Higher = larger, more diffuse and farther shadow.
Check: ≤ 5 distinct shadows in the app, each of one level. auto (count)

**F3 · Shadow in two layers.** One large, soft shadow (ambient light) and one small, short and darker one (contact with the surface). At high levels, the contact layer disappears.
Check: levels 1–3 have two layers.

**F4 · Depth without shadow.** Lighter than the background = closer; darker = farther. In flat design, use background tones and short solid shadows (no blur) to give layers.
Check: cards on a light-gray background are lighter than the background.

**F5 · Overlapping creates layers.** A card that leaves the limit of the background block, an image that crosses two sections or an avatar with a ring in the background color over another give depth without shadow.
Check: (taste) at least one point of overlap on marketing screens.

**F6 · Shadow in dark mode.** In dark, a shadow hardly shows: show elevation by lightening the surface (one tone up per level) and with a subtle 1 px border.
Check: in dark, raised surfaces are lighter than the background.

---

## G. Separation and finish

**G1 · Fewer borders.** Before adding a border, try: level 1 shadow, backgrounds in different tones, or more space. A border on everything leaves the screen cluttered.
Check: at most one kind of separator per region; cards without border AND shadow at the same time (choose one).

**G2 · Improve the defaults.** A bulleted list becomes icons or checks; a quote gets large decorative quotation marks; a link gets a custom underline; checkbox and radio get the brand color (`accent-color`).
Check: no `<ul>` of features with the default bullet on a landing page.

**G3 · Color with accent borders.** A 3–4 px band in the brand color at the top of a card, on the left of an alert or under the active menu item gives color without tinting the screen.
Check: (taste) alerts use a side border or a tinted background, not both strong.

**G4 · Backgrounds with intention.** To break the monotony: alternate section backgrounds (two tones), use a gradient of two nearby hues (≤ 30° apart) or a repeated pattern in low contrast. No rainbow gradient.
Check: gradients with nearby hues.

**G5 · The empty state is the first impression.** Every list and panel has a drawn empty state: illustration or icon, one sentence about what will show up there and the action that creates the first item. Hide filters and tabs that are no use with zero items.
Check: each list has an empty state with an action.

**G6 · Think outside the box.** Not every piece of data is a table. A dropdown can have sections and icons; a table can have rows with two lines of text and an avatar; radio options can be selectable cards.
Check: (taste) the important choices use selectable cards instead of a native select.

---

## H. Images and icons

**H1 · Good photos or none.** A generic stock photo looks fake. Use a real photo, consistent illustration or nothing. In Forja, images through Codex (`references/codex-images.md`).
Check: all the images of a set have the same style and light.

**H2 · Text over an image with stable contrast.** Dark overlay (black at 40–60%), gradient in the region of the text, image with less contrast/brightness or a very diffuse text shadow. The text passes 4.5:1 at any point of the photo.
Check: contrast measured at the worst point of the image behind the text.

**H3 · Everything has the right size.** An icon drawn for 16–24 px looks crude at 64 px: for large sizes, put the small icon inside a shape with a background. Logo and screenshots are not shrunk to the point of being unreadable; use a crop.
Check: UI icons at 16, 20 or 24 px; above 32 px, icon inside a container.

**H4 · User content is unpredictable.** Uploaded avatars and photos sit in a box of fixed proportion with `object-fit: cover`. Photos with a background similar to that of the UI get a subtle inner shadow (inset 1 px, black at 10%) so they do not bleed.
Check: every user image with `aspect-ratio` and `object-fit`. auto

**H5 · Icons from a single family.** One set (Lucide, Phosphor, Heroicons) with the same stroke (1.5 or 2 px) and the same style (line or solid). No emoji as an interface icon.
Check: no emoji in a button, menu or title.

---

## I. Components

**I1 · Button hierarchy.** Primary (solid, 1 per area), secondary (outline or soft background), tertiary (text only). Destructive follows the same hierarchy. Height 40 px on desktop, 44–48 px for touch; horizontal padding ≈ 2× the vertical.
Check: one solid per group of actions. auto

**I2 · Touch targets.** At least 44×44 px for touch and 24×24 px with a pointer; if the visual is smaller, enlarge the clickable area. Between two targets, at least 8 px.
Check: auto (with `--mobile`)

**I3 · Forms.** One column; label above the field; a placeholder does not replace a label; field with a height of 40–48 px and font ≥ 16 px on the phone; the width of the field suggests the size of the answer (short postal code, long name); error below the field, in text, without erasing what was typed; the submit button says the result.
Check: no input without a `<label>`; input font ≥ 16 px on mobile.

**I4 · Tables.** Numbers aligned right with `tabular-nums`; header in secondary text, not in heavy bold; rows of 44–56 px; light separators or soft zebra, not a full grid; row action on the right.
Check: auto (numbers)

**I5 · Cards.** Padding of 16–24 px; inner radius = outer radius − padding; one primary action at most; title, metadata and action in three levels of hierarchy.
Check: concentric nested radii.

**I6 · Modals and overlays.** Width 400–640 px; background darkened by 40–60%; a title that says the action; buttons in the footer with the primary at the end; it closes with Esc and a click outside (except in a form with typed data).
Check: focus goes to the modal and comes back on close.

**I7 · Navigation.** Active item with 2 signals (weight + color, or background + color); at most 7 items at the first level; icons in the sidebar all with a label.
Check: the active one stands out in grayscale.

**I8 · States of every component.** Rest, hover, visible focus (2 px ring with 2 px of offset), active, disabled (opacity 40–50% and no pointer), loading (keeps the label and shows a spinner), error.
Check: visible focus on every control (Tab through the screen).

---

## J. Dark mode

**J1 · It is not inverting.** Very dark gray background (not pure black): #0B0B0C to #18181B. Main text at 90–95% lightness, not pure white.
Check: dark background with lightness between 4% and 10%.

**J2 · Lower saturation.** Brand colors come out 10–20% less saturated and a little lighter in dark, otherwise they vibrate.
Check: the primary of dark is a lighter tone of the same hue.

**J3 · Elevation by light.** Each level of surface is one tone lighter (see F6). 1 px borders with white at 6–10%.
Check: 3–4 tones of surface in dark.

**J4 · Contrast in both themes.** Every text/background pair passes in light and in dark. Test both.
Check: auto (run the audit in both themes).

---

## K. The mistakes of "AI-made UI"

| Symptom | Rule | Fix |
|---|---|---|
| Purple-blue gradient on everything, background with a "glow" | E8, G4 | One dominant brand color; gradient only of neighboring hues and in one place |
| All cards equal, in a grid of 3, with an icon in a circle | B1, G6 | One highlight; vary the size; icon inside a shape only when it helps |
| Everything centered | D7 | Text on the left; center only for blocks of up to 3 lines |
| Five similar title sizes | D1 | Closed scale, jumps ≥ 25% |
| Pure gray, with no temperature | E5 | Grays tinted by the brand |
| Border AND shadow AND background on each card | G1 | One separator per region |
| Solid buttons side by side | I1, B8 | One primary; the rest secondary or text |
| Spacings of 13, 17, 22 px | C2 | Spacing scale |
| Unreadable light-gray text | E6 | 4.5:1 |
| Emoji as an icon | H5 | One icon family |
| Uppercase eyebrow above every title | B1, D8 | Only when it helps to navigate; with tracking |
| "Label: value" on everything | B5 | The value explains itself |
| 24 px radius on everything, including inputs | A4, I5 | One base radius; concentric |
| Page stretched to 1440 px | C4 | Maximum width by content |
