# Systems — Concurrency and progress

Concepts for systems where multiple actors, tasks, or processes can interleave.

### Safety

**Meaning.** The property that bad states or prohibited transitions do not happen.

**Use.** Invariants, financial correctness, data integrity, access control, concurrency, and state machines.

**Ask.** What must never happen, even under retries, crashes, races, and partial failure?

**Moves.** State invariants precisely, validate transitions, make critical writes atomic, enforce constraints close to storage, and test adversarial interleavings.

**Verify.** Model invariants, property-test state transitions, inspect failure injection, and audit after-the-fact consistency.

**Adjacent.** Liveness, atomicity, linearizability, fail-safe.

### Liveness

**Meaning.** The property that the system eventually makes useful progress. Something good must happen, not merely avoid bad things.

**Use.** Loading screens, queues, distributed consensus, locks, retries, background jobs, and state machines.

**Ask.** Is there a reachable or realistic interleaving in which nothing ever completes?

**Moves.** Bound retries, avoid circular waiting, use timeouts, ensure runnable work is scheduled, and measure completion rather than only absence of errors.

**Verify.** Test deadlock, starvation, permanent pending states, silent worker loss, and recovery after crashes.

**Adjacent.** Safety, deadlock freedom, starvation freedom, visibility of system status.

### Deadlock freedom

**Meaning.** The system avoids circular waiting in which actors each hold what another needs and none can progress.

**Use.** Locks, transactions, workflows, resource allocation, concurrent jobs, and interdependent services.

**Ask.** Can dependency edges form a cycle under any ordering or failure mode?

**Moves.** Impose lock ordering, use timeouts, avoid nested blocking, reduce resource hold time, break cycles with arbitration, and detect/dump dependency graphs.

**Verify.** Stress concurrent paths with varied ordering, cancellation, timeouts, and partial resource acquisition.

**Adjacent.** Liveness, starvation freedom, race condition, priority inversion.

### Race condition

**Meaning.** Race conditions occur when behavior depends on the timing or interleaving of concurrent operations, producing results not guaranteed by program logic.

**Use.** Async UI, caches, auth, form submission, background jobs, shared mutable state, and distributed writes.

**Ask.** What assumptions become false if operations reorder, duplicate, overlap, or complete after cancellation?

**Moves.** Remove shared mutable state, serialize critical sections, use versioned updates, tie effects to cancellation tokens, and encode state machines explicitly.

**Verify.** Force artificial delays, repeated submissions, out-of-order responses, and cancellation between dependent steps.

**Adjacent.** Atomicity, idempotent submission, linearizability, optimistic UI.

### Atomicity

**Meaning.** A composite operation is observed as either completely done or not done at all; no intermediate state is visible.

**Use.** Database transactions, file writes, money movement, multi-object updates, state transitions, and deployments.

**Ask.** Can observers or recovery logic see a partially completed version of this operation?

**Moves.** Use transactions where appropriate, single compare-and-swap or atomic writes, outbox patterns, idempotency, and crash-safe ordering.

**Verify.** Kill processes at each step and inspect visible state, retries, cleanup, and compensating actions.

**Adjacent.** Linearizability, rollback, safety, eventual consistency.

### Starvation freedom

**Meaning.** Every eligible actor eventually receives service, not merely some actor or the system as a whole.

**Use.** Schedulers, queues, locks, rate limits, tenant isolation, background jobs, and priority systems.

**Ask.** Can low-priority or unlucky work be postponed forever by a continuous stream of higher-priority work?

**Moves.** Use fairness, aging, bounded priority inversion, quotas, and explicit service classes with minimum guarantees.

**Verify.** Generate continuous high-priority load and measure worst-case wait for lower-priority eligible work.

**Adjacent.** Liveness, fairness, priority inversion, load shedding.

### Priority inversion

**Meaning.** A high-priority task is indirectly blocked by a lower-priority task, often through a shared lock or resource.

**Use.** Real-time systems, schedulers, lock contention, background work, rendering, and latency-sensitive services.

**Ask.** Can important work wait behind unimportant work because of resource ownership rather than scheduling intent?

**Moves.** Use priority inheritance, shorten critical sections, avoid shared locks across priority classes, and isolate latency-sensitive resources.

**Verify.** Measure tail latency while low-priority work holds shared resources under load.

**Adjacent.** Starvation freedom, tail latency, deadlock freedom, fairness.

### Livelock

**Meaning.** System participants remain active and responsive but repeatedly react to one another without making useful progress.

**Use.** AI coordination, networking retries, job systems, lock-free algorithms, physics correction loops, and multi-agent movement.

**Ask.** Is work being done while the overall state keeps cycling or yielding, rather than moving toward completion?

**Moves.** Introduce stable priority, backoff, jitter, ordering, or one-sided yielding; measure progress rather than only activity.

**Verify.** Stress repeated contention and inspect progress counters, retries, state cycles, and completion latency.

**Adjacent.** Deadlock freedom, starvation freedom, liveness, race condition.
