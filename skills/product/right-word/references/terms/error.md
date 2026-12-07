# Error tolerance

Making a mistake is cheap and going back is easy.

### Graceful degradation

*If one part fails, the rest keeps going.*

**Meaning.** When a dependency fails, the product keeps its core working with reduced features instead of failing as a whole.

**Ask.** If this dependency is down, what keeps working and what quietly disappears?

**You've met it.** The store's site opens and sells even with the recommendations widget down.

**Dumb prompt.** “Handle errors from the recommendations service.”

**Smart prompt.** “Degrade gracefully: if recommendations time out after 800 ms, hide the rail and keep checkout untouched; log it, don't show an error.”

**Verify.** Kill the recommendations service in staging: the core flow completes and no error is user-visible.

**Adjacent.** Fault isolation, timeout, progressive enhancement.

**Source.** @poteto. Deeper: `glossary/resilience/failure-design-and-flow-control.md`.

### Poka-yoke

*Design so the error is impossible.*

**Meaning.** Mistake-proofing: shape the input so the wrong action can't happen, instead of detecting it afterwards.

**Ask.** Which wrong inputs could the UI make impossible instead of validating afterwards?

**You've met it.** The USB-C cable that goes in both ways; the old flash drive that only goes in one.

**Dumb prompt.** “Validate the date range.”

**Smart prompt.** “Poka-yoke the date range: the end picker disables dates before the start; quantities use a stepper bounded by stock; no free-text for enums.”

**Verify.** Try to submit every invalid combination: the UI makes each one unreachable.

**Adjacent.** Constrained input, error prevention.

**Source.** @chenchengpro (57 words).

### Error prevention and recovery

*First avoid it; if it happens, say how to get out.*

**Meaning.** Prevent the errors you can, and for the rest say what happened, why, and the exact next step, keeping the user's input.

**Ask.** When this fails, does the user keep their input and see the one action that fixes it?

**You've met it.** The form that keeps everything you typed and points to the single wrong field.

**Dumb prompt.** “Show an error message.”

**Smart prompt.** “Write recoverable errors: say what failed in the user's terms, keep every input, focus the field, and offer the one action that fixes it ('Use another card').”

**Verify.** Trigger each error: input is preserved and the message names an action.

**Adjacent.** Poka-yoke, validation timing, undo.

**Source.** @chenchengpro (57 words).

### Complete state coverage

*Each screen has all its states drawn.*

**Meaning.** Every view is designed for loading, empty, partial, error, success, offline and permission-denied, not just the happy path.

**Ask.** Which of loading, empty, partial, error, offline and no-permission is not designed yet?

**You've met it.** The app that, with no internet, shows the last data and a notice, instead of a white screen.

**Dumb prompt.** “Design the screen.”

**Smart prompt.** “Cover every state for the list: loading (skeleton), empty, filtered-empty, partial, error with retry, offline with cached data, no permission.”

**Verify.** State matrix screens × states with no empty cell; each state reachable in the prototype.

**Adjacent.** Empty state, vacuously true.

**Source.** @chenchengpro (57 words).

### Undo over confirm

*Let people undo instead of asking "are you sure?".*

**Meaning.** Let the action happen immediately and offer undo, instead of interrupting every action with a confirmation dialog.

**Ask.** Is this action reversible, so it can happen now with Undo instead of a dialog?

**You've met it.** Archiving an email and seeing "Undo" for a few seconds.

**Dumb prompt.** “Add a confirmation before deleting.”

**Smart prompt.** “Prefer undo over confirm: archive immediately with an 'Undo' toast for 6 s and soft-delete for 30 days; keep a typed confirmation only for irreversible, high-blast-radius actions.”

**Verify.** Every destructive action is either undoable or behind a typed confirmation; none uses a plain 'Are you sure?'.

**Adjacent.** Undo, destructive action protection, blast radius.

**Source.** @chenchengpro (57 words).

### Last-write-wins

*In a conflict, the last write stays, and someone loses something.*

**Meaning.** A conflict rule where the most recent write overwrites earlier ones; simple, but silently discards concurrent edits.

**Ask.** If two people edit this at the same time, whose change survives and does anyone notice?

**You've met it.** Two people editing the same old spreadsheet: one saves over the other.

**Dumb prompt.** “Handle two people editing the same item.”

**Smart prompt.** “Decide the conflict rule explicitly: last-write-wins only for single-owner fields; for shared notes use per-field merge or show 'Edited by Ana 2 min ago — review changes'.”

**Verify.** Two clients edit concurrently: the chosen rule is applied and no edit disappears without a trace.

**Adjacent.** Race condition, linearizability, local-first.

**Source.** @chenchengpro (57 words).

### Local-first

*The data lives on the device; the cloud syncs.*

**Meaning.** The app reads and writes a local copy first and syncs in the background, so it works offline and feels instant.

**Ask.** Does this need to work with no or bad network, and where does the truth live meanwhile?

**You've met it.** Notes apps that open and edit on the plane and sync on landing.

**Dumb prompt.** “Make it work offline.”

**Smart prompt.** “Make drafts local-first: write to IndexedDB on every change, sync with a CRDT when online, and show 'Offline — changes will sync' without blocking.”

**Verify.** Airplane mode: create, edit, reopen; reconnect: everything syncs once with no duplicates.

**Adjacent.** Eventual consistency UX, idempotency, last-write-wins.

**Source.** @chenchengpro (57 words).
