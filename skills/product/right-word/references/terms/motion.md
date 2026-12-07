# Motion and feel

The movement explains what happened.

### Coyote time

*A short window that accepts the action right after the "right" moment.*

**Meaning.** A short grace window that still accepts an input just after the moment it technically stopped being valid.

**Ask.** Is a gesture or input rejected when the user was a few milliseconds late?

**You've met it.** In platform games you can still jump a few frames after leaving the edge.

**Dumb prompt.** “Swipe to dismiss is too strict.”

**Smart prompt.** “Add coyote time to swipe-to-dismiss: accept the release up to 120 ms after the finger crosses back under the threshold if velocity still points outward.”

**Verify.** Slow-motion recording of near-threshold swipes: borderline releases dismiss; clear reversals don't.

**Adjacent.** Input buffering, hysteresis.

**Source.** @poteto. Deeper: `glossary/ux/input-forgiveness-and-errors.md`.

### Hitstop

*A pause of a few frames that gives weight to the impact.*

**Meaning.** Freezing motion for a few frames at the moment of impact so the hit reads as heavy and certain.

**Ask.** Does the key success moment feel weightless because nothing pauses on impact?

**You've met it.** In fighting games the screen "freezes" for an instant when the hit connects.

**Dumb prompt.** “Make the payment success feel more satisfying.”

**Smart prompt.** “Add a hitstop on payment success: hold the button's pressed frame 60 ms, then release into the checkmark; no confetti.”

**Verify.** Frame-step the recording: the hold exists, is under 100 ms, and is skipped with reduced motion.

**Adjacent.** Impact frame, follow-through.

**Source.** @poteto. Deeper: `glossary/ux/interaction-and-motion.md`.

### Impact frame

*An exaggerated frame at the instant of the impact.*

**Meaning.** A single, exaggerated frame at the peak of an action that the eye registers more than it sees.

**Ask.** Is there one frame that marks the instant of completion?

**You've met it.** The white or distorted frame on the hit in an anime, almost imperceptible and still felt.

**Dumb prompt.** “The completion moment is flat.”

**Smart prompt.** “Give task completion an impact frame: on the frame the box is checked, scale the check to 1.15 for one frame and settle back with a spring.”

**Verify.** Frame-step shows exactly one overshoot frame; reduced motion shows the static end state.

**Adjacent.** Hitstop, anticipation.

**Source.** @poteto. Deeper: `glossary/ux/interaction-and-motion.md`.

### Frequency-gated motion

*The more frequent the action, the less animation.*

**Meaning.** Motion budget is inversely proportional to how often an interaction happens: rare moments can celebrate, hundred-times-a-day actions should be instant.

**Ask.** How many times a day is this used, and is its animation short enough for that?

**You've met it.** The keyboard shortcut that opens the command palette does not animate; the onboarding can.

**Dumb prompt.** “Add animations to the app.”

**Smart prompt.** “Gate motion by frequency: actions used more than ~10× a day get no transition or under 120 ms; first-run and success moments get up to 400 ms.”

**Verify.** List interactions with their expected daily frequency and their duration; no high-frequency action exceeds 150 ms.

**Adjacent.** Animate the result not the wait, reduced motion.

**Source.** @chenchengpro (57 words).

### Ease-out vs ease-in

*Entrance with ease-out; ease-in only to leave.*

**Meaning.** Ease-out starts fast and settles, so the UI responds immediately; ease-in starts slow and feels laggy, so keep it for exits.

**Ask.** Do entering elements start fast, and do exits stay shorter?

**You've met it.** The menu that appears fast and slows down feels responsive; the one that speeds up slowly feels stuck.

**Dumb prompt.** “The dropdown feels slow.”

**Smart prompt.** “Use ease-out (cubic-bezier(0.22, 1, 0.36, 1)) for entering elements, 160–200 ms; ease-in only on exit and shorter; never ease-in-out on a user-triggered open.”

**Verify.** Grep for transition timing: no ease-in on enter, no linear on UI movement.

**Adjacent.** Transform-origin, frame budget.

**Source.** @chenchengpro (57 words).

### Transform-origin

*The animation grows from whatever opened it.*

**Meaning.** Popovers and menus should scale from the point they are anchored to, so the motion says where they came from.

**Ask.** Does each popover grow from the control that opened it?

**You've met it.** A menu that is born from the button you tapped, not from the center of the screen.

**Dumb prompt.** “The popover animation looks off.”

**Smart prompt.** “Set transform-origin to the trigger's edge (Radix: var(--radix-popover-content-transform-origin)) and scale from 0.96, never from 0.”

**Verify.** Open each popover from each side: the scale anchor is the trigger in every placement.

**Adjacent.** Spatial consistency, ease-out.

**Source.** @chenchengpro (57 words).

### Interruptible animation

*You can change your mind in the middle of the animation.*

**Meaning.** An animation that can be redirected mid-flight from its current state instead of finishing or snapping.

**Ask.** What happens if the user reverses the action mid-animation?

**You've met it.** Closing the drawer while it is still opening makes it go back from where it is.

**Dumb prompt.** “The sheet glitches when I tap fast.”

**Smart prompt.** “Make the sheet interruptible: drive it with a spring from the current position and velocity; a tap mid-animation reverses from where it is.”

**Verify.** Tap open/close rapidly 10×: no snap, no queued animations, ends in the last requested state.

**Adjacent.** Velocity handoff, CSS transitions over keyframes.

**Source.** @chenchengpro (57 words). Deeper: `glossary/ux/interaction-and-motion.md`.
