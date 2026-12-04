# UX — Accessibility and inclusion

Concepts for making interaction available across bodies, senses, devices, attention, and context.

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
