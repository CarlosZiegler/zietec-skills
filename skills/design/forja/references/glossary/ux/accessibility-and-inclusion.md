# UX — Accessibility and inclusion

Concepts for making interaction available across bodies, senses, devices, attention, and context. Accessibility here includes remapping, subtitles, color-blind modes through color independence, and motion comfort through reduced motion rather than treating inclusion as a separate feature layer.

### Accessible name

**Meaning.** The programmatically exposed name by which assistive technology identifies a control or object.

**Use.** Icon buttons, links, form fields, menus, dialogs, custom controls, images, and repeated controls.

**Ask.** Can a screen-reader user tell what this control does and which object it affects?

**Moves.** Use visible labels where possible, native elements, concise `aria-label` only when needed, and names that include object/context for repeated actions.

**Verify.** Inspect the accessibility tree and test with a real screen reader; identical labels like “Edit” on ten rows are not enough.

**Adjacent.** Screen reader semantics, keyboard operability, information scent.

### Keyboard operability

**Meaning.** Every interactive capability must be reachable and usable without a pointer.

**Use.** Menus, dialogs, drag-and-drop, editors, tables, custom widgets, and hidden gestures.

**Ask.** Can a keyboard-only user discover, reach, operate, escape, and reverse every action?

**Moves.** Use native controls, logical tab order, visible focus, keyboard shortcuts with alternatives, roving tabindex where appropriate, and non-drag alternatives.

**Verify.** Unplug or ignore the pointer and complete the whole task with Tab, arrows, Enter, Space, and Escape as appropriate.

**Adjacent.** Focus visibility, accessible name, drag alternative, reduced motion.

### Focus visibility

**Meaning.** The currently focused interactive element is visually obvious enough for keyboard users to track their location.

**Use.** All interactive interfaces, especially dark themes, dense layouts, custom components, and focus trapping.

**Ask.** Can the user immediately see where focus is against every background and state?

**Moves.** Preserve or design strong focus rings, avoid removing outlines without replacement, account for contrast and adjacent colors, and test forced-colors modes.

**Verify.** Tab through every flow in all themes and zoom levels; focus must never be hidden behind sticky or layered UI.

**Adjacent.** Keyboard operability, color contrast, layout stability.

### Reduced motion

**Meaning.** A user preference indicating that nonessential motion should be minimized because of comfort, attention, or vestibular sensitivity.

**Use.** Animation, transitions, parallax, autoplay, shimmer, scroll effects, and large moving surfaces.

**Ask.** Does meaning depend on motion, and does the interface remain fully understandable when motion is reduced?

**Moves.** Respect `prefers-reduced-motion`, shorten or remove nonessential movement, avoid parallax and large translation, and preserve state changes through static cues.

**Verify.** Enable reduced motion and compare task completion, state clarity, and visual comfort.

**Adjacent.** Vestibular safety, hitstop, shimmer, animation-induced layout shift.

### Color independence

**Meaning.** Meaning is not carried by color alone; another cue remains available when color is absent or misperceived.

**Use.** Status, errors, charts, diffs, required fields, severity, selection, and destructive actions.

**Ask.** If color is removed, blurred, or misperceived, does the meaning survive?

**Moves.** Pair color with text, icons, shape, position, pattern, or labels; do not rely on hue-only legends or red/green distinctions.

**Verify.** Test grayscale, color-vision simulations, forced colors, print, and low-quality displays.

**Adjacent.** Color contrast, accessible name, error identification.

### Hit target size

**Meaning.** The interactive area must be large enough and separated enough for reliable physical activation.

**Use.** Touch interfaces, dense tables, icon buttons, nested controls, mobile navigation, and destructive actions.

**Ask.** Can users hit the intended target without precision perfect motor control?

**Moves.** Use platform-appropriate minimums, expand hit area beyond the visual glyph, separate adjacent targets, and avoid nested conflicting hit areas.

