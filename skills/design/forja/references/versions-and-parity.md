# Versions, parity and deck (V2 → V3 → V4 without losing anything)

It applies when the package is past the first delivery and the user asks **in those words** for a new version (V3, V4…) and confirmed that it is not an adjustment at the same link (`updating-a-product.md` §0b: an adjustment never creates a version). **Since v2.16 the inventory and the parity (§1 and §3) also hold for every product with a history**, even when the request arrives as a new product or under another name (`sources-and-legacy.md`): a product with five generations was treated as a new product and lost what the five earlier generations had. The parity (§3) and the gates for bars, truncation and deck (§4–6) also hold in every round of adjustments. It was born in a real product. There were 4 versions in 5 days, with more than 500 artboards, a 73-slide deck and a meeting with the client. The complaints that became rules:

- "I do not want to lose content at every version";
- "I want the artifacts organized";
- "phone images overlapping, screens cut off";
- "ugly diagrams".

An adjustment or pivot at the same link stays in `updating-a-product.md`.

## 1. Before building: align and inventory

1. **Align what will be delivered** before starting (AskUserQuestion, once). Ask which surfaces go in, whether the site/checkout goes in, whether the deck is updated or new, and whether the delivery comes out at once or in parts. "Complete V4 in the Forja standard" means states, design system, **all** the screens and flows, documentation and deck.
2. **Inventory of the earlier versions.** Run `python3 scripts/parity_check.py --old <proj_v2> <proj_v3> --new <proj_v4> --map state/parity.json`. The first run writes the draft: what matches by name becomes "kept" and the rest becomes "missing".
3. Also read the **meeting notes** and the user's requests since the last version. Each request becomes a row in the **Feature map**, with the feature, the screen where it lives and the status. That map goes on a page of the Product canvas. A feature requested and without a screen is a failure, just like a missing artboard.

## 2. Organized artifacts

- **New version (requested and confirmed) = new artifacts.** Never overwrite V1, V2 or V3: the client may have the links. Rounds within the same version republish the **same** artifacts, with no new number (no V4.1).
- **Titles in the pattern** `<Product> · V<n> · <surface>`: App, Panel, Owner, Site and checkout, Foldables, Product (doc, flows, parity, feature map) and Design System.
- **Pages in order**: Home/index → screens by flow → states → variants → languages → dark.
- **"Delivery index" artifact**: a simple page with all the links of all the versions, of the decks and of the docs. The current version is marked. The deck ends with a slide of links that points to it.
- At delivery, list the links grouped by version. The user will ask for "all the links of all the versions".

## 3. Parity: no artboard disappears

Each old artboard needs a destination in `state/parity.json`, with one of these statuses:

| Status | When |
|---|---|
| kept | it exists in the new one, same screen |
| brought back | it had disappeared in an intermediate version and came back |
| equivalent | another artboard fulfills the role (point to which) |
| folded into the doc | it became a section of the documentation |
| moved canvas | it lives in another artifact of the new version |
| discontinued | it left by decision; reason mandatory (from the user or recorded in the meeting) |
| off canvas | it was never an artboard (e.g. support file) |
| open | it depends on the user; it becomes a question at delivery |
| missing | forbidden at delivery |

`parity_check.py` fails if there is an artboard without a destination, a destination that does not exist, a discontinued one without a reason or any "missing". The map becomes the page **"Parity V<n-1> → V<n>"** on the Product canvas, with a link to each artboard. The summary (counts by status) goes to the delivery.

**Having a destination is not enough: compare 1:1, in a fixed order** (since v3.1; it is the comparison step of `extract-taste`, ibelick/skills, applied to the package itself). The parity proves that the artboard exists, not that it is still good: a screen can be "kept" and have lost the weight of the title, the breathing room or the photo the owner liked. For each artboard that is `kept`, `brought back` or `equivalent` (and, in an adjustment, for each artboard touched), put the old screenshot and the new one side by side, at the same size (screenshots with a stable id, §5; `screenshots.py --before` keeps the previous ones), and look for the **first** difference in this order:

1. size and weight of the largest text;
2. line height and tracking;
3. ink levels (text, secondary, tertiary);
4. hairlines and radii;
5. spacing;
6. states and timings (what comes in, in how long, what stays still).

Fix or classify the first one, look again, move to the next. Each difference has an owner, and only three are accepted:

- **requested**: it is in the Feature map or in a request of the user (point to which);
- **improvement**: a decision of this round, with the reason in Decisions;
- **loss**: nobody asked for it and it did not improve. It goes back to what it was before delivery.

A difference without an owner is a loss. What the user praised (`state/keepers.json`) is compared first and only changes at their request. Record the result in the `compared` field of each row of `state/parity.json` (`"same"`, `"requested: …"`, `"improvement: …"` or `"loss fixed: …"`) and run the gate with `--compared`:

```sh
python3 scripts/parity_check.py --old <old_proj> --new <new_proj> --map state/parity.json --compared
```

With many artboards, compare all the praised ones, all the key screens and all the ones touched in the round, and the rest by a sample of one in five; the others get `"outside the sample"`. Say at delivery how many were compared (the gate prints "compared 1:1: n of m · outside the sample: k").

