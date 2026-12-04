# Logic and measurement — Truth, evidence, and metrics

Concepts for whether a claim, test, metric, or experiment actually supports the conclusion drawn from it.

### Vacuously true

**Meaning.** A universal claim over zero cases is technically true but carries no evidence: “all tests passed” means little if no tests ran.

**Use.** Test output, migrations, validation, monitoring, audits, experiments, and “no errors found” claims.

**Ask.** How many cases actually ran, matched, or were eligible?

**Moves.** Report denominators, fail when empty execution is unexpected, distinguish skipped/not-run/passed, and require nonzero coverage for critical gates.

**Verify.** Inspect counts, scopes, filters, silent catches, empty fixtures, and whether the harness would fail if nothing executed.

**Adjacent.** Denominator blindness, false negative, measurement error, selection bias.

### Denominator blindness

**Meaning.** A numerator is interpreted without knowing the population it came from, making rates and outcomes misleading.

**Use.** Conversion, retention, incident metrics, test pass rates, fraud rates, performance sampling, and user research.

**Ask.** Out of how many eligible users, requests, sessions, or cases?

**Moves.** Always pair counts with eligible population, define inclusion/exclusion, segment carefully, and expose missing or filtered data.

**Verify.** Reconstruct the query or measurement pipeline and compare numerator/denominator definitions across time and cohorts.

**Adjacent.** Vacuously true, base rate fallacy, selection bias, measurement error.

### False positive

**Meaning.** A signal incorrectly claims that the condition is present.

**Use.** Alerts, tests, fraud detection, accessibility scanners, security scanning, experiments, and monitoring.

**Ask.** How often does this signal fire when nothing is actually wrong?

**Moves.** Measure precision, tune thresholds, add confirmatory checks, deduplicate symptoms, and evaluate alert cost in operator time.

**Verify.** Review labeled examples, compare signal with ground truth, and track actionability rather than only detection volume.

**Adjacent.** False negative, observer effect, base rate fallacy, measurement error.

### False negative

**Meaning.** A signal fails to detect a condition that is actually present.

**Use.** Monitoring blind spots, tests that cannot fail, security scans, accessibility checks, fraud detection, and validation.

**Ask.** What real failures would this measurement never observe?

**Moves.** Add negative control cases, test the detector, diversify instrumentation, combine signals, and audit what is outside its field of view.

**Verify.** Inject known failures and confirm they are detected; inspect untested paths, sampling exclusions, and silent success defaults.

**Adjacent.** False positive, vacuously true, measurement error, observer effect.

### Base rate fallacy

**Meaning.** Interpretation ignores how common or rare a condition is in the underlying population, making even accurate tests misleading.

**Use.** Fraud, security alerts, medical-style classification, anomaly detection, experimentation, and quality signals.

**Ask.** Before interpreting this positive or negative signal, how rare is the real condition?

**Moves.** Compute positive predictive value and negative predictive value with realistic prevalence, not only sensitivity/specificity.

**Verify.** Evaluate detector performance on representative traffic and report confusion matrices or calibrated probabilities.

**Adjacent.** False positive, denominator blindness, selection bias, measurement error.

### Survivorship bias

**Meaning.** Analysis focuses on the examples that survived a process and misses those that disappeared.

**Use.** Retention, customer feedback, successful projects, performance traces, user reviews, and incident analysis.

**Ask.** Who or what is missing because it churned, crashed, was filtered out, or never reached the measurement point?

**Moves.** Instrument the full funnel, preserve dropout data, compare cohorts, and seek disconfirming or absent cases.

**Verify.** Trace from initial population through every filter and loss point before interpreting outcomes.

**Adjacent.** Selection bias, denominator blindness, observer effect, Simpson's paradox.

### Selection bias

**Meaning.** The observed sample differs systematically from the population the conclusion is applied to.

**Use.** User research, surveys, beta groups, telemetry, experiments, reviews, and performance measurement.

**Ask.** How did these observations come to be in the sample?

**Moves.** Define target population, sample deliberately, weight or stratify where appropriate, and separate exploratory evidence from representative evidence.

**Verify.** Compare sample composition with the population and inspect self-selection, platform, geography, device, timing, and eligibility effects.

**Adjacent.** Survivorship bias, denominator blindness, observer effect, correlation versus causation.

### Goodhart's law

**Meaning.** When a measure becomes a target, people optimize the measure in ways that can destroy its usefulness as a measure.

**Use.** KPIs, developer productivity, test coverage, SEO, engagement, support metrics, performance budgets, and incentives.

**Ask.** What behavior would maximize this number without improving the real outcome?

**Moves.** Use paired guardrail metrics, qualitative review, rotating or composite measures, and incentives tied to outcomes rather than a single proxy.

**Verify.** Look for gaming patterns, threshold clustering, metric/outcome divergence, and harm to unmeasured qualities.

**Adjacent.** Observer effect, measurement error, denominator blindness.

### Observer effect

**Meaning.** Observing or measuring a system changes the behavior being measured.

**Use.** Performance profiling, user research, experiments, logging overhead, security monitoring, and team metrics.

**Ask.** Does the act of measurement alter latency, behavior, honesty, or the population observed?

**Moves.** Minimize instrumentation cost, compare passive and active measurement, measure measurement overhead, and interpret awareness effects explicitly.

**Verify.** Toggle instrumentation, vary observation intensity, and compare measured with less-intrusive ground truth.

**Adjacent.** Goodhart's law, measurement error, selection bias.

### Correlation versus causation

**Meaning.** Two variables moving together does not by itself establish that one caused the other.

**Use.** Product analytics, SEO, experiments, incident analysis, performance attribution, and growth decisions.

**Ask.** What alternative explanation, confounder, reverse causality, or shared cause could produce the same pattern?

**Moves.** Prefer controlled experiments where feasible, use causal reasoning explicitly, isolate confounders, and label observational claims appropriately.

**Verify.** Test whether changing the proposed cause actually changes the outcome under controlled conditions.

**Adjacent.** Simpson's paradox, selection bias, measurement error, base rate fallacy.