**Verify.** Test touch, pointer, zoom, tremor, one-handed use, and accidental activation rates.

**Adjacent.** Fitts's law, destructive action protection, keyboard operability.

### Zoom and reflow

**Meaning.** Content must remain usable when text or the viewport is enlarged, without requiring two-dimensional scrolling or losing functionality.

**Use.** Text-heavy interfaces, forms, tables, navigation, dashboards, and mobile/desktop responsive design.

**Ask.** At high zoom or narrow width, does content reflow into a coherent single-column reading path?

**Moves.** Avoid fixed heights, clipping, absolute positioning, and horizontal-only layouts; use wrapping, logical spacing, and container-aware adaptation.

**Verify.** Test 200% and 400% zoom, text-only zoom, narrow widths, long translations, and browser font-size settings.

**Adjacent.** Content hierarchy, progressive disclosure, cognitive accessibility.

### Focus states / controller navigation

**Meaning.** The current interaction target is always visible and reachable through keyboard, gamepad, switch control, or other non-pointer input.

**Use.** Menus, dialogs, complex widgets, game HUDs, TV interfaces, forms, and any input mode without direct pointing.

**Ask.** Can users tell where focus is, predict where it moves next, and escape every region without using a pointer?

**Moves.** Maintain a visible focus ring or highlight, implement logical directional navigation, manage focus on dialogs and removals, avoid traps, and support controller-friendly spatial movement.

**Verify.** Navigate complete flows using only keyboard and only controller; inspect focus after modal close, deletion, loading, errors, and route changes.

**Adjacent.** Focus visibility, keyboard operability, input remapping, hit target size.

### Readable text at distance (legibility)

**Meaning.** Text remains legible at the actual viewing distance, size, contrast, and motion conditions rather than only on a designer's close-up monitor.

**Use.** Game HUDs, television interfaces, subtitles, dashboards, presentations, signage, accessibility, and small-screen adaptation.

**Ask.** Can users read essential text from the intended couch, desk, handheld, or motion context without leaning in or stopping play?

**Moves.** Increase size and weight for distance, use high-contrast backing, limit line length, avoid thin strokes, separate critical text from decoration, and scale with resolution rather than pixels alone.

**Verify.** Test at physical distance on target displays, under glare and motion, with minimum font sizes and users who have low vision.

**Adjacent.** Color independence, zoom and reflow, safe area / overscan, subtitles and captions.

### Input remapping

**Meaning.** Users can reassign controls to match their bodies, devices, preferences, and muscle memory rather than being forced into one fixed mapping.

**Use.** Games, creative tools, accessibility, keyboard shortcuts, controllers, assistive devices, and applications with frequent repeated actions.

**Ask.** Can a user move important actions away from painful, unreachable, or conflicting inputs without losing critical functionality?

**Moves.** Allow remapping across devices, show conflicts clearly, provide reset and profiles, preserve discoverability of current bindings, and avoid hard-coding hidden input assumptions.

**Verify.** Test complete workflows after remapping, including tutorials, prompts, chorded inputs, simultaneous inputs, device switching, and profile persistence.

**Adjacent.** Keyboard operability, focus states and controller navigation, input dead zones / response curves, poka-yoke.

### Subtitles and captions

**Meaning.** Spoken dialogue and important audio information are represented as timed text; captions also carry non-speech sound meaning.

**Use.** Games, video, voice interfaces, tutorials, livestreams, noisy environments, hearing accessibility, and language comprehension.

**Ask.** Can a user understand essential dialogue, speaker identity, timing, and meaningful sound cues without hearing the audio?

**Moves.** Provide accurate synchronized captions, distinguish speakers, include relevant sound effects, control size/contrast/background, and avoid covering critical visuals.

**Verify.** Test with sound off, long lines, overlapping speakers, fast dialogue, small screens, bright scenes, and user-configured caption sizes.

**Adjacent.** Readable text at distance, color independence, localization, safe area / overscan.
