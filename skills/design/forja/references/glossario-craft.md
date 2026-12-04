# Glossário de craft: nomes precisos para estados, flows e leis (Forja v2.15.3)

A pasta `glossario/` é a cópia do [software-craft-glossary](https://github.com/Learnmore-smart/software-craft-glossary) (MIT; fonte e commit em `glossario/FONTE.md`). São cerca de 110 conceitos de UX, resiliência, concorrência, consistência, desempenho e medição. Cada um vem com **Meaning · Use · Ask · Moves · Verify · Adjacent**. O seed veio da lista de termos (coyote time, hitstop, optimistic UI, liveness…) que o Carlos trouxe.

A Forja usa o glossário para **dar nome ao que cada estado e cada passo prometem** e para dizer **como verificar**. O jargão não vai para a tela. Fica nas notas de flow, no `DESIGN.md`, nas leis e no `CLAUDE.md`, onde o agente de código lê.

## 1. Como ler

- Leia **só o arquivo da seção** que o problema pede (a tabela de rotas está em `glossario/README.md`); nunca o glossário inteiro.
- Use de 1 a 3 conceitos por ponto. Nomear dez termos numa nota é ruído.
- Separe vizinhos que se confundem: latência percebida não é latência real; segurança não é liveness; degradação graciosa não é optimistic UI.
- Converta em decisão: para cada termo usado, escreva a **ação** (Moves) e a **verificação** (Verify), não só o nome.

## 2. Onde entra na Forja

| Onde | O que escrever | Exemplo |
|---|---|---|
| Catálogo de estados (`content_*.py`, §5) | ao lado de cada estado `vale`, o termo e a verificação | "Carregando · Skeleton screen: mesma geometria do conteúdo; verificar: `shift_check` sem salto" |
| Sticky de passo de flow (`flows.md` §3) | em toda ação assíncrona (salvar, enviar, pagar, sincronizar), o padrão escolhido | "Optimistic UI: o coração enche na hora; se falhar, volta e avisa (Rollback)" |
| Leis (`leis-do-produto.md`) | campo `termos` com a garantia | "Read-your-writes", "Linearizability" |
| `DESIGN.md` → Estados de tela | o termo e o Verify de cada estado não óbvio | |
| `CLAUDE.md` → Provar que funciona | o Verify de cada termo citado, como checklist | "testar rede lenta, envio duplicado, offline, rejeição do servidor" |
| Revisão de design (§9) | o achado com o termo, quando ajuda a explicar | "Information scent fraco: 'Soluções' no menu não promete reembolso" |

## 3. Mapa rápido: estado ou situação da Forja → termo

| Na Forja | Termo(s) | Arquivo |
|---|---|---|
| Carregando, skeleton | Skeleton screen, Shimmer, Loading priority, Perceived latency | `ux/async-states-and-feedback.md`, `ux/perception-and-cognition.md` |
| Atualizando, dado velho com refresh | Stale-while-revalidate, Visibility of system status | `ux/async-states-and-feedback.md`, `ux/perception-and-cognition.md` |
| Ação que confia no sucesso (curtir, mover, marcar feito) | Optimistic UI, Rollback, Reconciliation | `ux/async-states-and-feedback.md` |
| Em andamento, enviando | Pending state, Input buffering | `ux/async-states-and-feedback.md`, `ux/input-forgiveness-and-errors.md` |
| Concluído com Desfazer, excluir | Undo, Destructive action protection, Confirmation | `ux/input-forgiveness-and-errors.md` |
| Formulário, validação | Validation timing, Forgiving format, Constrained input, Typo tolerance | `ux/input-forgiveness-and-errors.md` |
| Gesto que tolera atraso (soltar, arrastar perto da borda) | Coyote time, Direct manipulation, Interruptibility | `ux/input-forgiveness-and-errors.md`, `ux/interaction-and-motion.md` |
| Momento de sucesso que precisa pesar (pagamento, meta) | Hitstop, Impact frame, Follow-through | `ux/interaction-and-motion.md` |
| Nada pula ao carregar ou trocar rótulo | Layout shift, Reserved space, Content jumping, Late-injected UI | `ux/layout-stability.md` |
| Falha parcial, serviço fora | Graceful degradation, Fault isolation, Timeout, Retry with backoff and jitter | `resilience/failure-design-and-flow-control.md` |
| Offline e sincronização | Eventual consistency UX, Read-your-writes, Reconciliation | `ux/async-states-and-feedback.md`, `systems/consistency-and-distribution.md` |
| Duas pessoas ou duas abas mexendo no mesmo item | Race condition, Atomicity, Linearizability | `systems/concurrency-and-progress.md`, `systems/consistency-and-distribution.md` |
| Fila, processo que pode travar | Liveness, Deadlock freedom, Starvation freedom | `systems/concurrency-and-progress.md` |
| Revelação progressiva, "Avançado" | Progressive disclosure, Cognitive load, Hick's law | `ux/navigation-and-information-architecture.md`, `ux/perception-and-cognition.md` |
| Rótulos de menu, navegação | Information scent, Wayfinding, Deep linking | `ux/navigation-and-information-architecture.md` |
| Alvos e acessibilidade | Hit target size, Accessible name, Focus visibility, Reduced motion, Color independence | `ux/accessibility-and-inclusion.md` |
| Métricas do pitch e do PRD | Denominator blindness, Vacuously true, Goodhart's law, Survivorship bias | `logic-and-measurement/truth-evidence-and-metrics.md` |
| "Todos os testes passaram", "0 falhas" de um gate | Vacuously true | `logic-and-measurement/truth-evidence-and-metrics.md` |

## 4. A regra do "vacuamente verdadeiro" vale para a própria Forja

"0 FAIL" num gate só diz algo se o gate mediu alguma coisa. Na entrega, diga **quantas pranchas, controles, leis ou slides** cada gate mediu (os scripts imprimem a contagem). Um gate que mediu 0 itens não conta como aprovado.
