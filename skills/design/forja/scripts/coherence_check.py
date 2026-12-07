# -*- coding: utf-8 -*-
"""Forja · coherence_check: what the per-artboard gates do not see (v2.17). Contract in references/coherence.md.

Each artboard can be right and the product still contradict itself from one screen to the next: the flow follows one
person and the final screenshot is of another, the total is not the sum of the parts, the role that does not see a piece
of data shows up with it on the screen. This gate reads the text the person sees on each artboard (initial state, holes
filled) and checks it against the project's single source of truth:

  build/scenarios.py  PEOPLE (who appears and the facts of each one), FACTS (what holds on any screen: catalog,
                      rates, today), FLOWS (person, role, artboards in order, expected state at each step) and,
                      optional, MATRIX (role × data) and SENSITIVE (how each sensitive piece of data shows in the text).
  each artboard       data-scenario="<person id>", data-viewer-role="<role of who is looking>",
                      data-kind="notification|lock-screen|widget" when that is the case; data-coherence="free" takes the
                      artboard out of the fact check (worst case), data-coherence="skip" on an element takes that part
                      out (calendar, chart).

Rules (FAIL, except where WARN is written):
  flow-missing-artboard · flow-person · flow-role · flow-state (has / lacks) · flow-click (via) · flow-device ·
  flow-no-after (the last step says what is seen after the last action) · flow-no-click (WARN) · flow-no-task (WARN)
  value-outside-facts · date-outside-facts      every money value and every date of an artboard with data-scenario
  installment-x-total · percent-x-base · weekday
  counters (data-count, data-item) · sum (data-sum, data-installment) · counters-text (WARN)
  indiscreet-notice    notification, lock screen or widget with a person's name next to sensitive data
  role-x-data          name + sensitive data on a screen of a role the MATRIX does not authorize (or only on a condition)
  unknown-scenario · no-people · no-flows
Product rules: build/gates/coherence_rules.py, if it exists, with `def rules(artboards, scenarios, F, W)`.

Usage: python3 scripts/coherence_check.py --ws . --project app/project [platform/project …] [--json state/coherence.json]
       (in a package split over several canvases, pass all the folders: the person and the facts are the same in all)
Exits with code 1 if there is a FAIL. Prints how many artboards, flows, steps and facts it measured: 0 FAIL without
measuring does not count.
"""
import argparse, datetime, glob, html, importlib.util, json, os, re, sys
from html.parser import HTMLParser

_S = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- single source of truth


def load_module(path, name):
    """Imports a project module by path (its folder joins the import path: scenarios may import siblings)."""
    d = os.path.dirname(os.path.abspath(path))
    if d not in sys.path:
        sys.path.insert(0, d)
    spec = importlib.util.spec_from_file_location(name, path)
    m = importlib.util.module_from_spec(spec); sys.modules[name] = m; spec.loader.exec_module(m)
    return m


def as_date(v):
    """(day, month, year) from a tuple, a date or a YYYY-MM-DD text; otherwise None."""
    if isinstance(v, (datetime.date, datetime.datetime)):
        return (v.day, v.month, v.year)
    if isinstance(v, (tuple, list)) and len(v) == 3 and all(isinstance(x, int) and not isinstance(x, bool) for x in v) \
            and 1 <= v[0] <= 31 and 1 <= v[1] <= 12 and v[2] >= 1900:
        return tuple(v)
    if isinstance(v, str):
        m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", v.strip())
        if m:
            return (int(m.group(3)), int(m.group(2)), int(m.group(1)))
    return None


def facts_of(obj, values=None, dates=None):
    """Collects every number and every date inside a structure (dict, list, tuple), at any level."""
    values = set() if values is None else values
    dates = set() if dates is None else dates
    d = as_date(obj)
    if d:
        dates.add(d)
    elif isinstance(obj, bool) or obj is None:
        pass
    elif isinstance(obj, (int, float)):
        values.add(round(float(obj), 2))
    elif isinstance(obj, dict):
        for v in obj.values():
            facts_of(v, values, dates)
    elif isinstance(obj, (list, tuple, set)):
        for v in obj:
            facts_of(v, values, dates)
    return values, dates


