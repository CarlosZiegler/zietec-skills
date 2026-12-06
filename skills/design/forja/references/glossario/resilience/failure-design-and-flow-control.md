# Resilience — Failure design and flow control

Concepts for systems that keep useful behavior alive under partial failure, dependency trouble, and overload.

### Graceful degradation

**Meaning.** When part of the system fails, lower-priority capability is reduced while the core experience continues.

**Use.** Dependency outages, optional personalization, media failures, offline mode, third-party widgets, and partial service failure.

**Ask.** What is the smallest useful version of the product that can survive this dependency failing?

**Moves.** Rank capabilities by criticality, isolate optional paths, use fallbacks, hide broken secondary features honestly, and preserve user work.

**Verify.** Disable dependencies one at a time and test core user tasks, error messages, and recovery when service returns.

**Adjacent.** Progressive enhancement, fault isolation, failover, stale-while-revalidate.

### Progressive enhancement

**Meaning.** Start with a useful baseline, then add richer behavior when the environment supports it.

**Use.** Web rendering, forms, media, offline behavior, low-power devices, older browsers, and assistive technology.

**Ask.** What still works if JavaScript, a dependency, a network capability, or a modern API is unavailable?

**Moves.** Build semantic baseline behavior first, layer client enhancement onto it, detect capabilities rather than inferring them, and preserve server truth.

**Verify.** Test without JavaScript or with blocked scripts, slow networks, older browsers, and partial asset failure.

**Adjacent.** Graceful degradation, hydration shift, offline-first, accessibility.

### Fault isolation

**Meaning.** A failure is contained so it cannot consume or corrupt unrelated parts of the system.

**Use.** Microservices, plugins, tenants, background jobs, UI widgets, process boundaries, and third-party integrations.

**Ask.** If this component fails badly, what blast radius does it have?

**Moves.** Separate processes/services/resources, use bulkheads and quotas, avoid shared unbounded queues, and design independent failure domains.

**Verify.** Inject CPU, memory, latency, crash, and data failures into one component and observe unrelated functionality.

**Adjacent.** Bulkhead pattern, graceful degradation, load shedding, circuit breaker.

### Circuit breaker

**Meaning.** A protective mechanism that stops calling a failing dependency for a period, then probes recovery carefully.

**Use.** Remote services, databases, payment providers, email services, search, and repeated timeout cascades.

**Ask.** Are we amplifying an outage by continuing to send traffic into a dependency that is already failing?

**Moves.** Track failure rates, open the circuit after threshold breach, fail fast or degrade while open, and half-open with limited probes.

**Verify.** Simulate dependency failure and recovery; measure retry volume, user-visible behavior, and false opening during transient faults.

**Adjacent.** Timeout, retry with backoff, failover, load shedding.

### Timeout

**Meaning.** A bound on how long an operation may wait before the caller stops waiting and chooses a fallback or failure path.

**Use.** Network calls, database queries, locks, background jobs, user-facing requests, and dependency coordination.

**Ask.** What is the maximum useful wait, and what happens after it?

**Moves.** Set explicit deadlines end to end, propagate cancellation, choose timeouts from dependency behavior and user need, and distinguish connect/read/overall limits.

**Verify.** Test slow-but-never-failing dependencies, cancellation propagation, retry multiplication, and timeout ordering across layers.

**Adjacent.** Circuit breaker, retry with backoff, tail latency, liveness.

### Retry with backoff and jitter

**Meaning.** Failed operations are retried after increasing delays randomized enough to avoid synchronized retry storms.

**Use.** Transient network errors, rate limits, flaky dependencies, distributed workers, and reconnect logic.

**Ask.** Is the operation safe to repeat, and are retries helping recovery or amplifying overload?

**Moves.** Retry only transient failures, use exponential backoff and jitter, cap attempts and total time, preserve idempotency keys, and coordinate with deadlines.

**Verify.** Test thundering retry behavior, duplicated side effects, permanent errors, dependency recovery, and total user-visible latency.

**Adjacent.** Timeout, idempotency, thundering herd, circuit breaker.

### Backpressure

**Meaning.** A downstream system signals or enforces a slower rate so producers do not overwhelm it.

**Use.** Queues, streams, APIs, workers, file processing, data pipelines, UI rendering, and event ingestion.

**Ask.** When the consumer is slow, where does work accumulate, and what bound prevents unbounded growth?

**Moves.** Bound queues, pause production, reduce concurrency, propagate credit/flow control, shed low-priority load, and expose saturation metrics.

**Verify.** Run consumers slower than producers and inspect memory, queue depth, latency, loss behavior, and recovery.

**Adjacent.** Load shedding, saturation, queueing delay, graceful degradation.

### Load shedding

**Meaning.** A system deliberately rejects or degrades some work during overload to protect the core service.

**Use.** Traffic spikes, expensive endpoints, abuse, dependency failure, capacity loss, and multi-tenant fairness.

**Ask.** Which work can be refused or degraded first, and in what order?

**Moves.** Define priority classes, enforce admission control, return fast honest overload responses, protect critical paths, and measure rejected work.

**Verify.** Load test beyond capacity; confirm the system degrades predictably rather than collapsing uniformly.

**Adjacent.** Backpressure, graceful degradation, circuit breaker, saturation.

### Idempotency

**Meaning.** Repeating the same operation produces the same final effect as performing it once. Idempotency makes retries safe when the client cannot tell whether the first attempt succeeded.

**Use.** Payments, mutations, webhooks, imports, job submission, retries, offline queues, and double-click-prone UI actions.

**Ask.** If the user clicks twice, the network retries, or a worker restarts after a timeout, can the operation duplicate effects?

**Moves.** Use idempotency keys, unique operation identifiers, safe upserts, deduplication, and server-side replay protection; expose retry-safe behavior in the UI.

**Verify.** Replay identical requests, interrupt requests mid-flight, and run concurrent submissions; verify exactly-once user-visible effects.

**Adjacent.** Retry with backoff and jitter, race condition, eventual consistency, optimistic UI.

