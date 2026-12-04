# Correção de sistema

O que precisa ser verdade sempre.

### Liveness

*Algo bom acaba acontecendo.*

**Meaning.** A guarantee that progress eventually happens (the request completes, the job finishes), as opposed to safety, which says something bad never happens.

**Ask.** Does every job, request or wait reach a terminal state within a bound?

**You've met it.** Uma fila que pode ser lenta, mas todo pedido sai um dia.

**Dumb prompt.** “Make sure jobs don't get stuck.”

**Smart prompt.** “State the liveness property: every queued job reaches done or failed within 15 min; a watchdog moves stuck jobs to failed with a reason.”

**Verify.** Inject a hung worker: the job still reaches a terminal state within the bound.

**Adjacent.** Safety, deadlock freedom, starvation freedom.

**Source.** @poteto. Deeper: `glossario/systems/concurrency-and-progress.md`.

### Deadlock freedom

*Ninguém fica esperando alguém que espera de volta.*

**Meaning.** No set of processes can end up each waiting on another forever.

**Ask.** Can two processes end up waiting on each other forever?

**You've met it.** Dois carros num cruzamento de quatro paradas, cada um esperando o outro ir.

**Dumb prompt.** “The app sometimes freezes.”

**Smart prompt.** “Guarantee deadlock freedom: acquire locks in a single global order, add timeouts on every wait, and never hold a lock across a network call.”

**Verify.** Stress test with randomized ordering: no wait exceeds the timeout.

**Adjacent.** Liveness, timeout.

**Source.** @poteto. Deeper: `glossario/systems/concurrency-and-progress.md`.

### Linearizability

*Parece que só existe uma cópia, atualizada na hora.*

**Meaning.** Every operation appears to take effect at a single instant between its start and end, so all readers see one consistent order.

**Ask.** Can two concurrent operations both succeed when only one should?

**You've met it.** O saldo do banco: depois que o pagamento confirma, nenhuma tela mostra o saldo antigo.

**Dumb prompt.** “Make sure the stock count is right.”

**Smart prompt.** “Make stock decrements linearizable: a single conditional update (UPDATE … WHERE stock > 0) so two buyers can never take the last item.”

**Verify.** Concurrent purchase test with 100 buyers for 1 item: exactly one succeeds.

**Adjacent.** Serializability, read-your-writes, race condition.

**Source.** @poteto. Deeper: `glossario/systems/consistency-and-distribution.md`.

### Vacuously true

*Verdade só porque não havia nada para checar.*

**Meaning.** A statement that holds because its condition never occurs, like a test that passes because the list was empty.

**Ask.** Would this check pass if it examined nothing?

**You've met it.** “Todos os meus unicórnios são azuis” é verdade se você não tem unicórnios.

**Dumb prompt.** “Make sure all tests pass.”

**Smart prompt.** “Guard against vacuous truth: each test asserts it checked at least N items; a gate with zero inputs fails instead of passing.”

**Verify.** Run every check on an empty fixture: it reports 'nothing checked' as a failure.

**Adjacent.** False negative, denominator blindness.

**Source.** @poteto. Deeper: `glossario/logic-and-measurement/truth-evidence-and-metrics.md`.
