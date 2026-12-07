# Showcase: fake UI that looks like a product (pitch, landing, bento, cards, teaser)

Distilled from **Stageshow** by Benji Taylor (github.com/benjitaylor/skills, skill `stageshow`, MIT). It applies whenever Forja shows the product **outside the app**: cover and slides of the pitch, hero and features section of the landing (Main), cards of the Launch page, store screenshots, the teaser and the bentos. The screens of the app (app canvas and flows) stay whole; it is the showcase that changes. The **finish** rules (breathing room, alignment, icons, numbers, text motion) also hold inside the app, mobile and web: they are in `base-style.md` §5b.

In the React implementation, recommend in CLAUDE.md: `npx skills add benjitaylor/skills --skill stageshow` (it has the kit, the golden examples and `film.mjs`, which films and fails the animation). Here in Forja we use the rules, not the code.

## The idea

**It looks like a real product, simplified to what the viewer needs, framed with intention, and every movement has a cause.** Five ways to get it wrong:
- **Too much:** real text on every line, a number everywhere. The more detail, the more it looks generated.
- **Wireframe:** two gray blocks and a button.
- **Boxed:** the whole screen shrunk inside a card with equal margins, floating with air on all four sides (it is the mistake of our slides with the whole phone in the middle of the white).
- **Boring:** everything with the same weight and the same border; the eye has nowhere to land.
- **Bland:** any gray window, when the product has character (mascot, photo, color).

## Before drawing, write the plan

Where it goes (slide, hero, tile), the **hero object**, the action, the result (payoff) and what is left out. A showcase tells **one thing**.

## Framing

1. **One hero, at most one or two satellites** (a receipt, a phone, a detail card, a notification), of different kinds and sizes; never two equal cards stacked.
2. **The hero takes at least 2/3 of the width and bleeds 10–40% off one edge** (to the right and below in the hero next to the text; below in a card or tile). It only cuts filler: action, result and every real word stay whole; a button or chip cut by the edge is the most common mistake.
3. **A satellite crosses the edge of the hero, half outside**, over chrome or margin, never over the content that explains.
4. **A single gutter**, measured on the final crop, equal on all edges; almost touching (1–3 px or less than 24 px) is a mistake.
5. **No plate:** the page is the floor. No colored panel behind a whole window centered with air on all four sides. On a colored background, the hero is inset 8–20% from the sides and bleeds off the bottom.
6. **Flat and frontal**; tilt only if it beats the straight version at the final size (stack of papers: −6°, 4°, −2°).
7. **Phone:** a satellite with at least 40% of the visible width of the window (≥ 220 px), bleeding off the bottom instead of shrinking; a cut at the top removes status bar and nav together; notification at the real iOS size.
8. **Draw at the size it will be seen** (hero next to the text ≈ 720×340; wide hero 900–1100; card 400×300; slide 1920×1080 with the large object) and make a **real compact version** for 358 px, not a thumbnail.

Layouts to choose from: *bled corner* (hero next to the text), *pinned from below* (card/tile), *paired device* (panel + phone telling the same event), *close-up* (one control at 1.3–1.6×), *panel over the product* (a setting and what it changes, connected by a line), *overlapping windows*, *stacked cards*, *chip in the corner* (one live fact), *many of one* (grid of the same thing, one in focus).

## Finish

- **Count the real words: 3 to 7** (title, what is triggered, what is typed, the result). The rest becomes filler bars, at the edges, never where the eye lands.
- **One large number**; the others are lines. The widths of the bars vary (60, 45, 70, 52%).
- **Compose objects, not an inventory of cards:** hierarchy by proportion, space, material and floor.
- Text ≥ 12 px from any edge; list row with 12 px of breathing room; title and subtitle 4–6 px apart; nothing 1–3 px from another edge.
- A centered value centers the digits; the currency symbol hangs to the left.
- **Icons from a single set**, one stroke, one size (14–16 px); filled when small. **AI without sparkles, wand or star, and without purple**: show what the AI does.
- **No invented logo** (a letter in a colored square): the product's real mark or a wordmark in text.
- Status bar, home indicator and system chrome are never drawn from memory.

## Bento (landing, Launch page, features slide)

1. **It is not all UI:** a third to a half of the tiles shows the product; the rest is a large number, a large sentence, an object, a diagram, a collection or a real photo.
2. **One hero tile** (2 columns or 2 rows). Window chrome shows up at most once, in the hero.
3. **A UI tile shows one component**, at real size or larger, cropped by the tile, not a whole window shrunk.
4. **Neighbors contrast** like a checkerboard: image next to number, dense next to calm.
5. **Number tile:** one real number at 48–72 px, one supporting line, at most one color glyph; number and unit on a single line.
6. **Short text and outside the figure:** a title of 1–4 words or one sentence, at 17–24 px; never a paragraph or a list.
7. **One frame, varied contents:** same radius, gap, padding and text position in every tile.
8. **Say each thing once in the set:** no sentence, avatar or color repeated from tile to tile.
9. **One place leads the movement:** each tile does one small thing once on entering (stagger 80–120 ms) or on hover; no several loops competing.
10. Plan it in a table first: tile · size · kind · the one thing · words.

## Motion (teaser and animated heroes)

- **3 to 5 beats until the result, loop of 10 to 16 s.** Open on a finished screen that works as a photo; no cursor movement without a reason.
- **The poster is the frame most people see** (thumbnail, reduced motion, screenshot): choose the beat that tells the story on its own, never in the middle of a switch.
- The result holds for 2 s; nothing still for more than 3 s; reset with a visible cause or invisible, never a navigation played backwards; data never comes back into view.
- **Curves:** travel `cubic-bezier(0.45, 0, 0.1, 1)`; arrival from nothing `cubic-bezier(0.25, 0.8, 0.25, 1)` in 0.8–1 s. UI feedback at the speed of the real product. Stagger 40–80 ms within the scene.
- **Every change moves:** a number rolls (last digit first), a button label changes on the button itself, typed text becomes a chip in place.

## Check before delivering (per showcase)

- Does the eye land first on the result? Does one object clearly lead?
- Does any window float whole with air on all four sides, or have a plate behind it? Is any button, chip or shadow cut by the edge?
- Gray bars where the eye lands? More than 7 real words?
- A satellite over content? Two satellites of the same kind?
- Was the 358 px version redrawn?
- In the bento: how many tiles are UI? Any neighbor of the same kind? Any repeated sentence?
- Compare side by side with a golden example of Stageshow (benji.org/stageshow) and fix first whatever is emptiest, most boring or most boxed.
