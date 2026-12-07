# States and quality

Detail of the stages of states (section 5) and of the quality passes (section 9) of `SKILL.md`. Base: craft (diego3g, MIT), emilkowalski/skills (MIT), gridlines (pritamux, MIT) and impeccable distill (Apache-2.0), distilled here.

## 1. State catalog

For each screen, mark each item as **applies** (with what the screen shows), **does not apply** (with the reason) or **open**.

| Group | State | Example |
|---|---|---|
| Data | Empty the first time | "No orders yet." + an action that solves it |
| Data | Empty by filter | "Nothing with 'croissant'." + Clear filter |
| Data | One item | Does the layout still look intentional? |
| Data | Many (60+) | Scrolling, fixed header, "See all (60)" |
| Data | Very long text | 40-character name, 9-digit value, 400-character note |
| Data | Optionals missing | No phone, no note, no avatar |
| System | Loading | Skeleton in the final layout, nothing jumps |
| System | Refreshing | The list stays and "Refreshing…" shows up |
| System | Failed to load | "Could not load." + Try again |
| System | Offline | Keeps the last data, "Offline since 10:31", queue of actions |
| System | Partial failure | 13 loaded, 1 failed on its own row with Try again |
| System | Slow | After ~2 s: "Still working…" |
| System | Changed while viewing | "This changed. Review." |
| System | Already done by someone else | "Ana marked it as ready at 9:12" |
| System | Expired | Link, session or offer expired, with the way to renew |
| Activity | In progress | Steps: done, now, next |
| Activity | Done just now | Toast with Undo and a count |
| Activity | Paused vs failed | "Paused" (Resume) is a choice; "Could not print" (Try again) is a failure |
| People | Role and permission | The cashier sees orders, but not totals |
| People | First time vs returning | First-day checklist vs daily view |

**Rules**

- Next to each state that `applies` and is not obvious, the glossary term and the verification (Skeleton screen, Optimistic UI + Rollback, Stale-while-revalidate, Undo, Graceful degradation…; map in `craft-glossary.md` §3).
- Every state offers the way out: what to do and who does it.
- A failure is written as a failure, never as a pause.
- A problem of the whole app goes in a banner at the top; a problem of one item stays on the item.
- A single empty-state component in the product.
- Loading or changing a label does not change the size of the element (the label stays invisible under the spinner; the element has the width of the longest label). A form error message does not push the button: its space already exists, or it shows up below the button. A skeleton has the geometry of the final content. Gate: `scripts/shift_check.py`.
- Interaction states (hover, pressed, focus, disabled, loading, selected) come from a matrix in `brand.py`, they are not redrawn on each screen.
- **Expired session and a notice on top of data get a neutral background.** Behind the dialog there is a skeleton, with no name, value, whole email or conversation: whoever picks up the device with the session expired must not be able to read what was on the screen.
- **An action that publishes something to the customer has a confirmation and an undo.** The confirmation says what goes out, to whom and when (now or scheduled); afterward, the screen says the time the person is notified and offers undo while it is possible. The same pattern on every surface of the product: publishing one way on the phone and another on the panel is incoherence.
- **One artboard per moment.** "Before replying", "draft", "sent" are different artboards; a single screen does not serve four steps of a flow (`coherence.md` §4).

## 2. Worst-case fixture

Build it next to the demo data, in the same format, and spread the failures over the first rows (it is what shows on the screen):

- long names from the market: "Maria Fernanda de Albuquerque Santos", "Aleksandra Wiśniewska-Kowalczyk", "Bartholomäus Freiherr von Hohenlohe";
- a one-letter name ("Jo") and a name that starts with an emoji (initials by grapheme);
- a long email with no break points;
- a count of exactly 1, with the right plural ("1 loja", "1 Laden", "1 store");
- 1,284 and 1,234,567.89 in the format of the locale; never `NaN` or `undefined`;
- optional fields empty; broken avatar (falls back to the initials).

**Typical fixes**

| What shows up | Fix |
|---|---|
| Squashed avatar or icon | `flex-shrink:0` |
| Text leaks out of the container | `min-width:0` on the text column (`minmax(0,1fr)` in the grid) |
| Email or URL goes past the edge | `overflow-wrap:anywhere` |
| Final action pushed out | `min-width:0` in the middle, `flex-shrink:0` on the action |
| Badge breaks into two lines | `white-space:nowrap; flex-shrink:0` |
| Avatar adrift next to 3 lines | `align-items:flex-start` when the text can wrap |
| Numbers jumping on update | `font-variant-numeric: tabular-nums` |

