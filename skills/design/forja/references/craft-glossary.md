# Craft glossary: precise names for states, flows and laws (since Forja v2.15.3)

The `glossary/` folder is the copy of the [software-craft-glossary](https://github.com/Learnmore-smart/software-craft-glossary) (MIT; source and commit in `glossary/SOURCE.md`). It has 185 concepts (copy of 2026-12-05; there were about 110) of UX, interface text, visual consistency, resilience, concurrency, performance, measurement, verification and product judgment. Each one comes with **Meaning · Use · Ask · Moves · Verify · Adjacent**. The seed came from the list of terms (coyote time, hitstop, optimiztic UI, liveness…) that Carlos brought.

Forja uses the glossary to **name what each state and each step promise** and to say **how to verify it**. The jargon does not go on the screen. It stays in the flow notes, in `DESIGN.md`, in the laws and in `CLAUDE.md`, where the coding agent reads it.

## 1. How to read it

- Read **only the file of the section** the problem asks for (the routing table is in `glossary/README.md`); never the whole glossary.
- Use 1 to 3 concepts per point. Naming ten terms in a note is noise.
- Separate neighbors that get confused: perceived latency is not real latency; safety is not liveness; graceful degradation is not optimiztic UI.
- Convert it into a decision: for each term used, write the **action** (Moves) and the **verification** (Verify), not just the name.

## 2. Where it comes into Forja

| Where | What to write | Example |
|---|---|---|
| State catalog (`content_*.py`, §5) | next to each state that `applies`, the term and the verification | "Loading · Skeleton screen: same geometry as the content; verify: `shift_check` with no shift" |
| Flow step sticky (`flows.md` §3) | on every asynchronous action (save, send, pay, sync), the chosen pattern | "Optimiztic UI: the heart fills at once; if it fails, it goes back and warns (Rollback)" |
| Laws (`product-laws.md`) | the `terms` field with the guarantee | "Read-your-writes", "Linearizability" |
| `DESIGN.md` → Screen states | the term and the Verify of each non-obvious state | |
| `CLAUDE.md` → Proving it works | the Verify of each term cited, as a checklist | "test slow network, duplicate submission, offline, server rejection" |
| Design review (§9) | the finding with the term, when it helps to explain | "Weak information scent: 'Solutions' in the menu does not promise a refund" |

## 3. Quick map: Forja state or situation → term

| In Forja | Term(s) | File |
|---|---|---|
| Loading, skeleton | Skeleton screen, Shimmer, Loading priority, Perceived latency | `ux/async-states-and-feedback.md`, `ux/perception-and-cognition.md` |
| Refreshing, stale data with refresh | Stale-while-revalidate, Visibility of system status | `ux/async-states-and-feedback.md`, `ux/perception-and-cognition.md` |
| Action that trusts success (like, move, mark done) | Optimiztic UI, Rollback, Reconciliation | `ux/async-states-and-feedback.md` |
| In progress, sending | Pending state, Input buffering | `ux/async-states-and-feedback.md`, `ux/input-forgiveness-and-errors.md` |
| Done with Undo, delete | Undo, Destructive action protection, Confirmation | `ux/input-forgiveness-and-errors.md` |
| Form, validation | Validation timing, Forgiving format, Constrained input, Typo tolerance | `ux/input-forgiveness-and-errors.md` |
| Gesture that tolerates delay (release, drag near the edge) | Coyote time, Direct manipulation, Interruptibility | `ux/input-forgiveness-and-errors.md`, `ux/interaction-and-motion.md` |
| Moment of success that has to carry weight (payment, goal) | Hitstop, Impact frame, Follow-through | `ux/interaction-and-motion.md` |
| Nothing jumps on load or when a label changes | Layout shift, Reserved space, Content jumping, Late-injected UI | `ux/layout-stability.md` |
| Partial failure, service down | Graceful degradation, Fault isolation, Timeout, Retry with backoff and jitter | `resilience/failure-design-and-flow-control.md` |
| Offline and sync | Eventual consistency UX, Read-your-writes, Reconciliation | `ux/async-states-and-feedback.md`, `systems/consistency-and-distribution.md` |
| Two people or two tabs touching the same item | Race condition, Atomicity, Linearizability | `systems/concurrency-and-progress.md`, `systems/consistency-and-distribution.md` |
| Queue, process that can get stuck | Liveness, Deadlock freedom, Starvation freedom | `systems/concurrency-and-progress.md` |
| Progressive disclosure, "Advanced" | Progressive disclosure, Cognitive load, Hick's law | `ux/navigation-and-information-architecture.md`, `ux/perception-and-cognition.md` |
| Menu labels, navigation | Information scent, Wayfinding, Deep linking | `ux/navigation-and-information-architecture.md` |
| Targets and accessibility | Hit target size, Accessible name, Focus visibility, Reduced motion, Color independence | `ux/accessibility-and-inclusion.md` |
| Metrics of the pitch and of the PRD | Denominator blindness, Vacuously true, Goodhart's law, Survivorship bias | `logic-and-measurement/truth-evidence-and-metrics.md` |
| "All tests passed", "0 failures" from a gate | Vacuously true | `logic-and-measurement/truth-evidence-and-metrics.md` |
| Button label, error, empty and confirmation text | Microcopy, Verb-first labels, One verb per action, Front-loading, Localization | `ux/copy-and-content-clarity.md` |
| Tokens, radii, alignment, density, the same item equal on every screen | Design tokens, Concentric radius, Optical alignment, Tabular numerals, Information density, Stable identity | `ux/visual-consistency-and-density.md` |
| Before → after parity, blind evaluation, reference screenshots | Visual regression testing, Golden / snapshot tests, Blind review, A/B captures, Regression gates | `logic-and-measurement/verification-and-quality.md` |
| Product laws and what the gate proves | Invariants, Property-based testing | `logic-and-measurement/verification-and-quality.md` |
| Activation, first value, defaults and exits of the onboarding | Time to value / aha moment, Sensible defaults, Pit of success, Escape hatch, Friction log, Paper cuts, Peak-end rule | `product-and-evolution/product-judgment-and-adoption.md` |

## 3b. Extra terms (`glossary/forja-extra.md`)

> Since the copy of 2026-12-05, 37 of these terms also exist in the glossary (Microcopy, Design tokens, Concentric radius, Time to value, Idempotency, Autosave…). Where the term is in both, **the glossary entry holds**, which has Ask, Moves and Verify; the one in `forja-extra.md` still holds for the "In Forja" line. Removing the repeated ones is the job of `right-word` (`generate.py --forja`), which is what generates the file.

The original glossary did not have 54 terms from @chenchengpro's list of 57 words (the reply to @poteto's post) or from @vineerpasam's two series of dumb→smart cards (engineering and UI: whitespace, 8-point grid, type scale). They are in `glossary/forja-extra.md`, each with **Meaning · Prompt · Verify · Adjacent · In Forja**, generated by the `right-word` skill (`skills/product/right-word`).

