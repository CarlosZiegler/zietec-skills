# Blind evaluation: the templates (since v2.17)

Whoever built does not evaluate: they already know where to tap, what each number means and which screen comes next. The evaluation is done by **a new agent (or a person) who did not see the build** and receives only what a user would receive. It happens after the gates, with `coherence_check.py` at 0 FAIL, and before delivery; in a package with several canvases, one per canvas of screens and one for the doc and the pitch.

This file has the two requests (screens; doc and pitch), the scale, the heuristics and the fixing rule. Without a separate agent, the delivery says the evaluation was done by whoever built it.

## 1. Preparing the material

```sh
python3 scripts/screenshots.py app=app/project --flows build/scenarios.py --out out/evaluation-app --fonts build/fonts --blobs build/blob_files.json
```

- The screenshots come from `FLOWS`, the **same list** that `coherence_check.py` checks (`references/coherence.md`). Evaluation and gate read the same thing; a list of screenshots assembled separately goes stale and hides steps.
- One folder per flow, with `TASK.md` and the screenshots `01.png`, `02.png`… in order, **every step**, including the screen that comes after each action. If a flow does not close in the folder, it does not close in the product.
- Screenshots with the real fonts and images, final state, with no retouching.
- One canvas: `--out out/evaluation`. Several: `out/evaluation-<canvas>`.
- Redoing the screenshots does not erase the report: the script only touches the flow folders. `--before` keeps the previous screenshots in `before/`, for the before and after of the fix.
- The task is written in `scenarios.py` the way the person would say it, with the context they would have ("A notice arrived that…") and **with no name of a button or of a screen**. It is written in the base language of the product, and the evaluator reports in the language the orchestrator asks for.

For the doc and the pitch, the screenshots are of the pages and of the slides (`screenshots.py product=product/project --only 'Doc-|Pitch-' --out out/evaluation-product`) and the material takes two files, described in section 3.

## 2. The request for screens (copy and fill in)

```
You are going to evaluate a product you did not see being built. It is not a review of code or of a design
system: it is what a real person would find when using it.

What you receive: the folder <out/evaluation-…>. Each subfolder is a flow: TASK.md (who you are and what
you want to do) and the screenshots 01.png, 02.png… in the order the screens appear.

What you do NOT open: anything outside that folder. Not the build, not the PRD, not the state files, not
the changelog, not the _sheets/ or before/ folder, if they exist. If the answer to a doubt is not on the
screen, that is a finding.

How to walk through each flow:
1. Read the task. Open the first screenshot at reading size (not as a thumbnail) and say, before looking
   at the next one: where you would tap, and what you expect to happen.
2. Open the next screenshot. Did what you expected happen? If not, what changed without explanation?
3. At the end: was the task accomplished? How do you know (what does the screen say that confirms it)?

On every screen, check:
- Sums: add up the parts and compare with the total; multiply the installment by the number of
  installments; redo every percentage; compare counters (the number on the filter with the rows, the
  summary with the list).
- Dates: does the weekday match the date? Do deadlines in days match the dates shown? Does the order make
  sense?
- Coherence: is it the same person from start to finish? The same role at the top? The same values from
  one screen to the next? Does what was done in one step show up done in the next?
- Privacy: should whoever is seeing this data see it? Does a notice or lock screen show a name next to a
  delicate subject? Is what the screen promises about who sees what the same on all of them?
- Clarity: does any word need explaining? Does any text speak to whoever built it instead of to whoever
  uses it? Are there two actions that look like the main one? Can you go back and undo?
- Money: does the price show everything that will be charged, and for how long? In which currency is the
  charge?
- Figures and images: does any look amateur, repeated or out of place? Does any caption claim what the
  image cannot prove?
- Phone: anything cut off, too small to tap, covered by a bar, or that does not fit the width?

What you deliver: EVALUATION.md at the root of the folder, with
(a) a table of findings: id, flow and screenshot, what you saw, why it is a problem, severity P0 to P3;
(b) per flow: finished or not, where you hesitated, how many steps more than seemed necessary;
(c) the ten heuristics with a score from 0 to 4 and one sentence of evidence each;
(d) what was missing to accomplish the task (screens, information, way back).
Write what you saw, with the screenshot, without suggesting the implementation solution. Do not round:
if you did not open a screenshot at reading size, say which.
```

## 3. The request for doc and pitch

What is measured here is **whether the reader understands and finds things**, without the author at their side. There are two files, and the second never goes to the evaluator:

- `QUESTIONS.md`: 10 to 15 reading questions, written the way someone from outside would ask ("How much does the person pay, in total, if they stay a year?", "Who can see X?", "What does this material ask me to decide?"). They cover price and total cost, what the product does and does not do, who sees what, deadlines, what is a hypothesis and what is asked of the reader.
- `ANSWER-KEY.md`: the expected answer to each question and the page or the slide where it is. The answers come from `scenarios.py`, the same way as the screens. It stays with whoever built it.

