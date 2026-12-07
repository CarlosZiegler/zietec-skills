# UX — Async states and feedback

Concepts for networked software, uncertain timing, and user trust while work is in flight.

### Optimistic UI

**Meaning.** The interface shows the likely successful result before the server confirms it, while keeping a truthful failure and rollback path.

**Use.** Likes, reordering, message sending, simple preference changes, collaboration edits, and fast mutations that usually succeed.

**Ask.** Is success likely enough, and failure reversible enough, that waiting for confirmation would mostly waste the user's time?

**Moves.** Apply local state immediately, reconcile with server truth, preserve ordering, make failure visible, and reverse or explain the change honestly.

**Verify.** Test slow networks, duplicate submits, offline use, server rejection, conflict, and rapid repeated action.

**Adjacent.** Rollback, reconciliation, perceived latency, eventual consistency UX.

### Skeleton screen

**Meaning.** Skeleton screens / placeholders are shaped like the content that is loading, preserving structure and making progress visible.

**Use.** Feeds, cards, profiles, dashboards, tables, article pages, and first-load experiences.

**Ask.** Does the placeholder accurately predict the final layout, or is it decorative filler that will jump away?

**Moves.** Match real content geometry, prioritize meaningful regions, avoid excessive shimmer, and replace sections progressively when possible.

**Verify.** Compare placeholder and loaded frames for layout shift, perceived speed, accessibility noise, and motion sensitivity.

**Adjacent.** Perceived latency, shimmer, layout stability, loading priority.

### Shimmer

**Meaning.** A subtle animated highlight over placeholder content indicating that loading is active.

**Use.** Skeleton screens and media placeholders where passive gray blocks would not clearly convey progress.

**Ask.** Does the animation communicate activity without attracting more attention than the content itself?

**Moves.** Keep motion slow and restrained, respect reduced-motion preferences, and remove shimmer as soon as real content or an error arrives.

**Verify.** Test reduced motion, contrast, battery-sensitive devices, and whether users mistake placeholders for real content.

**Adjacent.** Skeleton screen, spinner, reduced motion, perceived latency.

### Pending state

**Meaning.** The visible representation that an action or request has been accepted but not yet completed.

**Use.** Buttons, uploads, saves, messages, jobs, purchases, deployments, and background processing.

**Ask.** Can the user tell the difference between not started, in progress, succeeded, failed, and cancelled?

**Moves.** Make pending state explicit, prevent unsafe duplicate submission, preserve input, show progress when known, and keep a recovery path visible.

**Verify.** Test double click, navigation away, network loss, timeout, retry, and completion after the user leaves the screen.

**Adjacent.** Visibility of system status, idempotent submission, optimistic UI, progress indicator.

### Rollback

**Meaning.** The system undoes or compensates for an optimistic or partial change when confirmation fails.

**Use.** Optimistic UI, multi-step writes, distributed transactions, local-first sync, deployments, and reversible user actions.

**Ask.** If any step fails, what user-visible state remains, and is it truthful?

**Moves.** Design compensation before optimism, preserve prior state, order dependent operations carefully, and explain irreversible residue clearly.

**Verify.** Force failure at every step, including after partial success, and compare final local/server/user-visible states.

**Adjacent.** Optimistic UI, undo, reconciliation, graceful degradation.

### Reconciliation

**Meaning.** The process of merging local optimistic or offline state with authoritative server or shared state.

**Use.** Collaboration, offline-first apps, cached data, optimistic mutations, sync engines, and multi-device use.

**Ask.** Which copy wins when versions disagree, and can the user understand why?

**Moves.** Use deterministic ordering where possible, preserve user intent, surface conflicts that cannot be merged safely, and avoid silently discarding work.

**Verify.** Test concurrent edits, offline/online transitions, deleted parents, reordering, partial failure, and repeated sync.

**Adjacent.** Optimistic UI, conflict resolution UI, eventual consistency UX, linearizability.

### Stale-while-revalidate

**Meaning.** Cached content is shown immediately while fresher content is fetched in the background.

**Use.** Feeds, catalogs, dashboards, content pages, lists, and repeat navigation.

**Ask.** Is immediate stale content more useful than waiting for fresh content, and can users tell when it changes?

**Moves.** Show cached data without destructive layout movement, update predictably, label sensitive stale state when necessary, and avoid staleness for high-risk data.

**Verify.** Test repeat visits, slow revalidation, changed data, user edits in another device, and sensitive values such as balances or inventory.

**Adjacent.** Eventual consistency UX, perceived latency, replication lag, layout stability.

### Eventual consistency UX

**Meaning.** Interface design for situations where different copies of data may temporarily disagree before converging.

**Use.** Social counts, search indexes, analytics, collaborative state, multi-device sync, notifications, and distributed backends.

**Ask.** Which inconsistencies are acceptable, which need labeling, and which must be prevented because they undermine trust or correctness?

**Moves.** Choose consistency by data criticality, expose sync state where confusion is costly, avoid exact claims for approximate values, and design convergence without surprising jumps.