# ---------------------------------------------------------------- visible text

BLOCK = {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article", "header", "footer", "nav", "main", "button",
         "label", "summary", "details", "dt", "dd", "figcaption", "table", "ul", "ol", "br", "blockquote", "form", "aside", "caption"}
MUTE = {"style", "script", "svg", "template", "helmet", "title"}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
MARKS = ("data-count", "data-item", "data-sum", "data-installment")


class Text(HTMLParser):
    """Blocks of visible text, in order; skips style, script, svg, anything `hidden` and anything with data-coherence="skip"."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocks, self.current, self.stack, self.attr_text, self.links, self.link = [], [], [], [], [], None
        self.marks = []   # (attribute, key, text) of data-count, data-item, data-sum, data-installment
        self.open_marks = []

    def _close(self):
        t = re.sub(r"\s+", " ", "".join(self.current)).strip()
        if t:
            self.blocks.append(t)
        self.current = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        mute = tag in MUTE or "hidden" in a or a.get("data-coherence") == "skip" or re.search(r"display\s*:\s*none", a.get("style") or "")
        if tag in BLOCK:
            self._close()
        for k in ("value", "alt", "aria-label", "placeholder"):
            if a.get(k) and not (tag == "input" and a.get("type") == "hidden"):
                self.attr_text.append(a[k])
        if tag == "input" and a.get("value") and a.get("type") not in ("hidden", "checkbox", "radio") and not self._mute():
            self.current.append(" " + a["value"] + " ")
        if tag == "td" or tag == "th":
            self.current.append(" · ")
        self.current.append(" ")   # an element boundary separates: "<b>R$ 91,70</b><span>10% de…</span>" are two texts, not "91,7010%"
        if self.link:
            self.link[1].append(" ")
        for m in self.open_marks:
            m[2].append(" ")
        if tag in VOID:
            self.marks += [(k, a[k], a.get("alt") or "") for k in MARKS if k in a]
            return
        self.stack.append((tag, bool(mute)))
        if tag == "a" and a.get("href"):
            self.link = [re.sub(r"[#?].*$", "", a["href"]), []]
        for k in MARKS:
            if k in a:
                self.open_marks.append([k, a[k], [], len(self.stack)])

    def handle_endtag(self, tag):
        for i in range(len(self.stack) - 1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break
        for m in [m for m in self.open_marks if m[3] > len(self.stack)]:
            self.marks.append((m[0], m[1], re.sub(r"\s+", " ", "".join(m[2])).strip())); self.open_marks.remove(m)
        self.current.append(" ")
        if self.link:
            self.link[1].append(" ")
        for m in self.open_marks:
            m[2].append(" ")
        if tag == "a" and self.link:
            self.links.append((self.link[0], re.sub(r"\s+", " ", "".join(self.link[1])).strip())); self.link = None
        if tag in BLOCK:
            self._close()

    def _mute(self):
        return any(m for _, m in self.stack)

    def handle_data(self, data):
        if self._mute():
            return
        self.current.append(data)
        if self.link:
            self.link[1].append(data)
        for m in self.open_marks:
            m[2].append(data)


def read_artboards(folders):
    """{(canvas, name): artboard}. The initial state comes from the logic's renderVals() (node), as in the layout gates."""
    sys.path.insert(0, _S)
    import preview as P, overlap_check as O
    sys.path.remove(_S); sys.path.append(_S)
    import tempfile
    js = os.path.join(tempfile.gettempdir(), "forja_coh_ctx_%d.js" % os.getpid()); open(js, "w").write(O.CTX_JS)
    out = {}
    for p in folders:
        ap = os.path.abspath(p)
        canvas = os.path.basename(os.path.dirname(ap)) if os.path.basename(ap) == "project" else os.path.basename(ap)
        for f in sorted(glob.glob(os.path.join(p, "*.dc.html"))):
            src = open(f, encoding="utf-8").read(); name = os.path.basename(f)[:-8]
            m = re.search(r"<x-dc>(.*)</x-dc>", src, re.S)
            body = m.group(1) if m else src
            if "{{" in body or "<sc-" in body:
                try:
                    body = P.fill(body, O.ctx_of(f, js))
                except Exception:
                    body = re.sub(r"\{\{[^}]*\}\}", " ", body)
            tx = Text(); tx.feed(body); tx.close(); tx._close()
            g = lambda rx: (re.search(rx, src) or [None, ""])[1]
            w = re.search(r'"\$preview": ?\{"width": ?(\d+)', src)
            out[(canvas, name)] = dict(name=name, canvas=canvas, file=f, src=src, blocks=tx.blocks, text=" ".join(tx.blocks),
                                       all=" ".join(tx.blocks + tx.attr_text), links=tx.links, marks=tx.marks,
                                       scenario=g(r'data-scenario="([^"]*)"'), role=g(r'data-viewer-role="([^"]*)"'), kind=g(r'data-kind="([^"]*)"'),
                                       condition=g(r'data-condition="([^"]*)"'), free='data-coherence="free"' in src,
                                       title=g(r"<title>([^<]*)</title>"), width=int(w.group(1)) if w else 0,
                                       lang=(g(r'<html[^>]*\blang="([a-zA-Z]{2})') or "en").lower())
    try:
        os.remove(js)
    except OSError:
        pass
    return out


