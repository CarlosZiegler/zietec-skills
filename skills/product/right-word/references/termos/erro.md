# Tolerância a erro

Errar é barato e voltar é fácil.

### Graceful degradation

*Se uma parte falha, o resto continua.*

**Meaning.** When a dependency fails, the product keeps its core working with reduced features instead of failing as a whole.

**Ask.** If this dependency is down, what keeps working and what quietly disappears?

**You've met it.** O site da loja abre e vende mesmo com o widget de recomendações fora do ar.

**Dumb prompt.** “Handle errors from the recommendations service.”

**Smart prompt.** “Degrade gracefully: if recommendations time out after 800 ms, hide the rail and keep checkout untouched; log it, don't show an error.”

**Verify.** Kill the recommendations service in staging: the core flow completes and no error is user-visible.

**Adjacent.** Fault isolation, timeout, progressive enhancement.

**Source.** @poteto. Deeper: `glossario/resilience/failure-design-and-flow-control.md`.

### Poka-yoke

*Desenhar para o erro ser impossível.*

**Meaning.** Mistake-proofing: shape the input so the wrong action can't happen, instead of detecting it afterwards.

**Ask.** Which wrong inputs could the UI make impossible instead of validating afterwards?

**You've met it.** O cabo USB-C que entra dos dois lados; o pen drive antigo que só entra de um.

**Dumb prompt.** “Validate the date range.”

**Smart prompt.** “Poka-yoke the date range: the end picker disables dates before the start; quantities use a stepper bounded by stock; no free-text for enums.”

**Verify.** Try to submit every invalid combination: the UI makes each one unreachable.

**Adjacent.** Constrained input, error prevention.

**Source.** @chenchengpro (57 words).

### Error prevention and recovery

*Primeiro evitar; se acontecer, dizer como sair.*

**Meaning.** Prevent the errors you can, and for the rest say what happened, why, and the exact next step, keeping the user's input.

**Ask.** When this fails, does the user keep their input and see the one action that fixes it?

**You've met it.** O formulário que mantém tudo o que você digitou e aponta o único campo errado.

**Dumb prompt.** “Show an error message.”

**Smart prompt.** “Write recoverable errors: say what failed in the user's terms, keep every input, focus the field, and offer the one action that fixes it ('Use another card').”

**Verify.** Trigger each error: input is preserved and the message names an action.

**Adjacent.** Poka-yoke, validation timing, undo.

**Source.** @chenchengpro (57 words).

### Complete state coverage

*Cada tela tem todos os seus estados desenhados.*

**Meaning.** Every view is designed for loading, empty, partial, error, success, offline and permission-denied, not just the happy path.

**Ask.** Which of loading, empty, partial, error, offline and no-permission is not designed yet?

**You've met it.** O app que, sem internet, mostra o último dado e um aviso, em vez de uma tela branca.

**Dumb prompt.** “Design the screen.”

**Smart prompt.** “Cover every state for the list: loading (skeleton), empty, filtered-empty, partial, error with retry, offline with cached data, no permission.”

**Verify.** State matrix screens × states with no empty cell; each state reachable in the prototype.

**Adjacent.** Empty state, vacuously true.

**Source.** @chenchengpro (57 words).

### Undo over confirm

*Deixe desfazer em vez de perguntar “tem certeza?”.*

**Meaning.** Let the action happen immediately and offer undo, instead of interrupting every action with a confirmation dialog.

**Ask.** Is this action reversible, so it can happen now with Undo instead of a dialog?

**You've met it.** Arquivar um e-mail e ver “Desfazer” por alguns segundos.

**Dumb prompt.** “Add a confirmation before deleting.”

**Smart prompt.** “Prefer undo over confirm: archive immediately with an 'Undo' toast for 6 s and soft-delete for 30 days; keep a typed confirmation only for irreversible, high-blast-radius actions.”

**Verify.** Every destructive action is either undoable or behind a typed confirmation; none uses a plain 'Are you sure?'.

**Adjacent.** Undo, destructive action protection, blast radius.

**Source.** @chenchengpro (57 words).

### Last-write-wins

*Em conflito, fica a última gravação, e alguém perde algo.*

**Meaning.** A conflict rule where the most recent write overwrites earlier ones; simple, but silently discards concurrent edits.

**Ask.** If two people edit this at the same time, whose change survives and does anyone notice?

**You've met it.** Duas pessoas editando a mesma planilha velha: uma salva por cima da outra.

**Dumb prompt.** “Handle two people editing the same item.”

**Smart prompt.** “Decide the conflict rule explicitly: last-write-wins only for single-owner fields; for shared notes use per-field merge or show 'Edited by Ana 2 min ago — review changes'.”

**Verify.** Two clients edit concurrently: the chosen rule is applied and no edit disappears without a trace.

**Adjacent.** Race condition, linearizability, local-first.

**Source.** @chenchengpro (57 words).

### Local-first

*O dado mora no aparelho; a nuvem sincroniza.*

**Meaning.** The app reads and writes a local copy first and syncs in the background, so it works offline and feels instant.

**Ask.** Does this need to work with no or bad network, and where does the truth live meanwhile?

**You've met it.** Apps de notas que abrem e editam no avião e sincronizam ao pousar.

**Dumb prompt.** “Make it work offline.”

**Smart prompt.** “Make drafts local-first: write to IndexedDB on every change, sync with a CRDT when online, and show 'Offline — changes will sync' without blocking.”

**Verify.** Airplane mode: create, edit, reopen; reconnect: everything syncs once with no duplicates.

**Adjacent.** Eventual consistency UX, idempotency, last-write-wins.

**Source.** @chenchengpro (57 words).
