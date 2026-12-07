# Response and latency

The system answers before you doubt.

### Perceived latency

*How long the wait feels, not how long it lasts.*

**Meaning.** The wait the user feels, shaped by feedback, motion and what they can do meanwhile, as opposed to the wait the clock measures.

**Ask.** What does the user see in the first 100 ms after acting, and can they do anything while waiting?

**You've met it.** The search that shows partial results while you type feels instant, even when the full one takes a second.

**Dumb prompt.** “Make the search faster.”

**Smart prompt.** “Cut perceived latency on search: show the input echo in under 100 ms and partial results as they stream; do not add a spinner under 300 ms.”

**Verify.** Record the interaction at 60 fps and count frames from keypress to first visible change.

**Adjacent.** Real latency, optimistic UI, skeleton screen.

**Source.** @poteto. Deeper: `glossary/ux/perception-and-cognition.md`.

### Optimistic UI

*Shows the result before the server confirms.*

**Meaning.** The interface applies the expected result immediately and reconciles with the server later, rolling back on failure.

**Ask.** Is the success rate high and the action reversible, so we can show the result before the server confirms?

**You've met it.** The heart of the like fills in the same frame as the tap, even with no network.

**Dumb prompt.** “Make liking feel snappy.”

**Smart prompt.** “Make like optimistic: fill the heart on tap, send in the background, roll back with a toast if the server rejects it.”

**Verify.** Throttle to offline, tap like, then restore: the heart must revert and the toast must appear once.

**Adjacent.** Rollback, reconciliation, pending state.

**Source.** @poteto. Deeper: `glossary/ux/async-states-and-feedback.md`.

### Doherty threshold

*Below ~400 ms the conversation with the machine does not break.*

**Meaning.** Below about 400 ms between action and response, people stay in flow; above it attention drifts and errors rise.

**Ask.** Which interactions take longer than 400 ms to show a meaningful change?

**You've met it.** Switching tabs in a native app does not "think"; in a slow app every tap becomes a pause.

**Dumb prompt.** “The app feels sluggish.”

**Smart prompt.** “Keep every navigation under the Doherty threshold (400 ms to first meaningful change); anything longer gets a visible acknowledgment within 100 ms.”

**Verify.** Measure INP and route-change time at p75 on a mid-range phone.

**Adjacent.** Response time limits, perceived latency.

**Source.** @chenchengpro (57 words).

### Response time limits

*0.1 s feels instant, 1 s keeps the flow, 10 s loses the attention.*

**Meaning.** Nielsen's three limits: 0.1 s feels instant, 1 s keeps the train of thought, 10 s is the most attention you get without progress feedback.

**Ask.** For each async action, which bucket is it in (0.1 s, 1 s, 10 s) and does its indicator match?

**You've met it.** An upload that shows a percentage holds you for a minute; a mute button loses you in three seconds.

**Dumb prompt.** “Add a loader.”

**Smart prompt.** “Map each action to a response time limit: under 0.1 s no indicator, up to 1 s a subtle pending state, over 1 s progress with an estimate, over 10 s let the user leave and notify.”

**Verify.** List every async action with its measured p75 and the indicator it shows; no action is in the wrong bucket.

**Adjacent.** Doherty threshold, visibility of system status.

**Source.** @chenchengpro (57 words).

### Prefetch on intent

*Starts loading when the person signals they are going to click.*

**Meaning.** Start loading the next view on a signal of intent (hover, press start, focus, scroll near) so the click lands on data that is already there.

**Ask.** Which next view is predictable enough to start loading on hover or press?

**You've met it.** Links that open at once because the site started fetching when the cursor stopped over them.

**Dumb prompt.** “Make page transitions faster.”

**Smart prompt.** “Prefetch on intent: start the route's data on hover after 80 ms or on pointerdown, cancel if the pointer leaves; never prefetch on viewport for mobile data plans.”

**Verify.** Network panel shows the request starting before the click; no prefetch fires for links merely scrolled past.

**Adjacent.** Perceived latency, stale-while-revalidate.

**Source.** @chenchengpro (57 words).

### Debounce vs throttle

*Debounce waits for the pause; throttle limits the pace.*

**Meaning.** Debounce runs once after input stops for N ms; throttle runs at most once per N ms while input continues.

**Ask.** Does this input fire work on every event, and should it wait for a pause or cap the rate?

**You've met it.** The search that only queries when you stop typing (debounce) versus the map that updates every 100 ms while you drag (throttle).

**Dumb prompt.** “Don't spam the API on every keystroke.”

**Smart prompt.** “Debounce the search query by 250 ms and cancel the in-flight request when a new one starts; throttle map pan updates to one per animation frame.”

**Verify.** Type ten characters fast: exactly one request completes and stale responses never overwrite newer ones.

**Adjacent.** Race condition, backpressure.

**Source.** @chenchengpro (57 words).

### Animate the result, not the wait

*Animate what changed, not the loading.*

**Meaning.** Spend motion on the state change the user caused, not on decorating a delay; a spinner that dances makes waiting feel longer.

**Ask.** Is any motion decorating a delay instead of showing a state change?

**You've met it.** The item that slides to its new place after sorting, instead of a loader spinning on top of the list.

**Dumb prompt.** “Add a nice loading animation.”

**Smart prompt.** “Do not animate the wait: show a static pending state, then animate the result (the new item slides into its slot in 200 ms ease-out).”

**Verify.** No animated element is visible while nothing has changed; every animation starts from a state change.

**Adjacent.** Skeleton screen, frequency-gated motion.

**Source.** @chenchengpro (57 words).

### Autosave

*It saves by itself; the Save button disappears.*

**Meaning.** Persist edits continuously in the background and show a quiet status, so there is no unsaved state to lose.

**Ask.** Can the user lose work by closing, crashing or losing the network before pressing Save?

**You've met it.** Docs that quietly say "Saved" at the top; you never look for the button.

**Dumb prompt.** “Don't let users lose their work.”

**Smart prompt.** “Autosave the draft 800 ms after the last edit, show 'Saving… / Saved' in the header, keep a local copy until the server confirms, and warn only if leaving with unconfirmed changes.”

**Verify.** Kill the tab mid-edit and reopen: the last edit is there; the status never says Saved before the server confirms.

**Adjacent.** Local-first, idempotency, debounce.

**Source.** @chenchengpro (57 words).

### Idempotency

*Doing it twice gives the same result as doing it once.*

**Meaning.** An operation is idempotent when repeating it has the same effect as doing it once, so retries and double clicks are safe.

**Ask.** What happens if this request arrives twice: double click, retry, webhook redelivery?

**You've met it.** Pressing the elevator button five times does not call five elevators.

**Dumb prompt.** “Make sure we don't charge twice.”

**Smart prompt.** “Make the charge endpoint idempotent: the client sends an Idempotency-Key per checkout; the server stores the first result for 24 h and returns it for any repeat.”

**Verify.** Fire the same request three times concurrently: one charge exists and all three responses are identical.

**Adjacent.** Retry with backoff and jitter, atomicity.

**Source.** @chenchengpro (57 words), @vineerpasam (dumb→smart cards).
