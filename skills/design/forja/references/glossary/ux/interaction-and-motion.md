# UX — Interaction and motion

Concepts for making software feel direct, physical, responsive, and understandable.

### Hitstop

**Meaning.** A deliberate, very short pause at the instant an action lands, used to make impact or completion feel substantial.

**Use.** Confirmation feedback, tactile controls, games, completion moments, drag release, and destructive or irreversible actions.

**Ask.** Does the important moment pass so quickly that the user barely registers cause and effect?

**Moves.** Add a restrained pause, haptic pulse, brief hold, or settling frame at the moment of impact; keep it rare and short.

**Verify.** Compare perceived weight and comprehension with and without the pause; ensure it never becomes accidental latency.

**Adjacent.** Impact frame, feedback, perceived latency, anticipation.

### Impact frame

**Meaning.** A brief visual break from the established pattern used to mark a moment as important.

**Use.** Critical alerts, successful completion, destructive confirmation, rare achievements, and transition punctuation.

**Ask.** Does the most important moment look exactly like every unimportant moment?

**Moves.** Use a short flash, inversion, emphasis, sound, haptic, or structural change; reserve it for genuinely significant events.

**Verify.** Users should be able to say what just happened without reading a log. Overuse means the signal no longer means anything.

**Adjacent.** Hitstop, salience, feedback, change blindness.

### Direct manipulation

**Meaning.** The user acts on the object itself rather than issuing an indirect command somewhere else.

**Use.** Dragging, resizing, sorting, drawing, sliders, maps, editors, cards, and spatial interfaces.

**Ask.** Can the user manipulate the thing they care about directly, or must they infer an indirect control mapping?

**Moves.** Support drag handles or whole-object dragging where safe, preserve grab offset, show live feedback, and keep object geometry continuous.

**Verify.** Observe whether users understand the mapping without instructions and can reverse mistakes easily.

**Adjacent.** Interruptibility, velocity handoff, spatial consistency, affordance.

### Interruptibility

**Meaning.** A motion or gesture can be redirected mid-flight instead of forcing the user to wait for a scripted animation to finish.

**Use.** Drawers, sheets, drag interactions, carousels, animated panels, and reversible transitions.

**Ask.** If the user changes their mind halfway through the motion, does the interface respond immediately from the current visible state?

**Moves.** Animate from the presentation value, keep input live, use interruptible springs for gesture-driven motion, and avoid input lockout during transitions.

**Verify.** Start, reverse, and re-grab interactions at random points; look for jumps, dead time, or queued animations.

**Adjacent.** Velocity handoff, spring dynamics, direct manipulation, hysteresis.

### Velocity handoff

**Meaning.** When a gesture ends, the following animation begins with the same velocity the user's hand or pointer already had.

**Use.** Flicking cards, dragging sheets, scrolling custom regions, throwing objects, and snap-to-target interactions.

**Ask.** Is there a visible seam where direct control ends and animation begins?

**Moves.** Track recent pointer velocity, pass it into the spring or decay animation, and preserve direction through retargeting.

**Verify.** Test slow and fast flicks; motion should feel continuous rather than restarting from rest.

**Adjacent.** Momentum projection, interruptibility, spring dynamics, direct manipulation.

### Momentum projection

**Meaning.** The system predicts where a moving gesture is going and chooses the destination from that projected endpoint rather than from the release position alone.

**Use.** Bottom sheets, carousels, swipe navigation, sortable items, snap points, and scroll-like interactions.

**Ask.** Does a small flick produce a meaningfully larger result, or does the interface ignore the user's momentum?

**Moves.** Estimate release velocity, project the resting point with decay, choose the nearest suitable snap target, then animate with velocity continuity.

**Verify.** Compare slow drags and fast flicks ending at the same position; they should be allowed to resolve differently.

**Adjacent.** Velocity handoff, rubber-banding, hysteresis, spring dynamics.

### Rubber-banding

**Meaning.** At a boundary, motion continues with increasing resistance instead of stopping dead.

