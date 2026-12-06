# Logic and measurement — Verification and quality

Concepts for proving that behavior, visuals, performance, and player experience still match intent after change.

### Invariants

**Meaning.** Conditions that must remain true before, during, or after valid operations, even when intermediate implementation steps are complex.

**Use.** Physics state, inventories, health/resources, world streaming, network replication, save games, economy integrity, and test design.

**Ask.** What must never become untrue, and where is that assumption currently checked rather than merely believed?

**Moves.** State invariants explicitly, assert them at boundaries, repair or reject invalid transitions, and include invariant checks in tests and diagnostics.

**Verify.** Fuzz state transitions, inspect save/load and crash-recovery paths, and test violations for safe failure rather than corruption.

**Adjacent.** Atomicity, correctness, property-based testing, defensive design.

### Fuzzing

**Meaning.** Automated testing feeds random, malformed, or unexpected inputs into a system to find crashes, assertion failures, hangs, and invalid states.

**Use.** Save parsing, replays, network packets, mod content, procedural generation, input systems, serialization, and game logic robustness.

**Ask.** What happens when inputs are corrupt, truncated, duplicated, reordered, extreme, or malicious rather than merely unusual?

**Moves.** Fuzz parsers and state machines, use coverage guidance where available, minimize reproducing cases, and run long enough to explore rare paths.

**Verify.** Track crashes, invariant violations, memory errors, timeouts, and whether found cases become regression tests.

**Adjacent.** Property-based testing, regression gates, cheat resistance, robustness.

### Property-based testing

**Meaning.** Tests define properties that should hold for many generated inputs rather than checking only hand-picked examples.

**Use.** Inventory rules, damage calculation, procedural generation, serialization round trips, pathfinding, economy conservation, networking, and simulation invariants.

**Ask.** What should always be true regardless of the specific input sequence?

**Moves.** Generate inputs and actions, shrink failing cases, encode invariants as properties, and combine with deterministic seeds for reproducibility.

**Verify.** Run many seeds in CI, inspect counterexample quality, and ensure failures identify the invariant rather than only crashing incidentally.

**Adjacent.** Invariants, fuzzing, golden tests, regression gates.

### Golden / snapshot tests

**Meaning.** A test compares current output with an approved reference output, exposing unexpected change in rendering, animation, procedural generation, serialization, or simulation.

**Use.** Visual regression, deterministic replay, generated worlds, UI layout, asset processing, balance snapshots, and migration validation.

**Ask.** Which outputs are stable enough to approve once and diff meaningfully when they change?

**Moves.** Control randomness and environment, keep snapshots small/reviewable, define tolerance for noise or platform variation, and make updates intentional.

**Verify.** Run across supported configurations; inspect diff clarity, false-positive rate, review workflow, and whether important behavior is actually covered.

**Adjacent.** Visual regression testing, determinism, regression gates, reference matching.

### Visual regression testing

**Meaning.** Automated comparisons detect unintended visual differences in rendered output across changes, browsers, devices, or configurations.

**Use.** UI components, game HUDs, shaders, lighting, animation, responsive layouts, typography, and asset pipelines.

**Ask.** Which visual properties must remain stable, and what tolerance separates meaningful regressions from harmless noise?

**Moves.** Capture controlled screenshots or frames, stabilize clocks and randomness, use perceptual or region-aware diffs, and make baseline updates an explicit review act.

**Verify.** Inspect false-positive rates across anti-aliasing, GPU, font, and platform variation; confirm real regressions produce actionable diffs.

**Adjacent.** Golden / snapshot tests, regression gates, A/B captures, reference matching (photo targets).

### Regression gates

**Meaning.** Automated checks block a change when important behavior, performance, or visual quality regresses beyond an agreed threshold.

**Use.** CI pipelines, rendering engines, gameplay simulation, performance budgets, memory use, load times, and release qualification.

**Ask.** Which regressions are important enough to stop integration, and which measurements are too flaky to enforce fairly?

**Moves.** Choose stable high-signal checks, calibrate thresholds from baseline variance, quarantine deliberately rather than silently ignoring failure, and require human review for intentional changes.

**Verify.** Measure false-positive and false-negative rates, time to diagnose failures, and whether gates catch real regressions before release.

**Adjacent.** Golden tests, visual regression testing, performance budgets, telemetry.

### Bisecting regressions

**Meaning.** A binary search over change history identifies the first commit, asset, configuration, or data migration that introduced a regression.

**Use.** Broken rendering, performance drops, gameplay changes, flaky tests, crashes, and regressions noticed long after introduction.

**Ask.** What is the smallest reproducible case, and can the system automatically decide whether each candidate revision is good or bad?

**Moves.** Preserve reproducible test commands, automate build/run checks where possible, bisect one variable at a time, and inspect the first bad change rather than guessing.

**Verify.** Confirm the identified change actually toggles the symptom when reverted or re-applied; record the reproducing case as a regression test.

