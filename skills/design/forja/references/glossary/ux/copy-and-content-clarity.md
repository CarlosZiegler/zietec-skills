# UX — Copy and content clarity

Concepts for interface language, action labels, information ordering, and letting design carry meaning.

### Microcopy

**Meaning.** The short interface text that explains state, action, constraint, or consequence at the exact moment a user needs it. Small words often determine whether a flow feels clear or risky.

**Use.** Buttons, forms, errors, empty states, permissions, confirmations, onboarding, and destructive or irreversible moments.

**Ask.** What does the user need to know right here that the interface otherwise leaves ambiguous?

**Moves.** Write concise context-specific copy, state consequences before commitment, avoid blame, use concrete nouns and verbs, and localize intentionally.

**Verify.** Test comprehension in realistic flows; inspect support tickets, hesitation, misclicks, and error recovery caused by ambiguous wording.

**Adjacent.** Verb-first labels, front-loading, empty state, error prevention and recovery.

### Verb-first labels

**Meaning.** Action labels that begin with the operation the user is taking, such as “Create invoice” rather than a vague noun or generic “Submit.”

**Use.** Buttons, menu items, commands, links, empty-state actions, and confirmation dialogs.

**Ask.** Can the user predict what will happen from the first word of the label?

**Moves.** Use a concrete verb plus object when needed, avoid duplicate generic actions, match the label to the outcome, and keep destructive verbs explicit.

**Verify.** Run first-click and label-comprehension tests; compare task completion and accidental-action rates.

**Adjacent.** One verb per action, microcopy, affordance, information scent.

### One verb per action

**Meaning.** A control should represent one clear operation. Labels that bundle multiple verbs or ambiguous outcomes force users to guess what will happen.

**Use.** Forms, bulk operations, dialogs, command palettes, onboarding, import/export, and settings.

**Ask.** Does this control do one thing, or does it silently combine save, publish, notify, close, and irreversible side effects?

**Moves.** Split compound actions, expose side effects explicitly, sequence dependent steps, and name the primary consequence rather than the implementation mechanism.

**Verify.** Ask users to predict outcomes before clicking; audit logs and user reports for surprise side effects.

**Adjacent.** Verb-first labels, microcopy, undo over confirm, escape hatch.

### Let the layout explain

**Meaning.** Use spatial structure, grouping, order, alignment, and proximity to communicate relationships instead of adding explanatory text for everything.

**Use.** Forms, dashboards, comparison screens, settings, onboarding, permissions, and complex workflows.

**Ask.** Which relationship is currently explained in words that grouping, ordering, or visual hierarchy could make self-evident?

**Moves.** Group related fields, place consequences near causes, align comparable values, order content by task flow, and use headings only where structure is insufficient.

**Verify.** Remove explanatory copy in a test version and see whether users still infer relationships correctly; inspect scan paths and completion time.

**Adjacent.** Visual hierarchy, information density, progressive disclosure, microcopy.

### Front-loading

**Meaning.** Putting the most important information at the beginning of a label, sentence, heading, or list item so users can scan and decide before reading everything.

**Use.** Navigation labels, notifications, error messages, search results, tables, truncated text, accessibility output, and mobile layouts.

**Ask.** If the text is truncated or only the first few words are read, does the user still get the essential distinction?

**Moves.** Lead with the object, outcome, severity, or differentiating detail; move filler and repeated context later; write for scanning and screen-reader order.

**Verify.** Test truncated widths and screen-reader output; measure scanning speed and mistaken selection among similar items.

**Adjacent.** Microcopy, information scent, visual hierarchy, progressive disclosure.

### Localization

**Meaning.** Copy, formatting, layout, imagery, and interaction details are adapted for a language and locale rather than merely translated word for word.

**Use.** International products, pluralization, dates, currency, input methods, names, reading order, legal copy, and content expansion or contraction.

**Ask.** Does the design still make sense when strings double in length, plural rules change, or the reading direction reverses?

**Moves.** Externalize strings, use locale-aware formatting, avoid concatenated sentences, support pseudolocalization, plan flexible layout, and review meaning with native speakers.

**Verify.** Test long and short locales, right-to-left layouts, plural/cardinal edge cases, mixed-direction text, truncation, and locale-specific formats.

**Adjacent.** Microcopy, front-loading, readable text at distance, accessibility.