# ---------------------------------------------------------------- money and dates in the text

CURRENCY = r"(?:R\$|US\$|A\$|C\$|€|£|\$|CHF)"
NUM = r"\d{1,3}(?:[.,  ]\d{3})+(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?"
RX_MONEY = re.compile(rf"(?:{CURRENCY})\s?({NUM})|({NUM})\s?(?:€|EUR\b|CHF\b)")
MONTHS = {
    "pt": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro|jan fev mar abr mai jun jul ago set out nov dez",
    "en": "january february march april may june july august september october november december|jan feb mar apr may jun jul aug sep oct nov dec",
    "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre|ene feb mar abr may jun jul ago sep oct nov dic",
    "de": "januar februar märz april mai juni juli august september oktober november dezember|jan feb mär apr mai jun jul aug sep okt nov dez",
}
WEEKDAYS = {   # Monday = 0; abbreviation or full name, never a loose prefix ("terminar" is not "terça")
    "pt": ["seg(?:unda)?(?:-feira)?", "ter(?:[çc]a)?(?:-feira)?", "qua(?:rta)?(?:-feira)?", "qui(?:nta)?(?:-feira)?", "sex(?:ta)?(?:-feira)?", "s[áa]b(?:ado)?", "dom(?:ingo)?"],
    "en": ["mon(?:day)?", "tue(?:s|sday)?", "wed(?:nesday)?", "thu(?:r|rs|rsday)?", "fri(?:day)?", "sat(?:urday)?", "sun(?:day)?"],
    "es": ["lun(?:es)?", "mar(?:tes)?", "mi[ée](?:rcoles)?", "jue(?:ves)?", "vie(?:rnes)?", "s[áa]b(?:ado)?", "dom(?:ingo)?"],
    "de": ["mo(?:ntag)?", "di(?:enstag)?", "mi(?:ttwoch)?", "do(?:nnerstag)?", "fr(?:eitag)?", "sa(?:mstag)?", "so(?:nntag)?"],
}


def number(t, lang):
    t = re.sub(r"[  \s]", "", t)
    dec, thou = (".", ",") if lang == "en" else (",", ".")
    if dec not in t and thou in t and len(t.rsplit(thou, 1)[1]) != 3:   # "34.90" in a Portuguese text: it is a decimal
        dec, thou = thou, dec
    return round(float(t.replace(thou, "").replace(dec, ".")), 2)


