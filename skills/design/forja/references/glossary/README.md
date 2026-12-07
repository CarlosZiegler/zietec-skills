# Glossary index

Read the smallest relevant file first. Entries are intentionally concise and practical. This copy keeps the 18 section files the Forja uses (interface, systems, verification and product); the game-craft, graphics and netcode files of the source are left out (see `FONTE.md`).

## UX and interface

| File | Focus | Example terms |
|---|---|---|
| [`ux/perception-and-cognition.md`](ux/perception-and-cognition.md) | How users perceive speed, meaning, effort, and control | perceived latency, cognitive load, affordance, mental model |
| [`ux/interaction-and-motion.md`](ux/interaction-and-motion.md) | Physical interaction and motion quality | hitstop, interruptibility, velocity handoff, rubber-banding |
| [`ux/input-forgiveness-and-errors.md`](ux/input-forgiveness-and-errors.md) | Human timing mistakes, validation, recovery, destructive actions | coyote time, input buffering, undo, validation timing |
| [`ux/navigation-and-information-architecture.md`](ux/navigation-and-information-architecture.md) | Findability, labels, hierarchy, disclosure | information scent, progressive disclosure, wayfinding |
| [`ux/async-states-and-feedback.md`](ux/async-states-and-feedback.md) | Loading, optimistic updates, rollback, stale data | optimistic UI, skeleton screen, rollback, loading masking |
| [`ux/layout-stability.md`](ux/layout-stability.md) | Layout shift, reserved space, font and hydration movement | CLS, scroll anchoring, hydration shift, late-injected UI |
| [`ux/visual-consistency-and-density.md`](ux/visual-consistency-and-density.md) | Visual hierarchy, identity, tokens, alignment, typography, density | stable identity, design tokens, Gestalt principles, safe area / overscan |
| [`ux/copy-and-content-clarity.md`](ux/copy-and-content-clarity.md) | Interface language, action labels, scanability, localization | microcopy, verb-first labels, front-loading, localization |
| [`ux/accessibility-and-inclusion.md`](ux/accessibility-and-inclusion.md) | Inclusive interaction, controller navigation, legibility, captions | keyboard operability, reduced motion, input remapping, subtitles and captions |

## Resilience, systems, and multiplayer

| File | Focus | Example terms |
|---|---|---|
| [`resilience/failure-design-and-flow-control.md`](resilience/failure-design-and-flow-control.md) | Partial failure, retries, overload, isolation | graceful degradation, circuit breaker, backpressure |
| [`systems/concurrency-and-progress.md`](systems/concurrency-and-progress.md) | Progress and correctness under concurrency | liveness, safety, deadlock freedom, livelock |
| [`systems/consistency-and-distribution.md`](systems/consistency-and-distribution.md) | Distributed agreement and replica behavior | linearizability, eventual consistency, quorum, split brain |
| [`systems/performance-and-resource-flow.md`](systems/performance-and-resource-flow.md) | Queues, saturation, tail behavior, resource bottlenecks | tail latency, Little's law, cache stampede |

## Logic, verification, and product

| File | Focus | Example terms |
|---|---|---|
| [`logic-and-measurement/truth-evidence-and-metrics.md`](logic-and-measurement/truth-evidence-and-metrics.md) | Evidence quality and metric traps | vacuously true, denominator blindness, Goodhart's law |
| [`logic-and-measurement/verification-and-quality.md`](logic-and-measurement/verification-and-quality.md) | Correctness evidence, regression practice, playtesting, visual quality | invariants, fuzzing, property-based testing, visual regression testing |
| [`product-and-evolution/product-judgment-and-adoption.md`](product-and-evolution/product-judgment-and-adoption.md) | Activation, product quality, capability growth, user value | job to be done, time to value, pit of success, friction log |
| [`product-and-evolution/contracts-and-change.md`](product-and-evolution/contracts-and-change.md) | Compatibility, rollout, API and product evolution | Hyrum's law, backward compatibility, canary release, kill switch |

## Entry shape

Every entry uses the same practical skeleton:

- **Meaning** — what the term means in plain language.
- **Use** — when the term is the right lens.
- **Ask** — the diagnostic question.
- **Moves** — design or engineering actions.
- **Verify** — how to observe or test it.
- **Adjacent** — nearby concepts it can be confused with.

See [`../references/term-template.md`](../references/term-template.md).
