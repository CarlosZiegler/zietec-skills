# Local engine, verification and publishing

## Structure of a build

```
<WS>/forja/<slug>/
├── build/
│   ├── brand.py            # the product's own tokens (palette, fonts, radii, shadows, SVG logo)
│   ├── i18n.py             # T(pt, en, de), set_lang, fname/pitch_file/doc_file, formats  (scripts/i18n.py)
│   ├── ui.py / icons.py    # components and icons in the product's art direction
│   ├── data.py             # shared fictional data (personas, .example domains, numbers)
│   ├── content_a/b/c.py    # doc: 01–02, 03–04, 05–06, with assert on the counts
│   ├── screens_m.py / screens_d.py   # 9 + 9 screens, with class Component extends DCLogic
│   ├── pitch.py            # 14 slides per language
│   ├── doc_blocks.py / paginate.py   # atoms, measurement in Chromium, A4 pagination and frame
│   ├── build_screens.py / build_pitch.py / build_doc.py / build_canvas.py
│   ├── preview.py / verify_pages.py / checklogic.js / check_links.py / contrast.py   (scripts/)
│   └── fonts/              # woff2 + local.css  (scripts/fetch_fonts.py)
└── project/                # what gets published: canvas.json + *.dc.html
```

The engine of one product is the starting point for the next: copy **the mechanics**, swap `brand.py`, components, content and layouts. Never reuse the visuals.

## Counts the asserts must guarantee

