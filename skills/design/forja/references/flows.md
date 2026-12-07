# Full screens and flows (as in a Figma file or on Mobbin)

The package does not stop at the 9 sample screens. After them (and before the final doc/pitch), Forja draws **the whole app**: each v1 screen and each flow step by step, with each action and each branch. It is what the user did in Doro (≈ 90 mobile screens + portal) and in AutoFolio (23 screens in the app + one page per feature, such as "Add car (smart)" with 31 steps in 3 rows).

It also holds **whenever the user brings a new feature** to an existing package: a new page for that feature only, with the complete flow, with a name ending in "(to approve)".

## 1. Screen inventory (before drawing)

The inventory follows the **surfaces chosen in the preflight** (full app mobile + web, web only, mobile only; `preflight-and-scope.md` §3). A surface out of scope shows up in the inventory as "does not apply, by the user's choice".

Generate `build/inventory.py` from the PRD (user stories + FR), one row per screen:

```python
SCREENS = [
  # id,          name,                  area,      flow(s),          origin
  ("M-Today",    "Today",               "student", ["F3"],           "US-03"),
  ("M-Workout-Set", "Log set",          "student", ["F3"],           "US-05"),
  ...
]
FLOWS = [
  # id, name, who, trigger, result, main screens in order, branches
  ("F3", "Do the workout of the day", "student", "taps Start workout", "session saved with loads", [...], ["skip exercise", "no connection", "leave midway"]),
]
```

- Every user story shows up on at least one screen; every screen belongs to at least one flow. The script fails if a story is left without a screen.
- Count: a typical v1 has 40–90 mobile screens and 15–40 desktop ones (with states). Fewer than 30 in total is a sign of a sample, not of an app.
- **Coverage by category** (checklist from the beUI Pro catalog): run the inventory against these categories and mark what does not apply, in writing:
  - **Entry**: welcome, create account, sign in, code or magic link, recover access, permissions with a pre-request.
  - **Core**: the main screen, the item in detail, create, edit, delete with undo, search and filter.
  - **Communication**: conversation or messages with the team, in-app notifications, reminders.
  - **Payment**: paywall or plans, checkout, success, failure, cancel, renew.
  - **Profile and settings**: account, privacy, export data, delete account, language, notifications.
  - **States** of each core screen: empty, loading, error, offline, no permission, plan limit, success.

  A whole category missing is the question the user will ask later ("can the student talk to the coach?"). Answer it first, in the inventory.

## 1b. Flow research on Mobbin and Appllama (mandatory before drawing each flow)

The visuals come from `base-style.md`; the **structure** of the flow (how many steps, where the branches are, how it fails and how it undoes) comes from real apps. For each flow of the inventory that has a known equivalent (sign in, create account, onboarding, conversation, checkout, subscription, filter, edit profile, upload file, share, invite…):

1. **Mobbin, in the user's Chrome**, only if the preflight marked `mobbin=ok` (`preflight-and-scope.md`; otherwise, the alternative the user chose, or skip if they said to skip). **The orchestrator does the research**, before delegating: the subagent does not have the user's Chrome (in Empore the research was left undone because of that). Start at `https://mobbin.com/discover/apps/ios/latest`, open the *Flows* menu and filter by the action, in iOS and, if there is a panel, Web. The action is written as in the menu (e.g. "Chatting & Sending Messages", "Creating Account", "Filtering & Sorting", "Editing Profile"). Each result shows the sequence of screens and the number of steps. (The old address `mobbin.com/search/apps/ios?content_type=flows…` returns 404 since December 2026; if the menu moves again, note it in `state/forja-log.md`.)
2. Choose **3 to 5 flows**: 1–2 from the same category as the product and 2–3 as quality references (Revolut, Airbnb, Flighty, Linear, the Claude app…).
3. **Appllama**, when the MCP is connected: 20–30 screens of the category for the states (empty, error, loading) that Mobbin shows little of.
4. Note in `build/flow_references.py`, per flow: `app · no. of steps · where the main action is · how it handles error and empty · how it undoes/confirms · what to take · what to avoid`. Only the pattern: do **not** copy pixels, texts, brands or put captures of other apps on the canvas.
5. On the page of the flow, the first sticky of the main row says in 2–3 lines "References: <app> does it in N steps, with X; we take Y; we avoid Z".
6. Compare: if our flow has twice the steps of the references, cut; if they have a branch ours does not (undo, draft, offline), add it.

