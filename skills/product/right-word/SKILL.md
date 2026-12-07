---
name: right-word
description: "Engineering and product lenses applied on their own: it reads a feature, a flow or a decision, recognizes what it involves (payment, offline, list, deletion, collaboration, integration…) and applies the right decisions (idempotency, optimistic UI, undo over confirm, local-first, blast radius…) with the test that proves each one, without interrogating the user. It also audits UI and performance with evidence and swaps vague requests for the right term. It gathers the words of @poteto, of @chenchengpro, the two card series of @vineerpasam (code and UI) and the software-craft-glossary. Use it when planning or changing a feature, writing an ADR, an acceptance criterion, a flow note or a prompt, reviewing a screen or a PR, and when the request is “make it faster”, “make it prettier” or “do not let it break”. The user may write in any language."
---

# right-word

You can only ask for what you can name. Here each name is also a **lens**: a question, a decision and a proof. Payment asks for idempotency, search asks for debounce, deleting asks for undo over confirm and the field app asks for local-first. The skill recognizes that on its own, decides by the default and records it.

What is inside:

- 69 terms, each with its meaning, **Ask** (the diagnostic question), where you have met it, vague request → sharp request and **Verify**;
- 22 feature traits, each linked to the lenses it asks for, with the default decision;
- the whole software-craft-glossary (MIT, 113 terms) to go deeper.

**Language.** The skill, its scripts and its outputs are in English. The user may write in any language: the trait detection reads English, Portuguese and German, and `search.py` accepts a request in any of the three. Write the result (note, ADR, criteria) in the language of the document it goes into, and keep the term itself in English.

## Principle: decide, do not interrogate

- **Do not run a round of questions.** Detect the traits, apply the default decision of each lens and write what you decided, with the reason and the Verify.
- **Ask only when three things hold together:** the decision is expensive to undo, there are two reasonable options and the default may be wrong for this product. Even then, go on with the default and mark it as **Open**. `lenses.py` already does that (e.g.: an offline edit conflict stays LWW per field until the owner says otherwise).
- **A lens that does not apply is left out, with the reason.** E.g.: “no optimistic UI on money: explicit pending state”.

## Files

| File | When to read it |
|---|---|
| `scripts/lenses.py` | every feature, flow or decision: it returns the lenses with the decision and the Verify |
| `references/lenses.md` | to see the trait → lenses map or adjust a default decision |
| `references/terms/README.md` | index of the 69 terms by group; then only the `<group>.md` that matters |
| `scripts/audit.py` | a live UI or a local build: it measures and names what it found |
| `scripts/search.py "<request>"` | find the term from the words of a vague request |
| `references/glossary/README.md` | when the term asks for more depth (Use · Ask · Moves) or is not among the 69 |
| `references/sources.md` | when quoting, teaching or building material for other people |
| `scripts/install.py <repo>` | take the skill into the repo of a product |
| `scripts/terms.py` | single source: terms, Ask, traits and decisions; change it here and run `scripts/generate.py --forja` |

Never load the whole glossary. Read the index, then one or two files.

## Mode 1: lenses of a feature (planning)

Use it when ideating, specifying or breaking any feature into tasks: PRD, story, ticket, flow note.

1. Run `python3 scripts/lenses.py -a <file>` or `python3 scripts/lenses.py "<description>"`.
2. Read the detected traits. If an obvious trait did not show up, force it with `--traits id`. If one showed up that does not hold, remove it with `--without id` and say why.
3. Apply the **Always** lenses (job to be done, Kano, pit of success, escape hatch) and the ones of each trait. Adjust each default decision to the product, without losing the number and the Verify.
4. Write the result where it will be read. `--format` picks the output:

   | Destination | `--format` |
   |---|---|
   | Development note of a flow | `note` |
   | Acceptance criteria | `criteria` |
   | Full plan | `plan` |
   | Architecture decision | `adr` |

5. The states the lenses ask for go into the list of states of the screen: Offline, Syncing, Pending, Undo, First-use empty.

## Mode 2: architecture and ADR

Use it when choosing a stack, a data model, a queue, sync, a provider or an integration.

- Run `lenses.py --format adr --adr <no.> --title "<decision>"` on the text of the problem. The ADR comes out with context (traits), decision (the lenses), consequences and verification. Fill in the cost (−) of each decision.
- The system lenses decide the architecture:
  - **idempotency** on every write that can repeat;
  - **linearizability** where two cannot both win;
  - **local-first** + **last-write-wins** per field in a field app;
  - **backoff with jitter** on every external call;
  - **liveness** on a queue and a job;
  - **seam** and **deep module** on a provider;
  - **single source of truth** on a rule and a price.
- A product law that becomes an invariant gets a **property-based test**. An approved output gets a **golden test**.

