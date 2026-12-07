# UX — Perception and cognition

Concepts for how users experience speed, effort, meaning, and control.

### Perceived latency

**Meaning.** How long a wait feels to the user, which may differ from measured latency. Visible progress often feels faster than an identical blank wait.

**Use.** Loading screens, mutations, startup, navigation, media playback, and any place users complain that something “feels slow.”

**Ask.** What does the user see during the wait, and does it communicate progress, continuity, or arrival?

**Moves.** Render useful content early, use progressive disclosure of loaded sections, show determinate progress when duration is known, preserve context, and avoid blocking input unnecessarily.

**Verify.** Compare measured timings with user perception; inspect filmstrips, loading states, and time-to-first-useful-content rather than only total completion time.

**Adjacent.** Actual latency, skeleton screen, optimistic UI, loading priority.

### Cognitive load

**Meaning.** The amount of working memory and attention a task demands. Interfaces fail when they make users hold or calculate information the system could carry for them.

**Use.** Dense forms, complex settings, onboarding, dashboards, error states, and multi-step flows.

**Ask.** What must the user remember, compare, decode, or calculate that the interface could make visible or unnecessary?

**Moves.** Group related decisions, reduce simultaneous choices, externalize state, use defaults, chunk steps, remove duplicate concepts, and postpone rare options.

**Verify.** Watch users complete the task without instructions; measure hesitation, backtracking, errors, and abandonment.

**Adjacent.** Progressive disclosure, recognition over recall, information scent, choice overload.

### Recognition over recall

**Meaning.** People are usually better at recognizing the right option than remembering it unaided. Interfaces should make possibilities visible rather than demand memory.

**Use.** Commands, navigation, forms, filters, file pickers, and recovery flows.

**Ask.** Is the user required to remember a command, location, exact spelling, or prior state when a visible cue could replace that memory?

**Moves.** Use visible labels, examples, autocomplete, recent items, previews, sensible defaults, and clear persistent navigation.

**Verify.** Test first-time and returning users without training; count help lookups and memory-dependent failures.

**Adjacent.** Cognitive load, affordance, information scent, mental model.

### Hick's law

**Meaning.** Decision time grows as the number and complexity of choices grows. More visible options usually cost more attention.

**Use.** Menus, pricing pages, settings, onboarding, toolbars, and empty states.

**Ask.** Which choices are genuinely needed now, and which are merely available?

**Moves.** Reduce the initial set, rank by likelihood, group related choices, use progressive disclosure, and make one recommended path clear.

**Verify.** Compare time-to-choice and abandonment before and after reducing or sequencing choices.

**Adjacent.** Progressive disclosure, choice overload, cognitive load, Fitts's law.

### Fitts's law

**Meaning.** The time to acquire a target depends on its size and distance. Small or distant controls are harder to hit, especially on touch and pointer devices.

**Use.** Buttons, icons, menus, hit areas, floating controls, destructive actions, and mobile interfaces.

**Ask.** Are frequent actions large and close enough, while rare or dangerous actions are not accidentally easy to hit?

**Moves.** Increase hit area beyond visual bounds, place frequent actions near the user's current context, separate destructive targets, and respect platform minimum target sizes.

**Verify.** Test with touch, pointer, zoom, tremor, and one-handed use; inspect hit areas rather than only visual glyphs.

**Adjacent.** Hit target size, Hick's law, destructive action protection, hysteresis.

### Jakob's law

**Meaning.** Users spend most of their time in other products, so they bring expectations formed elsewhere. Familiar patterns reduce learning cost unless there is a strong reason to deviate.

**Use.** Navigation, icons, gestures, form conventions, placement of account/settings/search, and platform-specific behavior.

**Ask.** Are we inventing a new pattern because it is better, or merely because it is different?

**Moves.** Follow platform and category conventions for common tasks; reserve novelty for the product's actual differentiator; label unfamiliar interactions.

**Verify.** Test whether first-time users predict behavior correctly before being taught.

**Adjacent.** Mental model, affordance, recognition over recall, platform convention.