Without Chrome or Appllama, or with the research skipped by the user, say so in one line in the report and go on with the patterns of `base-style.md` §6 and of `ui-patterns.md`. The research never disappears silently.

## 2. Pages on the canvas

| Page | Content |
|---|---|
| **App · student (mobile)** (named after the role of the product) | every screen of the inventory, numbered and in navigation order, in rows by area (Entry, Today, Workouts, Check-in, Plan, Profile). Only in the base language. |
| **Panel · team (desktop)** | the same for desktop, when there is one. |
| **Flow F1 · <name>** … one page per flow | the flow step by step (section 3). |
| **Flow map** | 1 diagram artboard: the areas, the flows and how they connect (arrows), with links to each page. |

The 9 screens in EN · PT · DE stay on the Mobile/Desktop pages of the package. The full-app and flow pages are **only in the base language** (the language switcher disappears from them) so the size does not explode; the handoff lists the strings for translation.

## 3. How to draw a flow page (AutoFolio pattern)

- **Rows** with a `title1` note above each one (≥ 223 px above):
  1. **Main path** (happy), from the trigger to the result;
  2. **Branches and states** (error, empty, offline, plan limit, permission denied, low AI confidence…);
  3. **Alternative paths** (another entry, undo, edit later, another role).
- **Each step is a whole screen** (390×844 or 1440×…), with the tapped element subtly highlighted (2 px ring in the accent + numbered badge "1" at the corner of the target) and board title `✓ F3·P4 · Log set`.
- **Below each screen, a sticky** (`w` equal to the screen, ≥ 160 px below) with: **action** → **result**; the business rule (BR/FR of the PRD) and the **law** that holds there, if any (L-03); what happens if it fails; expected time. On every asynchronous action (save, send, pay, sync), the chosen pattern with the glossary name and the verification ("Optimiztic UI: marks at once; if the server refuses, it goes back and warns", `craft-glossary.md`). The **dev notes** of the step come from the lenses of the feature: `lenses.py "<what the step does>" --format note` (right-word), one line per lens that holds there (e.g. "Idempotency: Idempotency-Key per attempt"). Short sentences.
- **Arrows between steps**: the `kind: arrow` note is not yours to use; use the order + the badge and, on the screens, **prototype links** (`<a href="F3-P5.dc.html">`) on the tapped element, so that `#play-F3-P1` plays the whole flow.
- **Sheets, keyboards, system permissions and toasts** become steps of their own (the state with the sheet open), not a note.
- **At the end of the main row**, a sticky "Questions for you" with the open decisions of the flow.
- Spacing: 80 px between screens of the same row; 120 px + the height of the sticky between rows.

## 4. Build and quality

- Reuse the components of the package (same `brand.py`, glass, tab bar, CTA, selection). Flow screens do not invent style.
- Realiztic data, coherent across steps (the same student, the same workout, the same numbers as the previous step).
- Each flow passes `slop_check.py`, checklogic (prototype links lead to the next step) and the overflow gate.
- Look at the flow in a contact sheet per row: does the sequence tell the story without reading the notes?
- In the handoff, `PRD.md` gets the table of flows (id, trigger, steps, branches) and `CLAUDE.md` says "implement flow by flow, in the order F1…Fn; each flow is done when the e2e walks the main path and the branches".

## 5. New feature in an existing package

1. Read the published canvas.json and the components of the build.
2. Inventory of the feature only (new screens + screens that change), with the branches.
3. A "**<Feature> (to approve)**" page with the 3 rows of section 3 and the questions.
4. Existing screens that change show up in the flow with the suffix "· changes" and a note of what changed.
5. No rewriting of the other pages; publish in patch mode.

## 6. Size (learned in a product with three generations)

The trilingual package + full app + 14 flows came to 441 files (205 of the package + 57 app screens + 23 of the panel + 154 steps + map), 14 MB and 28 pages. The Design type accepts 512 files and 40 pages per canvas. If the inventory goes past that, publish the flows on a **second canvas** ("<Product> · App and flows") and put a link on both. Do not cut steps to fit.
