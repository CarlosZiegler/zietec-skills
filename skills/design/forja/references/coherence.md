# Coherence across screens: the single source of truth and the gate (since v2.17)

The per-artboard gates (links, bars, truncation, shifts, slop) say whether **each screen** is well made. None of them says whether the screens tell **the same story**. That is where a package with 0 FAIL everywhere still misleads: the flow follows one person and ends on the record of another, the total of the month is not the sum of the rows, the role that does not see health data shows up reading a report of pain. Whoever catches that is the one looking from outside, late and at a high cost.

The rule has two parts: **a single source of truth before any screen** and **a gate that checks the screens against it**, run before the blind evaluation.

```sh
python3 scripts/coherence_check.py --ws . --project app/project platform/project --json state/coherence.json
```

In a package with several canvases, pass **all** the `project` folders together: the person and the facts are the same in all of them.

## 1. What the project declares (`build/scenarios.py`)

It is an ordinary Python module. The screens read from it; no value is typed on the screen. What is derived (total for the period, expiry date, sum of the month) is **computed there**, with `assert` in the file itself, and goes into the facts.

```python
TODAY = (10, 3, 2027)                    # the day the story happens (day, month, year)
FEE, PACKAGE = 25.00, 1200.00

PEOPLE = {                               # who shows up on the screens; the key is the data-scenario of the artboards
    "ana": dict(name="Ana Souza", total=PACKAGE, period=round(PACKAGE + 12 * FEE, 2),
                paid_on=(10, 3, 2027), appointment=(15, 3, 2027)),
    "team": dict(name=""),               # team screens with no person in focus
}
FACTS = dict(catalog=[PACKAGE, 780.00], fee=FEE, sold_today=PACKAGE + 780.00)   # holds on any screen

FLOWS = [
    dict(id="01-buy", canvas="app", person="ana", role=None,
         task="You want the package of 4 appointments. Buy it and say by when the first appointment happens.",
         steps=[dict(artboard="A-Plans", person="", has=["R$ 1.200"]),
                dict(artboard="A-Pay", via="Comprar o pacote", has=["6x de R$ 200,00"]),
                dict(artboard="A-Paid", via="Pagar R$ 1.200", has=["Pagamento confirmado"], lacks=["Pagar R$"])]),
]

# optional (they can live in build/privacy.py)
MATRIX = {"Recepção": dict(health=False, payments=True, documents="only with a recorded reason")}   # role × data
SENSITIVE = dict(health=[r"diagn[oó]stico", r"\blaudo\b"], documents=[r"foto do documento"])          # how the data shows up in the text
```

The names of the structure are in English; the values (names of people, labels, texts in `has`/`lacks`/`via`) are in the base language of the product, exactly as the screens show them (the example is a Portuguese product).

| Name | What it is | How the gate reads it |
|---|---|---|
| `PEOPLE[id]` | a person and everything that is true about them | every number and every date inside the dictionary, at any level, is a **fact** of theirs; `name` is the name that shows on the screen |
| `FACTS` | what holds for everyone (catalog, fees, totals for the period) | same reading; `TODAY` goes in by itself |
| date | tuple `(day, month, year)`, `datetime.date` or text `"YYYY-MM-DD"` | the screen may show "10 mar", "10 de março de 2027", "10/03/2027", "Mar 10, 2027" |
| `FLOWS[i]` | `id`, `canvas` (if there is more than one), `person`, `role`, `task`, `steps` | see section 3 |
| step | `artboard`; `has` and `lacks` (texts the screen must have, or must not have yet); `via` (label of the action, on the previous screen, that leads here) or `jump` (reason, when there is no click: a notice arrived, a day went by); `person` and `role` only when they change on purpose | `person=""` = a screen with no data of a person (entry, public page) |
| `MATRIX[role][data]` | `True` sees it, `False` does not, text = sees it on a condition | the role is the `data-viewer-role` of the artboard |
| `SENSITIVE[data]` | expressions that give the data away in the text | a sentence that denies it ("the Front desk does not see reports") does not count |

## 2. What each artboard declares (attributes on the root)

| Attribute | When | What for |
|---|---|---|
| `data-scenario="<id>"` | every screen with data of a person | whose data it is; it links the artboard to the facts |
| `data-viewer-role="<role>"` | a product with more than one role | who is looking (the role the top of the screen shows) |
| `data-kind="notification"` \| `"lock-screen"` \| `"widget"` \| `"push"` | notices outside the app (or a file name `N-…`) | the rule of the discreet notice |
| `data-condition="<data>"` | the role sees the data only on a condition and this is the screen of that case | the condition also shows up written on the screen |
| `data-coherence="free"` | worst case, sample screen from another world | it leaves the fact check; say why in the note of the artboard |
| `data-coherence="skip"` on an element | calendar, chart axis, long history | the passage does not go into the text checked |

Counters and sums of the **same screen** are declared where they show up, because only whoever drew it knows what counts what:

```html
<h1 data-count="queue">2 in the queue</h1>       <!-- every data-count="queue" of the screen says the same number -->
<a data-item="queue" …>Ana Souza</a>             <!-- and the screen lists that many items (or says "showing 5 of 18") -->
<b data-sum="day">R$ 1.980</b> = <span data-installment="day">R$ 1.200</span> + <span data-installment="day">R$ 780</span>
```

