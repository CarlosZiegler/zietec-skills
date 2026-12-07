# Product judgment

What to do first and what not to do.

### Time to value

*How long until the person really gains something.*

**Meaning.** Time from first open to the first moment the product delivers its promise; shorter predicts retention better than more features.

**Ask.** How long from first open to the first real result, and what stands in the way?

**You've met it.** A photos app that already shows your photos organized before asking for sign-up.

**Dumb prompt.** “Improve onboarding.”

**Smart prompt.** “Cut time to value to under 60 s: skip signup until the first result, prefill with sample or imported data, and make the first screen the core action.”

**Verify.** Fresh-install timing: first value moment under the target in 5 out of 5 runs.

**Adjacent.** Cold start, sensible defaults, empty state.

**Source.** @chenchengpro (57 words).

### Pit of success

*The easy path is the right one.*

**Meaning.** Design so the easiest, default path is the correct one and doing the wrong thing takes effort.

**Ask.** If the user only follows defaults, do they end in a correct and safe state?

**You've met it.** A framework in which the shortest code is already safe against injection.

**Dumb prompt.** “Users keep misconfiguring it.”

**Smart prompt.** “Make it a pit of success: the default template is already valid, the most visible button is the safe choice, and unsafe options need an explicit toggle.”

**Verify.** A new user following only defaults ends in a valid, safe configuration.

**Adjacent.** Sensible defaults, poka-yoke.

**Source.** @chenchengpro (57 words).

### Sensible defaults

*It already comes configured the way most people want.*

**Meaning.** Preselect the choice most users would make so most never touch the setting.

**Ask.** Which choice would most users make, and is it already selected?

**You've met it.** The time zone that is already right because the app read it from the device.

**Dumb prompt.** “Add more settings.”

**Smart prompt.** “Ship sensible defaults: currency and timezone from the device, reminders on at 9:00, the most common plan preselected; every default is one tap to change.”

**Verify.** Usage data or test: most users never change the default and the ones who do find it.

**Adjacent.** Pit of success, escape hatch.

**Source.** @chenchengpro (57 words).

### Escape hatch

*There is always a way out for whoever needs more.*

**Meaning.** A deliberate way out of the abstraction for advanced cases (raw export, custom CSS, API), so the simple path doesn't trap anyone.

**Ask.** What does a power user do when the simple path is not enough?

**You've met it.** The visual editor that lets you open the HTML when the block is not enough.

**Dumb prompt.** “Some users need custom stuff.”

**Smart prompt.** “Provide an escape hatch: everything the UI does is also available via export and API; advanced users can override the template with raw markdown.”

**Verify.** Pick 3 advanced requests from support: each is possible without a feature request.

**Adjacent.** Low floor high ceiling, progressive disclosure.

**Source.** @chenchengpro (57 words).

### Low floor, high ceiling

*Easy to start, with no limit to grow.*

**Meaning.** Easy for a beginner to start (low floor) while letting experts go far (high ceiling), without separate products.

**Ask.** Can a beginner start with zero setup while experts still go far?

**You've met it.** A spreadsheet: a sum in seconds, a financial model in weeks.

**Dumb prompt.** “Make it simple but powerful.”

**Smart prompt.** “Low floor, high ceiling: first use needs zero configuration; power features live behind shortcuts and formulas, never in the first screen.”

**Verify.** A first-timer finishes the core task unaided; an expert can do the 3 advanced scenarios.

**Adjacent.** Escape hatch, progressive disclosure.

**Source.** @chenchengpro (57 words).

### Paper cuts

*Small annoyances that, added up, drive people away.*

**Meaning.** Small, individually minor annoyances that together make a product feel careless.

**Ask.** Which small frictions appear in the core flows every day?

**You've met it.** The field that loses focus, the shortcut that does not work, the clipped text: none is serious, all together are tiring.

**Dumb prompt.** “Polish the app.”

**Smart prompt.** “Run a paper-cut pass: list every small friction in the 5 core flows, fix all under 1 hour each, and track the count to zero.”

**Verify.** Paper-cut list with status; count trends down each release.

**Adjacent.** Friction log, complete state coverage.

**Source.** @chenchengpro (57 words).

