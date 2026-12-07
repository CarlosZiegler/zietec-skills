# Automatic lenses: trait of the feature → lenses

Generated from `scripts/terms.py` (TRIGGERS). `scripts/lenses.py` detects the traits in the text of the feature and applies
these default decisions without asking. Only what is under **Open** is the owner's decision, and it already comes with the default.

## Always, in every feature

- **Job to be done**: One sentence: when <situation>, I want <progress>, so that <result>; what does not serve the job goes.
- **Kano model**: Classifies the feature: basic, performance or delight. Basics before any delight.
- **Pit of success**: Whoever just follows the defaults ends in a correct and safe state.
- **Escape hatch**: There is a way out for the advanced case (export, API, manual editing) without asking for a feature.

## Always, in every review

- **Paper cuts**: Lists the small frictions of the main flows and fixes the ones that take under 1 h.
- **Friction log**: Someone uses it end to end as a real user and notes each stumble by severity.
- **Let the layout explain**: Cuts the help text that only repeats what the grouping already shows.
- **Dogfooding**: The team uses it for real work before the launch.
- **Low floor, high ceiling**: A beginner starts without configuring; an expert goes far without another product.

## Payment, charge or balance (`money`)

Words that trigger it: pagamento, pagar, cobranc, cobrar, checkout, assinatura, plano pago, pix, boleto, stripe, fatura, reembolso, estorno, saldo, carteira, payment, charge, invoice, refund, billing, subscription, rechnung, pay, paid plan, wallet, balance, chargeback, payout.

- **Idempotency**: Idempotency-Key per payment attempt; repeating returns the first result.
- **Invariant**: Balance and totals never diverge from the sum of the lines; checked in the domain and in the database.
- **Backoff with jitter**: Retry only on network failure or 5xx, with backoff and jitter; never on a card decline.
- **Error prevention and recovery**: A decline explains the reason and offers another payment method without losing the cart.
- **Response time limits**: No optimistic UI on money: explicit pending state until confirmation, progress above 1 s.
- **Peak-end rule**: The paid moment has a clear confirmation and a summary of what the person gained.

## Booking, schedule or limited stock (`stock`)

Words that trigger it: reserva, reservar, agenda, agendar, horario, vaga, estoque, lugar, assento, ingresso, booking, slot, inventory, stock, seat, termin, reservation, reserve, schedule, appointment, ticket, capacity, availability.

- **Linearizability**: Booking is a single conditional update; two requests for the last item, only one wins.
- **Invariant**: Never more bookings than capacity; checked in the database (constraint), not only on the screen.
- **Idempotency**: Resending the same booking does not create two.
- **Error prevention and recovery**: Whoever loses the race sees the next free slot, without starting over.

## Form or sign-up (`form`)

Words that trigger it: formulario, cadastro, cadastrar, preencher, onboarding form, form, input, signup, sign up, registro, sign-up, register, registration, fill in, fill out.

- **Poka-yoke**: A choice instead of free text wherever there is a list; limits in the control, not in the validation.
- **Error prevention and recovery**: Validates on leaving the field, keeps everything that was typed and focuses the field with the error.
- **Sensible defaults**: Fills in what can be inferred (country, currency, time zone, data already known).
- **Autosave**: A long form saves a draft; closing and coming back loses nothing.
- **Verb-first labels**: The final button says the result: "Create account", not "Submit".

## List, search or filter (`list`)

Words that trigger it: lista, listagem, busca, buscar, pesquis, filtro, filtrar, tabela, feed, catalogo, search, filter, table, list, listing, catalog, results.

- **Debounce vs throttle**: Search with a 250 ms debounce and cancellation of the previous request.
- **Empty state**: Three distinct screens: first use, filter with no result and failure to load.
- **Perceived latency**: Skeleton with the final geometry; partial results when there is streaming.
- **Prefetch on intent**: The detail of the item starts loading on hover or on touch.
- **Information density**: Density by use: the operator sees more rows; the newcomer sees fewer and larger.

## Quick, frequent action (`toggle`)

Words that trigger it: curtir, like, favoritar, favorito, marcar, concluir, check, toggle, seguir, salvar item, estrela, pin, fixar, follow, complete task, favorite, bookmark, mark as done, star.

- **Optimistic UI**: It changes at once; sends in the background; if it fails, it goes back and warns once.
- **Idempotency**: A double tap does not duplicate: the final state is what counts.
- **Frequency-gated motion**: No long animation: 150 ms at most.
- **Undo over confirm**: Unmarking is the undo itself; no dialog.

## Delete, archive or cancel (`destructive`)

Words that trigger it: excluir, apagar, deletar, remover, arquivar, cancelar conta, cancelar a conta, cancelar assinatura, cancelar a assinatura, cancelar o plano, descartar, cancel subscription, delete, remove, archive, discard, loschen, cancel account, cancel the account, cancel the subscription, cancel the plan, erase, trash.