**Verify.** Test multi-device sequences, delayed replication, user edits after refresh, and permanent divergence failures.

**Adjacent.** Stale-while-revalidate, replication lag, linearizability, reconciliation.

### Loading priority

**Meaning.** Not all content should load or render with equal urgency; the user's next task determines what comes first.

**Use.** Startup, dashboards, feeds, detail pages, media, personalization, and progressive rendering.

**Ask.** What is the first useful thing the user came for, and what is blocking it unnecessarily?

**Moves.** Prioritize above-the-task content, defer secondary data, parallelize independent requests, avoid waterfalls, and render partial states intentionally.

**Verify.** Measure time to first useful interaction and inspect request/render order on realistic networks.

**Adjacent.** Perceived latency, skeleton screen, progressive enhancement, bottleneck.

### Prefetch on intent

**Meaning.** Loading likely next data or code when the user signals intent—such as hovering, focusing, scrolling near, or selecting—before the final click or navigation.

**Use.** Navigation, search results, menus, media, pagination, and multi-step flows where the next action is highly predictable.

**Ask.** Which intent signals are reliable enough to justify speculative work, and what should happen when the prediction is wrong?

**Moves.** Prefetch on hover, focus, visibility, or selection; cap speculative work; cancel stale requests; respect data-saver and reduced-resource contexts.

**Verify.** Compare click-to-content latency before and after prefetching, and monitor wasted bytes, server load, cache hit rate, and mispredictions.

**Adjacent.** Perceived latency, loading priority, stale-while-revalidate, optimistic UI.

### Animate the result, not the wait

**Meaning.** Motion should explain what changed when work completes rather than decorate the waiting period. A meaningful transition preserves continuity; a busy spinner only fills time.

**Use.** Loaded content, mutations, list insertions, completion states, navigation, and asynchronous updates.

**Ask.** When the result arrives, can the user see what appeared, changed, moved, or disappeared?

**Moves.** Use short entrance, exit, and layout transitions for the resulting state; avoid celebratory or looping animation that delays access to the result.

**Verify.** Inspect interaction recordings: the first useful result should arrive as early as possible, and motion should clarify rather than extend the wait.

**Adjacent.** Perceived latency, skeleton screen, spatial continuity, interruptibility.

### Complete state coverage

**Meaning.** Every important interface state is designed, not only the happy path: empty, loading, partial, error, offline, permission-denied, success, and edge-case content.

**Use.** New screens, asynchronous data, form flows, dashboards, integrations, search, and any feature with variable data or permissions.

**Ask.** What does the user see when there is no data, partial data, slow data, stale data, denied access, or a failed mutation?

**Moves.** Enumerate states before implementation, design transitions between them, write copy for each state, and make recovery actions visible.

**Verify.** Exercise the matrix in tests or storybook-style fixtures; verify that no state renders as a blank, broken, or misleading screen.

**Adjacent.** Empty state, graceful degradation, error prevention and recovery, optimistic UI.

### Empty state

**Meaning.** The designed experience shown when a valid screen has nothing to display yet. A good empty state explains what the space is for and how to make it useful.

**Use.** New accounts, cleared filters, blank lists, zero search results, unused features, and first-run experiences.

**Ask.** Does “nothing” mean the user has not started, there is no matching data, permission is missing, or loading has not finished?

**Moves.** State the situation plainly, show one useful next action, offer examples or templates when helpful, and avoid fake success or dead-end copy.

**Verify.** Create zero-data, no-result, and permission-limited fixtures; verify that each empty state is distinguishable and actionable.

**Adjacent.** Complete state coverage, microcopy, onboarding, sensible defaults.

### Instant feedback

**Meaning.** The interface acknowledges input immediately, even when the real work finishes later. The first response confirms that the action was received; it does not falsely claim completion.

**Use.** Button presses, toggles, drag start, form submission, capture controls, and any interaction where silence would feel like a missed input.

**Ask.** What changes within the first frame or first perceptible instant after input, before network or computation results are known?

**Moves.** Use pressed states, optimistic affordances, haptics, sound, or immediate visual transitions; clearly separate acknowledgement from final success or failure.

**Verify.** Measure input-to-first-visible-response on target devices and compare it with time-to-final-result; test slow and failed operations.

**Adjacent.** Perceived latency, optimistic UI, response time limits, hitstop.

### Loading masking (corridors, elevators, fades)

**Meaning.** Waiting is hidden inside an action the user already expects to take time, such as moving through a corridor, riding an elevator, or crossing a fade transition.

**Use.** World streaming, large asset loads, level transitions, multiplayer matchmaking, media startup, and heavyweight application navigation.

**Ask.** Can necessary loading happen behind motion or narration that preserves momentum instead of interrupting it with a visible wait?

**Moves.** Prefetch behind constrained spaces, gate progress with natural animation or dialogue, use fades to hide asset swaps, and always provide a fallback when loading exceeds the mask.

**Verify.** Measure exposed waiting under realistic disk/network conditions and test low-end paths where the mask is shorter than the load.

**Adjacent.** Prefetch on intent, perceived latency, skeleton screen, animate the result, not the wait.