### Friction log

*An honest usage diary, step by step.*

**Meaning.** A step-by-step written account of using the product as a real user, noting every moment of confusion or delight, with severity.

**Ask.** Has someone used this end to end as a real user and written down each stumble?

**You've met it.** The engineer who tries to integrate their own API from zero and notes each stumble.

**Dumb prompt.** “Review the onboarding.”

**Smart prompt.** “Write a friction log of signup to first value: each step with what I expected, what happened, and red/yellow/green severity; attach screenshots.”

**Verify.** The log exists, every red item has an owner, and a rerun shows fewer reds.

**Adjacent.** Paper cuts, time to value.

**Source.** @chenchengpro (57 words).

### Kano model

*Basic, performance and delight weigh differently.*

**Meaning.** Features fall into must-haves (absence angers, presence is invisible), performance (more is better) and delighters (unexpected joy) that decay into must-haves.

**Ask.** Is this a must-have, a performance axis or a delighter?

**You've met it.** Nobody praises the hotel for having hot water; everyone complains when it is missing.

**Dumb prompt.** “Prioritize the backlog.”

**Smart prompt.** “Classify the backlog with the Kano model: ship every must-have first, invest in one performance axis, add at most one delighter per release.”

**Verify.** Every backlog item has a Kano class and must-haves are all done before any delighter.

**Adjacent.** Time to value, peak-end rule.

**Source.** @chenchengpro (57 words).

### Peak-end rule

*We remember the peak and the end, not the average.*

**Meaning.** People judge an experience mostly by its most intense moment and its ending, not by its average.

**Ask.** What is the best moment of this flow and how does it end?

**You've met it.** A tiring trip that ends with a great dinner becomes a good memory.

**Dumb prompt.** “Make the experience better.”

**Smart prompt.** “Design for peak-end: invest in the success moment (hitstop on completion) and the ending (a summary of what was achieved); don't spread polish evenly.”

**Verify.** The flow has one designed peak and a designed end screen; both tested.

**Adjacent.** Hitstop, time to value.

**Source.** @chenchengpro (57 words).

### Cold start

*The empty product on day 1 does not show its value.*

**Meaning.** The problem of a product that needs data, content or network effects to be useful, facing a new user who has none.

**Ask.** Is the product useful for someone with no data, content or contacts yet?

**You've met it.** A social app with no friends or a metrics dashboard with no data.

**Dumb prompt.** “New users don't get it.”

**Smart prompt.** “Solve cold start: import from an existing source on day 1, show sample data clearly labeled, and give single-player value before any network effect.”

**Verify.** A new account with no import still shows useful output in the first session.

**Adjacent.** Empty state, time to value.

**Source.** @chenchengpro (57 words).

### Job to be done

*The person "hires" the product for progress, not for a function.*

**Meaning.** The progress a person is trying to make in a situation; they hire a product for that job, and it competes with every other way of getting it done.

**Ask.** What progress is the person trying to make, and what else could they hire instead?

**You've met it.** Whoever buys a drill wants the picture on the wall, not the hole.

**Dumb prompt.** “Add more features for small businesses.”

**Smart prompt.** “Frame the feature as a job to be done: 'When an invoice is overdue, I want to nudge the client without sounding rude, so I get paid this week'; cut anything that doesn't serve that job.”

**Verify.** Every screen in the flow maps to a step of the job; five target users describe the job in their own words the same way.

**Adjacent.** Time to value, Kano model.

**Source.** @chenchengpro (57 words).

### Dogfooding

*Really using your own product, every day.*

**Meaning.** The team uses its own product for real work, so it feels the paper cuts before customers do.

**Ask.** Does the team use this for real work before customers do?

**You've met it.** The team of a notes app that writes its own meeting minutes in it.

**Dumb prompt.** “Make sure the app is good before launch.”

**Smart prompt.** “Dogfood for two weeks before launch: the team runs its real workflow in the app, logs every friction in a shared friction log, and fixes all reds before release.”

**Verify.** The friction log has entries from at least 3 people across 10 working days; every red item is closed or explicitly deferred.

**Adjacent.** Friction log, paper cuts.

**Source.** @chenchengpro (57 words).
