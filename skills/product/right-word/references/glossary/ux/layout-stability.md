# UX — Layout stability

Concepts for keeping the user's visual and spatial context stable while content loads, changes, or adapts.

### Layout shift

**Meaning.** A visible movement of existing content after it has been presented, often because something loads, resizes, or is inserted nearby.

**Use.** Images, ads, embeds, fonts, banners, hydration, async data, conditional UI, and responsive interfaces.

**Ask.** Does content move after the user has started reading, aiming, or tapping?

**Moves.** Reserve dimensions, avoid insertion above existing content, keep placeholders aligned with final content, and use transform-based motion rather than layout-changing motion.

**Verify.** Measure CLS and test realistic loading at slow network, CPU throttling, mobile widths, zoom, and cached/uncached states.

**Adjacent.** Cumulative Layout Shift, content jumping, hydration shift, late-injected UI.

### Cumulative Layout Shift (CLS)

**Meaning.** A web performance metric that quantifies unexpected layout movement during a page's lifecycle; lower is better, with 0.1 a common good threshold.

**Use.** Frontend performance review, Core Web Vitals, page-quality diagnosis, and regression testing.

**Ask.** Which elements contribute the largest shift fractions, and when do they occur relative to user interaction?

**Moves.** Fix root causes rather than hiding movement: dimensions, aspect ratios, font metrics, reserved slots, stable placeholders, and careful injection order.

**Verify.** Use field or lab measurement plus visual inspection; a good score with visibly annoying movement still needs investigation.

**Adjacent.** Layout shift, reserved space, font loading shift, animation-induced layout shift.

### Content jumping

**Meaning.** The user-visible experience of content suddenly moving under the eyes or pointer.

**Use.** Reading-heavy pages, forms, lists, sticky controls, infinite scroll, and asynchronously updating interfaces.

**Ask.** Can the user continue reading or tap the same target without the interface moving underneath them?

**Moves.** Keep stable anchors, insert below the viewport where possible, preserve scroll position, and batch updates when appropriate.

**Verify.** Test while actively reading, scrolling, typing, and tapping during asynchronous updates.

**Adjacent.** Layout shift, scroll anchoring, perceived latency, hydration shift.

### Scroll anchoring

**Meaning.** The browser or application preserves the user's position relative to visible content when layout changes elsewhere.

**Use.** Infinite feeds, long pages, document editors, chat, expanding sections, and async insertion above the viewport.

**Ask.** When content is added above, does the user stay with the content they were viewing or get pulled away?

**Moves.** Prefer native browser anchoring, compensate scroll position deliberately when necessary, and avoid fighting the user's scroll gesture.

**Verify.** Insert content above and below the viewport during active reading; test both wheel, touch, keyboard, and programmatic scrolling.

**Adjacent.** Content jumping, layout stability, spatial consistency, wayfinding.

### Reserved space

**Meaning.** Space is allocated before asynchronous content arrives so its eventual insertion does not move surrounding content.

**Use.** Images, video, ads, embeds, cards, banners, recommendations, comments, and dynamic widgets.

**Ask.** Do we know enough about the final size to reserve it honestly?

**Moves.** Use width/height, aspect-ratio, min-height, fixed slots for known embeds, and stable fallback dimensions; do not reserve misleading shapes.

**Verify.** Compare before/after frames during loading across responsive sizes and failure states.

**Adjacent.** Aspect-ratio reservation, skeleton mismatch, late-injected UI, layout stability.

### Aspect-ratio reservation

**Meaning.** Reserving a box according to the final content's width-to-height ratio before the content itself loads.

**Use.** Responsive images, video, thumbnails, maps, charts, cards, and media embeds.

**Ask.** Is the intrinsic ratio known and consistent across breakpoints?

**Moves.** Use intrinsic dimensions or CSS `aspect-ratio`; account for captions, controls, borders, and adaptive crops that alter final height.

**Verify.** Test uncached loading, image failure, art-directed variants, and all supported breakpoints.

**Adjacent.** Reserved space, CLS, skeleton screen, hydration shift.

### Font loading shift

**Meaning.** Text layout changes when a webfont with different metrics replaces a fallback font.

**Use.** Typography-heavy pages, hero sections, navigation, buttons, dashboards, and brand fonts.

**Ask.** Does text change width, line count, or control size when the final font arrives?

**Moves.** Choose metric-compatible fallbacks, tune fallback metrics where supported, preload critical fonts, and avoid hiding text unnecessarily.

**Verify.** Compare fallback and final font renders; inspect line wrapping, overflow, and navigation movement at multiple widths.

**Adjacent.** FOUT, FOIT, CLS, reserved space.

### Late-injected UI

**Meaning.** Interface inserted after initial render, often asynchronously, which can displace content or change meaning after the user has oriented.

**Use.** Cookie banners, recommendations, toolbars, upsells, notifications, chat widgets, personalized blocks, and experiments.

**Ask.** Is the late element important enough to justify interrupting the user's spatial context?

**Moves.** Reserve space, defer nonessential injection, insert near the user's current context rather than above it, and avoid pushing primary content down.

**Verify.** Test slow and fast connections, returning users, experiment branches, keyboard focus, and screen-reader announcement order.

**Adjacent.** Layout shift, progressive disclosure, content jumping, hydration shift.

### Hydration shift

**Meaning.** Layout or interaction state changes when client-side hydration replaces, enhances, or reorders server-rendered UI.

**Use.** Server-rendered React/Next/Vue/Svelte apps, progressive enhancement, islands, and client-only data.

**Ask.** Does the server-rendered page truthfully match the first client-rendered state?

**Moves.** Make server and client initial state consistent, avoid client-only conditional layout, reserve client widgets, and handle authentication/personalization deliberately.

**Verify.** Compare pre-hydration and post-hydration frames, focus order, text selection, form state, and interactive readiness.

**Adjacent.** Layout shift, skeleton mismatch, progressive enhancement, optimistic UI.

### Animation-induced layout shift

**Meaning.** Animation moves surrounding layout because animating layout properties changes document geometry.

**Use.** Accordions, expanding cards, sticky headers, hover scale, toasts, drawers, and reorderable lists.

**Ask.** Does the animation move unrelated content or merely the element being animated?

**Moves.** Prefer transform and opacity, contain layout effects, reserve expansion space when movement is intentional, and avoid hover states that alter geometry.

**Verify.** Inspect surrounding content during animation, not only the animated element; test reduced motion and narrow widths.

**Adjacent.** Layout shift, jank, spatial consistency, hitstop.