### Mental model

**Meaning.** The user's internal explanation of what the system is, how it works, and what an action will do. Users act on that model, not on the implementation model.

**Use.** Onboarding, navigation, permissions, sync, billing, destructive actions, automation, and any system with hidden state.

**Ask.** What does the user believe is happening, and where does that belief diverge from system reality?

**Moves.** Name objects in the user's language, expose causal feedback, make state visible, align metaphors with behavior, and correct misleading expectations early.

**Verify.** Ask users to predict outcomes before acting; compare predictions across common and edge cases.

**Adjacent.** Information scent, affordance, feedback, visibility of system status.

### Affordance

**Meaning.** The perceived possibility of action offered by an object. A control that looks clickable invites clicking; a control that looks static does not.

**Use.** Buttons, cards, rows, links, draggable objects, toggles, sliders, and touch interfaces.

**Ask.** Can users tell what actions are available before they experiment?

**Moves.** Use platform-native control shapes, consistent visual treatment, cursor/hover/focus feedback, labels, shadows, handles, and spatial placement that matches the action.

**Verify.** Ask users what they think can be clicked, dragged, edited, or expanded before letting them interact.

**Adjacent.** Signifier, feedback, direct manipulation, exit affordance.

### Signifier

**Meaning.** The explicit cue that communicates where an action is possible. Signifiers make affordances discoverable; an affordance may exist, but users need a perceptible sign to discover it.

**Use.** Icon-only controls, hidden gestures, truncation, expandable sections, drag-and-drop, and nested menus.

**Ask.** What visible cue tells the user that this hidden action exists?

**Moves.** Add labels, chevrons, handles, overflow icons, hint motion, keyboard shortcuts in menus, and persistent cues for hidden content.

**Verify.** Test discoverability without hints; hidden actions with no signifier should count as missing for most users.

**Adjacent.** Affordance, progressive disclosure, hidden-content cue, wayfinding.

### Visibility of system status

**Meaning.** Users should be able to tell what the system is doing and what state it is in within a reasonable time.

**Use.** Saving, syncing, uploading, loading, background jobs, connectivity, automation, and permission states.

**Ask.** After every meaningful action, can the user tell whether it is pending, succeeded, failed, or still unchanged?

**Moves.** Provide timely feedback, persistent state labels where ambiguity is costly, progress for long operations, and honest recovery paths.

**Verify.** Trace every state transition and confirm there is a visible, accurate representation for pending, success, failure, cancellation, and retry.

**Adjacent.** Feedback, perceived latency, optimistic UI, error recovery.

### Response time limits

**Meaning.** User perception changes at distinct latency thresholds: an action can feel instant, continuous, delayed, or broken depending on how long feedback takes.

**Use.** Performance budgets, input feedback, navigation, mutations, startup, and any interaction where small timing differences change user behavior.

**Ask.** Which operations cross perceptual thresholds, and what feedback is visible before and after each threshold?

**Moves.** Set explicit targets for input acknowledgment, first useful content, and completed work; render immediate acknowledgment, then progressive results; prioritize interaction latency over cosmetic throughput.

**Verify.** Measure event-to-feedback and event-to-completion at p50, p95, and p99 on real devices and networks; compare the timings with the intended thresholds.

**Adjacent.** Perceived latency, Doherty threshold, tail latency, visibility of system status.


### Doherty threshold

**Meaning.** A classic rule of thumb that user engagement rises when a system responds in roughly 400 milliseconds or less. It is a useful target for tight task loops, not a universal law.

**Use.** Short repeated interactions such as editing, querying, navigating, command execution, and collaborative work.

**Ask.** Does the system stay inside the fast conversational loop for the operations users repeat most often?

**Moves.** Optimize the common path first, remove blocking round-trips, cache or prefetch likely data, and give immediate local feedback when completion cannot be instant.

**Verify.** Measure the repeated task loop end to end; check whether the median and tail remain near the chosen sub-second target.

**Adjacent.** Response time limits, perceived latency, prefetch on intent, optimistic UI.

