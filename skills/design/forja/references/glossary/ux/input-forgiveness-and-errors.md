# UX — Input forgiveness and errors

Concepts for designing around real human timing, mistakes, uncertainty, and recovery.

### Coyote time

**Meaning.** A short grace period after a strict boundary has technically passed, allowing an intended action to still count.

**Use.** Timing-sensitive input, edge transitions, form submission, gesture recognition, focus loss, game-like interactions, and strict validation boundaries.

**Ask.** Are users punished for acting slightly before or after the machine's exact boundary even though their intent is clear?

**Moves.** Add small, explicit tolerance windows; buffer intent; widen effective hit areas; and treat boundary-adjacent actions as humanly plausible rather than automatically invalid.

**Verify.** Test realistic mistiming, interruptions, latency, and slow users. The grace window should be bounded, intentional, and observable.

**Adjacent.** Input buffering, hysteresis, forgiving format, error prevention.

### Input buffering

**Meaning.** The system stores input received slightly before it can be acted on, then applies it when the valid state arrives.

**Use.** Rapid typing, game controls, async validation, navigation transitions, disabled-then-enabled controls, and queued actions.

**Ask.** Is valid intent discarded merely because it arrived a few milliseconds too early?

**Moves.** Buffer recent input for a short, explicit window; flush it on state transition; expire stale intent; and never buffer dangerous actions without clear rules.

**Verify.** Test fast repeated input across transitions and latency. Confirm no duplicated, reordered, or unexpectedly replayed dangerous actions.

**Adjacent.** Coyote time, hysteresis, idempotent submission, race condition.

### Undo

**Meaning.** A reversible action lets users recover after committing, reducing the cost of mistakes and often replacing intrusive confirmation.

**Use.** Deletion, moving, archiving, sending, bulk edits, reordering, and destructive operations that can be safely reversed.

**Ask.** Can the user recover their prior state easily, completely, and within a clear time window?

**Moves.** Prefer undo over confirmation when reversal is cheap; make scope and duration clear; preserve dependent data; and expose undo where the action happened.

**Verify.** Test restoration of nested, dependent, shared, and asynchronously modified objects — not only the happy path.

**Adjacent.** Confirmation, destructive action protection, rollback, error recovery.

### Confirmation

**Meaning.** An interruption that asks the user to approve a consequential action before it happens.

**Use.** Irreversible deletion, spending money, public exposure, permission changes, data loss, or actions whose scope is easy to misunderstand.

**Ask.** Is confirmation necessary because the cost is high and reversal impossible, or is it merely compensating for weak design?

**Moves.** Confirm only high-impact or irreversible actions; state the object and consequence specifically; prefer undo when possible; distinguish destructive styling.

**Verify.** Test whether users understand what will happen. Repeated habitual confirmation means the dialog has become noise.

**Adjacent.** Undo, destructive action protection, error prevention, progressive disclosure.

### Validation timing

**Meaning.** The moment when the system checks and reports input validity shapes whether feedback feels helpful or hostile.

**Use.** Forms, signup, checkout, search, structured input, and server-dependent validation.

**Ask.** Are errors shown before the user has finished typing, or only after the best moment to correct them has passed?

**Moves.** Validate format progressively when useful, avoid premature errors, validate on blur or submit for open-ended fields, preserve input, and place messages near the cause.

**Verify.** Test slow typing, paste, autofill, correction, submission, and server failure. Confirm users can recover without losing work.

**Adjacent.** Error identification, forgiving format, cognitive load, feedback.

### Forgiving format

**Meaning.** Input handling accepts reasonable human variation instead of demanding one machine-perfect representation.

**Use.** Dates, phone numbers, currencies, names, URLs, addresses, IDs, and copy-pasted data.

**Ask.** Does the system reject input it could safely interpret?

**Moves.** Trim whitespace, accept common separators, normalize case where safe, tolerate punctuation, show examples, and parse meaning rather than surface formatting.

**Verify.** Test realistic pasted, typed, international, and malformed input. Never relax validation where ambiguity would change meaning.

**Adjacent.** Typo tolerance, constrained input, validation timing, coyote time.

### Typo tolerance

**Meaning.** Search or input systems account for small spelling mistakes rather than treating exact spelling as the user's responsibility.

**Use.** Search, commands, mentions, navigation, autocomplete, and structured identifiers.

**Ask.** Does a small mistake produce a useful correction or a dead end?

**Moves.** Use fuzzy matching where appropriate, suggest corrections, rank exact matches higher, show why results match, and preserve the original query.

**Verify.** Test common misspellings, transposed letters, missing characters, multilingual input, and false-positive corrections.

**Adjacent.** Forgiving format, recognition over recall, information scent, search snippet.

### Constrained input

