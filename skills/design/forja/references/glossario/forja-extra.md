# Forja extra: termos que faltavam no glossário

Gerado pela skill `right-word` (`skills/product/right-word/scripts/gerar.py --forja`). Não edite à mão: mude `termos.py` lá e gere de novo.

Completa o software-craft-glossary com a lista de 57 palavras do @chenchengpro (resposta ao post do @poteto) e os 12 cards dumb→smart de engenharia do @vineerpasam. Os termos que o glossário já tinha (coyote time, optimistic UI, feature flag, backoff with jitter…) ficam no arquivo original.

Formato curto: **Meaning · Ask · Prompt · Verify · Adjacent · Na Forja**. O **Prompt** é o pedido já com o termo e o critério; copie o padrão para notas de flow, leis e `CLAUDE.md`.

## Resposta e latência

### Doherty threshold

**Meaning.** Below about 400 ms between action and response, people stay in flow; above it attention drifts and errors rise.

**Ask.** Which interactions take longer than 400 ms to show a meaningful change?

**Prompt.** Keep every navigation under the Doherty threshold (400 ms to first meaningful change); anything longer gets a visible acknowledgment within 100 ms.

**Verify.** Measure INP and route-change time at p75 on a mid-range phone.

**Adjacent.** Response time limits, perceived latency.

**Na Forja.** CLAUDE.md, Provar que funciona: orçamento de tempo por rota.

### Response time limits

**Meaning.** Nielsen's three limits: 0.1 s feels instant, 1 s keeps the train of thought, 10 s is the most attention you get without progress feedback.

**Ask.** For each async action, which bucket is it in (0.1 s, 1 s, 10 s) and does its indicator match?

**Prompt.** Map each action to a response time limit: under 0.1 s no indicator, up to 1 s a subtle pending state, over 1 s progress with an estimate, over 10 s let the user leave and notify.

**Verify.** List every async action with its measured p75 and the indicator it shows; no action is in the wrong bucket.

**Adjacent.** Doherty threshold, visibility of system status.

**Na Forja.** Catálogo de estados: qual indicador cada espera ganha.

### Prefetch on intent

**Meaning.** Start loading the next view on a signal of intent (hover, press start, focus, scroll near) so the click lands on data that is already there.

**Ask.** Which next view is predictable enough to start loading on hover or press?

**Prompt.** Prefetch on intent: start the route's data on hover after 80 ms or on pointerdown, cancel if the pointer leaves; never prefetch on viewport for mobile data plans.

**Verify.** Network panel shows the request starting before the click; no prefetch fires for links merely scrolled past.

**Adjacent.** Perceived latency, stale-while-revalidate.

**Na Forja.** CLAUDE.md: rotas com loader (TanStack Router preload='intent').

### Debounce vs throttle

**Meaning.** Debounce runs once after input stops for N ms; throttle runs at most once per N ms while input continues.

**Ask.** Does this input fire work on every event, and should it wait for a pause or cap the rate?

**Prompt.** Debounce the search query by 250 ms and cancel the in-flight request when a new one starts; throttle map pan updates to one per animation frame.

**Verify.** Type ten characters fast: exactly one request completes and stale responses never overwrite newer ones.

**Adjacent.** Race condition, backpressure.

**Na Forja.** Sticky de flow em busca e filtros.

### Animate the result, not the wait

**Meaning.** Spend motion on the state change the user caused, not on decorating a delay; a spinner that dances makes waiting feel longer.

**Ask.** Is any motion decorating a delay instead of showing a state change?

**Prompt.** Do not animate the wait: show a static pending state, then animate the result (the new item slides into its slot in 200 ms ease-out).

**Verify.** No animated element is visible while nothing has changed; every animation starts from a state change.

**Adjacent.** Skeleton screen, frequency-gated motion.

**Na Forja.** estilo-base.md, escada de duração; anti-slop.

### Autosave

**Meaning.** Persist edits continuously in the background and show a quiet status, so there is no unsaved state to lose.

**Ask.** Can the user lose work by closing, crashing or losing the network before pressing Save?

**Prompt.** Autosave the draft 800 ms after the last edit, show 'Saving… / Saved' in the header, keep a local copy until the server confirms, and warn only if leaving with unconfirmed changes.

**Verify.** Kill the tab mid-edit and reopen: the last edit is there; the status never says Saved before the server confirms.

**Adjacent.** Local-first, idempotency, debounce.