**Adjacent.** Regression gates, crash reporting, golden / snapshot tests, determinism.

### Crash reporting

**Meaning.** Crashes and fatal errors are captured with enough context to reproduce, prioritize, and fix them without exposing unnecessary user data.

**Use.** Client applications, games, mobile apps, servers, plugins, beta programs, and release quality monitoring.

**Ask.** Can the team tell what crashed, how often, on which build and hardware, and what the user was doing immediately beforehand?

**Moves.** Capture symbols, stack traces, build identifiers, device context, breadcrumbs, and privacy-aware repro metadata; group duplicates and alert on regressions.

**Verify.** Trigger representative crashes in debug and release builds; inspect symbolication, grouping quality, upload latency, and personally identifiable information.

**Adjacent.** Telemetry / heatmaps, regression gates, bisecting regressions, liveness.

### Telemetry / heatmaps

**Meaning.** Instrumented events reveal where users go, struggle, die, abandon, click, or spend time; heatmaps aggregate that behavior spatially or across flows.

**Use.** Level design, onboarding, UX flows, performance analysis, balancing, feature adoption, and live operations.

**Ask.** Which decision would this measurement change, and what privacy or sampling constraints apply?

**Moves.** Define questions before events, capture coarse context rather than raw surveillance, validate event accuracy, segment carefully, and visualize repeated behavior rather than anecdotes.

**Verify.** Compare telemetry with direct observation or playtests, inspect missing-event bias, and confirm dashboards match known scripted scenarios.

**Adjacent.** Playtesting, crash reporting, observer effect, Goodhart's law.

### Playtesting

**Meaning.** Real people attempt realistic goals while designers observe what they understand, miss, enjoy, fear, or exploit.

**Use.** Game feel, onboarding, UX comprehension, difficulty tuning, accessibility, narrative pacing, and discovering emergent exploits.

**Ask.** What do players do when nobody explains the intended answer or rescues them from confusion?

**Moves.** Recruit appropriate players, define tasks without leading, observe silently, probe expectations afterward, and repeat after targeted changes rather than treating one session as truth.

**Verify.** Track where multiple players hesitate, misread, fail, or improvise; separate usability evidence from individual taste.

**Adjacent.** Blind review, telemetry / heatmaps, first-time user experience, flow.

### A/B captures

**Meaning.** Paired screenshots, videos, traces, or inputs are captured under two versions so differences can be compared directly.

**Use.** Visual tuning, performance optimization, animation timing, layout changes, rendering features, localization, and gameplay feel review.

**Ask.** Are both captures taken under the same state, timing, camera, input sequence, hardware, and environment?

**Moves.** Control variables, synchronize capture points, label versions, include failure cases, and inspect differences side by side or overlaid.

**Verify.** Confirm that the only intentional variable differs; use repeatable captures that another reviewer can regenerate.

**Adjacent.** Visual regression testing, golden / snapshot tests, reference matching (photo targets), look development.

### Blind review

**Meaning.** Reviewers evaluate work without knowing the author, intended cleverness, or sometimes which version is which, reducing explanation bias.

**Use.** Visual quality review, gameplay feel comparison, writing review, hiring work samples, design critique, and subjective tradeoff decisions.

**Ask.** Does the work communicate its quality and intent without the creator narrating what reviewers are supposed to notice?

**Moves.** Hide authorship and labels where feasible, randomize version order, collect independent impressions before discussion, and record concrete observations rather than votes alone.

**Verify.** Compare blind comments with revealed-context comments; look for disagreements caused by reputation, effort, or explanation rather than observable behavior.

**Adjacent.** Playtesting, A/B captures, observer effect, reference matching (photo targets).

### Reference matching (photo targets)

**Meaning.** Real-world or target references define concrete visual goals for lighting, material, scale, motion, color, or composition.

**Use.** Look development, environment art, material authoring, lighting validation, animation reference, and photorealistic rendering.

**Ask.** What observable target are we matching, and which properties matter most rather than copying superficial similarity?

**Moves.** Capture references with known exposure, lens, scale, lighting, and color conditions; compare in controlled scenes and document intentional deviations.

**Verify.** Use side-by-side or alternating comparisons under matched conditions; measure whether viewers can identify the intended reference qualities.

**Adjacent.** Look development, A/B captures, visual regression testing, golden / snapshot tests.

### Look development

**Meaning.** Iterative exploration establishes the intended visual character of materials, lighting, camera, color, atmosphere, and rendering features before mass production.

**Use.** Games, film-like rendering, product visualization, environment art, UI art direction, and engine feature validation.

**Ask.** What visual promise should the finished experience keep, and under what lighting and motion conditions must it still hold?

**Moves.** Build representative test scenes, compare against reference, tune through motion and interaction, document constraints, and validate across target hardware.

**Verify.** Review approved look targets against production scenes, worst-case lighting, motion, compression, and performance settings.

**Adjacent.** Reference matching (photo targets), A/B captures, visual hierarchy, frame budget.

