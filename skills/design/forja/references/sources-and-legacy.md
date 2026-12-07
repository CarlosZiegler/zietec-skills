# Sources and legacy: read everything before, lose nothing after (since v2.16)

Detail of section 0.0 of `SKILL.md` (step 0). It holds in **every** package; it weighs more when the product already has a history.

It was born in a real product (2026-12-05), which had 40 artifacts in five generations (two under one name, three under another, and a CRM), 2 conversations, 6 PDFs, 10 audio files and a site. The build started from a summary. 5 audio files, 4 PDFs and the new site were left unread; features that had a whole canvas (store, ambassador, courses, owner's app) became one artboard or disappeared. Every per-artboard gate gave 0 FAIL. The owner summed it up: "every time a new version is created something gets lost, a good screen, a nice photo, a flow".

## 1. New product or product with a history

Before anything else, look for the client and the product **under every name** (the origin case had four) in three places: artifacts (`list` with the name), earlier conversations and memory. Found any artifact, build or conversation: it is a **product with a history**, even if the request says "redo", "create the new X" or brings a new name. A new name does not reset the past.

A product with a history triggers three obligations, which do not depend on the user saying "version":

1. the inventory of sources (§2) goes to the user **before** the research and the build, and the build only starts with their "ok";
2. the legacy is inventoried and each old artboard gets a destination (§3, the same rule as `versions-and-parity.md` §3);
3. the feature map (§4) is the scope list. No screen is drawn outside it.

## 2. Inventory of sources (`state/sources.json`)

One row per source. A source is everything a requirement, decision, price, text or image comes from:

| kind | what goes in | how to read it |
|---|---|---|
| `file` | each file sent in any round (PDF, audio, txt, spreadsheet, json) | extracted text or transcript in a file of `context/sources/` |
| `conversation` | each earlier conversation about the product | search by topic, with the user's decisions copied (who said what) |
| `artifact` | each artifact of the product, of every generation | `list_files` written to `state/legacy/<slug>.json`; docs and decks read |
| `site` | each page of the client's site and of the competitors | fetched **in this round**, with the date; price and deadline change |
| `memory` | memory files of the product | read |

```json
{"product": "Acme Platform", "names": ["Acme Squad", "Acme Club", "Acme Club CRM"],
 "confirmed_by_user": "2026-12-05",
 "sources": [
  {"id": "f07", "kind": "file", "title": "Technical manual of the app (16 pages)", "path": "/mnt/user-data/uploads/d15da3de-…pdf",
   "sha": "ab12…", "status": "read", "proof": "context/sources/technical-manual.txt", "items": 18},
  {"id": "f21", "kind": "artifact", "title": "Acme Club · V5 · Customer app", "slug": "b8e20d49-…", "artifact_type": "Design",
   "status": "read", "proof": "state/legacy/b8e20d49-….json", "items": 96},
  {"id": "f30", "kind": "site", "title": "acme.example/store", "status": "read", "proof": "context/sources/site.md",
   "fetched_at": "2026-12-05", "items": 9},
  {"id": "f02", "kind": "file", "title": "Cross-cutting project (copy)", "status": "duplicate", "of": "f01"}
 ]}
```

Rules:

- **`read` has proof.** The `proof` field points to the extraction file (not to the original) and `items` says how many requirements, screens, rules or prices came out of it. A source without an extraction was not read.
- **A summary does not replace the source.** A consolidated context file is one more source (`summary_of: [ids]`), never the place of the originals. The origin case was built on a 9 KB `CONTEXT.md`.
- **`unread` is a failure.** Either read it, or mark it `out` with the user's sentence in `decision`.
- **A repeated file** (same hash) goes in as `duplicate` pointing to the first one.
- **Show the list and wait.** With a history, send the user the grouped list (files, conversations, artifacts by generation, site) with the status of each item and what has not been read yet, and **stop**. The build starts when they confirm; record the date in `confirmed_by_user`. With nobody to answer, the build does not start: prepare everything and leave the question.
- **Contradictions between sources** go to `state/conflicts.md` with the two versions and the origin of each one, and become a question. The newest source **from the client** wins by default (the site today says 3 business days; the November research said 8), but a request of the user newer than everything beats them all ("centralize on the platform" knocks down the screens that still send people to WhatsApp).

Gate before the build: `python3 scripts/sources_check.py --state state --sources-only --uploads <uploads folder>` with 0 FAIL.

## 3. Legacy: each old artboard has a destination

For each artifact of the Design type in the inventory, write `state/legacy/<slug>.json` with `{"artboards": [{"file": "A-Store-01", "title": "Store · showcase", "page": "Club"}]}` (output of `list_files` plus the title from `canvas.json`). Then fill in `state/parity.json` with the destination of each one, in the statuses of `versions-and-parity.md` §3. `discontinued` requires the reason **from the user or from the client**, with the source; "we simplified" is not a reason.

Before drawing, **look at** the old artboards of the features that continue (render or open them): what was good comes in as the starting point, it is not redrawn worse from zero.

Reading the legacy without spending the context:

- **One folder per artifact.** Download the artboards of each artifact to a folder of its own (the session's downloads folder mixes everything) and render from there.
- **Do not list the files of a large canvas** to find out what it has: the index is already in `state/legacy/`. For the inventory, `canvas.json` and the map pages are enough.
- **`variant_of`**: in the inventory, mark the artboard that is the same screen in another theme, language or plan color (`"variant_of": "A-Store-01"`). Whoever looks at the legacy knows what can be skipped; the parity still requires the destination of all of them.
- **Long document** (a doc from another tool): read it tab by tab, node by node, writing to disk, in the stage that uses the document.
- **Page assembled in the browser**: when the normal read returns only title and description, read the texts in the bundle the page itself serves or open it in the browser; it is not the site blocking.

## 4. Feature map (`state/features.json`)

Every feature requested in any source or already drawn in any generation:

```json
{"features": [
 {"id": "FT-031", "name": "Partner store with cart", "source": ["f21#Club", "f05"], "surface": "app",
  "status": "v1", "screens": ["A-52", "A-64", "A-65"], "flows": ["F16"], "artboards_before": 14, "reduction_reason": ""},
 {"id": "FT-044", "name": "Owner's app", "source": ["f24"], "surface": "app-admin", "status": "phase 2",
  "reason": "Carlos, Dec 4: out of v1"}
]}
```

- `source` cites the id of the source (and the page or the passage). A feature without a source does not go in; a source without a feature is a source that was not really read.
- `v1` requires an existing screen **and** a flow. `phase 2` and `discontinued` require a `reason` with the source.
- **It shrank**: a feature that had 6 or more artboards and was left with less than a third needs a `reduction_reason`. One "Club" artboard does not cover store, courses, community and ambassador.
- The map becomes a page of the Product canvas ("Feature map") and the summary by status goes to the delivery.

## 5. Keepers: what the user praised does not disappear (`state/keepers.json`)

When the user praises or approves something specific ("I liked the design", "this screen turned out well", "this photo"), record it **right then**: `{"id": "g03", "file": "build/images/founder.webp", "sha": "…", "quote": "he is the image of the product", "date": "2026-12-05"}`. A keeper only leaves or changes with `replaced_by` and `user_ok`. A new round starts by reading the keepers.

### 5b. Left out: what left on purpose stays on record (`state/left-out.json`)

It is another file because it is another meaning. The keeper **has to stay in the package**; what was left out **left by decision** (a section that did not fit, a screen postponed to another canvas, content without a source) and has to stay **on record**, to show up at delivery and come back in the next round: `{"items": [{"id": "x04", "what": "Second testimonial on the phone landing", "reason": "the artboard went past the height limit", "source": "M-Landing", "moved_to": "Testimonials page"}]}`. Each item says `what`, `reason` and `source`. Keeping a cut in `keepers.json` makes the gate report `keeper-gone` on everything that was cut.

## 6. Where the build lives

The session's workspace disappears. At the end of each round, keep `build/`, `state/`, `context/` and `project/` in a place that lasts: the products repository or a folder of the user's (ask for the folder in the preflight). The delivery says where it ended up (`state/delivery.json`: `saved_at`).

When changing workspace (new round, new session), `state/`, `context/` and the `proof` files **travel together**: the `proof` of a source is a path relative to the workspace, and a source read in one round becomes `source-without-proof` in the next if the extraction was left behind.

## 7. Large package: one canvas per surface

Past **150 artboards**, split: App, Platform (panel), Site and checkout, and Product (doc, flows, pitch, feature map, parity), plus the Design System and an index with all the links. A canvas of 400 artboards gets slow, hard to review and hides what is missing. The titles follow `<Product> · <surface>` and the flows that cross surfaces live on the Product canvas, with a link to the screens.

**Order.** The Product canvas opens the work, it does not close it: sources, research, visual references of the competitors, design brief, laws, feature map and the single source of truth (`build/scenarios.py`) are ready **before the first canvas of screens** (`delivery_check.py --phase start`). The canvases of screens read those records from the workspace; none repeats the research. The doc, the pitch and the end-to-end flows of the Product canvas close at the end, when the screens exist. A screen that depends on a canvas that does not exist yet stays in `left-out.json` with `moved_to`.

## 8. Gates

- Before the build: `sources_check.py --sources-only` (list complete, read and confirmed).
- Before publishing: `sources_check.py --state state --project <folders> --uploads <uploads>` (parity, features, keepers and what was left out) and `delivery_check.py --history`.
- In the stage of one canvas, in a split package: `sources_check.py … --project <canvas folder> --surface <name>`. Only the features of that surface count as FAIL; those of the others and the old artboards still without a destination come out on one line, as pending. The gate of the package is the final round, without `--surface` and with all the folders.
- At delivery: counts by status (sources read, old artboards by destination, features by status, keepers) and the list of what was left `open`.
