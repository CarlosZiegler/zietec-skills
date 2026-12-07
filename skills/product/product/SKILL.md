---
name: product
description: Decides whether an app or micro-SaaS idea is worth building and sharpens the product before designing it - pain, ICP, proposition, price, activation, retention, distribution and verdict. Also audits existing products. The user may write in any language.
---

# Product: from the idea to the verdict

An idea goes in (1–2 sentences) or a product that already exists (URL, screens, PRD). A 1-page **Product Brief** comes out with the verdict **Build / Adjust / Stop**, in the user's language. Forja reads this brief before drawing the screens.

**Reference base**: `revenue-centric-design` (heliocosta-dev, principles by Richard, @richardrx).

- If it is installed, open only the topic of the question and cite the principle by name.
- If it is not, use the rules below and suggest `npx skills add heliocosta-dev/revenue-centric-design`.
- Its license requires attribution and forbids use in betting, casinos and gambling. Refuse products of that kind.

## Modes

- **New idea**: steps 1 to 9.
- **Audit** ("review it", "why does it not convert", "what to improve"): go to the Audit section. Do not redesign anything.
- **Quick** (called by Forja): steps 1 to 9 with the minimum of each one, with no questions, in up to one page.

## Inputs (ask once, only what blocks)

Use AskUserQuestion with a recommended option:

- market and country;
- who pays;
- ambition: extra income, own business or partnership.

With nobody to answer: assume and say what you assumed.

## 1. Pain before the solution

- Write the problem without mentioning the product: who suffers, at what moment and how much it costs today (time, money, risk).
- Gather real evidence: 1- to 3-star reviews of the competitors, Reddit, forums, groups. Keep 5 signals with a source, paraphrased or quoted in under 15 words.
- What the person does today (spreadsheet, WhatsApp, agency, nothing) is the real competitor.
- Without evidence of pain, the verdict is at most **Adjust**.

## 2. Narrow ICP

- Choose a deliberately underserved niche, never "everyone".
- Name who pays and who uses, separately.
- Test: can you list 20 real people or companies of this ICP and where they are? If you cannot, narrow it.

## 3. Proposition and category

- One sentence: for [ICP] who [pain], [product] [result], unlike [alternative] because [mechanism].
- Whoever is the same competes on price; whoever is different competes on category. Name the contrast: mechanism, narrative or experience.
- The promise is the size of the proof. Say which proof the product delivers on first use.

## 4. First value and activation

- **Aha moment**: the action that, once done, predicts retention. Define the activation event (e.g. "first report exported within 24 h").
- **Time to value**: target in minutes.
- Deliver the promised result before teaching the mechanics. Active onboarding, never a tour.
- Cut administrative friction (long sign-up). Keep the declarative friction that qualifies the person.
- Never an empty dashboard: sample data or a guided first step.

## 5. Price and model

- Floor = cost + margin. Ceiling = perceived value. Never "competitor minus 20%".
- Price is a filter: it chooses who comes in, who stays and who expands.
- Freemium only when serving the free user costs little.
- Three plans (Good-Better-Best) with the middle one as the target.
- Upgrade at the moment of the limit, framed as a loss, never by interruption.
- Charge the first 10 from day 1.
- Every price of your own is marked as a hypothesis.

## 6. Retention

- Why would the person come back in week 2? Define the recurring trigger (new data, useful reminder, collaboration).
- Perceived loss retains more than promised benefit. Say what they lose by leaving (history, data, reports).
- Churn before 30 days is an onboarding problem, not a missing feature.

## 7. Scope of v1

- List the features and cut until the core that delivers the aha is left. Average feature adoption is low, and every feature costs maintenance.
- A feature request does not buy a feature. The default is the parking lot.
- Separate inside and outside v1, with the reason for each item left out.

## 8. Distribution

- Building is the comfort zone; selling is the game.
- One main channel, chosen after testing 3 (Bullseye). Never five at the same time.
- Plan for the first 10 paying customers: where they are, message, offer.
- Consumer app: the short-video format that already goes viral in the niche. B2B: channel or partner (agency, accountant, association).
- Funnel math: revenue target → paying customers → trials → visits, with the rates marked as hypotheses.

## 9. Hypotheses, stopping and verdict

- **5 hypotheses**: has to be true / how I test it within 2 weeks / sign of success. The riskiest comes first.
- **Cheap test before the code**: landing page with a waitlist, manual sale (concierge) or clickable prototype with 5 interviews.
- **Stopping criterion**: what, if it happens, makes you drop the idea.
- **Scorecard** from 1 to 5, each score with one line of why: Pain, ICP, Difference, Willingness to pay, Channel reach, Ease of building, Founder fit.
- **Verdict**:
  - Build: total ≥ 25 and Pain ≥ 4.
  - Adjust: say exactly what to change.
  - Stop: say why.

Be honest. A weak idea is called weak.

## Audit (existing product)

1. Find the bottleneck:
   - nobody comes in → distribution;
   - they come in and leave without paying → onboarding, design or price;
   - they pay and cancel → retention or expectation.
2. Map the journey to value and attack the biggest drop, not the first step.
3. Rank the findings by impact on revenue. Each finding carries a named principle, the move and how to measure it.
4. Stop and let the user choose what to do.

## Rules

- **Numbers**: never invent them. Use a source, or mark as a hypothesis or `[TBD]`.
- **Law and regulation**: confirm in 2 official sources before writing.
- **Name the mechanism** (decoy, anchoring, loss aversion, Zeigarnik effect, Schwartz's levels of awareness). Naming the lever is half the value.
- Quotes from sources always short; the rest, paraphrased.

## Output: Product Brief (1 page)

1. Problem and evidence (with sources)
2. ICP: who pays and who uses
3. Proposition in 1 sentence and the contrast
4. Aha, activation event and time to value
5. Price and model (hypothesis)
6. Retention trigger
7. Scope of v1: inside and outside
8. Main channel and the plan for the first 10
9. 5 hypotheses and stopping criterion
10. Scorecard and verdict
11. Sources

**Format**:

- Read once: in the answer.
- To keep or share: a doc.
- Inside Forja: it becomes `product_brief.py`, read by the Vision Board, the PRD and the pitch.

**Natural next steps**: the `naming` skill (if there is no name yet), then `forja`.