Variants count too: dark, EN/ES, 130%, collection or plan colors and foldables. The documentation counts too: epics, stories and business rules of the previous version stay in the new one.

## 4. Fixed bars and the fold (the "overlapping")

Found in the fourth version of a product: the chat composer covered the last message, the home indicator crossed text and the tab bar floated with content showing underneath. There were 323 findings, which dropped to 0 after the fix in the kit.

- **The bar takes up space in the flow.** Tab bar, dock, composer and fixed CTA sit at the end of the column (flex), and `<main class="scr">` scrolls above them. The scroll ends 8 px above the bar, and the 34 px safe area stays free.
- **Fitting the fold in the standard screenshot (390×844).** The last visible element ends whole, and the rest starts below the fold. Do not leave an orphan title, author or label at the end.
- **Long version** separate for screens that scroll (`screenshots.py` writes them to `long/`).
- Lists that cut on purpose (carousel) carry `data-scroll="intentional"` and `data-fade`.
- Gates: `python3 scripts/bars_check.py project --fonts build/fonts [--blobs blobmap.json]` and `python3 scripts/trunc_check.py project …`, both with 0 failures on every canvas. These gates catch what `overlap_check.py` does not see. The overlap compares text with text. These compare the content with the bars, with the edge and with the crop of each box.
- Emergency patch (meeting deck in 1 h): in the screenshot, a gradient of the background behind the bar hides the content below. That only counts for the screenshot. The real fix is in the kit.

## 5. Screenshots with a stable id

- `python3 scripts/screenshots.py app=app/project panel=panel/project --out screenshots --fonts build/fonts --blobs blobmap.json` shoots everything at 2x and keeps `screenshots/index.json`.
- **The id does not change when the screen changes.** Deck, doc and landing point to the id. The index keeps `uid` (canvas/file), `new` and `long`. After each round, list the screenshots that changed (`state/screenshots_changes_<round>.json`) to update only those in the deck.

## 6. Deck from the screenshots

- **Source of each image = key → id of the screenshot.** Use a map `src.py` (key → title or prefix of the screenshot) and convert to webp at most 1920 wide. On the slides, write `/_blob/K:<key>`. The build swaps it for the URL of the asset (`img/blobs.json`: key → blob id). That way the slide survives a change of image.
- **Upload**: `upload_asset` in batches of 10. Update `blobs.json` and rebuild.
- **The box has the proportion of the screenshot.** For the phone, the content box (without the border of the frame) is 390:844. For a tall desktop screenshot that is cropped, the box has the proportion of the crop. `object-fit: cover` with a different proportion cuts the sides of the screen, and the user sees "dashboard cut off".
- **Phones side by side, with no overlapping**, even on the cover. If the overlap is on purpose, put `data-overlays`.
- **Nothing repeated**: the same screenshot or the same topic does not show up on two slides. Cut slides the user does not want (a "what changed" slide and one about internal gaps rarely go to the client).
- Gate: `python3 scripts/deck_check.py <folder> --blobs <id→file> --shots /tmp/deck`. It covers the 96 px safe area, cover that crops, clipped image, overlapping images and image outside the slide. Then look at the PNGs.
- **Publish**: `publish_files` in patch mode with `base_version`, sending `deck.json` and the slides. To remove slides, use `remove`. The deck of the previous version stays frozen.
- **Meeting scheduled**: close to the time, fix only what the user pointed out and do not change the content of the deck. What is in progress goes in a separate artifact later.

## 7. Measured diagrams

A good-looking diagram is not drawn with fixed coordinates. The way is this:

- **Layout in the flow** (CSS grid with lanes: `grid-template-columns: 170px repeat(n, 1fr)` and rows `minmax(120px, auto)`). The node has automatic height, so the text is never clipped ("Suggests 3 substitutes / Equivalent ones, from her protocol." used to show up clipped).
- **Measure in Chromium** the box of each node (`[data-diagram]`) and only then draw the arrows in an `<svg>` on top.
- **Orthogonal connectors** with rounded corners and an arrow `marker`. The radius is limited by `r = min(R, |dy|/2, gap/2)`, and the gap between nodes is at least 2r + arrow. With a gap of 24 px and a radius of 12 px, the last segment went negative and the arrow came out backwards.
- Node text ≥ 24 px on the 1920 slide. The gate measures the clipped text and the lowest point (≤ safe area).

## 8. Brand with a real person

When the brand is a person (the specialist, the influencer), they have to be in evidence. Even so, **do not generate their face or copy photos of them**. Use frames with the caption "Official photo of <name> · archive of <brand>". Before & After goes in only as a frame for real authorized photos. The frames and the authorization go in as an open point at delivery.

## 9. Theme per plan or collection

If the product sells plans or collections with their own color, the app can lean toward the color of the plan. Do it like this:

- tokens per plan in the DS (light and dark);
- a "Plan color" page;
- contrast measured in each color;
- the conflict with the brand manual, if there is one, recorded for the client to validate.

## 10. Delivery of a version

1. Links grouped by version, with the index first.
2. Summary of the parity (counts) and of the feature map.
3. What changed in this round: the gates, with the numbers before → after.
4. Open points, as questions.