**Meaning.** The interface prevents invalid states by shaping what can be entered rather than only complaining afterward.

**Use.** Dates, ranges, quantities, enums, colors, coordinates, file types, and strongly structured values.

**Ask.** Can the impossible state be made unrepresentable without making legitimate input harder?

**Moves.** Use appropriate controls, masks, ranges, pickers, steppers, and type-specific keyboards; keep manual escape hatches for edge cases.

**Verify.** Test boundary values, paste, keyboard-only input, localization, and cases the control cannot represent.

**Adjacent.** Error prevention, forgiving format, validation timing, progressive disclosure.

### Destructive action protection

**Meaning.** High-cost actions are designed so accidents are hard and intentional use remains clear.

**Use.** Deletion, transfer of ownership, public publishing, spending, revocation, bulk mutation, and production operations.

**Ask.** Is the destructive path visually, spatially, and procedurally distinct from routine actions?

**Moves.** Separate the action, label the object and consequence, use friction proportional to cost, require scoped confirmation when needed, and provide undo or recovery where possible.

**Verify.** Test misclick distance, keyboard flow, screen-reader labeling, bulk selection, mobile ergonomics, and recovery after completion.

**Adjacent.** Confirmation, undo, error prevention, fail-safe.

### Undo over confirm

**Meaning.** Prefer reversible action followed by undo over interrupting every action with a confirmation dialog. Undo preserves flow while still protecting users from mistakes.

**Use.** Deletes, moves, archive actions, bulk edits, preference changes, and other operations that can be reversed safely.

**Ask.** Is the action reversible enough that confirmation is friction, or is it irreversible enough that interruption is justified?

**Moves.** Perform low-risk actions immediately, offer time-bound undo, make scope clear, reserve confirmations for irreversible or high-impact operations.

**Verify.** Count accidental losses, confirmation fatigue, and successful undo recovery; test whether users understand exactly what will be undone.

**Adjacent.** Undo, confirmation, destructive action protection, error prevention and recovery.


### Poka-yoke

**Meaning.** A mistake-proofing technique that designs the system so incorrect use is impossible, difficult, or immediately obvious before damage occurs.

**Use.** Forms, connectors, setup flows, destructive operations, data import, configuration, and repeated manual tasks.

**Ask.** Which recurring user mistakes can be prevented by shape, constraints, sequencing, defaults, or validation rather than instructions?

**Moves.** Constrain invalid choices, separate lookalike actions, use type and format validation, require intentional sequencing, and design safe defaults.

**Verify.** Review error logs and usability sessions for prevented mistakes; verify that legitimate edge-case use remains possible.

**Adjacent.** Error prevention and recovery, constrained input, forgiving format, sensible defaults.


### Error prevention and recovery

**Meaning.** Good error design first reduces the chance of failure, then makes failure understandable and recoverable when it still happens.

**Use.** Forms, imports, payments, integrations, destructive actions, network operations, and setup flows.

**Ask.** What is the user trying to accomplish, what can fail, and what is the fastest safe path back to progress?

**Moves.** Prevent invalid input where possible, preserve work, explain the cause and next step in plain language, offer retry or repair, and avoid blaming the user.

**Verify.** Test the top failure modes end to end; measure recovery completion, repeated errors, abandoned flows, and lost work.

**Adjacent.** Poka-yoke, validation timing, no lost work, graceful degradation.


### Autosave

**Meaning.** Persisting work continuously or at meaningful checkpoints without requiring an explicit save action. Autosave reduces dependence on user memory and protects against interruptions.

**Use.** Editors, forms, drafts, settings, annotations, and any workflow where losing input is costly.

**Ask.** What work disappears if the browser crashes, the network drops, the user navigates away, or another device changes the same state?

**Moves.** Save incremental changes, communicate save status, debounce writes, resolve conflicts safely, and retain local drafts when the server is unavailable.

**Verify.** Kill the network, reload, crash the client, and edit concurrently; verify that user-visible work and save state survive accurately.

**Adjacent.** No lost work, local-first, debounce / throttle, reconciliation.


### No lost work

**Meaning.** The product invariant that user effort is not silently destroyed by crashes, navigation, validation errors, expired sessions, network failure, or conflicting edits.

**Use.** Long forms, editors, uploads, checkout, messaging, multi-device work, and offline or unreliable-network usage.

**Ask.** At every failure point, what evidence of user effort survives, where is it stored, and how does the user recover it?

**Moves.** Persist drafts locally and remotely, warn only when loss is truly unavoidable, restore state after interruption, preserve invalid input, and expose conflict resolution.

**Verify.** Run interruption and failure drills; count bytes, entries, files, and minutes of work lost rather than treating loss as a binary event.

**Adjacent.** Autosave, undo over confirm, error prevention and recovery, local-first.