**Na Forja.** Estados: Salvando, Salvo, Falhou ao salvar.

### Idempotency

**Meaning.** An operation is idempotent when repeating it has the same effect as doing it once, so retries and double clicks are safe.

**Ask.** What happens if this request arrives twice: double click, retry, webhook redelivery?

**Prompt.** Make the charge endpoint idempotent: the client sends an Idempotency-Key per checkout; the server stores the first result for 24 h and returns it for any repeat.

**Verify.** Fire the same request three times concurrently: one charge exists and all three responses are identical.

**Adjacent.** Retry with backoff and jitter, atomicity.

**Na Forja.** Leis: toda ação de dinheiro tem lei de idempotência.

## Movimento e sensação

### Frequency-gated motion

**Meaning.** Motion budget is inversely proportional to how often an interaction happens: rare moments can celebrate, hundred-times-a-day actions should be instant.

**Ask.** How many times a day is this used, and is its animation short enough for that?

**Prompt.** Gate motion by frequency: actions used more than ~10× a day get no transition or under 120 ms; first-run and success moments get up to 400 ms.

**Verify.** List interactions with their expected daily frequency and their duration; no high-frequency action exceeds 150 ms.

**Adjacent.** Animate the result not the wait, reduced motion.

**Na Forja.** estilo-base.md, escada de duração.

### Ease-out vs ease-in

**Meaning.** Ease-out starts fast and settles, so the UI responds immediately; ease-in starts slow and feels laggy, so keep it for exits.

**Ask.** Do entering elements start fast, and do exits stay shorter?

**Prompt.** Use ease-out (cubic-bezier(0.22, 1, 0.36, 1)) for entering elements, 160–200 ms; ease-in only on exit and shorter; never ease-in-out on a user-triggered open.

**Verify.** Grep for transition timing: no ease-in on enter, no linear on UI movement.

**Adjacent.** Transform-origin, frame budget.

**Na Forja.** estilo-base.md, curvas.

### Transform-origin

**Meaning.** Popovers and menus should scale from the point they are anchored to, so the motion says where they came from.

**Ask.** Does each popover grow from the control that opened it?

**Prompt.** Set transform-origin to the trigger's edge (Radix: var(--radix-popover-content-transform-origin)) and scale from 0.96, never from 0.

**Verify.** Open each popover from each side: the scale anchor is the trigger in every placement.

**Adjacent.** Spatial consistency, ease-out.

**Na Forja.** Componentes de sobreposição.

## Consistência visual

### Concentric radius

**Meaning.** Nested rounded corners look right only when inner radius equals outer radius minus the padding between them.

**Ask.** Do nested rounded corners follow inner = outer − padding?

**Prompt.** Make nested radii concentric: inner = outer − padding (card 20, padding 8 → inner 12); never the same radius inside and out.

**Verify.** Script over the tokens: every nested pair satisfies inner = outer − gap ± 1.

**Adjacent.** Design tokens, optical alignment.

**Na Forja.** estilo-base.md, raios.

### Tabular numerals

**Meaning.** Digits that all share one width (font-variant-numeric: tabular-nums), so changing numbers don't shift and columns align.

**Ask.** Do changing or aligned numbers shift width as they update?

**Prompt.** Use tabular numerals on every changing or aligned number (prices, timers, tables, counters) and right-align numeric columns.

**Verify.** shift_check on a counter tick reports no movement; columns align at the decimal.

**Adjacent.** Layout shift, visual hierarchy.

**Na Forja.** §9 shift_check; tabelas de preço.

### Design tokens

**Meaning.** Named design decisions (color.surface.raised, space.3, radius.card) used everywhere instead of raw values, so the system changes in one place.

**Ask.** Are there raw colours, spacings or radii outside the token file?

**Prompt.** Replace raw values with design tokens: no hex, px spacing or radius literals outside tokens.css; components read semantic tokens, not palette tokens.

**Verify.** Grep the components for #hex and bare px: zero hits outside the token file.

**Adjacent.** Single source of truth, concentric radius.

**Na Forja.** DESIGN.md; Design System.

### Optical alignment

**Meaning.** Adjusting position so shapes look aligned even when their bounding boxes are not (a play triangle nudged right, a round icon slightly larger).

**Ask.** Does any icon or glyph look off-centre even though its box is centred?

