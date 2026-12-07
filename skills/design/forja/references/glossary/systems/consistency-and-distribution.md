# Systems — Consistency and distribution

Concepts for replicas, coordination, and what users or services may observe over time.

### Linearizability

**Meaning.** Once an operation completes, later operations observe a state consistent with it; the system behaves as if there is one up-to-date copy.

**Use.** Money, inventory, permissions, uniqueness, locks, leader election, and user-visible writes that must not regress.

**Ask.** After the client receives success, can any later read observe an older state?

**Moves.** Route critical operations through a consistent authority, use consensus or strongly consistent stores, propagate versions/tokens, and avoid serving critical reads from stale replicas.

**Verify.** Test concurrent writes/reads, failover, retries, replica lag, and client-visible ordering around acknowledgements.

**Adjacent.** Serializability, read-your-writes, eventual consistency, replication lag.

### Serializability

**Meaning.** Concurrent transactions produce a result equivalent to some serial execution order.

**Use.** Multi-step database operations, inventory, accounting, reservations, and correctness under interleaving transactions.

**Ask.** Can concurrent transactions interleave in a way no serial order could explain?

**Moves.** Use appropriate isolation levels, constraints, locking/versioning, idempotent retries, and transaction boundaries that match business invariants.

**Verify.** Run concurrent property tests and inspect anomalies such as lost update, write skew, phantom behavior, and constraint violations.

**Adjacent.** Linearizability, atomicity, race condition, consensus.

### Eventual consistency

**Meaning.** If updates stop, replicas eventually converge to the same state, but intermediate reads may disagree.

**Use.** Replicated caches, social counts, search indexes, global distribution, offline sync, and low-criticality data.

**Ask.** Is temporary disagreement acceptable, bounded, and understandable for this data?

**Moves.** Use it intentionally for latency/availability, label approximate or syncing state where needed, design merge rules, and choose stronger consistency for critical invariants.

**Verify.** Test convergence time, permanent divergence, user-visible jumps, conflicting writes, and cross-device behavior.

**Adjacent.** Eventual consistency UX, replication lag, read-your-writes, reconciliation.

### Read-your-writes

**Meaning.** After a user performs a successful write, that user's subsequent reads reflect it.

**Use.** Profiles, settings, posts, carts, permissions, collaboration, and any interface where users expect immediate continuity.

**Ask.** Can the same user write successfully and then immediately not see their own change?

**Moves.** Read critical data from the write authority or quorum, use consistency tokens, route follow-up reads by session/user, or maintain truthful local state.

**Verify.** Test write-then-read immediately across refreshes, devices, replica failover, and cache layers.

**Adjacent.** Linearizability, eventual consistency, optimistic UI, replication lag.

### Consensus

**Meaning.** Distributed nodes agree on a value or sequence despite failures and message delays.

**Use.** Leader election, replicated logs, configuration, distributed locks, coordination, and strongly consistent metadata.

**Ask.** Which component decides authoritative order when nodes disagree?

**Moves.** Use proven consensus systems or managed coordination services; do not casually invent distributed lock or election protocols.

**Verify.** Test partitions, leader loss, delayed messages, split votes, restart, and minority/majority behavior.

**Adjacent.** Quorum, split brain, fencing token, linearizability.

### Quorum

**Meaning.** Operations are coordinated through overlapping subsets of replicas so decisions cannot diverge without intersection.

**Use.** Distributed databases, consensus, replicated configuration, reads/writes, and failover design.

**Ask.** Do write and read quorums overlap enough for the consistency guarantee claimed?

**Moves.** Choose read/write quorum settings deliberately, understand latency/availability tradeoffs, and monitor replica health.

**Verify.** Test replica loss, uneven latency, partial writes, failover, and stale-read behavior under each setting.

**Adjacent.** Consensus, linearizability, replication lag, split brain.

### Split brain

**Meaning.** Network partition causes two parts of a system to believe they are authoritative simultaneously.

**Use.** Leader election, clustered databases, failover, distributed locks, active-active systems, and disaster recovery.

**Ask.** Can two leaders or writers accept conflicting operations at the same time?

**Moves.** Use consensus-backed leadership, fencing, lease validation, minority/majority rules, and explicit partition behavior.

**Verify.** Partition nodes, isolate old leaders, write through both sides, then heal and inspect divergence or duplicated authority.

**Adjacent.** Fencing token, consensus, quorum, linearizability.

### Fencing token

**Meaning.** A monotonically increasing token proves which holder of a lock or leadership role is newer, allowing stale holders to be rejected.

**Use.** Distributed locks, leader election, storage writes, failover, and paused process recovery.

**Ask.** If a leader pauses and loses leadership, can it wake later and still write as if it were authoritative?

**Moves.** Include tokens in every protected write, enforce monotonic acceptance at the resource, and never treat lock acquisition alone as permanent proof.

**Verify.** Pause the old leader, failover, resume it, and confirm downstream resources reject its stale writes.

**Adjacent.** Split brain, consensus, linearizability, idempotency.

### Last-write-wins

**Meaning.** A conflict-resolution rule where the write with the latest timestamp or version ordering replaces earlier values. It is simple but can silently discard meaningful concurrent edits.

**Use.** Replicated state, offline sync, collaborative editing, settings, cached data, and distributed systems that must choose a deterministic winner.

**Ask.** When two writes conflict, is discarding the older value acceptable for every field and user expectation?

**Moves.** Use it only where overwriting is semantically safe; prefer field-level merging, CRDTs, operational transform, explicit conflicts, or version checks when edits matter.

**Verify.** Simulate concurrent edits with clock skew and offline delay; inspect which user intent survives and whether data loss is visible.

**Adjacent.** Eventual consistency, read-your-writes, race condition, reconciliation.


### Local-first

**Meaning.** Software that treats the user’s local device as a primary place to read, write, and retain data, synchronizing with peers or servers when connectivity allows.

**Use.** Offline-capable editors, personal data, field work, collaborative tools, unreliable networks, and products where ownership or continuity matters.

**Ask.** Can users keep working, retain their data, and understand synchronization state when the network or service is unavailable?

**Moves.** Store data locally, sync opportunistically, make conflict behavior explicit, design for migration and export, and avoid hiding divergence behind a cloud spinner.

**Verify.** Disconnect the network, restart the app, use multiple devices, and test long offline periods; verify preservation, merge behavior, and user-visible sync state.

**Adjacent.** No lost work, eventual consistency, autosave, last-write-wins.