```
You are going to read a product document and a pitch you did not see being written, the way someone who
will decide based on them would read them.

What you receive: the folder <out/evaluation-…> with doc/ (one page per file, in order), pitch/ (one slide
per file) and QUESTIONS.md.
What you do NOT open: anything outside that folder; in particular, no answer-key file.

How to read: first the whole pitch, in one go, as in a presentation with no presenter. Then the document.
Then answer the questions, one by one, only with what is on the pages: the answer, the page or the slide
where you found it, and how much you searched (found it at once · searched · did not find it). Do not
deduce what is not written: a question with no answer in the material is a finding, not a failure of
yours.

Besides the questions, note: a page almost empty or too cramped to read in print; a screenshot too small
to understand the screen; a word that needed explaining; a slide that only makes sense with someone
presenting; a number that shows up with two values; a claim without a source; what the material asks the
reader to decide, and whether that is stated clearly.

What you deliver: EVALUATION.md with the answers (question, answer, where, effort), the findings with
severity P0 to P3 and the ten heuristics with a score (read "system" as "document").
```

Afterward, whoever built it compares the answers with the answer key. An answer different from the key is a defect of the document: either the information is not there, or it is where nobody looks, or it is stated in two ways.

## 4. Severity

| | What it is | What is done |
|---|---|---|
| **P0** | blocks the task or misleads: the person concludes something false (value, deadline, who sees a piece of data), or cannot finish | fixed before delivery |
| **P1** | delays or confuses: hesitation, a path longer than necessary, information that exists but cannot be found | fixed before delivery |
| **P2** | looks careless: small incoherence, vague label, alignment, weak figure | fix what fits; the rest is listed |
| **P3** | taste | recorded |

A path longer than expected, a detour or giving up is a finding, even if the task ends.

## 5. The ten heuristics (score from 0 to 4, with evidence)

0 = fails in almost every flow · 2 = works with stumbles that repeat · 4 = no finding.

| # | Heuristic | The question |
|---|---|---|
| 1 | System status in view | do I know what happened after each action, and what is pending? |
| 2 | Language of the user's world | are the words, the units and the order the person's, not the builder's? |
| 3 | Control and freedom | can I go back, cancel and undo without losing what I did? |
| 4 | Consistency | does the same thing have the same name, the same place and the same value on every screen? |
| 5 | Error prevention | does the action with no way back ask for confirmation with what will happen? |
| 6 | Recognizing instead of remembering | do I have to keep in my head something I saw on another screen? |
| 7 | Shortcuts for daily users | does the frequent task have a short path? |
| 8 | Only what matters on the screen | is there text, a number or an action that competes for attention without helping the task? |
| 9 | Errors that can be understood and solved | does the message say what happened and what to do, in the person's language? |
| 10 | Help in the right place | when I get stuck, is the explanation there, short? |

A score of 2 or less on any one becomes an item of the fix, even without a P0.

**The next point of each score** (critique rubric of Impeccable, reread on 2026-12-06). For each heuristic below 4, the evaluator says which findings, if fixed, take the score to the next point, with the P0 and P1 first: `H4: 2 → 3 with A-07, A-12`. A score without that path is an opinion; with it, the fix knows where to start and the next round knows what to check.

**One finding per defect, with no ceiling and no bundle.** Ten screens with the same error of value are ten findings of the same family, not one finding "several wrong values": the next round checks each one. The grouping by family happens in the fix (§6, step 2), not in the report.

## 6. The fixing rule (in this order)

1. **In the single source of truth first.** A finding about a value, date, deadline, count, rule or who sees what is fixed in `build/scenarios.py` (or `build/privacy.py`), with the `assert` that pins it. Fixing the screen lets the next screen get it wrong the same way.
2. **Then in the gate.** Each finding belongs to a family (flow that does not close, sum that does not match, role × data, indiscreet notice, rule stated in two ways). Extend the gate for the **family**, not for the case: declare the flow that was missing, mark the counter, add the rule in `build/gates/coherence_rules.py`. Run it against what is published: what the rule catches beyond the finding is a fix of the same round.
3. **Only then the artboards.** Rebuild, run the gates of the skill and the coherence one until 0 FAIL.
4. **Other canvases.** A new rule that catches a canvas already published: fix it there too (`batch.py <canvas> <batch> --ids …`) or record it as pending with the reason. An incoherence fixed on one canvas and alive on another is the same incoherence.
5. **Redo the screenshots** (`screenshots.py --flows … --before`) and look at the fixed flows at reading size.
6. **Record finding by finding** in `state/evaluation.md`: id, **fixed** (what changed and where), **partly** (what is missing and why) or **open** (what it needs: source, client's decision, another stage). At the end of the section, the scoreboard by severity and "what the new rules caught" (how many FAIL, on which canvases). `delivery_check.py` requires the file when an `EVALUATION.md` exists.

7. **Next round: new evaluation first, check afterward.** Whoever evaluates again **does not receive** the previous report or `state/evaluation.md`: they walk through the flows as on the first time and give the scores. Only with the new report delivered is the previous one opened and checked finding by finding: **resolved**, **still there** or **not checked** (the screen was not seen in this round). That list "since the last round" goes at the end of `state/evaluation.md` and **never** changes the scores or the findings of the new evaluation. An old finding that is still there and that the new evaluation did not see goes in as a finding of its own, with the same severity.

P0 and P1 close before delivery. What stays open is stated in the delivery message, with the reason, without rounding.