**Prompt.** Optically align icons in buttons: nudge asymmetric glyphs by their visual centroid (play +1.5 px right) and scale circles ~6% larger than squares.

**Verify.** Overlay screenshots at 400%: perceived centers line up.

**Adjacent.** Concentric radius, visual hierarchy.

**Na Forja.** Revisão visual §9.

### Information density

**Meaning.** How much useful information a surface shows per unit of space; tools want more, first-run wants less.

**Ask.** Does this surface show the right amount for its user: an operator or a first-timer?

**Prompt.** Set information density per surface: the operator table shows 20 rows at 36 px with inline actions; onboarding shows one decision per screen.

**Verify.** Count rows above the fold at 1440×900 and decisions per onboarding screen against the target.

**Adjacent.** Progressive disclosure, cognitive load.

**Na Forja.** Escopo de telas; desktop vs mobile.

### Stable identity

**Meaning.** An object keeps the same name, icon, color and position everywhere it appears, so people recognize it instead of re-reading it.

**Ask.** Does this entity keep one name, icon, colour and place on every screen?

**Prompt.** Give each entity a stable identity: one name, one icon, one color token, reused in lists, detail, search and notifications; never rename between screens.

**Verify.** Table of entities × surfaces: every cell uses the same name and icon.

**Adjacent.** Spatial consistency, Jakob's law.

**Na Forja.** Glossário de domínio; paridade entre telas.

### Visual hierarchy

**Meaning.** Order of attention created by size, weight, color and space, so the most important thing is seen first.

**Ask.** What is seen first on this screen, and is it the most important thing?

**Prompt.** Establish visual hierarchy: one primary per screen (the total, 32/600), secondary at 15/500, metadata at 13/400 muted; only one filled button.

**Verify.** Squint test / blur screenshot: the primary element is still the first thing seen.

**Adjacent.** Information density, tabular numerals.

**Na Forja.** Revisão de design §9.

### Whitespace

**Meaning.** The empty space around and between elements; it groups, separates and gives the eye a place to rest, so content reads as calm and deliberate.

**Ask.** Is any space filled just because it was empty, and do sections have room to breathe?

**Prompt.** Double the whitespace between sections (64 → 128 px on desktop), keep 24–32 px inside cards, and let one element per section breathe; never fill a gap just because it is there.

**Verify.** Screenshot at 1440 and 390: section gaps are at least 2× the gaps inside cards, and no card touches another or the viewport edge.

**Adjacent.** 8-point grid, Visual hierarchy, Information density.

**Na Forja.** estilo-base.md, espaçamento; revisão visual §9.

### 8-point grid

**Meaning.** Every margin, padding, gap and size is a multiple of 8 px (4 px for fine adjustments), so spacing decisions repeat and things line up.

**Ask.** Are there spacing values that are not on the scale (13, 17, 22 px)?

**Prompt.** Use an 8-point grid: every margin, padding and gap comes from the spacing tokens 4, 8, 16, 24, 32, 48, 64; no 13, 17 or 22 px anywhere.

**Verify.** Audit computed spacing on the main screens: at least 90 % of values are multiples of 4, and none are outside the token list.

**Adjacent.** Design tokens, Whitespace, Concentric radius.

**Na Forja.** brand.py (escala de espaço); slop_check.

### Type scale

**Meaning.** A fixed set of font sizes, each a set ratio (e.g. 1.25) above the last, used everywhere instead of inventing a size when one is needed.

**Ask.** How many font sizes does this screen use, and do they come from one scale?

**Prompt.** Use a type scale with a 1.25 ratio and at most 5 sizes (e.g. 14, 16, 20, 25, 31); emphasis comes from weight and colour, never from a new size.

**Verify.** Count distinct computed font sizes per screen: 5 or fewer, all from the scale.

**Adjacent.** Visual hierarchy, Design tokens.

**Na Forja.** brand.py (escala tipográfica); estilo-base.md.

## Informação e navegação

### Empty state

**Meaning.** The screen shown when there's no data yet; it should explain what goes here and offer the first action, not just say 'nothing here'.

**Ask.** What does this view show on day one, after a filter that matches nothing, and when loading fails?

**Prompt.** Design the empty state: one sentence on what will appear here, one primary action to create the first item, and an example or import option; distinct from 'no results' and 'error'.

**Verify.** Each list has three different screens: first-use empty, filtered-to-nothing, and failed-to-load.

**Adjacent.** Cold start, time to value.