| In Forja | Extra term(s) |
|---|---|
| Action on money, stock, duplicate submission | Idempotency, Invariant, Single source of truth |
| Every wait (which indicator it gets) | Response time limits, Doherty threshold, Animate the result not the wait |
| Save, draft, offline | Autosave, Local-first, Last-write-wins |
| Search, filters, map | Debounce vs throttle, Prefetch on intent |
| Duration and curve of the animations | Frequency-gated motion, Ease-out vs ease-in, Transform-origin |
| Tokens, radii, numbers, space and typography | Design tokens, Concentric radius, Tabular numerals, Optical alignment, 8-point grid, Type scale, Whitespace |
| Empty, error, state matrix | Empty state, Complete state coverage, Error prevention and recovery, Undo over confirm, Poka-yoke |
| Interface text | Microcopy, Verb-first labels, One verb per action, Front-loading |
| Brief and onboarding | Job to be done, Time to value, Cold start, Sensible defaults, Pit of success |
| Launch and build | Dogfooding, Tracer bullet, Feature flag, Blast radius, Seam, Deep module |
| Laws → oracle | Invariant, Property-based test, Golden test |

In the flow note, use the **Prompt** of the term as a template: term, number or rule, failure and verification. So as not to choose term by term, run the lenses of the feature (`skills/product/right-word/scripts/lenses.py`): it detects the traits (payment, offline, list, deletion…) and returns the right lenses with the default decision.

## 4. The "vacuously true" rule holds for Forja itself

"0 FAIL" on a gate only says something if the gate measured something. At delivery, say **how many artboards, controls, laws or slides** each gate measured (the scripts print the count). A gate that measured 0 items does not count as passed.