## 3. What the gate checks

| Rule | What it fails |
|---|---|
| `flow-missing-artboard` | a step points to an artboard that does not exist |
| `flow-person` | the artboard of a step belongs to another person (or does not say whose it is) |
| `flow-role` | the role of the artboard is not that of the flow |
| `flow-state` | a `has` is missing, or a `lacks` is already on the screen |
| `flow-click` | the previous screen does not have the `via` action leading to this one |
| `flow-device` | the flow mixes widths (the person uses a single device) |
| `flow-no-after` | the last step does not say what the person sees after the last action |
| `value-outside-facts`, `date-outside-facts` | on an artboard with `data-scenario`, a money value or a date that is not in the person's facts or in `FACTS` |
| `installment-x-total` | "6x de R$ 215,00" on a screen whose total is R$ 1.200 |
| `percent-x-base` | "10% de R$ 1.200 = R$ 130,00" |
| `weekday` | "ter, 15 mar" (Tue, Mar 15) on a day that is a Monday |
| `counters`, `sum` | two equal `data-count` with different numbers; a number different from the quantity of `data-item`; parts that do not add up to the total |
| `indiscreet-notice` | notification, lock screen or widget with the name of a person next to sensitive data |
| `role-x-data` | name (or a person's screen) + sensitive data on a screen of a role the matrix denies, or without the declared condition |
| `unknown-scenario`, `no-people`, `no-flows`, `no-single-source` | the contract is half done |

Warnings (WARN): `flow-no-click` (step without `via` or `jump`), `counters-text` ("none late" and "1 late" on the same screen, with no mark), `no-sensitive`, `unknown-role`.

The script reads the **initial state** of each artboard, with the holes filled by its `renderVals()`, like the layout gates. It prints how many artboards, flows, steps and facts it measured; 0 FAIL without measuring does not count. `delivery_check.py` requires `state/coherence.json` with 0 FAIL.

## 4. The three families that fail most

They are the three the blind evaluation found most in packages with every per-artboard gate at 0 FAIL. Written as a rule **after** the screens, they catch dozens of artboards already published; written **before**, they catch the error in the first round, and the evaluation is left with what only a person sees.

**Flow continuity.** Each screen is drawn in its batch, with the example that was at hand; in the flow, the task follows Ana and the final screenshot is Bia's, the top shows another role, the item sent disappears from the queue of whoever approves. The most common form is **the screen that comes after is missing**: the action exists ("Send for review", "Publish", "Pay") and nobody drew what the person sees next. That is why every flow is declared with the state of each step, and the last step always says what is seen after the last action. A single artboard does not serve four moments: the state "already replied" is another artboard.

**Aggregates that do not add up.** The total of the month typed on one screen and the rows typed on another; "Today 4" with three orders in the list; the card installment computed on the price without the item the person added. The fix is not to get the number right on the screen: it is to make the aggregate **come from the parts** in `scenarios.py` (a list of orders, and the total is its sum, with `assert`) and to mark on the screen what counts what (`data-count`, `data-sum`).

**Role × data.** The matrix of who sees what is drawn on one page and forgotten on the others: whoever attends comments on health data their role does not see, the administrator opens the full menu, the notice on the lock screen brings the name and the subject. The matrix lives in a single place (`MATRIX`), every artboard says the role of whoever is looking, and what is said one way on one screen ("only you and your doctor see this") is the same sentence, coming from the same file, on all of them.

## 5. Product rules

What belongs to the domain does not go into the skill's script. It stays in `build/gates/coherence_rules.py`, which the gate loads if it exists:

```python
import re

def rules(artboards, scenarios, F, W):
    """artboards[name] = dict(text, blocks, src, scenario, role, kind, width, lang, links, canvas…). Returns how many facts it measured."""
    n = 0
    for name, b in artboards.items():
        for m in re.finditer(r"Taxa de agendamento:? R\$ [\d.,]+(.{0,12})", b["text"]):
            n += 1
            if "por mês" not in m.group(1):
                F("rate-without-period", name, "the booking fee shows without “por mês”")
    return n
```

With more than one canvas, the key is `canvas/name`. Examples of what usually lives here: the price of each channel, the single sentence of a deadline rule, what each plan gives, the name of a role.

## 6. How to use it throughout the build

1. **Before any canvas of screens**: `scenarios.py` with the people, the facts and the flows (`delivery_check.py --phase start` requires it). The flows come from the flows of the PRD; the tasks are the ones the evaluation will use.
2. **At each batch of screens**: run the gate. A rule that fails on 40 artboards is one fix in `scenarios.py` or in the kit, not 40 edits.
3. **New rule** (of the product, or after a finding of the evaluation): run it first against what is already published, sort out the false positives of the rule, and only then touch an artboard. A rule that is too broad teaches people to ignore the gate.
4. **New rule that catches another canvas already published**: fix it there too, in the same round (`batch.py <canvas> <batch> --ids …`), or list it as pending with the reason. It never stays only on the canvas at hand.
5. **Before the blind evaluation**: 0 FAIL, and the screenshots come from the same list of flows (`screenshots.py --flows`, in `blind-evaluation.md`).