**Na Forja.** Catálogo de estados: Vazio (E-*vazio*) com imagem.

### Keyboard-first

**Meaning.** Every frequent action has a shortcut and a command palette (⌘K) reaches everything by name.

**Ask.** Can the frequent actions be done without the mouse, and is there one place to find any action?

**Prompt.** Make it keyboard-first: ⌘K command palette indexing every action and entity, single-key shortcuts for the top 10 actions shown in tooltips, and visible focus.

**Verify.** Complete the 5 core tasks with the keyboard only; every menu item shows its shortcut.

**Adjacent.** Keyboard operability, frequency-gated motion.

**Na Forja.** Desktop; acessibilidade.

### Let the layout explain

**Meaning.** Use grouping, alignment and order to communicate relationships, instead of adding labels and helper text.

**Ask.** Which helper texts only restate what grouping or order could show?

**Prompt.** Let the layout explain: group related fields in one card, order them as the user thinks, and delete helper text that only restates the grouping.

**Verify.** Remove all helper text in a test: users still fill the form correctly.

**Adjacent.** Visual hierarchy, microcopy.

**Na Forja.** Anti-slop: texto que só repete o layout.

### Front-loading

**Meaning.** Put the distinguishing words at the start of labels, titles and messages, because people scan the first two words.

**Ask.** Do titles and messages put the distinguishing words first?

**Prompt.** Front-load every title and notification: the object and outcome in the first 3 words ('Payment declined: card expired'), no preambles.

**Verify.** Truncate each label to 24 chars: it still identifies the item.

**Adjacent.** Information scent, microcopy.

**Na Forja.** Texto da interface; e-mails transacionais.

## Tolerância a erro

### Poka-yoke

**Meaning.** Mistake-proofing: shape the input so the wrong action can't happen, instead of detecting it afterwards.

**Ask.** Which wrong inputs could the UI make impossible instead of validating afterwards?

**Prompt.** Poka-yoke the date range: the end picker disables dates before the start; quantities use a stepper bounded by stock; no free-text for enums.

**Verify.** Try to submit every invalid combination: the UI makes each one unreachable.

**Adjacent.** Constrained input, error prevention.

**Na Forja.** Formulários; leis de produto.

### Error prevention and recovery

**Meaning.** Prevent the errors you can, and for the rest say what happened, why, and the exact next step, keeping the user's input.

**Ask.** When this fails, does the user keep their input and see the one action that fixes it?

**Prompt.** Write recoverable errors: say what failed in the user's terms, keep every input, focus the field, and offer the one action that fixes it ('Use another card').

**Verify.** Trigger each error: input is preserved and the message names an action.

**Adjacent.** Poka-yoke, validation timing, undo.

**Na Forja.** Estados: Erro; texto.

### Complete state coverage

**Meaning.** Every view is designed for loading, empty, partial, error, success, offline and permission-denied, not just the happy path.

**Ask.** Which of loading, empty, partial, error, offline and no-permission is not designed yet?

**Prompt.** Cover every state for the list: loading (skeleton), empty, filtered-empty, partial, error with retry, offline with cached data, no permission.

**Verify.** State matrix screens × states with no empty cell; each state reachable in the prototype.

**Adjacent.** Empty state, vacuously true.

**Na Forja.** Catálogo de estados §5; gate de estados §9.

### Undo over confirm

**Meaning.** Let the action happen immediately and offer undo, instead of interrupting every action with a confirmation dialog.

**Ask.** Is this action reversible, so it can happen now with Undo instead of a dialog?

**Prompt.** Prefer undo over confirm: archive immediately with an 'Undo' toast for 6 s and soft-delete for 30 days; keep a typed confirmation only for irreversible, high-blast-radius actions.

**Verify.** Every destructive action is either undoable or behind a typed confirmation; none uses a plain 'Are you sure?'.

**Adjacent.** Undo, destructive action protection, blast radius.

**Na Forja.** Estados: Concluído com Desfazer.

### Last-write-wins

**Meaning.** A conflict rule where the most recent write overwrites earlier ones; simple, but silently discards concurrent edits.

**Ask.** If two people edit this at the same time, whose change survives and does anyone notice?

**Prompt.** Decide the conflict rule explicitly: last-write-wins only for single-owner fields; for shared notes use per-field merge or show 'Edited by Ana 2 min ago — review changes'.

**Verify.** Two clients edit concurrently: the chosen rule is applied and no edit disappears without a trace.