def money(t, lang):
    """[(value, start, end, text)] of each money value."""
    return [(number(m.group(1) or m.group(2), lang), m.start(), m.end(), m.group(0)) for m in RX_MONEY.finditer(t)]


def dates_in(t, lang):
    """[((day, month, year or None), start, end, text)] of each date with day and month."""
    names = {}
    for group in MONTHS.get(lang, MONTHS["en"]).split("|"):
        for i, n in enumerate(group.split()):
            names[n] = i + 1
    alt = "|".join(sorted(names, key=len, reverse=True))
    out = []
    for m in re.finditer(rf"\b(\d{{1,2}})(?:º|°|\.)?\s+(?:de\s+)?({alt})\b\.?(?:,?\s+(?:de\s+)?((?:19|20)\d{{2}})\b)?", t, re.I):
        out.append(((int(m.group(1)), names[m.group(2).lower()], int(m.group(3)) if m.group(3) else None), m.start(), m.end(), m.group(0)))
    if lang == "en":
        for m in re.finditer(rf"\b({alt})\b\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?:,?\s+((?:19|20)\d{{2}})\b)?", t, re.I):
            out.append(((int(m.group(2)), names[m.group(1).lower()], int(m.group(3)) if m.group(3) else None), m.start(), m.end(), m.group(0)))
    for m in re.finditer(r"\b(\d{1,2})[/.](\d{1,2})[/.](\d{4})\b", t):
        a, b = int(m.group(1)), int(m.group(2))
        d, month = (b, a) if lang == "en" and "/" in m.group(0) else (a, b)
        if 1 <= d <= 31 and 1 <= month <= 12:
            out.append(((d, month, int(m.group(3))), m.start(), m.end(), m.group(0)))
    return [(x[0], x[1], x[2], x[3].rstrip(".,")) for x in out if 1 <= x[0][0] <= 31]


def near(v, values, tol=0.006):
    return any(abs(v - f) <= tol for f in values)


