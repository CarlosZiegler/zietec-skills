# Workflow: how Forja runs in practice

This is the way Forja was used on more than 30 products, with the stages added since v2. `SKILL.md` says **what** comes out; this file says **how** the session goes.

This file describes **full mode**. Fast mode (the first pass of an idea, since v4.1) has its own, shorter path in `references/fast-mode.md` §3. In both, each stage opens with `python3 scripts/timing.py --ws . start <stage>` and a wait for the user with `timing.py wait <what>`.

```
Idea → Preflight (tools + scope, one question) → Product (verdict) → Name
     → Research + check by another agent + Mobbin (orchestrator) → Overview
     → 5 design options → choice → product laws (approve)
     → single source of truth (scenarios.py: people, facts, flows) → delivery_check --phase start
     → Subagent: directions → choice → build in published batches (batch.py) → coherence gate
       → quality passes → blind evaluator → fix (truth → gate → artboards) → gates
     → Launch + handoff (DESIGN, PRD, LAWS, CLAUDE) → Delivery + list of all the apps
     → [only if asked, after the adjustments] Navigable prototype
```

## 0. Before anything else: preflight

Every session starts with `references/preflight-and-scope.md`: the preflight script, the check of the tools only the agent sees (Mobbin in Chrome, Codex on the user's computer, subagents, artifact types) and **one** question with the scope (full app mobile + web, web only, mobile only) and what to do about each missing tool (give access, use something else or skip). Forja also runs in the hands of friends of Carlos, who may not have Mobbin or Codex.

## 1. The idea arrives

Common formats:

- pasted text, sometimes long, written by another AI or by the user;
- the link of a similar product ("something like this, but for Germany", "but for mobile");
- PDFs, screenshots or a video of an existing product;
- several ideas in a single message.

Rules:

- **Do not ask the obvious.** Market, language and audience are usually in the text or in the history. Use the defaults (EN · PT · DE, pitch for a partner or mentor) and say what you assumed. Scope and tools are the exception: they go in the preflight question when the request does not say.
- **Read the link** (WebFetch) before anything else. Describe the reference product with facts: audience, flow, price, company.
- **Several ideas**: ask a single question for each open point (market, language) and then build in a batch.

## 2. Quick research + overview

First, run stages 0.1 (skill `product`, quick mode) and 0.2 (skill `naming`, quick mode) of `SKILL.md`. Then do 3–6 searches to find:

- the "why now" hook (law, deadline, change of habit), confirmed in 2 sources;
- who already does exactly this (direct competitor) and what the client does today (real competitor);
- risks that change the product: intellectual property (third-party manuals, brands, catalogs), children's data, health, the AI Act, private copying.

Hand the claims (laws, deadlines, prices, "nobody does this") to a separate subagent that checks each one at the source. Only what came back confirmed goes into the overview.

Then send a **short overview** with `SendUserMessage`:

- the product verdict in 1 line (Build, Adjust or Stop) and the adjustment, if any;
- the recommended name and the 2 alternatives;
- 1 paragraph about the reference product;
- the proposed version (local hook, flow, what is specific to the market);
- **corrections that change the plan** (e.g. "BILT already does this", "BILLY cannot be used without a license", "BuT does not pay for apps");
- "I have already started the full package… at the end I will send you the list with all the apps".

If the user asked "send me an overview first", **stop here** and wait for approval. Otherwise, keep building.

If the user corrects the idea later ("no, what I wanted was…"), confirm in 1–3 lines the new understanding and the cautions that come into the product, and redo it in the **same** artifact (see `updating-a-product.md`).

## 2b. Design options and laws (before delegating)

- **5 design options** (`design-options.md`): the orchestrator looks at the competitors, builds the 5 with the picker and asks. With the user present, the choice happens before delegating; the subagent receives the chosen option, not the 5.
- **Product laws** (`product-laws.md`): they come from the PRD; the short list goes to the user to approve along with the overview or right after the option is chosen.
- **Single source of truth** (`coherence.md`): `build/scenarios.py` with the people, the facts and the flows comes from the PRD and the flows, before any screen; the subagent receives the file ready or the task of writing it first.
- **What holds for the whole product closes here.** In a package with several canvases, research, visual references, brief, laws and single source of truth belong to the first stage (the Product canvas opens the work). `python3 scripts/delivery_check.py --ws . --phase start` with 0 FAIL before delegating the first canvas of screens; the following ones read the workspace and repeat nothing.
- **Mobbin and Chrome belong to the orchestrator.** The subagent does not have the user's Chrome: the research of flows on Mobbin (`flows.md` §1b) and of visual references is done here, before delegating, and goes to the subagent as `build/flow_references.py` and `build/visual_references.py`. In Empore this was not done and the flows came out with no real reference.

## 3. Delegating the build

Each package is large: ~220 files, research, 3 languages, verification. Delegate the build to **one subagent per product** (Agent tool, general-purpose type), with the brief of `new-product-brief.md` filled in:

- the idea with the facts already gathered and the corrections communicated to the user ("keep this core");
- base language of the screens, tone of the German (du/Sie), pitch audience;
- slug of the folder and where to copy the engine from (the most recent build);
- initial art direction, different from the earlier ones, and the "set to avoid";
- the `product_brief.py` and the chosen name;
- whether there is a stop at the directions (user present, outside a batch) or whether to follow the recommended one;
- the mandatory gates (complete pitch, doc without overflow, checklogic, links);
- the format of the reply, including a 1-line description for the list of apps.

In a **batch** (2–5 products), launch the subagents together, each with a different initial art direction (font + palette + archetype).

**Package with several canvases** (above 150 artboards): ask in the preflight how to run it and, by default, use **one subagent per canvas, in sequence**, all in the same workspace. The order is: what holds for the whole product (sources, research, references, laws, single source of truth; `delivery_check.py --phase start`), then each canvas of screens with the coherence gate running over **all** the canvases that already exist, and last the doc, the pitch and the end-to-end flows. The blind evaluation of each canvas is requested by the orchestrator, outside the subagent that built it.

**Stop at the directions**: with the user present and outside a batch, the subagent first returns `directions.html` and the table of the 3 directions. Send the file to the user (SendUserFile, `display: render`), ask with AskUserQuestion and resume the same subagent with the choice.

### 3b. Progress and resuming

A build takes more than an hour and the session can crash (Empore crashed 1h06 into the work with only 3 files published). So:

Detail in `resuming-and-publishing.md`. The essentials:

- The subagent **publishes early and in small batches** with `scripts/batch.py`: Design System as soon as it exists; then Directions, Mobile in the base language, the other languages, Desktop, States, doc, pitch, app and flows, each block as soon as it is ready. The `canvas.json` of each batch only points to what has already gone up.
- **Before starting** each stage, it writes its section in `state/progress.md` (what goes in, done, missing); right after each publish, `batch.py --mark <version>` writes `state/published.json` and a line with the time goes to the project changelog. Long commands run separately, with the output to a file.
- **The log belongs to whoever executes**: the subagent writes its lines in `state/forja-log.md`, numbered, right then; the orchestrator adds what it checked itself (what it opened and ran, not only what it read in the report).
- **Resuming**: if the session or the subagent crashes, read `state/progress.md`, the last lines of the changelog and `batch.py --status`; `batch.py <canvas> --verify` says whether the disk matches what was published. Do not list the files of a large canvas. Resume the same subagent (`SendMessage`) if it exists; otherwise, a new one with the original brief + "resume from state/progress.md". Never start over from zero with files on disk.

The orchestrator (you) rebuilds nothing: it reads the reply, checks whether the gates were met and, if something is missing, **resumes the same subagent** with `SendMessage` (it keeps the context and the build). Examples of resuming:

- "look at all 28 EN and DE slides, not just a sample";
- "align slide 10 with the new risk R2";
- "the badge 'Awaiting signature' overflows the wristband on desktop".

## 4. Gates before calling it done

- Complete pitch in the 3 languages (see the gate in `SKILL.md`).
- Doc: every page with `main.scrollHeight ≤ 948`, table of contents with the right numbers.
- Screens: logic tested, links and language switcher correct, no overflow.
- States: catalog marked per screen, States page with the full-screen ones and the worst case of the list.
- Quality passes done (simplify, gridlines, worst case, anti-slop, self-review) and the list of what changed, with the counts of `slop_check.py` and the 6 answers.
- Layout shifts (`shift_check.py`), translation (`translation_check.py`), laws (`laws_check.py`) and images (`images_check.py`) with 0 FAIL, with the counts of what each one measured.
- Coherence across screens (`coherence_check.py`, all the `project` folders together) with 0 FAIL and the counts.
- Blind evaluator done by a subagent that did not build it, with the request of `blind-evaluation.md` and the screenshots of `screenshots.py --flows` (P0 and P1 fixed in the order single source of truth → gate → artboards, each finding recorded in `state/evaluation.md`), or the delivery says there was none.
- Launch: 6 screenshots and storyboard; handoff: `DESIGN.md`, `PRD.md`, `LAWS.md`, `CLAUDE.md` generated.
- No email of the user anywhere; contact in the pitch = only the name.
- `Artifact action=list scope=files` confirms everything under `project/`.

## 5. Delivery

A short answer, in the user's language:

1. What the product is in 1 sentence, the verdict, the name and what the canvas has.
2. Corrections from the research (direct competitor, legal rule, old data).
3. Main hypothesis and price (marked as hypotheses).
4. Chosen direction and art direction in 1 line; what the quality passes fixed.
5. Handoff files sent.
6. Laws (how many approved, which ones wait for the ok) and what was missing in the preflight.
7. **List of all the Forja apps**, with link and 1 line each (the newest first).
8. Sources with links.
9. Last, the question about the navigable prototype (**After the adjustments**, recommended · **Now** · **Not needed**).

Do not describe each screen; the user opens the canvas.

## 6. Requests after delivery

| Request | What to do |
|---|---|
| "Adjust the idea and reference the links I sent you" | `updating-a-product.md`: repositioning + "References and links" section in the doc + affected slides |
| "No, what I wanted was…" (pivot) | Same artifact, same build; redo screens, doc and pitch; remove orphans with `null` |
| Any adjustment, fix or new feature | **Same package, same link, with no new version** (`updating-a-product.md` §0b): copy of `project/` before, before → after parity with 0 problems |
| "Make a V3" / "new version" | Confirm once (adjusting at the same link is the recommended option); only with the confirmation, `versions-and-parity.md` |
| "Build the prototype" / "I want to navigate" | `navigable-prototype.md`: prototype of the base language, `--check --clicks`, its own artifact at the same slug at every round |
| "Add a language switcher" (old package) | Language retrofit in `updating-a-product.md` |
| "Compare with this competitor / my repository" | Read (WebFetch, `gh api`, or the user's browser if the repository is private), compare in a table, recommend and offer to update the package |
| "Which other niches?" | Answer in the chat with options and offer to build |
| "Generate the video" | Skill `ads-video` with the `teaser.json` of the Launch page |
| "Go back to Forja v1" / did not like the result | Use the skill `forja-v1` (folder `skills/design/forja-v1`, commit `64941bb`) |