**Use.** Scroll edges, zoom limits, draggable panels, sliders, sheets, and constrained canvases.

**Ask.** Does reaching the edge feel like a frozen failure or like a soft physical boundary?

**Moves.** Apply diminishing displacement beyond the limit, then spring back when the gesture ends; keep resistance progressive rather than binary.

**Verify.** Drag gently and aggressively past the edge; both should remain controllable, and release should settle predictably.

**Adjacent.** Spatial consistency, spring dynamics, direct manipulation, hysteresis.

### Spatial consistency

**Meaning.** Objects enter, exit, and move along paths that preserve the user's understanding of where they came from and where they went.

**Use.** Menus, modals, sheets, popovers, navigation transitions, minimization, and expanding cards.

**Ask.** Does the interface preserve spatial cause and effect, or do objects appear and vanish without a coherent origin?

**Moves.** Animate from the trigger or source region, reverse along the same conceptual path, and keep related objects spatially stable.

**Verify.** Ask users where content went after dismissal or expansion; confusion often signals a broken spatial model.

**Adjacent.** Direct manipulation, mental model, affordance, wayfinding.

### Hysteresis

**Meaning.** A deliberate difference between entering and exiting a threshold prevents rapid flickering or accidental reversal.

**Use.** Gesture recognition, sticky headers, drag thresholds, hover intent, snapping, toggles, and auto-hiding chrome.

**Ask.** Does the UI oscillate when the user hovers or drags near a boundary?

**Moves.** Use separate activation and deactivation thresholds, small movement requirements, time delays where appropriate, and cancellation paths.

**Verify.** Test boundary-adjacent input repeatedly; the interface should not flutter or feel unresponsive.

**Adjacent.** Input buffering, rubber-banding, interruptibility, destructive action protection.

### Frame budget

**Meaning.** The maximum time available to produce each frame while preserving smooth motion — roughly 16.7 ms at 60 Hz, less at higher refresh rates.

**Use.** Animation performance, scrolling, drag interactions, rendering bottlenecks, and input responsiveness.

**Ask.** Which work is consuming the frame: layout, paint, JavaScript, images, or main-thread tasks?

**Moves.** Reduce per-frame work, animate compositor-friendly properties, defer nonurgent computation, split long tasks, and simplify costly visual effects.

**Verify.** Measure with performance traces on realistic devices, not only a fast desktop; inspect dropped frames during interaction.

**Adjacent.** Jank, perceived latency, interaction to next paint, long task.

### Jank

**Meaning.** Visible stutter or irregular motion caused when frames miss their timing budget.

**Use.** Scrolling, animation, dragging, loading, transitions, and media-heavy interfaces.

**Ask.** Is motion consistently smooth, or does it pause, jump, or unevenly accelerate?

**Moves.** Remove main-thread blockers, avoid layout thrashing, preload critical assets, reduce paint cost, and use simpler motion under load.

**Verify.** Record frame timings and watch real interaction at target refresh rates and device classes.

**Adjacent.** Frame budget, perceived latency, layout shift, motion blur.

### Anticipation

**Meaning.** A small preparatory motion or cue that tells the user what is about to happen.

**Use.** Expanding panels, drag targets, destructive confirmations, pull-to-refresh, menus, and gesture-driven interfaces.

**Ask.** Does the user get a warning or directional hint before a large change occurs?

**Moves.** Use small pre-movement, highlight, stretch, tilt, or progressive resistance before the main transition.

**Verify.** Users should not feel surprised by where the interface is moving or what the gesture will commit.

**Adjacent.** Impact frame, spatial consistency, hysteresis, feedback.

### Follow-through

**Meaning.** Motion continues briefly after the main action, helping the result settle naturally rather than stopping abruptly.

**Use.** Cards, panels, drag release, completion transitions, reordering, and playful but restrained interface moments.

**Ask.** Does motion stop unnaturally hard, making the interface feel mechanical or disconnected?

**Moves.** Let springs settle, use slight overshoot only where momentum justifies it, and keep follow-through subtle for frequent tasks.

