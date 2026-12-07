---
name: simplify-design
description: Simplifies screens, flows and interfaces by removing what does not earn its place - one main action, fewer elements, colors, sizes and steps, without losing function or accessibility. Use for "simplify this", "it is cluttered", "clean up this screen". The user may write in any language.
---

# Simplify design

Simplicity is not removing features. It is removing what stands between the person and their goal. Every element justifies its existence or goes. Answer in the user's language.

## Modes

- **Review** ("what can be removed?"): report only. Nothing changes until the user chooses.
- **Apply** ("simplify", "clean up"): cut, render before and after, report.
- **Autocheck**: called by another skill (e.g. Forja before the self-review). Cut within scope and return the list of what changed.

## 1. Find the essence

- What is the job of the screen and the **one** next action? If it cannot be said in one sentence, ask. Do not guess.
- Which 20% deliver 80% of the value?
- Read the brief, the DESIGN.md or the design system. Where the system defines a value, the system wins.

## 2. Inventory with numbers (before)

Render the screen and count:

- interactive elements;
- actions that look primary;
- saturated colors;
- font sizes and weights;
- levels of nested containers and cards inside cards;
- steps of the flow;
- words on the screen.

Those numbers are the "before".

## 3. Classify each element

| Decision | When |
|---|---|
| Keep | it serves the main action or the person's decision |
| Merge | two blocks say or do the same thing |
| Hide | it is rare: it goes to "More", an accordion or the next step |
| Move | it is used somewhere else and should live there |
| Remove | nobody would miss it |

Each decision carries 1 line of why.

## 4. Cut by dimension

**Architecture**

- One primary action, few secondary ones, the rest tertiary or hidden.
- Nothing repeated that was already said somewhere else.

**Visual**

- 1 to 2 brand colors plus neutrals. Status colors stay, always with a shape or text alongside.
- One font family, 3 to 4 sizes, 2 to 3 weights.
- Remove borders, shadows and backgrounds that do not serve the hierarchy.
- Never a card inside a card. Space and alignment in place of boxes.

**Layout**

- Simple vertical flow when possible.
- One alignment per group.
- One spacing scale, with generous breathing room.

**Interaction**

- Fewer choices.
- Smart defaults in place of options.
- In-place editing instead of a modal.
- If the flow can lose a step, it loses it.

**Text**

- Cut filler, not meaning.
- Active voice: "Save changes", not "The changes will be saved".
- No jargon. No title that repeats the introduction.
- Button = verb + object.

**Code** (when the screen is code)

- Dead CSS and orphan components go.
- Three variants usually cover 90% of the cases.
- Shallower component tree.
- Prefer the component that already exists and the browser's native feature to the hand-made one.

## 5. Never sacrifice

- accessibility: labels, contrast, targets of at least 44 px, visible focus;
- information the person needs to decide;
- the states: empty, error, loading, offline;
- hierarchy: something still has to win the first glance;
- the real complexity of the domain: too simple becomes a mystery;
- necessary function: what leaves the view needs a way to reach it.

## 6. Verify (after)

- Render again at the same sizes (390 and 1440 px).
- Redo the count of step 2.
- 5-second test: is what you see first the most important thing?
- Did the main task get faster? Is everything necessary still reachable?

## 7. Report

- Before and after table with the numbers of step 2.
- What left, merged or was hidden: why and where the access went.
- What stayed on purpose, although it looks like something to cut.
- In Review mode: findings ranked (blocks or misleads > delays > looks careless). Stop until the user chooses.

## Rules

- Changing a shared piece (a button used on 20 screens) is not a local cut: list the affected screens before changing it.
- Say no to good ideas to make room for great execution.
- In doubt between hiding and removing, hide and record it.

Base: distill (pbakaus/impeccable, Apache-2.0), critique rules of craft (diego3g, MIT) and Refactoring UI.
