# Product and evolution — Contracts and change

Concepts for evolving software without breaking users, integrators, data, or trust.

### Hyrum's law

**Meaning.** With enough users, every observable behavior of a system may be depended on, whether or not it was part of the intended contract.

**Use.** APIs, UI automation, data exports, error messages, ordering, timing, HTML structure, and undocumented behavior.

**Ask.** Which behaviors are we accidentally promising because users can observe them?

**Moves.** Define explicit contracts, hide or randomize noncontractual details where appropriate, document stability guarantees, and treat breaking observable behavior carefully.

**Verify.** Search integrations and support history for dependence on implementation details before changing them.

**Adjacent.** API contract, backward compatibility, Postel's law, semantic versioning.

### Postel's law

**Meaning.** The traditional robustness principle: be conservative in what you send and liberal in what you accept. It is useful but dangerous when tolerance hides ambiguity or abuse.

**Use.** APIs, parsers, forms, protocols, data ingestion, integrations, and backward compatibility.

**Ask.** Which inputs can safely be normalized, and where does tolerance create security, correctness, or compatibility debt?

**Moves.** Accept benign variation, emit strict standards, validate semantic meaning, document tolerated forms, and reject ambiguous or dangerous input.

**Verify.** Test malformed input, version skew, security edge cases, and whether permissive parsing becomes an accidental contract.

**Adjacent.** Forgiving format, tolerant reader, Hyrum's law, API contract.

### API contract

**Meaning.** The explicit agreement about inputs, outputs, semantics, errors, ordering, versioning, and stability that consumers may rely on.

**Use.** Public/private APIs, webhooks, SDKs, events, internal service boundaries, and integration design.

**Ask.** What exactly can consumers depend on, and what is explicitly unstable or private?

**Moves.** Document semantics not just shapes, version breaking changes, specify error behavior, preserve compatibility where promised, and test contract compliance.

**Verify.** Contract-test representative consumers, version-skew scenarios, missing/extra fields, retry behavior, and failure modes.

**Adjacent.** Hyrum's law, backward compatibility, semantic versioning, tolerant reader.

### Backward compatibility

**Meaning.** New versions continue to work correctly with clients, data, or integrations built for older versions.

**Use.** APIs, file formats, databases, SDKs, plugins, migrations, protocols, and long-lived user content.

**Ask.** Will an older client, existing document, or deployed integration still function after this change?

**Moves.** Add rather than remove where possible, use versioned schemas, tolerate unknown fields, preserve defaults, and plan migrations with rollback in mind.

**Verify.** Test old clients/new server, new clients/old server, old data/new code, and rollback halfway through migration.

**Adjacent.** Forward compatibility, API contract, expansion and contraction migration, deprecation.

### Forward compatibility

**Meaning.** Older versions can tolerate or interoperate with data or messages produced by newer versions.

**Use.** Rolling deploys, mobile releases, file formats, protocols, event schemas, and mixed-version fleets.

**Ask.** What happens when an old version sees a field, enum, value, or message it does not understand?

**Moves.** Use extensible formats, tolerate unknown fields, avoid enum assumptions, version messages, and design safe degradation.

**Verify.** Test mixed-version deployments and rollbacks, especially where mobile clients update slowly.

**Adjacent.** Backward compatibility, tolerant reader, progressive rollout, Postel's law.

### Feature flag

**Meaning.** A runtime control that enables, disables, or varies behavior independently of deployment.

**Use.** Progressive rollout, experimentation, kill switches, permissioning, unfinished features, migrations, and operational control.

**Ask.** Can this behavior be turned off quickly without a deploy, and who is actually exposed?

**Moves.** Keep flags small and observable, default safely, expose targeting clearly, remove stale flags, and test both states plus transition behavior.

**Verify.** Test flag on/off, partial rollout, cache delay, rollback, expired flags, and mixed-version behavior.

**Adjacent.** Canary release, progressive rollout, dark launch, backward compatibility.

### Canary release

**Meaning.** A change is exposed to a small portion of traffic or users first so problems can be detected before broad rollout.

**Use.** Deployments, migrations, APIs, infrastructure changes, algorithms, pricing, and high-risk UI changes.

**Ask.** What evidence would cause us to stop, and how quickly can exposure be reversed?

**Moves.** Choose meaningful cohorts, monitor leading indicators and guardrails, automate rollback where safe, and compare like-for-like baselines.

**Verify.** Exercise rollback before rollout, confirm cohort isolation, and test measurement blindness or delayed detection.

**Adjacent.** Progressive rollout, feature flag, false negative, observer effect.

### Progressive rollout

**Meaning.** Exposure expands in controlled stages rather than switching everyone at once.

**Use.** Product changes, infrastructure migrations, experiments, permissions, regional deployment, and irreversible operations.

**Ask.** What is the safest sequence of exposure, and what must be true before advancing?

**Moves.** Start internal/low-risk, increase cohorts deliberately, separate rollout from deploy, monitor guardrails, and define pause/rollback criteria.

**Verify.** Test each stage transition, mixed states, user reassignment, cache lag, and rollback from every stage.

**Adjacent.** Canary release, feature flag, dark launch, backward compatibility.

### Deprecation

**Meaning.** A managed process for warning consumers that a capability will be removed while giving them a practical migration path.

**Use.** APIs, SDKs, product features, file formats, integrations, configuration, and internal platforms.

**Ask.** Who depends on this, how will they know, what do they do instead, and when is removal justified?

**Moves.** Provide clear timelines and alternatives, measure usage, warn in-band and out-of-band, support migration, and remove only after obligations are met.

**Verify.** Search consumers, test warning behavior, measure remaining use, and rehearse removal behind a flag or staged rollout.

**Adjacent.** API contract, backward compatibility, Hyrum's law, expansion and contraction migration.

### Kill switch

**Meaning.** A remote or operational control can disable a feature, integration, or behavior quickly without deploying new code.

**Use.** Risky launches, third-party dependencies, experimental features, abuse response, performance incidents, legal compliance, and irreversible operations.

**Ask.** If this feature causes harm in production, how quickly can it be turned off, by whom, and what do users experience afterward?

**Moves.** Build server-controlled flags, separate enablement from deployment, define safe fallback behavior, restrict and audit activation, and test the off path before launch.

**Verify.** Exercise the kill switch in staging and incident drills; measure time to disable, propagation delay, cached behavior, and user-facing degradation.

**Adjacent.** Feature flag, progressive rollout, graceful degradation, rollback.