- **Undo over confirm**: Archives at once with "Undo" for 6 s and a 30-day trash; typed confirmation only for the irreversible.
- **Blast radius**: Bulk delete shows how many items and who is affected before acting.
- **Verb-first labels**: "Delete project" and "Keep project", never "Yes" and "No".
- **One verb per action**: Archive (comes back) and Delete (does not come back) are never synonyms.

## Field use, offline or bad network (`offline`)

Words that trigger it: offline, sem internet, sem rede, em campo, de campo, obra, rural, sincroniz, sync, conexao ruim, low connectivity, field, baustelle, no internet, no network, in the field, construction site, bad connection, poor connection.

- **Local-first**: Writes to the device first and syncs later; the screen never blocks waiting for the network.
- **Autosave**: Each change goes to local storage at once.
- **Idempotency**: Each record has an id generated on the device; resending the queue does not duplicate.
- **Backoff with jitter**: Send queue with backoff and jitter when the network comes back.
- **Complete state coverage**: Offline, Syncing, Conflict and Failed states, visible and discreet.

Open: Edit conflict on the same record: last-write-wins per field (default) or manual review. It stays LWW per field until someone asks for the opposite.

## Several people on the same data (`collaboration`)

Words that trigger it: equipe edita, time edita, mesmo registro, edicao simultanea, compartilhad, colaborativ, multiusuario, varios usuarios, tempo real, realtime, shared, collaborat, multiplayer, team edits, same record, simultaneous editing, multi-user, several users, real time, real-time.

- **Last-write-wins**: LWW only on a field with one owner; shared text uses merge or a notice "edited by Ana 2 min ago".
- **Optimistic UI**: Your own edit shows at once; that of the others arrives with the author indicated.
- **Stable identity**: Each person with the same color and avatar everywhere.
- **Linearizability**: Counters and single states (assignee, status) change by conditional operation.

## First use and activation (`first_use`)

Words that trigger it: onboarding, primeiro uso, primeiro acesso, boas-vindas, boas vindas, welcome, ativacao, activation, first run, trial, first use, first access, getting started.

- **Time to value**: First real result in under 60 s; sign-up only after the value.
- **Cold start**: Import from where the person already has the data, or a sample marked as a sample.
- **Empty state**: Each empty list teaches the first step with one action.
- **Sensible defaults**: Initial setup already done; adjustments later.
- **Progressive disclosure**: One decision per screen; the advanced shows up with use.

## Dashboard, report or values (`numbers`)

Words that trigger it: dashboard, painel, relatorio, grafico, metrica, kpi, preco, valor, total, saldo, report, chart, price, metric, graph, amount, value, revenue.

- **Tabular numerals**: Every number that changes or aligns uses tabular-nums; columns aligned right.
- **Visual hierarchy**: One main number per screen; the rest in secondary size and color.
- **Information density**: Dense table for whoever operates; large summary for whoever only consults.
- **Single source of truth**: Each metric has a single definition, used in the dashboard, in the export and in the email.

## Navigation, menu or settings (`navigation`)

Words that trigger it: menu, navegacao, configurac, ajustes, settings, sidebar, abas, tabs, navigation, preferenc, configuration, preferences.

- **Information scent**: Labels with the user's word; each item with one line that says what is inside.
- **Progressive disclosure**: The 4–5 most used options visible; the rest in "Advanced" with a count.
- **Keyboard-first**: On desktop, ⌘K finds any screen or action.
- **Front-loading**: The word that differentiates comes first in each label.

## Gesture, sheet or transition (`gesture`)

Words that trigger it: swipe, deslizar, arrastar, drag, sheet, gaveta, modal, popover, transicao, gesto, pull to refresh, carrossel, slide, drawer, transition, gesture, carousel.

- **Coyote time**: Accepts the gesture up to 120 ms after the limit if the velocity still points outward.
- **Interruptible animation**: Spring from the current position and velocity; reversing midway does not jump.
- **Ease-out vs ease-in**: Entrance ease-out 160–220 ms; shorter exit.
- **Transform-origin**: Popover and menu are born from the control that opened them.

## Moment of success or goal (`success`)

Words that trigger it: sucesso, concluido, meta, conquista, parabens, streak, sequencia, celebr, success, achievement, goal, completed, done screen, congratulations, celebration, milestone.

- **Hitstop**: A 60 ms pause on the final tap before the check; no confetti by default.
- **Impact frame**: One highlight frame at the instant of completion; static with reduced motion.
- **Peak-end rule**: End of the flow with a summary of what was achieved and the next step.

## Long processing, upload or AI (`long_wait`)

Words that trigger it: upload, importar, importacao, exportar, processando, gerar, geracao, ia ,  ai , llm, transcri, render, relatorio pdf, import, export, generate, processing, generation, transcription, pdf report.

- **Response time limits**: Above 1 s, progress with an estimate; above 10 s, the person can leave and is notified.
- **Animate the result, not the wait**: No animation decorating the wait; the result comes in with movement.
- **Liveness**: Every job ends in Done or Failed with a reason within a deadline.
- **Graceful degradation**: If the AI service goes down, the rest of the app goes on and the action shows "try again".

