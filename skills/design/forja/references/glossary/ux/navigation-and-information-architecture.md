# UX — Navigation and information architecture

Concepts for whether people can find, understand, and move toward what they need.

### Information scent

**Meaning.** How strongly a label, link, or snippet signals that it leads toward the user's goal.

**Use.** Navigation labels, cards, search results, documentation, settings, empty states, and calls to action.

**Ask.** From the user's goal, does this label smell like the destination or like organizational jargon?

**Moves.** Use the user's words, name outcomes and objects, prefer specific labels over vague categories, and make snippets answer “what will I get?”

**Verify.** Test label-only navigation prediction before users click. Measure wrong turns, backtracking, search refinement, and abandonment.

**Adjacent.** Mental model, recognition over recall, search snippet, wayfinding.

### Progressive disclosure

**Meaning.** Complexity is revealed in stages: the common path first, advanced detail only when requested or needed.

**Use.** Forms, settings, filters, dashboards, onboarding, expert tools, documentation, and feature-rich interfaces.

**Ask.** Which options are needed by most users now, and which only by a minority or later step?

**Moves.** Put essentials in the default path, provide a visible disclosure cue, preserve advanced state, and never hide required actions without signaling them.

**Verify.** Test both novice completion and expert reachability. Hidden content without a cue is effectively absent.

**Adjacent.** Cognitive load, Hick's law, signifier, hidden-content cue.

### Wayfinding

**Meaning.** The interface's ability to help users know where they are, where they can go, and how to return.

**Use.** Multi-page apps, documentation, onboarding, checkout, dashboards, and deep hierarchies.

**Ask.** Can users orient themselves after landing deep inside the product without starting from the home page?

**Moves.** Use stable navigation, descriptive headings, breadcrumbs where hierarchy matters, current-state indicators, deep links, and consistent spatial structure.

**Verify.** Start users at deep links and ask them to describe location, parent scope, and available next steps.

**Adjacent.** Orientation cue, breadcrumbs, spatial consistency, information scent.

### Breadcrumbs

**Meaning.** A compact trail of hierarchical context that shows where the current page sits and allows upward navigation.

**Use.** Deep documentation, catalogs, settings, admin tools, file-like hierarchies, and multi-level resources.

**Ask.** Is hierarchy real and useful enough that users need to move upward, or would breadcrumbs merely duplicate navigation?

**Moves.** Show meaningful ancestors, truncate carefully, keep the current page non-clickable, and preserve labels users recognize.

**Verify.** Test at narrow widths, deep nesting, localization, and keyboard/screen-reader use.

**Adjacent.** Wayfinding, content hierarchy, deep linking, orientation cue.

### Content hierarchy

**Meaning.** The ordering and emphasis of information according to importance, sequence, and relationships rather than visual noise.

**Use.** Landing pages, dashboards, settings, forms, articles, error states, and data-dense screens.

**Ask.** Does the first thing users see answer the first question they actually have?

**Moves.** Put primary outcomes before secondary detail, group related information, use headings that name content, and make the next action visually unambiguous.

**Verify.** Scan tests, squint tests, and user recall should confirm the intended order; validate at mobile and zoomed widths.

**Adjacent.** Progressive disclosure, wayfinding, typography hierarchy, cognitive load.

### Deep linking

**Meaning.** A URL or route can represent a specific object, state, or location so users can share, return, or recover context.

**Use.** Detail pages, filtered views, tabs, onboarding states, search results, collaboration, and support.

**Ask.** If the user copies the current link, does another person — or the same user later — land in the same meaningful place?

**Moves.** Encode durable object identity and meaningful state in routes, avoid ephemeral client-only state for shareable views, and handle missing permissions gracefully.

**Verify.** Test refresh, back/forward, sharing, logged-out access, deleted objects, and permission differences.

**Adjacent.** Wayfinding, state restoration, orientation cue, graceful degradation.

### Keyboard-first interface

**Meaning.** An interface designed so primary work can be done efficiently from the keyboard rather than treating keyboard access as a secondary accessibility patch.

**Use.** Power-user tools, command-driven workflows, dense tables, editors, admin systems, and any product where speed matters.

**Ask.** Can a user discover, navigate, act, and recover without reaching for a pointer or memorizing hidden conventions?

**Moves.** Provide visible focus, predictable tab order, shortcuts for repeated actions, command search, contextual shortcut help, and non-modal escape paths.

**Verify.** Complete core tasks keyboard-only and measure time, errors, and discovery; include users who rely on keyboards as well as power users.

**Adjacent.** Keyboard operability, command palette, recognition over recall, low floor high ceiling.


### Command palette

**Meaning.** A searchable command surface that lets users invoke actions, navigate, and inspect context without hunting through menus. It compresses a large capability set behind a lightweight entry point.

**Use.** Complex applications, editors, dashboards, admin tools, and products with many infrequently used actions.

**Ask.** Can users find the action they mean even when they do not know where it lives or exactly what it is called?

**Moves.** Index commands, entities, and navigation targets; rank by context and recency; support aliases, keyboard navigation, previews, and clear destructive-action labeling.

**Verify.** Measure command discovery and time-to-action for new and experienced users; test misspellings, synonyms, empty results, and dangerous commands.

**Adjacent.** Keyboard-first interface, recognition over recall, progressive disclosure, escape hatch.