## Mode 3: changing a flow or a decision

Use it in a repo that already exists, when a feature changes or a decision is reviewed.

1. Run `lenses.py -a <new version> --before <previous version>`.
2. **APPLY**: lenses that come in, each with a decision and a Verify.
3. **REVIEW**: lenses that leave. Do not remove a test or a guarantee without confirming that the feature no longer needs them.
4. Update the ADR (date, decision, reason), `LENSES.md` and the flow note.
5. Run the Verify of the lenses that stay. An invariant that broke is a regression, not a change of decision.

## Mode 4: auditing UI and performance

Use it with the UI live (URL, localhost or a build in a file).

- Run `python3 scripts/audit.py <url> [--mobile] [--search "<selector>"]`. It measures:
  - CLS and what jumped;
  - LCP and long tasks;
  - repeated requests;
  - requests per keystroke in the search;
  - generic labels;
  - numbers without tabular-nums;
  - images without dimensions;
  - small touch targets on mobile.
- Each finding comes with a term, evidence, a sharp fix request and a Verify. It exits with code 1 if there is a FAIL.
- The audit is never vacuously green. If it found neither controls nor numbers, it fails.
- Then review by hand what a script does not measure (Mode 5), using the **Always, in every review** lenses of `references/lenses.md`.

## Mode 5: reviewing (screen, PR, spec)

Write each finding as **term + evidence + action**. Example: “Weak information scent: ‘Solutions’ does not promise a refund; rename it to ‘Returns and refunds’.”

Use the **Ask** of the term as the review question. The term is there to be searched and learned, not to make the criticism harsher.

## Mode 6: sharpening a request

Use it when someone writes a vague prompt, task or ticket.

1. **Find the vague verb:** “faster”, “prettier”, “not break”, “consistent”, “be careful with”.
2. **Search for 1 to 3 terms** with `search.py`. If none fits, do not force it.
3. **Separate the neighbors:**
   - perceived latency is not real latency;
   - debounce is not throttle;
   - liveness is not safety;
   - undo is not confirmation.
4. **Rewrite** in the mold and show the before and the after, one line each:

   ```
   <term>: <behavior with a number or a rule>; <what happens on failure>.
   Verify: <a test an agent can run or observe>.
   ```

> **Dumb.** Make sure we don't charge twice.
> **Smart.** Make the charge endpoint idempotent: the client sends an Idempotency-Key per checkout; the server stores the first result for 24 h and returns it for any repeat.
> **Verify.** Fire the same request three times concurrently: one charge exists and all three responses are identical.

## Mode 7: teaching

For cards, slides or team onboarding, each term becomes a card with four parts:

- the name;
- one line of explanation;
- **You've met it**;
- the dumb → smart pair.

Cite the source of each term (`references/sources.md`). Do not copy the text of the posts.

## In the product repo

Run `python3 scripts/install.py <repo>`. It does three things:

- copies the skill to `.claude/skills/right-word`;
- puts in `CLAUDE.md` a short block saying when to use the lenses;
- creates `LENSES.md`, the record per feature.

Running it again updates the copy and the block without duplicating. From then on, every agent that touches a feature goes through Mode 1 or Mode 3.

## Rules

- **Lenses by the trait, not by the list.** Only the ones the feature asks for, plus the ones of the Always block. Running all 69 on everything is noise.
- **1 to 3 terms per request** in Mode 6. Ten terms in a prompt make the agent lose focus.
- **Every term comes with a Verify.** Without verification, the term is only decoration.
- **The jargon does not go on the screen.** It stays in the prompt, the spec, the flow note, the ADR and the code. The user reads “Undo”, not “undo over confirm”.
- **Use numbers.** Write “Debounce 250 ms”, not “a reasonable debounce”, and “Ease-out 200 ms”, not “a smooth animation”.
- **Do not invent a term.** If the concept is neither here nor in the glossary, describe the behavior in plain words.

## Together with ui-craft

The “layout” trait pulls the visual lenses (hierarchy, whitespace, 8-point grid, type scale, tokens). The measures and the visual audit are in the ui-craft skill (`skills/design/ui-craft`): `tokens.py` generates the tokens with checked contrast and its `audit.py` points to the broken rule. The `audit.py` here measures behavior and performance (CLS, LCP, debounce, repeated requests). Run both.

## Together with Forja

Forja uses right-word at four points:

- **Glossary:** `references/glossary/forja-extra.md` (54 terms, generated with `generate.py --forja`).
- **Plan:** the lenses step after the PRD generates `build/lenses.md`.
- **Artboards:** the flow notes and the ADRs of the ARD use the decisions of the lenses.
- **Handoff:** `LENSES.md` goes in the package and the skill is installed in the product repo.

Forja's `laws_check` accepts the terms in the product laws.