**Adjacent.** Race condition, linearizability, local-first.

**Na Forja.** Leis: conflito de edição.

### Local-first

**Meaning.** The app reads and writes a local copy first and syncs in the background, so it works offline and feels instant.

**Ask.** Does this need to work with no or bad network, and where does the truth live meanwhile?

**Prompt.** Make drafts local-first: write to IndexedDB on every change, sync with a CRDT when online, and show 'Offline — changes will sync' without blocking.

**Verify.** Airplane mode: create, edit, reopen; reconnect: everything syncs once with no duplicates.

**Adjacent.** Eventual consistency UX, idempotency, last-write-wins.

**Na Forja.** Estados: Offline; ARD.

## Texto da interface

### Microcopy

**Meaning.** The short text on buttons, labels, errors and empty states; it carries the action and the reassurance at the moment of decision.

**Ask.** At this decision point, does the text say the outcome and remove the main fear?

**Prompt.** Rewrite microcopy at decision points: button says the outcome, the line under it removes the main fear (price, commitment), errors name the fix; max 8 words per button.

**Verify.** Read each screen's text alone: the user knows what each button does and what it costs.

**Adjacent.** Verb-first labels, front-loading.

**Na Forja.** traducao_check; anti-slop.

### Verb-first labels

**Meaning.** Action labels start with the verb and name the object ('Send invoice'), never 'OK', 'Submit' or 'Yes'.

**Ask.** Does every button name the action and its object?

**Prompt.** Use verb-first labels: 'Delete project' / 'Keep project' instead of 'Yes' / 'No'; the primary button repeats the dialog's verb.

**Verify.** No button in the app reads OK, Submit, Yes or No.

**Adjacent.** One verb per action, microcopy.

**Na Forja.** Texto da interface; slop_check.

### One verb per action

**Meaning.** Each action has exactly one verb across the product; 'Remove', 'Delete' and 'Discard' are not synonyms.

**Ask.** Is the same action called by different verbs anywhere?

**Prompt.** One verb per action: build a verb glossary (Archive = reversible, Delete = permanent) and replace every synonym in UI, emails and docs.

**Verify.** Grep the strings for synonym pairs: each action maps to one verb.

**Adjacent.** Stable identity, verb-first labels.

**Na Forja.** Glossário de domínio; traducao_check.

## Julgamento de produto

### Time to value

**Meaning.** Time from first open to the first moment the product delivers its promise; shorter predicts retention better than more features.

**Ask.** How long from first open to the first real result, and what stands in the way?

**Prompt.** Cut time to value to under 60 s: skip signup until the first result, prefill with sample or imported data, and make the first screen the core action.

**Verify.** Fresh-install timing: first value moment under the target in 5 out of 5 runs.

**Adjacent.** Cold start, sensible defaults, empty state.

**Na Forja.** Brief §1; flows de onboarding.

### Pit of success

**Meaning.** Design so the easiest, default path is the correct one and doing the wrong thing takes effort.

**Ask.** If the user only follows defaults, do they end in a correct and safe state?

**Prompt.** Make it a pit of success: the default template is already valid, the most visible button is the safe choice, and unsafe options need an explicit toggle.

**Verify.** A new user following only defaults ends in a valid, safe configuration.

**Adjacent.** Sensible defaults, poka-yoke.

**Na Forja.** Leis; padrões de configuração.

### Sensible defaults

**Meaning.** Preselect the choice most users would make so most never touch the setting.

**Ask.** Which choice would most users make, and is it already selected?

**Prompt.** Ship sensible defaults: currency and timezone from the device, reminders on at 9:00, the most common plan preselected; every default is one tap to change.

**Verify.** Usage data or test: most users never change the default and the ones who do find it.

**Adjacent.** Pit of success, escape hatch.

**Na Forja.** Brief; telas de configuração.

### Escape hatch

**Meaning.** A deliberate way out of the abstraction for advanced cases (raw export, custom CSS, API), so the simple path doesn't trap anyone.

**Ask.** What does a power user do when the simple path is not enough?

**Prompt.** Provide an escape hatch: everything the UI does is also available via export and API; advanced users can override the template with raw markdown.

**Verify.** Pick 3 advanced requests from support: each is possible without a feature request.

**Adjacent.** Low floor high ceiling, progressive disclosure.

**Na Forja.** Roadmap; API.

### Low floor, high ceiling