## External integration, webhook or third-party API (`integration`)

Words that trigger it: webhook, integracao, api externa, terceiro, provedor, gateway, sincronizar com, oauth, import from, integration, third-party, provider, external api, third party, sync with.

- **Idempotency**: Webhook processed by event id; redelivery does not repeat the effect.
- **Backoff with jitter**: Outgoing calls with backoff, jitter and a limit of attempts.
- **Graceful degradation**: A provider down does not take the screen down; it shows the last known data.
- **Seam**: Provider behind an interface of your own; the test uses a fake.
- **Deep module**: One domain function (e.g. charge(order)) hides the provider's SDK.

## Queue, scheduled task or notification (`jobs`)

Words that trigger it: fila, job, agendad, cron, lembrete, notificac, e-mail automatico, email automatico, worker, queue, scheduled, reminder, notification, automatic email, background task.

- **Liveness**: Every job has a deadline; a watchdog moves the stuck ones to Failed with a reason.
- **Idempotency**: Running the same job twice does not send two notifications.
- **Deadlock freedom**: Locks in a fixed order and with a timeout; no lock during a network call.
- **Vacuously true**: A monitor that processed nothing alerts instead of staying green.

## Migration, refactor or risky launch (`change`)

Words that trigger it: migracao, migrar, refator, reescrever, lancamento, deploy, rollout, versao nova, mudar decisao, trocar provedor, migration, refactor, rewrite, release, migrate, launch, new version, change the decision, switch provider.

- **Tracer bullet**: First a thin slice end to end in staging, then the rest.
- **Feature flag**: Turns on by group (team → 5% → 100%) with an off switch that needs no deploy.
- **Blast radius**: The plan says who is affected at each step and the command to go back.
- **Golden test**: Approved outputs (PDF, email, export) compared before and after.
- **Seam**: The swap happens behind an interface; the rest of the code does not change.

## Business rule, calculation or price (`rule`)

Words that trigger it: regra, calculo, calcular, imposto, desconto, comissao, juros, divisao, rateio, tarifa, pricing, tax, discount, rule, formula, calculation, calculate, commission, interest, split, fee, rate.

- **Invariant**: The rule written as an invariant in the domain, with a name and a test.
- **Property-based test**: The test generates thousands of inputs and checks the rule (e.g. the split adds up to the total).
- **Single source of truth**: Price tables and tax rates in a single place, read by the app, the site and the docs.
- **Guard clause**: Invalid inputs rejected at the top, before the calculation.

## Interface text, email or notice (`copy`)

Words that trigger it: texto, mensagem, botao, rotulo, copy, e-mail, email, aviso, toast, label, message, button, text, wording, notice, microcopy.

- **Microcopy**: At the point of decision, the text says the result and removes the main fear.
- **Verb-first labels**: Buttons with verb + object; no OK, Submit or Yes.
- **One verb per action**: Glossary of the product's verbs, the same in the UI, in the emails and in the docs.
- **Front-loading**: Subject and title start with what happened.

## Slowness or performance (`slow`)

Words that trigger it: lento, lentidao, demora, travando, desempenho, performance, rapido, carregamento, slow, latency, fast, slowness, takes long, laggy, loading time, speed.

- **Perceived latency**: Visible response within 100 ms on every action.
- **Doherty threshold**: Navigation under 400 ms at p75 on an average phone.
- **Prefetch on intent**: Likely routes load on hover or on touch.
- **Debounce vs throttle**: No continuous event triggers work without debounce or throttle.

## Screen, layout or landing (`layout`)

Words that trigger it: layout, landing, pagina inicial, hero, redesign, bonito, bonita, limpo, moderno, feio, feia, apertad, polir, espacamento, tipografia, fonte, polish, clean, modern, ugly, spacing, typography, home page, beautiful, pretty, cramped, font.

- **Visual hierarchy**: One title, one main button; everything else quieter (ui-craft B1–B8).
- **Whitespace**: Twice the space between sections as inside the cards; nothing touching (ui-craft C1, C3).
- **8-point grid**: Margins, paddings and gaps only from the scale 4/8/12/16/24/32/48/64 (ui-craft C2).
- **Type scale**: At most 5–6 sizes per screen; emphasis by weight and color, not by a new size (ui-craft D1).
- **Design tokens**: Tokens generated from the brand color with contrast checked: ui-craft tokens.py; visual audit: ui-craft audit.py.

## Visual system and consistency (`visual`)

Words that trigger it: design system, tema, tokens, dark mode, modo escuro, consistencia, componentes, theme, style guide, consistency, components.

- **Design tokens**: No loose value outside the tokens; components read semantic tokens.
- **Type scale**: The type scale is a token: 5 sizes at most, fixed ratio.
- **8-point grid**: The spacing scale is a token: 4, 8, 16, 24, 32, 48, 64.
- **Concentric radius**: Inner radius = outer − spacing in every nesting.
- **Optical alignment**: Asymmetric icons compensated by eye.
- **Stable identity**: Each entity with the same icon, color and name across the app.
