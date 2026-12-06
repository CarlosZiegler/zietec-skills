# Glossário de craft: nomes precisos para estados, flows e leis (Forja v2.15.3)

A pasta `glossario/` é a cópia do [software-craft-glossary](https://github.com/Learnmore-smart/software-craft-glossary) (MIT; fonte e commit em `glossario/FONTE.md`). São 185 conceitos (cópia de 05/12/2026; eram cerca de 110) de UX, texto de interface, consistência visual, resiliência, concorrência, desempenho, medição, verificação e julgamento de produto. Cada um vem com **Meaning · Use · Ask · Moves · Verify · Adjacent**. O seed veio da lista de termos (coyote time, hitstop, optimistic UI, liveness…) que o Carlos trouxe.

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
| Rótulo de botão, texto de erro, de vazio e de confirmação | Microcopy, Verb-first labels, One verb per action, Front-loading, Localization | `ux/copy-and-content-clarity.md` |
| Tokens, raios, alinhamento, densidade, o mesmo item igual em toda tela | Design tokens, Concentric radius, Optical alignment, Tabular numerals, Information density, Stable identity | `ux/visual-consistency-and-density.md` |
| Paridade antes → depois, avaliação às cegas, prints de referência | Visual regression testing, Golden / snapshot tests, Blind review, A/B captures, Regression gates | `logic-and-measurement/verification-and-quality.md` |
| Leis do produto e o que o gate prova | Invariants, Property-based testing | `logic-and-measurement/verification-and-quality.md` |
| Ativação, primeiro valor, padrões e saídas do onboarding | Time to value / aha moment, Sensible defaults, Pit of success, Escape hatch, Friction log, Paper cuts, Peak-end rule | `product-and-evolution/product-judgment-and-adoption.md` |

## 3b. Termos extras (`glossario/forja-extra.md`)

> Desde a cópia de 05/12/2026, 37 destes termos também existem no glossário (Microcopy, Design tokens, Concentric radius, Time to value, Idempotency, Autosave…). Onde o termo está nos dois, **vale a entrada do glossário**, que tem Ask, Moves e Verify; a do `forja-extra.md` continua valendo pela linha "Na Forja". Tirar os repetidos é trabalho da `right-word` (`gerar.py --forja`), que é quem gera o arquivo.

O glossário original não tinha 54 termos da lista de 57 palavras do @chenchengpro (a resposta ao post do @poteto) nem das duas séries de cards dumb→smart do @vineerpasam (engenharia e UI: whitespace, 8-point grid, type scale). Eles estão em `glossario/forja-extra.md`, cada um com **Meaning · Prompt · Verify · Adjacent · Na Forja**, gerados pela skill `right-word` (`skills/product/right-word`).

| Na Forja | Termo(s) extra |
|---|---|
| Ação de dinheiro, estoque, envio duplicado | Idempotency, Invariant, Single source of truth |
| Toda espera (qual indicador ela ganha) | Response time limits, Doherty threshold, Animate the result not the wait |
| Salvar, rascunho, offline | Autosave, Local-first, Last-write-wins |
| Busca, filtros, mapa | Debounce vs throttle, Prefetch on intent |
| Duração e curva das animações | Frequency-gated motion, Ease-out vs ease-in, Transform-origin |
| Tokens, raios, números, espaço e tipografia | Design tokens, Concentric radius, Tabular numerals, Optical alignment, 8-point grid, Type scale, Whitespace |
| Vazio, erro, matriz de estados | Empty state, Complete state coverage, Error prevention and recovery, Undo over confirm, Poka-yoke |
| Texto da interface | Microcopy, Verb-first labels, One verb per action, Front-loading |
| Brief e onboarding | Job to be done, Time to value, Cold start, Sensible defaults, Pit of success |
| Lançamento e build | Dogfooding, Tracer bullet, Feature flag, Blast radius, Seam, Deep module |
| Leis → oráculo | Invariant, Property-based test, Golden test |

Na nota de flow, use o **Prompt** do termo como molde: termo, número ou regra, falha e verificação. Para não escolher termo por termo, rode as lentes da feature (`skills/product/right-word/scripts/lentes.py`): ela detecta os traços (pagamento, offline, lista, exclusão…) e devolve as lentes certas com a decisão padrão.

## 4. A regra do "vacuamente verdadeiro" vale para a própria Forja

"0 FAIL" num gate só diz algo se o gate mediu alguma coisa. Na entrega, diga **quantas pranchas, controles, leis ou slides** cada gate mediu (os scripts imprimem a contagem). Um gate que mediu 0 itens não conta como aprovado.
