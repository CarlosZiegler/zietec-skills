# Glossary index

Read the smallest relevant file first. Entries are intentionally concise and practical.

## UX

| File | Focus | Example terms |
|---|---|---|
| [`ux/perception-and-cognition.md`](ux/perception-and-cognition.md) | How users perceive speed, meaning, effort, and control | perceived latency, cognitive load, affordance, mental model |
| [`ux/interaction-and-motion.md`](ux/interaction-and-motion.md) | Physical interaction and motion quality | hitstop, interruptibility, velocity handoff, rubber-banding |
| [`ux/input-forgiveness-and-errors.md`](ux/input-forgiveness-and-errors.md) | Human timing mistakes, validation, recovery, destructive actions | coyote time, input buffering, undo, validation timing |
| [`ux/navigation-and-information-architecture.md`](ux/navigation-and-information-architecture.md) | Findability, labels, hierarchy, disclosure | information scent, progressive disclosure, wayfinding |
| [`ux/async-states-and-feedback.md`](ux/async-states-and-feedback.md) | Loading, optimistic updates, rollback, stale data | optimistic UI, skeleton screen, rollback, stale-while-revalidate |
| [`ux/layout-stability.md`](ux/layout-stability.md) | Layout shift, reserved space, font and hydration movement | CLS, scroll anchoring, hydration shift, late-injected UI |
| [`ux/accessibility-and-inclusion.md`](ux/accessibility-and-inclusion.md) | Inclusive interaction and perception | keyboard operability, reduced motion, focus visibility |

## Resilience, systems, and performance

| File | Focus | Example terms |
|---|---|---|
| [`resilience/failure-design-and-flow-control.md`](resilience/failure-design-and-flow-control.md) | Partial failure, retries, overload, isolation | graceful degradation, circuit breaker, backpressure |
| [`systems/concurrency-and-progress.md`](systems/concurrency-and-progress.md) | Progress and correctness under concurrency | liveness, safety, deadlock freedom, race condition |
| [`systems/consistency-and-distribution.md`](systems/consistency-and-distribution.md) | Distributed agreement and replica behavior | linearizability, eventual consistency, quorum, split brain |
| [`systems/performance-and-resource-flow.md`](systems/performance-and-resource-flow.md) | Queues, saturation, tail behavior, resource bottlenecks | tail latency, Little's law, cache stampede |

## Logic, measurement, and evolution

| File | Focus | Example terms |
|---|---|---|
| [`logic-and-measurement/truth-evidence-and-metrics.md`](logic-and-measurement/truth-evidence-and-metrics.md) | Evidence quality and metric traps | vacuously true, denominator blindness, Goodhart's law |
| [`product-and-evolution/contracts-and-change.md`](product-and-evolution/contracts-and-change.md) | Compatibility, rollout, API and product evolution | Hyrum's law, backward compatibility, canary release |

## Entry shape

Every entry uses the same practical skeleton:

- **Meaning** — what the term means in plain language.
- **Use** — when the term is the right lens.
- **Ask** — the diagnostic question.
- **Moves** — design or engineering actions.
- **Verify** — how to observe or test it.
- **Adjacent** — nearby concepts it can be confused with.

See [`../references/term-template.md`](../references/term-template.md).
