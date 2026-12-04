# Engenharia (prompts)

Os termos que trocam um prompt vago por um verificável.

### Invariant

*O que tem que ser verdade sempre, em qualquer estado.*

**Meaning.** A condition that must hold before and after every operation (balance never negative, an order has exactly one owner).

**Ask.** What must be true about this data before and after every operation?

**You've met it.** Uma conta bancária que não pode ficar com saldo negativo, aconteça o que acontecer.

**Dumb prompt.** “Make sure the data stays valid.”

**Smart prompt.** “State the invariant: an invoice's total always equals the sum of its lines; enforce it in the domain constructor and a DB check, and test it after every mutation.”

**Verify.** Property test runs random sequences of mutations and asserts the invariant after each.

**Adjacent.** Guard clause, property-based test, single source of truth.

**Source.** @vineerpasam (dumb→smart cards).

### Tracer bullet

*Uma fatia fina de ponta a ponta antes de engordar.*

**Meaning.** A minimal end-to-end slice through every layer (UI, API, DB) that works for real, built first to get feedback, then expanded.

**Ask.** What is the thinnest slice that crosses every layer and works for real?

**You've met it.** Ligar a luz de um cômodo antes de instalar a casa toda.

**Dumb prompt.** “Build the export feature.”

**Smart prompt.** “Build a tracer bullet for export: one button, one hardcoded CSV column, real endpoint, real download; ship it to staging before adding formats or filters.”

**Verify.** The slice runs end to end in staging; the PR touches every layer and nothing else.

**Adjacent.** Seam, feature flag.

**Source.** @vineerpasam (dumb→smart cards).

### Deep module

*Interface pequena, muita coisa resolvida dentro.*

**Meaning.** A module whose simple interface hides substantial complexity (Ousterhout); shallow modules expose as much as they hide.

**Ask.** Does the interface hide the complexity, or leak provider and implementation details to callers?

**You've met it.** open(path): uma chamada esconde disco, cache, permissões e sistema de arquivos.

**Dumb prompt.** “Refactor this into smaller functions.”

**Smart prompt.** “Make payments a deep module: one function charge(order) hides provider choice, retries and currency; callers never see the provider SDK.”

**Verify.** Count the public surface: fewer exported functions, callers don't import provider types.

**Adjacent.** Seam, single source of truth.

**Source.** @vineerpasam (dumb→smart cards).

### Seam

*Um ponto onde dá para trocar o comportamento sem editar o código.*

**Meaning.** A place where you can change behavior without editing in that place (Feathers), usually an injected dependency or interface, used to test and to swap.

**Ask.** Where can behaviour be swapped for a test or another provider without editing the caller?

**You've met it.** A tomada da parede: você troca o aparelho sem mexer na fiação.

**Dumb prompt.** “Make this testable.”

**Smart prompt.** “Add a seam at the clock and the email sender: inject them as parameters so tests pass a fake clock and an in-memory outbox.”

**Verify.** Tests run without network or real time; swapping the provider touches one file.

**Adjacent.** Deep module, golden test.

**Source.** @vineerpasam (dumb→smart cards).

### Guard clause

*Sai cedo quando a entrada é inválida.*

**Meaning.** An early return at the top of a function that rejects invalid input, so the main path is flat and assumptions are explicit.

**Ask.** Which invalid inputs are handled deep in nested logic instead of rejected at the top?

**You've met it.** O porteiro que barra quem não tem convite antes da festa, em vez de procurar dentro.

**Dumb prompt.** “Clean up this nested if mess.”

**Smart prompt.** “Use guard clauses: validate and return early for missing user, empty cart and closed store at the top; the happy path has no nesting.”

**Verify.** Max nesting depth 2 in the function; each guard has a test.

**Adjacent.** Invariant, poka-yoke.

**Source.** @vineerpasam (dumb→smart cards).

### Blast radius

*Até onde o estrago vai se der errado.*

**Meaning.** How much breaks, and for whom, if a change or failure goes wrong; design to keep it small.

**Ask.** If this change is wrong, who is affected and how fast can it be undone?

**You've met it.** Um disjuntor por cômodo: um curto apaga a cozinha, não a casa.

**Dumb prompt.** “Be careful with this migration.”

