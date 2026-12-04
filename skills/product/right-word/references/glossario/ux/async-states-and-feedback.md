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

**Meaning.** A placeholder shaped like the content that is loading, used to preserve structure and make progress visible.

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