**Meaning.** Easy for a beginner to start (low floor) while letting experts go far (high ceiling), without separate products.

**Ask.** Can a beginner start with zero setup while experts still go far?

**Prompt.** Low floor, high ceiling: first use needs zero configuration; power features live behind shortcuts and formulas, never in the first screen.

**Verify.** A first-timer finishes the core task unaided; an expert can do the 3 advanced scenarios.

**Adjacent.** Escape hatch, progressive disclosure.

**Na Forja.** Escopo e personas.

### Paper cuts

**Meaning.** Small, individually minor annoyances that together make a product feel careless.

**Ask.** Which small frictions appear in the core flows every day?

**Prompt.** Run a paper-cut pass: list every small friction in the 5 core flows, fix all under 1 hour each, and track the count to zero.

**Verify.** Paper-cut list with status; count trends down each release.

**Adjacent.** Friction log, complete state coverage.

**Na Forja.** Revisão §9; lista de ajustes.

### Friction log

**Meaning.** A step-by-step written account of using the product as a real user, noting every moment of confusion or delight, with severity.

**Ask.** Has someone used this end to end as a real user and written down each stumble?

**Prompt.** Write a friction log of signup to first value: each step with what I expected, what happened, and red/yellow/green severity; attach screenshots.

**Verify.** The log exists, every red item has an owner, and a rerun shows fewer reds.

**Adjacent.** Paper cuts, time to value.

**Na Forja.** Revisor cego §9; réplica de fluxos.

### Kano model

**Meaning.** Features fall into must-haves (absence angers, presence is invisible), performance (more is better) and delighters (unexpected joy) that decay into must-haves.

**Ask.** Is this a must-have, a performance axis or a delighter?

**Prompt.** Classify the backlog with the Kano model: ship every must-have first, invest in one performance axis, add at most one delighter per release.

**Verify.** Every backlog item has a Kano class and must-haves are all done before any delighter.

**Adjacent.** Time to value, peak-end rule.

**Na Forja.** Roadmap e cronograma.

### Peak-end rule

**Meaning.** People judge an experience mostly by its most intense moment and its ending, not by its average.

**Ask.** What is the best moment of this flow and how does it end?

**Prompt.** Design for peak-end: invest in the success moment (hitstop on completion) and the ending (a summary of what was achieved); don't spread polish evenly.

**Verify.** The flow has one designed peak and a designed end screen; both tested.

**Adjacent.** Hitstop, time to value.

**Na Forja.** Momentos de sucesso; fim de fluxo.

### Cold start

**Meaning.** The problem of a product that needs data, content or network effects to be useful, facing a new user who has none.

**Ask.** Is the product useful for someone with no data, content or contacts yet?

**Prompt.** Solve cold start: import from an existing source on day 1, show sample data clearly labeled, and give single-player value before any network effect.

**Verify.** A new account with no import still shows useful output in the first session.

**Adjacent.** Empty state, time to value.

**Na Forja.** Brief; onboarding.

### Job to be done

**Meaning.** The progress a person is trying to make in a situation; they hire a product for that job, and it competes with every other way of getting it done.

**Ask.** What progress is the person trying to make, and what else could they hire instead?

**Prompt.** Frame the feature as a job to be done: 'When an invoice is overdue, I want to nudge the client without sounding rude, so I get paid this week'; cut anything that doesn't serve that job.

**Verify.** Every screen in the flow maps to a step of the job; five target users describe the job in their own words the same way.

**Adjacent.** Time to value, Kano model.

**Na Forja.** Brief §1 (dor, ICP); skill produto.

### Dogfooding

**Meaning.** The team uses its own product for real work, so it feels the paper cuts before customers do.

**Ask.** Does the team use this for real work before customers do?

**Prompt.** Dogfood for two weeks before launch: the team runs its real workflow in the app, logs every friction in a shared friction log, and fixes all reds before release.

**Verify.** The friction log has entries from at least 3 people across 10 working days; every red item is closed or explicitly deferred.

**Adjacent.** Friction log, paper cuts.

**Na Forja.** Lançamento; revisor cego §9.

## Engenharia (prompts)

### Invariant

**Meaning.** A condition that must hold before and after every operation (balance never negative, an order has exactly one owner).

**Ask.** What must be true about this data before and after every operation?

**Prompt.** State the invariant: an invoice's total always equals the sum of its lines; enforce it in the domain constructor and a DB check, and test it after every mutation.