**Smart prompt.** “Limit the blast radius: run the migration per tenant behind a flag, start with internal accounts, keep the old column for rollback, and cap writes per minute.”

**Verify.** Document who is affected at each step and the rollback command; dry run on a copy.

**Adjacent.** Feature flag, canary release, fault isolation.

**Source.** @vineerpasam (dumb→smart cards).

### Feature flag

*Ligar e desligar uma função sem novo deploy.*

**Meaning.** A runtime switch that decouples deploying code from releasing a feature, for gradual rollout and instant rollback.

**Ask.** Can this be released gradually and switched off without a deploy?

**You've met it.** Um interruptor que acende a nova sala só para alguns convidados primeiro.

**Dumb prompt.** “Release the new checkout carefully.”

**Smart prompt.** “Put the new checkout behind a feature flag: on for staff, then 5%, 25%, 100% with a kill switch; remove the flag within two sprints of 100%.”

**Verify.** Flag off restores the old path in under a minute; a ticket exists to delete the flag.

**Adjacent.** Blast radius, canary release.

**Source.** @vineerpasam (dumb→smart cards). Deeper: `glossario/product-and-evolution/contracts-and-change.md`.

### Backoff with jitter

*Tentar de novo cada vez mais devagar, com um pouco de sorteio.*

**Meaning.** Retry after exponentially growing delays with randomness added, so clients don't retry in sync and stampede the recovering service.

**Ask.** When this call fails, will all clients retry at the same moment?

**You've met it.** Depois de uma queda, se todo mundo liga ao mesmo tempo a linha cai de novo.

**Dumb prompt.** “Retry if the request fails.”

**Smart prompt.** “Retry with exponential backoff and full jitter: base 200 ms, cap 10 s, max 5 attempts, only for idempotent requests and 5xx/timeouts, never for 4xx.”

**Verify.** Simulated outage with 1,000 clients: retries spread out, no synchronized spikes.

**Adjacent.** Idempotency, circuit breaker.

**Source.** @vineerpasam (dumb→smart cards). Deeper: `glossario/resilience/failure-design-and-flow-control.md`.

### Golden test

*Compara a saída com uma versão aprovada guardada.*

**Meaning.** A test that compares output to a reviewed, stored 'golden' file; any diff must be reviewed and re-approved.

**Ask.** Which output is reviewed by a human and should not change silently?

**You've met it.** A foto de referência do produto que a fábrica compara com cada peça.

**Dumb prompt.** “Make sure the PDF doesn't break.”

**Smart prompt.** “Add golden tests for invoice rendering: render 5 fixtures to PDF text and PNG, compare with approved files, and require review to update them.”

**Verify.** Changing a margin fails the test with a visible diff.

**Adjacent.** Property-based test, seam.

**Source.** @vineerpasam (dumb→smart cards).

### Single source of truth

*Cada fato vive em um lugar só.*

**Meaning.** Each piece of data or rule is defined in exactly one place and everything else reads from it.

**Ask.** Where is this fact defined, and how many other places copy it?

**You've met it.** Um calendário da família: se cada um tem o seu, alguém perde o dentista.

**Dumb prompt.** “Keep prices in sync between app and site.”

**Smart prompt.** “Make the price table the single source of truth: one prices.json generates the app constants, the site and the docs; no price literal elsewhere.”

**Verify.** Grep for price literals outside the source: zero; changing the source updates all three.

**Adjacent.** Design tokens, invariant.

**Source.** @vineerpasam (dumb→smart cards).

### Property-based test

*Testa uma regra contra milhares de entradas geradas.*

**Meaning.** Instead of example cases, state a property that must hold for all inputs and let a generator search for counterexamples.

**Ask.** Which rule must hold for every input, not just three examples?

**You've met it.** Em vez de testar 3 contas, garantir que dividir e somar a conta sempre dá o total.

**Dumb prompt.** “Add tests for the split-bill function.”

**Smart prompt.** “Write a property-based test for split: for any total and 1–20 people, the shares sum exactly to the total and differ by at most 1 cent (fast-check).”

**Verify.** The generator runs 1,000 cases; a planted rounding bug is found and shrunk.

**Adjacent.** Invariant, golden test, vacuously true.

**Source.** @vineerpasam (dumb→smart cards).