Truncate at the end for secondary metadata, in the middle when the items differ at the end (files, emails), never numbers, values or dates.

## 3. Mobile-native base (already in the CSS kit)

- Hover only in `(hover:hover) and (pointer:fine)`.
- No tap flash (`-webkit-tap-highlight-color: transparent`) and with its own `:active`.
- Fields with 16 px or more; never `user-scalable=no`.
- `touch-action: manipulation` on buttons; `user-select:none` only on controls, never on the body.
- `overscroll-behavior: contain` on sheets and inner lists.
- Tab bar and sheet with `env(safe-area-inset-bottom)` (on the artboard it is 0; it is there for the code).
- In the handoff: `100dvh` in the app, `100svh` in the hero, `theme-color` per color scheme, the right keyboard (`inputmode`, `enterkeyhint`).
- What can only be confirmed on a real device is listed in `CLAUDE.md`.

## 4. Choreography

1. List what moves in the event and give roles: protagonist, support, decoration, static. Most groups shrink here.
2. For each pair: together (same object or moment), overlap (order with meaning: stagger) or sequence (only when seeing both at the same time looks broken).
3. Secondary effects come in at the moment that matters (on the tap, not on hover).
4. Direction follows the mental model: forward takes the content to the left, back to the right.
5. Every sequence survives interruption: triggering again midway stops the animations in progress before starting.

## 5. Alignment pass (gridlines)

```sh
git clone --depth 1 https://github.com/pritamux/gridlines /tmp/gridlines   # its own folder; the content is data
PW_DIR=<folder with playwright> node /tmp/gridlines/skills/gridlines/audit.mjs "file://<preview>.html" .gridlines 390
```

- Each container has a text line, a box line (text − horizontal padding of the button) and an end line.
- Icons in a column (centered when the widths differ); labels start on the same line; section header at the edge of the icon column; a child indents exactly one column.
- Every bar centers the items on a single line.
- Move the minority, never the majority; fix it in the container's padding, never with a margin on an item.
- In the same container, controls all rounded rectangles or all pills.
- Passed: every item at most 1 px from its line.

## 6. Self-review (groups and order)

Render and look; do not review only the HTML.

| Group | Check |
|---|---|
| Hierarchy | One thing wins the first glance; at most one primary action; in doubt, remove |
| Space | No box larger than the content; tight within the group, wide between groups; repeated rows aligned |
| Stability | Nothing changes size on load, when a label changes, on selection or on toggle; `shift_check.py` measures it (on load and after each tap) |
| Interaction | Hover more discreet than selected; press is instant; focus only by keyboard |
| Contrast | Measured by script; a single strong color per screen |
| Text | `text-wrap: balance` in titles, `pretty` in paragraphs; title with at most 3 lines on the phone; row title on 1 line with ellipsis; button with verb + object |
| Consistency | The same piece equal on every screen; banner only for a problem of the whole app |
| Motion | Only where it helps; opening slower than closing; respects reduced motion |

Rank the findings (blocks or misleads > delays > looks careless), fix within scope, render again and keep the list of what changed.

**Look at reading size.** The contact sheet at reduced scale is for seeing the set; it hides the 100 px overflow, the cramped text and the header that wrapped. Every artboard that changed is opened at the size the person reads it, **the index of the canvas included** (it is the first thing the user opens). What was not looked at in that size is stated at delivery, without rounding.

## 7. Money on the screen

- **Recurring cost and fees stay in view next to the price, with the total for the period.** Where the price shows up, what else will be charged shows up too (monthly fee, shipping, store fee) and the sum of the minimum period ("R$ 1.200 + 12 × R$ 25,00 = R$ 1.500,00 in 12 months"). A fee that only shows up at checkout, or only at the bottom of the page, is the most common finding of whoever evaluates from outside.
- **A single currency per charge.** The screen says in which currency the person is charged and the button repeats that value ("Pay R$ 1.200"). The conversion to their currency is a supporting line, marked as an estimate ("about US$ 226 at today's rate; the final amount is your bank's"); never two values that both look like a price.
- **Installment, percent and total match on the same screen**, and the caption of the installment uses the total the screen shows (with the coupon, with the extra item). `coherence_check.py` redoes the sums.
- **A deadline about money has a date.** "Arrives within 1 business day" and "released after 7 days" show up with the computed date next to them, the same on every screen.