| Section | Items |
|---|---|
| Vision Board | 4 audience groups, 5–6 capabilities, 4 goals, matrix with 5 alternatives |
| PRD | 7 goals, 3 personas, 32 FR (~20 Must / 9 Should / 2 Could / 1 Won't), 12 NFR, 12 rules, 8 risks |
| Flows | 7 flows with person/system steps and exceptions |
| Stories | 8 epics, 38 stories, Fibonacci, sprints of ~40 pts consistent with 60 days, each story in exactly 1 sprint |
| ARD | 4 principles, 6 layers, 22 entities, ~30 endpoints, 12 events, 7 ADRs (+1 when an adjustment asks for it) |
| Timeline | Gantt, v1 criterion in 1 sentence, 8 conditions traced to US/NFR |

When an adjustment changes a count, update the assert **and** every text that cites it, in the 3 languages, in the doc and in the pitch.

## Build order

1. `python3 scripts/fetch_fonts.py "<css2 query>" build/fonts`, once per product.
2. Generate the screens in the 3 languages and measure the natural height of the mobile ones (`preview.natural_height`). Write `sizes.json`.
3. Generate the pitch in the 3 languages.
4. Generate the doc: atoms → measurement → pagination → 2nd pass of the table of contents, per language. Write `doc_pages.json` with the start of each section per language (the doc switcher uses it).
5. Generate `canvas.json`.
6. Run the verifications:

```sh
node scripts/checklogic.js project [build/logic_tests.js]   # logic + holes + interaction tests of the product
python3 scripts/check_links.py project --screen-base en      # links, EN·PT·DE switcher, <html lang>, language leftovers
python3 scripts/verify_pages.py project "Doc-*"              # doc overflow (main ≤ 948)
python3 scripts/verify_pages.py project "Pitch-*" all        # overflow + screenshots of every slide
python3 scripts/contrast.py build                            # color pairs of brand.py
python3 scripts/shift_check.py project --fonts build/fonts   # shifts on load and after each tap
python3 scripts/coherence_check.py --ws . --project project --json state/coherence.json   # the screens tell the same story (coherence.md)
python3 scripts/translation_check.py project --screen-base en --doc-base pt --keep state/do_not_translate.txt
python3 scripts/laws_check.py build/laws.py --ids state/ids.json --md build/handoff/LAWS.md --lang pt --product "<Name>"
```

7. Build a contact sheet of the slides and of the pages (Pillow or a screenshot of an HTML grid) and **look** at it with Read, language by language. The sheet at reduced scale shows the set; what changed (and the index of the canvas) is opened at reading size.

The layout gates (`bars_check`, `trunc_check`, `overlap_check`, `shift_check`, `screenshots`) measure with the fonts of `--fonts` or `FORJA_FONTS`, with a relative or absolute path. If the folder does not exist, a file is missing or a declared font does not load, they stop with the `FONTS` lines (code 2) instead of measuring with the fallback font; check the line `fonts   …: loaded on the N artboards that use them` in each result.

## Names, classes and scripts of the project

- **Reserved file prefixes**: `Main`, `M-` and `D-` are screens that exist in every language of the package and carry the switcher (`check_links.py` requires the switcher on them); `Pitch-NN` and `Doc-NN` are the slides and the pages; `N-` is a notice outside the app (notification, lock screen, widget), which `coherence_check.py` reads with the rule of the discreet notice. An artboard in a single language uses another prefix (dark theme: `E-Dark-…`, not `D-…`); if the reserved name is unavoidable, `data-single-language` on the root.
- **A screen class carries the prefix of the canvas** (`sk-`, `pl-`, `dn-`). The base CSS of the kit uses short names (`.sub`, `.ph`, `.bar`, the root of the theme); a new class with the same name inherits the style of the kit piece without anyone asking, and the defect only shows up on the sheet. Write the base CSS of the kit to a file (`build/kit_base.css`) and run `slop_check.py … --base-css build/kit_base.css`: the reuse comes out as `class-collides-with-kit`.
- **New CSS goes at the end of the block**, never by replacing a passage that "should exist": a replacement that does not find the passage does not warn.
- **Generated ids are stable**: Python's `hash()` changes at every run and marks every artboard as changed; use `zlib.crc32` of the content.
- **A project script that imports a script of the skill** adds the skill's folder at the **end** of the path (`sys.path.append`), never at the front: the folder has templates with common names (`i18n.py`) that shadow the project's modules. The skill's scripts already put themselves at the end.
- **Run the skill's scripts, not copies.** A copy of a gate in `build/` goes stale silently and brings back the noise the skill already fixed. When a gate of the skill needs a workaround, record it in the log with the excerpt and propose the fix in the skill.
- **Artboard height**: up to 8,000 px (limit of the Design type; `delivery_check.py` fails above it). A page that goes past that becomes **two artboards** (part 1 and part 2, side by side, with "continues in…" in the note); shrinking in rounds of cuts removes content the user asked for. What leaves anyway goes to `state/left-out.json`.

## Progress and publishing in batches

Detail, the template of `progress.md` and resuming in `resuming-and-publishing.md`.

- The section of the stage in `state/progress.md` is written **before** starting (what goes in, Done, Missing, exact next step) and updated at each step.
- Publish each block as soon as it is ready, in the order: Design System → `canvas.json` + `Main` → Directions → Mobile (base language) → other languages → Desktop → States → doc → pitch → app and flows → Launch.
- Each batch is assembled by `python3 scripts/batch.py <canvas> <batch> [--n 15]`, which writes a `canvas.json` with only what has already gone up plus the batch (the canvas never points to an artboard that is not live yet) and prints the list of files of the publish.
- Right after each publish: `python3 scripts/batch.py <canvas> <batch> --mark <version>` (it writes `state/published.json`: canvas, batch, version, files, sha) and a line with the time in the project changelog.
- Resuming after a crash: `progress.md`, changelog, `batch.py --status` and `batch.py <canvas> --verify`; continue from the first block not published.
- Fixing an artboard already published: `batch.py <canvas> --verify --copy <previous copy>` and `batch.py <canvas> <batch> --ids <artboard>`; patch with the path from the record, without listing the canvas.

## Publishing in the Design type

1. `Artifact action=quickstart intent=design design_systems=false` returns the `type_url`.
2. Publish with `type_url`, `title` = "<Name> · <short description>", `auto_open: "after_first_write"`, with no files. Read the instructions of the type: they rule the format of `canvas.json`.
3. Publish with `url`, `root` = `<WS>/forja/<slug>` (the **parent folder** of `project/`) and `files` = `{"project/canvas.json": "project/canvas.json", "project/Main.dc.html": "project/Main.dc.html", …}`.
4. `Artifact action=list scope=files url=<url>`: everything under `project/`, nothing loose at the root (if there is, remove it with `null`). On a large canvas, or when the type asks not to reread after publishing, the file count the publish returns and `state/published.json` count as the check.
5. Do not verify visually after publishing, unless the user asks.

## Lessons learned

- **Publishing at the wrong root**: with `root` = `project/`, `canvas.json` ended up at the root of the artifact. Use the parent folder and keys `project/...`.
- **Stickies**: the type does not accept `fill: "yellow"`; omit `fill` (the default is already yellow).
- **False positives of verify**: horizontal carousel, content clipped inside the pitch phones, entrance animation measured midway, proper names that are common words ("Zugang" = access).
- **Incomplete pitch** (a real complaint): the risks showed 5 of 8, the matrix was full of "?" and there were slides with an empty middle. Mandatory gate: look at the 42 slides.
- **Status pill overflow** on desktop: short labels, icon in its own column and `text-overflow: ellipsis`.
- **Rendering 42 slides** can go past the 2-minute limit of a command: run it in the background or split by language.
- **Translation by hash**: `tr_*.py` tables keyed by the hash of the base-language text; changing the base text requires a new entry in each other language. Keep a `verify_i18n`/`check_links` that reports a missing key.
- **Doc in German** comes out ~5–10% longer in pages; normal.
- **Dates**: the next step of the pitch has a real date, after the day of delivery.
- **Contact**: never the user's work email; in the pitch, only the name.
- **Artifact tools under other names** (server `claude-artifacts`): `quickstart` + publish with `type_url` become `create_from_type` (slug of the Design type, once, with the title). Publish with `root`/`files` becomes `publish_files` in `patch` mode, one at a time, with the `base_version` of the previous result. `null` becomes `remove`. Images go through `upload_asset`.
- **Loose images in `project/img/`** do not show up on the canvas. Upload them as assets and use `/_blob/<id>` (§4.6). It already happened in a real product.
- **Narrow table on mobile**: a cell with `.num` (`white-space: nowrap`) in a fixed column invades the neighboring column ("Every 15 days" on top of the text). In 390 px tables, give `white-space: normal` to the labels and measure the height again in German, because the screen grows.