**Verify.** Property test runs random sequences of mutations and asserts the invariant after each.

**Adjacent.** Guard clause, property-based test, single source of truth.

**Na Forja.** Leis do produto (cada lei é um invariante).

### Tracer bullet

**Meaning.** A minimal end-to-end slice through every layer (UI, API, DB) that works for real, built first to get feedback, then expanded.

**Ask.** What is the thinnest slice that crosses every layer and works for real?

**Prompt.** Build a tracer bullet for export: one button, one hardcoded CSV column, real endpoint, real download; ship it to staging before adding formats or filters.

**Verify.** The slice runs end to end in staging; the PR touches every layer and nothing else.

**Adjacent.** Seam, feature flag.

**Na Forja.** Roadmap por fatias; cronograma.

### Deep module

**Meaning.** A module whose simple interface hides substantial complexity (Ousterhout); shallow modules expose as much as they hide.

**Ask.** Does the interface hide the complexity, or leak provider and implementation details to callers?

**Prompt.** Make payments a deep module: one function charge(order) hides provider choice, retries and currency; callers never see the provider SDK.

**Verify.** Count the public surface: fewer exported functions, callers don't import provider types.

**Adjacent.** Seam, single source of truth.

**Na Forja.** ARD; CLAUDE.md, arquitetura.

### Seam

**Meaning.** A place where you can change behavior without editing in that place (Feathers), usually an injected dependency or interface, used to test and to swap.

**Ask.** Where can behaviour be swapped for a test or another provider without editing the caller?

**Prompt.** Add a seam at the clock and the email sender: inject them as parameters so tests pass a fake clock and an in-memory outbox.

**Verify.** Tests run without network or real time; swapping the provider touches one file.

**Adjacent.** Deep module, golden test.

**Na Forja.** CLAUDE.md, Provar que funciona.

### Guard clause

**Meaning.** An early return at the top of a function that rejects invalid input, so the main path is flat and assumptions are explicit.

**Ask.** Which invalid inputs are handled deep in nested logic instead of rejected at the top?

**Prompt.** Use guard clauses: validate and return early for missing user, empty cart and closed store at the top; the happy path has no nesting.

**Verify.** Max nesting depth 2 in the function; each guard has a test.

**Adjacent.** Invariant, poka-yoke.

**Na Forja.** Código do build.

### Blast radius

**Meaning.** How much breaks, and for whom, if a change or failure goes wrong; design to keep it small.

**Ask.** If this change is wrong, who is affected and how fast can it be undone?

**Prompt.** Limit the blast radius: run the migration per tenant behind a flag, start with internal accounts, keep the old column for rollback, and cap writes per minute.

**Verify.** Document who is affected at each step and the rollback command; dry run on a copy.

**Adjacent.** Feature flag, canary release, fault isolation.

**Na Forja.** Lançamento e handoff.

### Golden test

**Meaning.** A test that compares output to a reviewed, stored 'golden' file; any diff must be reviewed and re-approved.

**Ask.** Which output is reviewed by a human and should not change silently?

**Prompt.** Add golden tests for invoice rendering: render 5 fixtures to PDF text and PNG, compare with approved files, and require review to update them.

**Verify.** Changing a margin fails the test with a visible diff.

**Adjacent.** Property-based test, seam.

**Na Forja.** Fixtures; tests/rodar.py.

### Single source of truth

**Meaning.** Each piece of data or rule is defined in exactly one place and everything else reads from it.

**Ask.** Where is this fact defined, and how many other places copy it?

**Prompt.** Make the price table the single source of truth: one prices.json generates the app constants, the site and the docs; no price literal elsewhere.

**Verify.** Grep for price literals outside the source: zero; changing the source updates all three.

**Adjacent.** Design tokens, invariant.

**Na Forja.** Leis e DESIGN.md (tokens).

### Property-based test

**Meaning.** Instead of example cases, state a property that must hold for all inputs and let a generator search for counterexamples.

**Ask.** Which rule must hold for every input, not just three examples?

**Prompt.** Write a property-based test for split: for any total and 1–20 people, the shares sum exactly to the total and differ by at most 1 cent (fast-check).

**Verify.** The generator runs 1,000 cases; a planted rounding bug is found and shrunk.

**Adjacent.** Invariant, golden test, vacuously true.

**Na Forja.** Leis → oráculo (TanStack Oracles).
