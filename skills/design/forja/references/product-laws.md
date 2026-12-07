# Product laws: what proves a feature works (since Forja v2.15.3)

Forja already knows the business rules: they are in the PRD (rules, requirements, user stories) and in the user's decisions. What was missing was delivering those rules in a format the coding agent can **prove**, not just read. This file says how to write the laws, where they show up in the package and how Claude Code uses them with [TanStack Oracles](https://github.com/TanStack/oracles) (`@tanstack/oracles`).

## 1. Why laws and not only acceptance criteria

Oracles defines an oracle like this: a **law** approved by the owner; the agent generates sequences of operations where the law matters; an **independent model** judges what production did; and defects planted on purpose (mutants) test whether the test notices the failure. Three of its rules change what Forja delivers:

- **The law comes before the code** and is approved by whoever decides the product. An approved law is not asked about again.
- **What production does is evidence, never authority.** If the code and the law disagree, the law holds until the owner decides. Adjusting the model to match the code is "model hacking".
- **A law is not a list of examples.** The Oracles review calls a law written as cases a shortcut ("law as examples"). A Given / When / Then criterion is an example: it stays in the PRD as an acceptance test, but it does not replace the law.

| | Acceptance criterion (US) | Law |
|---|---|---|
| Form | Given a paid order, when I tap Download, then the PDF is saved | The receipt downloaded for any paid order always has the same total and items as the order at the moment of payment |
| Covers | one path | the whole domain (any order, any sequence, offline, two tabs) |
| Proven with | e2e | oracle (history generator + model + mutants); e2e where only the real app proves it |

## 2. Writing the laws (`build/laws.py`)

After the PRD (section 2 of `SKILL.md`), before the screens. Format in the header of `scripts/laws_check.py`. Each law:

| Field | What goes in | Example (Empore) |
|---|---|---|
| `law` | **one** sentence about the whole domain, with a quantifier (every, never, always, any, each, no) | "A person is never scheduled for two services that overlap in time." |
| `authority` | the ids of the PRD that decide (BR, FR, US, NFR, ADR) | `["RN-05", "RF-11"]` |
| `domain` | for which inputs and sequences it holds | "any sequence of creating, swapping, accepting and declining schedules, including in two tabs and offline" |
| `observation` | what is looked at and where (screen with a stable number, endpoint, event) | "Dienste list (screen 4.1) and `GET /dienste?person=`" |
| `checkpoint` | when the law holds | "after each operation confirmed by the server" |
| `model` | the suggested independent model, simpler than production | "map person → intervals; overlap by direct comparison" |
| `stories` | the sequences that reach the states that matter | "swap the person after accepting; two coordinators scheduling at the same time" |
| `defect` | the plausible defect the law has to catch (it becomes a mutant) | "checking only the same day and not the overlap; ignoring a declined schedule that comes back" |
| `proof` | `oracle`, `e2e`, `real-app-only` (push, real payment, system permission, performance on a device) or `manual` | `oracle` |
| `terms` | 1–3 glossary terms that name the guarantee (`craft-glossary.md`, incl. `glossary/forja-extra.md`) | `["Idempotency", "Linearizability"]` |
| `status` | `proposed` until the user approves; `approved` after | |
| `open` | questions that change the law | "does a 5-minute overlap count?" |

The ids keep the prefix the PRD uses in its base language (RN/RF/RNF in a Portuguese PRD, BR/FR/NFR in an English one); `laws_check.py` only needs them to match `state/ids.json`.

**Where to take the laws from** (in this order):
1. Each **business rule** of the PRD (the 12): it becomes a law or goes into `NO_LAW` with the reason ("legal text, with no observable behavior"). The gate fails on a rule with no destination.
2. **Money, counts and sums** that show up on a screen (totals, balance, receipt, plan limit).
3. **Permission and privacy**: who sees what, deletion of data (GDPR/LGPD), role.
4. **Concurrency and order**: two people, two tabs, offline and sync, undo.
5. **Limits and states**: trial that expires, plan at the limit, expired invitation.

A typical v1 has 8 to 15 laws. Fewer than 6 is a sign that the rules were left out.

## 3. Approving

The laws go in the overview of the key screens or along with the PRD, in a short list (id, sentence, proof). The user approves, cuts or corrects. Only then `status="approved"`. With no answer, they stay `proposed` and the delivery says so. `LAWS.md` makes it clear that a proposed law needs the ok before it becomes an oracle.

A change of law later (the user changed the rule) follows Oracles: show the old law and the new one, with the reason, and only then rewrite.

## 4. Where the laws show up in the package

- **Doc**: an appendix "Product laws" after the PRD (id, law, authority, proof), in the 3 languages, with the glossary of the terms used.
- **Flows**: the sticky of the step where the law is observed cites the id ("L-03 holds here: the total changes along with it").
- **Handoff**: `LAWS.md`, generated by script, in the base language:
  ```sh
  python3 <forja>/scripts/laws_check.py build/laws.py --ids state/ids.json --md build/handoff/LAWS.md --lang <base> --product "<Name>"
  ```
  `state/ids.json` is the list of the ids of the PRD (generate it from the `content_*.py`). The gate runs with 0 FAIL before delivery.
- **`CLAUDE.md`**: the section "Proving it works" (`launch-and-handoff.md` §2) tells the coding agent to use Oracles from `LAWS.md`.

## 5. What Forja does NOT do

- It does not run Oracles or write the code of the oracle: the package has no production code. Claude Code runs it, in the product repository, with the `oracles-design` skill (or `oracles-explore` to find laws in code that already exists).
- It does not invent a rule to have a law: a law with no authority in the PRD or in a decision of the user is proposed and goes as a question.
- It does not replace e2e: the activation flow and the main flows keep their end-to-end tests. A `real-app-only` law becomes a verification task on the device.

## 6. Cautions with Oracles

- It is recent and still small (December 2026), and the strongest integration is with JavaScript and TypeScript. For Expo/React Native, the domain laws (backend, rules, sync) run in Node; the rest stays in e2e.
- The Oracles skill installs `@tanstack/oracles@latest` in the product's project and writes agent instructions. That happens in the product repository, with the user knowing, never inside the Forja session.