**Verify.** Inspect the final 200–400 ms of motion; it should communicate arrival without delaying the next action.

**Adjacent.** Spring dynamics, rubber-banding, hitstop, velocity handoff.

### Frequency-gated motion

**Meaning.** The more often an event happens, the less motion it should use. Frequent interactions need restraint so animation does not become noise or delay.

**Use.** Hover feedback, repeated list updates, notifications, keystroke-level interactions, dashboards, and dense tools.

**Ask.** Will this animation run dozens or hundreds of times in a session, and does it still help at that frequency?

**Moves.** Reserve expressive motion for rare or meaningful transitions; shorten repeated motion; replace continuous decoration with subtle state changes; provide reduced-motion alternatives.

**Verify.** Exercise realistic high-frequency usage and inspect whether motion adds delay, distraction, or visual fatigue.

**Adjacent.** Reduced motion, interruptibility, animate the result not the wait, juice.


### Ease-out versus ease-in

**Meaning.** Ease-out starts quickly and settles gently, making entrances feel responsive; ease-in starts slowly and accelerates, often making departures or destructive exits feel natural but entrances feel sluggish.

**Use.** Motion timing for entrances, exits, menus, sheets, tooltips, drag release, and transition choreography.

**Ask.** Is the object entering the user’s attention or leaving it, and does the curve match that direction?

**Moves.** Prefer fast-start ease-out for user-triggered entrances, ease-in for departures, and combined curves only when the motion represents a continuous physical path.

**Verify.** Compare interaction recordings frame by frame; users should perceive immediate response without abrupt stops or lingering finishes.

**Adjacent.** Interruptibility, velocity handoff, anticipation, follow-through.


### Interruptible animation

**Meaning.** Animation that can be redirected mid-flight without snapping, queuing awkwardly, or ignoring newer input. The current velocity and position become the starting point for the next motion.

**Use.** Sheets, drawers, drag interactions, scrolling, menus, transitions, and interfaces where input can arrive faster than animation completes.

**Ask.** If the user reverses or changes the action halfway through, does the interface respond immediately from the current visual state?

**Moves.** Avoid rigid fire-and-forget timelines for interactive elements; preserve position and velocity; cancel obsolete animations; make state transitions reversible.

**Verify.** Automate rapid repeated input and inspect for jumps, stuck states, delayed reversals, or outdated final positions.

**Adjacent.** Interruptibility, velocity handoff, spatial continuity, rubber-banding.


### Spatial continuity

**Meaning.** The visual sense that an object is the same thing as it moves, resizes, opens, or changes state. Continuity helps users track cause and effect instead of re-finding the object.

**Use.** Expand/collapse behavior, shared-element transitions, zooming, navigation, drag-and-drop, cards, modals, and list reordering.

**Ask.** Can the user follow where the object came from and where it went without reading or searching again?

**Moves.** Transform geometry instead of cross-fading when possible, choose a meaningful transform origin, preserve stable identity, and align motion direction with spatial relationships.

**Verify.** Record transitions and ask whether object identity remains obvious; test reduced-motion alternatives for the same spatial information.

**Adjacent.** Spatial consistency, transform origin, stable identity, animate the result not the wait.


### Juice

**Meaning.** Small sensory details—motion, sound, haptics, particles, or impact timing—that make an interaction feel alive. Juice should reinforce causality, not decorate confusion.

**Use.** Games, creative tools, tactile controls, success moments, destructive confirmations, and high-frequency direct manipulation.

**Ask.** Does the extra feedback clarify impact and causality, or is it noise layered over weak interaction design?

**Moves.** Add juice sparingly around meaningful events, tune intensity by frequency and importance, preserve performance, and provide reduced-motion or reduced-sensory paths.

**Verify.** Watch users for delight versus annoyance, measure frame cost, and verify that the interaction remains understandable with effects removed.

**Adjacent.** Hitstop, impact frame, frequency-gated motion, peak-end rule.

