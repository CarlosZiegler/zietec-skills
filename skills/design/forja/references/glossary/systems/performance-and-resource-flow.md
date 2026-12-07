# Systems — Performance and resource flow

Concepts for how latency, throughput, queues, and bottlenecks behave under real load.

### Tail latency

**Meaning.** The slowest small percentage of requests — often p95, p99, or p99.9 — which can dominate user pain even when averages look good.

**Use.** User-facing APIs, databases, search, rendering, microservice fan-out, and service-level objectives.

**Ask.** What happens to the slowest 1% or 0.1%, and what causes those outliers?

**Moves.** Measure percentiles, trace fan-out, reduce variance, bound queues, isolate noisy resources, and optimize the causes of outliers rather than only the mean.

**Verify.** Inspect percentile histograms under realistic concurrency, payload sizes, cache states, and dependency behavior.

**Adjacent.** Queuing delay, saturation, priority inversion, perceived latency.

### Throughput

**Meaning.** The amount of useful work completed per unit time.

**Use.** APIs, workers, pipelines, databases, rendering loops, and capacity planning.

**Ask.** Are we measuring completed useful work or merely started work?

**Moves.** Define the unit of work, measure at saturation, distinguish goodput from raw request rate, and connect throughput with latency rather than treating it alone.

**Verify.** Load test at increasing concurrency and identify where throughput plateaus, errors rise, or latency becomes unacceptable.

**Adjacent.** Saturation, bottleneck, Little's law, load shedding.

### Queuing delay

**Meaning.** Time spent waiting for a resource to become available rather than actively executing work.

**Use.** CPU scheduling, connection pools, databases, locks, workers, serverless concurrency, and thread pools.

**Ask.** Is latency dominated by service time or by waiting in line?

**Moves.** Measure queue time separately, tune concurrency deliberately, reduce lock contention, control fan-in, and avoid unbounded queues.

**Verify.** Compare arrival rate, service time, queue depth, and percentile latency as concurrency increases.

**Adjacent.** Little's law, backpressure, tail latency, saturation.

### Little's law

**Meaning.** In a stable system, the average number of items in the system equals arrival rate multiplied by average time in the system: `L = λW`.

**Use.** Capacity analysis, concurrency estimation, queue diagnosis, latency reasoning, and resource sizing.

**Ask.** Given the incoming rate and latency, how much work must be concurrently in flight?

**Moves.** Use the relationship to sanity-check pool sizes, concurrency limits, queue growth, and capacity assumptions; remember it is an average relationship, not a tail guarantee.

**Verify.** Compare measured concurrency, throughput, and latency; large mismatches often reveal measurement boundary errors.

**Adjacent.** Queuing delay, throughput, saturation, backpressure.

### Saturation

**Meaning.** The degree to which a resource is fully utilized and developing queued work.

**Use.** CPU, memory, disk, network, connection pools, worker pools, database capacity, and incident diagnosis.

**Ask.** Is the resource merely busy, or is excess work accumulating behind it?

**Moves.** Measure utilization plus queueing/errors, remove bottlenecks, reduce demand, shed low-priority work, or add capacity with attention to downstream constraints.

**Verify.** Load test until queue depth and latency rise nonlinearly; identify the first saturated resource and the next bottleneck after it.

**Adjacent.** Bottleneck, backpressure, load shedding, queuing delay.

### Bottleneck

**Meaning.** The resource or stage that currently limits the system's overall performance.

**Use.** Performance optimization, scaling, rendering, databases, pipelines, architecture review, and capacity planning.

**Ask.** Which stage, if improved, would actually improve the user-visible or system-level outcome?

**Moves.** Measure end to end before optimizing, improve the current constraint, then remeasure because the bottleneck moves; avoid optimizing nonconstraints.

**Verify.** Compare before/after measurements at the system boundary, not only inside the optimized component.

**Adjacent.** Saturation, throughput, tail latency, frame budget.

### Cache stampede

**Meaning.** Many requests simultaneously recompute or refetch the same expired cached value, overwhelming the origin.

**Use.** Hot keys, CDN/application caches, expensive computations, viral traffic, deploys, and cache flush events.

**Ask.** What happens when a popular cache entry expires during high traffic?

**Moves.** Use request coalescing, locks with care, stale-while-revalidate, early probabilistic refresh, jittered expiry, and origin protection.

**Verify.** Expire hot keys under concurrent load and inspect origin QPS, latency, duplicated computation, and stale behavior.

**Adjacent.** Thundering herd, hot key, backoff and jitter, load shedding.

### Debounce / throttle

**Meaning.** Two rate-shaping techniques for bursts of events: debounce waits for a quiet period before acting, while throttle acts at a bounded rate during continuous activity.

**Use.** Search input, resize and scroll handlers, autosave, validation, analytics, drag updates, and high-frequency UI events.

**Ask.** Should the system react only after activity settles, or continuously but at a controlled rate?

**Moves.** Debounce expensive completion-triggered work, throttle continuous progress or layout updates, choose leading versus trailing edges deliberately, and cancel stale work.

**Verify.** Generate realistic event bursts and verify request counts, input freshness, responsiveness, and final-state correctness.

**Adjacent.** Autosave, validation timing, input buffering, tail latency.


### Cold start

**Meaning.** The extra cost incurred when a system, process, runtime, cache, or connection must initialize before it can serve useful work. Cold starts are especially visible in serverless, mobile, desktop, and fresh-browser paths.

**Use.** Application launch, serverless functions, preview deployments, cache-empty paths, mobile startup, and first-time user experience.

**Ask.** Which first-use path pays initialization cost, how often do users hit it, and what useful work can happen during initialization?

**Moves.** Measure startup separately, trim blocking dependencies, warm critical paths, cache carefully, parallelize initialization, and render useful shell or content early.

**Verify.** Measure first-run and warm-run distributions on real environments; inspect time to first input, first useful content, and first completed task.

**Adjacent.** Perceived latency, response time limits, tail latency, skeleton screen.