# ---------------------------------------------------------------- the gate

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ws", default=".")
    ap.add_argument("--scenarios", default="", help="default: <ws>/build/scenarios.py")
    ap.add_argument("--project", nargs="*", default=[], help="project folders (all of the package); default: <ws>/project or <ws>/*/project")
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    ws = a.ws
    findings, by_rule, measured = [], {}, 0

    def F(rule, artboard, msg):
        findings.append(("FAIL", rule, artboard, msg)); by_rule[rule] = by_rule.get(rule, 0) + 1

    def W(rule, artboard, msg):
        findings.append(("WARN", rule, artboard, msg))

    cpath = a.scenarios or os.path.join(ws, "build", "scenarios.py")
    if not os.path.exists(cpath):
        print(f"FAIL no-single-source  {cpath} does not exist: example people, facts and flows live in one file (references/coherence.md)")
        sys.exit(1)
    SC = load_module(cpath, "scenarios")
    pv = os.path.join(os.path.dirname(cpath), "privacy.py")
    PV = load_module(pv, "privacy") if os.path.exists(pv) else None
    get = lambda name, default: getattr(SC, name, getattr(PV, name, default) if PV else default)
    PEOPLE, FLOWS = getattr(SC, "PEOPLE", {}), getattr(SC, "FLOWS", [])
    MATRIX, SENS = get("MATRIX", {}), get("SENSITIVE", {})
    if not PEOPLE:
        F("no-people", "scenarios.py", "PEOPLE is empty or missing: declare who appears on the screens and the facts of each one")
    if not FLOWS:
        F("no-flows", "scenarios.py", "FLOWS is empty or missing: declare each flow (person, role, artboards in order, state at each step)")
    gv, gd = facts_of(getattr(SC, "FACTS", {}))
    today = as_date(getattr(SC, "TODAY", None))
    if today:
        gd.add(today)
    ref = datetime.date(today[2], today[1], today[0]) if today else datetime.date.today()

    def years_of(d, month):
        """A date without a year on the screen: the year that puts it near the story's TODAY counts (~6 months before to ~13 after)."""
        out = []
        for y in (ref.year - 1, ref.year, ref.year + 1):
            try:
                if -200 <= (datetime.date(y, month, d) - ref).days <= 400:
                    out.append(y)
            except ValueError:
                pass
        return out or [ref.year]
    facts = {k: facts_of(v) for k, v in PEOPLE.items()}
    names = sorted({str(v.get("name", "")).strip() for v in PEOPLE.values() if isinstance(v, dict) and v.get("name")}, key=len, reverse=True)
    first_names = sorted({n.split()[0] for n in names if len(n.split()[0]) >= 3})
    has_name = lambda t: next((n for n in names + first_names if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", t)), None)

    folders = a.project or ([os.path.join(ws, "project")] if os.path.isdir(os.path.join(ws, "project")) else sorted(glob.glob(os.path.join(ws, "*", "project"))))
    B = read_artboards(folders)
    by_name = {}
    for (cv, n), b in B.items():
        by_name.setdefault(n, []).append(b)

    def find(name, canvas=None):
        c = [b for b in by_name.get(name, []) if not canvas or b["canvas"] == canvas]
        return c[0] if c else None

    # ---------- 1. flows: the same person, the same role, the same device, and the state that follows from the click
    nsteps = 0
    for fx in FLOWS:
        fid = fx.get("id") or fx.get("folder") or "?"
        steps = fx.get("steps", [])
        if not fx.get("task"):
            W("flow-no-task", fid, "no `task`: it is the text the blind evaluation hands over, written the way the person would say it")
        prev, widths = None, set()
        for i, st in enumerate(steps):
            nsteps += 1; measured += 1
            n = st.get("artboard") or st.get("id")
            b = find(n, fx.get("canvas"))
            if not b:
                F("flow-missing-artboard", n, f"{fid}, step {i + 1}: the artboard does not exist" + (f" on the canvas {fx['canvas']}" if fx.get("canvas") else "")); prev = None
                continue
            widths.add(b["width"])
            person = st["person"] if "person" in st else fx.get("person")
            if person is not None:
                measured += 1
                ok = {person} | set(fx.get("people", []))
                if person == "" and b["scenario"]:
                    pass   # step declared without a person (entry, public page): the artboard may or may not have one
                elif person and not b["scenario"]:
                    F("flow-person", n, f"{fid}, step {i + 1}: the artboard does not say whose data it shows (data-scenario=\"{person}\" is missing)")
                elif person and b["scenario"] not in ok:
                    F("flow-person", n, f"{fid}, step {i + 1}: the flow follows “{person}” and the artboard belongs to “{b['scenario']}”")
            role = st["role"] if "role" in st else fx.get("role")
            if role is not None and (role or b["role"]):
                measured += 1
                if (b["role"] or "") != role:
                    F("flow-role", n, f"{fid}, step {i + 1}: the artboard is of the role “{b['role'] or 'none'}”; the step is of “{role or 'none (entry screen)'}”")
            for t in st.get("has", []):
                measured += 1
                if t not in b["all"]:
                    F("flow-state", n, f"{fid}, step {i + 1}: “{t}” is missing, and it follows from the previous step")
            for t in st.get("lacks", []):
                measured += 1
                if t in b["all"]:
                    F("flow-state", n, f"{fid}, step {i + 1}: “{t}” could not be here yet")
            if i > 0 and prev:
                labels = [lab for href, lab in prev["links"] if os.path.basename(href) == n + ".dc.html"]
                if st.get("via"):
                    measured += 1
                    if not any(st["via"] in r for r in labels):
                        F("flow-click", n, f"{fid}, step {i + 1}: in {prev['name']} there is no “{st['via']}” leading to this screen (links to here: {[r[:40] for r in labels[:3]] or 'none'})")
                elif not st.get("jump"):
                    W("flow-no-click", n, f"{fid}, step {i + 1}: say the action that brings the person here (via=\"label\") or the reason for the jump (jump=\"…\")")
            prev = b
        measured += 2
        if len(widths) > 1 and not fx.get("widths"):
            F("flow-device", fid, f"the flow mixes widths {sorted(widths)}: the person uses a single device (or declare widths=[…] with the reason)")
        if steps and not steps[-1].get("has"):
            F("flow-no-after", fid, "the last step does not declare `has`: it must say what the person sees after the last action (does the after screen exist?)")

    # ---------- 2. facts per person, sums, calendar, counters
    free = 0
    for (cv, n), b in sorted(B.items()):
        lang, t = b["lang"], b["text"]
        mon, dts = money(t, lang), dates_in(t, lang)
        installments = []   # (n, value, position)
        for m in re.finditer(r"\b(\d{1,2})\s?x\s+(?:de\s+|of\s+|à\s+|zu\s+je\s+)?", t):   # "6x de R$ …"; "12 × R$ …" is a calculation, not an installment
            v = next((d for d in mon if d[1] == m.end()), None)
            if v:
                installments.append((int(m.group(1)), v[0], v[1], m.start()))
        # installment × n = a total on the same screen
        for np_, v, pos, start in installments:
            if re.search(r"(?i)juros|interest|zinsen|inter[eé]s", t[start:start + 90]):
                continue
            others = [d[0] for d in mon if d[1] != pos and d[0] > v + 0.005]
            if not others:
                continue
            measured += 1
            if not any(abs(np_ * v - o) <= 0.005 * np_ + 0.006 for o in others):
                F("installment-x-total", n, f"{np_}x of {v:.2f} = {np_ * v:.2f}, and no value on the screen is that total (the screen shows {sorted(set(others))[:5]})")
        # percentage × base = value, in the same block
        for bl in b["blocks"]:
            dv = money(bl, lang)
            for m in re.finditer(r"(?<![\d.,])(\d{1,3}(?:[.,]\d+)?)\s?%\s+(?:de|do|da|sobre|of|on|von|auf|del)\s+(?:o\s+|a\s+)?", bl):
                base = next((d for d in dv if d[1] == m.end()), None)
                others = [d[0] for d in dv if base and d[1] != base[1]]
                if not base or not others:
                    continue
                measured += 1
                exp = round(float(m.group(1).replace(",", ".")) / 100 * base[0], 2)
                if not any(abs(o - exp) <= 0.011 or abs(o - (base[0] - exp)) <= 0.011 for o in others):
                    F("percent-x-base", n, f"{m.group(1)}% of {base[0]:.2f} = {exp:.2f} (or {base[0] - exp:.2f} with the discount); the block shows {others[:4]}: “{bl[:80]}”")
        # weekday × date
        wd = WEEKDAYS.get(lang, WEEKDAYS["en"])
        for (d, month, year), start, end, txt in dts:
            before = t[max(0, start - 18):start].lower()
            m = re.search(r"(?<!\w)(" + "|".join(wd) + r")\.?,?\s*(?:dia\s+|den\s+|the\s+)?$", before)
            if not m:
                continue
            measured += 1
            day = next(i for i, w in enumerate(wd) if re.fullmatch(w, m.group(1)))
            ok, cand = False, [year] if year else years_of(d, month)
            for y in cand:
                try:
                    ok = ok or datetime.date(y, month, d).weekday() == day
                except ValueError:
                    pass
            if not ok:
                F("weekday", n, f"“{m.group(1)}, {txt}” does not match the calendar of {' or '.join(map(str, cand))}" + ("" if today or year else " (declare TODAY in scenarios.py to fix the year)"))
        # declared counters
        counts, items, sums, parts = {}, {}, {}, {}
        for attr, k, tx in b["marks"]:
            if attr == "data-item":
                items[k] = items.get(k, 0) + 1
            elif attr == "data-count":
                of = re.search(r"\b(\d+)\s+(?:de|of|von)\s+(\d+)\b", tx)
                num = re.search(r"\d+(?:[.,]\d{3})*", tx)
                zero = re.search(r"(?i)\b(nenhum|nenhuma|zero|none|no|kein\w*|ningún|ninguna)\b", tx)
                v = (int(of.group(2)), int(of.group(1))) if of else ((int(re.sub(r"\D", "", num.group(0))), None) if num else ((0, None) if zero else None))
                if v:
                    counts.setdefault(k, []).append((v, tx))
            else:
                dv = money(tx, lang); num = re.search(NUM, tx)
                v = dv[0][0] if dv else (number(num.group(0), lang) if num else None)
                if v is not None:
                    (sums if attr == "data-sum" else parts).setdefault(k, []).append(v)
        for k, vs in counts.items():
            measured += 1
            if len({v[0][0] for v in vs}) > 1:
                F("counters", n, f"“{k}” shows different numbers on the same screen: " + " × ".join(f"“{tx[:30]}”" for _, tx in vs[:4]))
            if k in items:
                total, showing = vs[0][0]
                expected = showing if showing is not None else total
                if items[k] != expected:
                    F("counters", n, f"“{vs[0][1][:30]}” and the screen lists {items[k]} item(s) of “{k}” (or say “showing X of N”)")
        for k, tot in sums.items():
            if k in parts:
                measured += 1
                if abs(sum(parts[k]) - tot[0]) > 0.011:
                    F("sum", n, f"“{k}”: the {len(parts[k])} parts add up to {sum(parts[k]):.2f} and the total on the screen is {tot[0]:.2f}")
        for m in re.finditer(r"(?i)\b(?:nenhum|nenhuma|0|zero|none|kein\w*)\s+([a-zà-ú]{5,})", t):
            stem = re.sub(r"(s|es)$", "", m.group(1).lower())
            m2 = re.search(r"(?i)\b([1-9]\d*)\s+" + re.escape(stem) + r"(?:s|es)?\b", t)
            if m2:
                W("counters-text", n, f"“{m.group(0)}” and “{m2.group(0)}” on the same screen: check whether they talk about the same set (mark it with data-count for the gate to measure)")
        # facts of the person
        person = b["scenario"]
        if b["free"]:
            free += 1
        elif person:
            if person not in PEOPLE:
                F("unknown-scenario", n, f"data-scenario=\"{person}\" is not in PEOPLE")
            else:
                pvals, pdts = facts[person][0] | gv, facts[person][1] | gd
                inst_pos = {p[2] for p in installments}
                for v, start, end, txt in mon:
                    measured += 1
                    if v == 0 or start in inst_pos or near(v, pvals):
                        continue
                    if v == int(v) and not re.search(r"[.,]\d{1,2}$", txt) and any(abs(f - v) < 0.5 for f in pvals):
                        continue   # value shown without cents
                    F("value-outside-facts", n, f"{txt} is not in the facts of “{person}” nor in FACTS: the value comes from scenarios.py, it is not typed on the screen")
                for (d, month, year), start, end, txt in dts:
                    measured += 1
                    if not any(fd[0] == d and fd[1] == month and (year is None or fd[2] == year) for fd in pdts):
                        F("date-outside-facts", n, f"{txt} is not in the facts of “{person}” nor in FACTS (and it is not TODAY)")

    # ---------- 3. notices, lock screen and widget; role × data
    if (MATRIX or any(b["kind"] for b in B.values())) and not SENS:
        W("no-sensitive", "scenarios.py", "SENSITIVE is missing: without it the gate measures neither indiscreet notices nor role × data")
    sens_rx = {k: [re.compile(x, re.I) for x in v] for k, v in SENS.items()}
    NEGATION = re.compile(r"(?i)(?<!\w)(não|nao|nunca|nem|ninguém|fechad[oa]s?|not|never|kein\w*|nicht|tampoco|jamás)(?!\w)")
    mz = {str(k).casefold(): v for k, v in MATRIX.items()}
    for (cv, n), b in sorted(B.items()):
        sentences = [f for bl in b["blocks"] for f in re.split(r"(?<=[.!?;])\s+", bl)]
        affirmative = [f for f in sentences if not NEGATION.search(f)]
        mark = lambda data: next((m.group(0) for f in affirmative for rx in sens_rx.get(data, []) for m in [rx.search(f)] if m), None)
        notice = b["kind"] in ("notification", "lock-screen", "lock", "widget", "push") or re.match(r"N-", n) \
            or re.search(r"(?i)notifica|tela de bloqueio|lock ?screen|sperrbildschirm|widget|\bpush\b", b["title"])
        if notice and sens_rx:
            measured += 1
            who = has_name(b["text"])
            data = next((d for d in sens_rx if mark(d)), None)
            if who and data:
                F("indiscreet-notice", n, f"notice with the name “{who}” next to sensitive data ({data}: “{mark(data)[:40]}”): whoever is next to the device reads it; say only that there is something to see")
        role = (b["role"] or "").casefold()
        if MATRIX and b["role"]:
            if role not in mz:
                W("unknown-role", n, f"data-viewer-role=\"{b['role']}\" is not in the MATRIX")
                continue
            has_person = bool(b["scenario"] and str(PEOPLE.get(b["scenario"], {}).get("name", ""))) or bool(has_name(b["text"]))
            for data, sees in mz[role].items():
                if sees is True or data not in sens_rx:
                    continue
                measured += 1
                found = mark(data)
                if not found or not has_person:
                    continue
                if sees is False or sees is None:
                    F("role-x-data", n, f"the role “{b['role']}” does not see “{data}” in the matrix, and the screen shows “{found[:40]}” next to a person")
                elif data not in re.split(r"[ ,]+", b["condition"] or ""):
                    F("role-x-data", n, f"the role “{b['role']}” only sees “{data}” on a condition ({sees}); the screen shows “{found[:40]}” without declaring the case (data-condition=\"{data}\" and the condition said on the screen)")

    # ---------- 4. product rules
    rp = os.path.join(os.path.dirname(cpath), "gates", "coherence_rules.py")
    own = 0
    if os.path.exists(rp):
        try:
            R = load_module(rp, "coherence_rules")
            before = len(findings)
            own = R.rules({n: b for (cv, n), b in B.items()} if len({cv for cv, _ in B}) == 1 else {f"{cv}/{n}": b for (cv, n), b in B.items()}, SC, F, W) or 0
            measured += int(own) if isinstance(own, int) else len(findings) - before
        except Exception as e:   # a broken rule must not become 0 FAIL
            F("project-rules", "coherence_rules.py", f"error running rules(): {type(e).__name__}: {e}")

    nf = sum(1 for x in findings if x[0] == "FAIL"); nw = len(findings) - nf
    print(f"coherence_check · {len(B)} artboards in {len(folders)} folder(s) · {len(PEOPLE)} people · {len(FLOWS)} flows ({nsteps} steps) · {measured} facts measured"
          + (f" · {free} free artboards (data-coherence)" if free else "") + (f" · product rules: {rp}" if os.path.exists(rp) else ""))
    seen = {}
    for lvl, rule, pr, msg in sorted(findings, key=lambda x: (x[0] != "FAIL", x[1], x[2])):
        seen[(lvl, rule)] = seen.get((lvl, rule), 0) + 1
        if seen[(lvl, rule)] <= 25:
            print(f"{lvl:4} {rule:22} {pr}: {msg}")
    for (lvl, rule), k in seen.items():
        if k > 25:
            print(f"{lvl:4} {rule:22} … and {k - 25} more (full list in --json)")
    print(f"\n{nf} FAIL, {nw} WARN")
    if measured == 0:
        print("WARNING: nothing was measured (0 FAIL without measuring does not count): check the folders and scenarios.py")
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        json.dump({"when": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "artboards": len(B), "people": len(PEOPLE), "flows": len(FLOWS),
                   "steps": nsteps, "measured": measured, "fail": nf, "warn": nw, "by_rule": by_rule,
                   "findings": [dict(level=l, rule=r, artboard=p, msg=m) for l, r, p, m in findings]}, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
