# -*- coding: utf-8 -*-
"""Forja · test product for the gates. Generates a small project/ with good artboards and artboards with planted
defects, and a build/laws.py with one good law and one bad one. tests/run.py runs the gates and checks that each
planted defect shows up and that the good artboards pass.

Usage: python3 tests/fixture.py <folder>   (creates <folder>/project and <folder>/build)
"""
import json, os, sys

KIT = """body{margin:0;font-family:Inter,system-ui,sans-serif;color:#15171b}
h1,h2{text-wrap:balance}
:focus-visible{outline:2px solid #0b6e4f;outline-offset:2px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 18px;border:0;border-radius:12px;background:#15171b;color:#fff;font:600 16px Inter,system-ui;cursor:pointer;transition:transform 160ms cubic-bezier(.23,1,.32,1)}
.btn:active{transform:scale(.97)}
.tn{font-variant-numeric:tabular-nums}
.lnk{color:#0b6e4f}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;transition-duration:.01ms!important}}"""


def board(title, body, logic, w=390, h=844, lang="en", extra_css=""):
    props = json.dumps({"$preview": {"width": w, "height": h}})
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
{KIT}
{extra_css}
</style>
</helmet>
<div style="width: {w}px; height: {h}px; box-sizing: border-box; padding: 24px 20px; display: flex; flex-direction: column; gap: 16px; background: #f4f5f7; overflow-y: auto">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{props}'>
{logic}
</script>
</body>
</html>
"""


BOARDS = {
    # good: toggle with a stable width (the price has tabular-nums and a minimum width), link to the list
    "Main.dc.html": board("Home", """<h1 style="margin: 0; font-size: 34px">Orders of the day</h1>
<p style="margin: 0; color: #4a505a">See what comes in today and confirm with one tap.</p>
<div role="group" aria-label="Period" style="display: flex; gap: 8px">
<button class="btn" type="button" aria-pressed="{{ monthly }}" onClick="{{ pickM }}">Monthly</button>
<button class="btn" type="button" aria-pressed="{{ yearly }}" onClick="{{ pickY }}">Yearly</button>
</div>
<p class="tn" style="margin: 0; font-size: 28px; min-width: 120px">{{ price }}</p>
<a class="btn" href="M-List.dc.html">See orders</a>""",
        """class Component extends DCLogic {
  renderVals() {
    const y = !!(this.state && this.state.yearly);
    return { monthly: !y, yearly: y, price: y ? '€290' : '€29',
      pickM: () => this.setState({ yearly: false }), pickY: () => this.setState({ yearly: true }) };
  }
}"""),
    # good: filter with sc-for, search field with onInput, item with a link and a <dc-import>
    "M-List.dc.html": board("Orders", """<h1 style="margin: 0; font-size: 28px">Orders</h1>
<label for="search" style="font-size: 14px; color: #4a505a">Search</label>
<input id="search" value="{{ q }}" onInput="{{ setQ }}" style="font-size: 16px; min-height: 44px; border: 1px solid #c9ced6; border-radius: 12px; padding: 0 12px">
<p class="tn" style="margin: 0; color: #4a505a">{{ total }}</p>
<sc-for list="{{ items }}" as="it" hint-placeholder-count="3">
<a href="M-Detail.dc.html" style="display: flex; justify-content: space-between; min-height: 44px; align-items: center; color: inherit; text-decoration: none; border-bottom: 1px solid #e3e6ea">
<span>{{ it.name }}</span><span class="tn">{{ it.value }}</span></a>
</sc-for>
<dc-import name="Badge" text="{{ badge }}" hint-size="120px,32px"></dc-import>
<a class="lnk" href="Main.dc.html">Home</a>""",
        """class Component extends DCLogic {
  renderVals() {
    const q = (this.state && this.state.q) || '';
    const all = [{ name: 'Ana Souza', value: '€12.00' }, { name: 'Bartholomäus von Hohenlohe', value: '€1,284.50' }, { name: 'Jo', value: '€3.10' }];
    const items = all.filter(i => i.name.toLowerCase().includes(q.toLowerCase()));
    return { q, items, total: items.length === 1 ? '1 order' : items.length + ' orders', badge: 'Today',
      setQ: (e) => this.setState({ q: e.target.value }) };
  }
}"""),
    "Badge.dc.html": board("Badge", """<span style="display: inline-flex; padding: 4px 10px; border-radius: 999px; background: #e6f2ed; color: #0b4d38">{{ text }}</span>""",
        """class Component extends DCLogic {
  renderVals() { return { text: this.props.text ?? 'Badge' }; }
}""", w=120, h=32),
    # good: the sheet opens on top (a layer), "Save" swaps its label without changing width
    "M-Detail.dc.html": board("Order", """<h1 style="margin: 0; font-size: 28px">Ana's order</h1>
<p class="tn" style="margin: 0">€12.00 · 2 items</p>
<button class="btn" type="button" onClick="{{ open }}">Confirm</button>
<button class="btn" type="button" style="width: 160px" onClick="{{ save }}">{{ label }}</button>
<sc-if value="{{ isOpen }}" hint-placeholder-val="{{ false }}">
<div class="sheet" role="dialog" aria-label="Confirm order" style="position: absolute; left: 0; right: 0; bottom: 0; padding: 24px; background: #fff; border-radius: 28px 28px 0 0">
<p style="margin: 0 0 12px">Confirm Ana's order?</p>
<button class="btn" type="button" onClick="{{ close }}">Close</button>
</div>
</sc-if>
<a class="lnk" href="M-List.dc.html">Back</a>""",
        """class Component extends DCLogic {
  renderVals() {
    const s = this.state || {};
    return { isOpen: !!s.isOpen, label: s.saving ? 'Saving…' : 'Save',
      open: () => this.setState({ isOpen: true }), close: () => this.setState({ isOpen: false }),
      save: () => this.setState({ saving: true }) };
  }
}""", extra_css=".sheet{box-shadow:0 -8px 30px rgba(0,0,0,.12)}"),
    # bad: everything the newer gates need to catch
    "M-Bad.dc.html": board("Bad", """<span style="font-size: 11px; text-transform: uppercase; letter-spacing: .08em; color: #6b7280">New</span>
<h1 style="margin: 0; font-size: 28px">Your <em>new</em> dashboard</h1>
<sc-if value="{{ loading }}" hint-placeholder-val="{{ true }}"><div style="height: 40px; background: #e5e7eb; border-radius: 12px"></div></sc-if>
<sc-if value="{{ ready }}" hint-placeholder-val="{{ false }}"><div style="height: 160px; background: #fff; border-radius: 20px; padding: 16px">Summary of the day</div></sc-if>
<p style="margin: 0">Supporting text that sits above the form.</p>
<sc-if value="{{ error }}" hint-placeholder-val="{{ false }}"><p role="alert" style="margin: 0; color: #b3261e">Fill in the email.</p></sc-if>
<button class="btn" type="button" onClick="{{ send }}">Send</button>
<button class="btn" type="button" style="align-self: flex-start" onClick="{{ copy }}">{{ copied }}</button>
<button class="btn" type="button" onClick="{{ crash }}">Break</button>
<a class="lnk" href="M-Detail.dc.html">See more →</a>
<a class="lnk" href="M-Missing.dc.html">Help</a>""",
        """class Component extends DCLogic {
  componentDidMount() { setTimeout(() => this.setState({ ready: true }), 400); }
  renderVals() {
    const s = this.state || {};
    return { loading: !s.ready, ready: !!s.ready, error: !!s.error, copied: s.cop ? 'Copied to the clipboard' : 'Copy',
      send: () => this.setState({ error: true }), copy: () => this.setState({ cop: true }),
      crash: () => { throw new Error('failure on purpose'); } };
  }
}""", extra_css=".hero-title{hyphens:auto}"),
    # orphan: no screen leads to it
    "M-Orphan.dc.html": board("Orphan", """<h1 style="margin: 0; font-size: 28px">Old settings</h1><a class="lnk" href="Main.dc.html">Home</a>""",
        """class Component extends DCLogic { renderVals() { return {}; } }"""),
    # pitch with numbered sections (landing and pitch slop)
    "Pitch-01.dc.html": board("Pitch 1", """<h2 style="margin: 0">01 · Problem</h2><p style="margin: 0">Today the order arrives through three channels.</p>
<h2 style="margin: 0">02 · Solution</h2><p style="margin: 0">A single queue.</p>
<h2 style="margin: 0">03 · Market</h2><p style="margin: 0">[TBD]</p>""",
        """class Component extends DCLogic { renderVals() { return {}; } }""", w=1920, h=1080),
}

def doc(lang, rows, title):
    trs = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows)
    return board(title, f"""<h2 style="margin: 0">{title}</h2>
<table style="font-variant-numeric: tabular-nums; border-collapse: collapse"><tbody>{trs}</tbody></table>
<p style="margin: 0">Maria Fernanda de Albuquerque · ChurchDesk · DSGVO</p>""",
        """class Component extends DCLogic { renderVals() { return {}; } }""", w=794, h=1123, lang=lang)


DOCS = {
    # PT and EN with two module names left in German (a defect found in a real product)
    "Doc-01.dc.html": doc("pt-BR", [("Kasualienverwaltung", "incluso"), ("Agenda de cultos", "incluso"),
                                    ("Dienstplanung für Ehrenamtliche", "incluso")], "Paridade de módulos"),
    "Doc-EN-01.dc.html": doc("en", [("Kasualienverwaltung", "included"), ("Service calendar", "included"),
                                    ("Dienstplanung für Ehrenamtliche", "included")], "Module parity"),
    "Doc-DE-01.dc.html": doc("de", [("Kasualienverwaltung", "inklusive"), ("Gottesdienstkalender", "inklusive"),
                                    ("Dienstplanung für Ehrenamtliche", "inklusive")], "Modulparität"),
}
BOARDS.update(DOCS)

CANVAS = {"v": 3, "title": "Forja test", "launch": {"view": "canvas", "page": "mobile"},
          "pages": [{"id": "mobile", "name": "Mobile"}, {"id": "pitch", "name": "Pitch"}, {"id": "doc", "name": "Doc"}],
          "boards": {}, "order": [], "notes": {}, "designSystems": []}

LAWS = '''# -*- coding: utf-8 -*-
RULES = ["RN-01", "RN-02", "RN-03"]
NO_LAW = {"RN-03": "legal wording rule, with no observable behavior"}
LAWS = [
  dict(id="L-01", name="Total equals the sum", status="approved",
       law="The total shown in Orders is always the sum of the confirmed orders of the day, after each confirmed operation.",
       authority=["RN-01", "RF-04"], domain="any sequence of creating, confirming, canceling and undoing orders, including offline",
       observation="the Orders number (screen 3.1) and GET /orders/today", checkpoint="after each operation confirmed by the server",
       model="in-memory list of the confirmed orders; total = sum", stories="cancel after undo; two tabs confirming the same order",
       defect="adding canceled orders; counting twice the order confirmed in two tabs", proof="oracle",
       terms=["Read-your-writes", "Atomicity"], open=[]),
  dict(id="L-02", name="Example in disguise", status="proposed",
       law="Given a paid order, when I tap Download, then the PDF is saved.",
       authority=[], domain="", observation="PDF", checkpoint="", model="", stories="", defect="", proof="e2e",
       terms=["Made-up Word"], open=[]),
]
'''


def main(out):
    proj = os.path.join(out, "project"); os.makedirs(proj, exist_ok=True)
    os.makedirs(os.path.join(out, "build"), exist_ok=True)
    x = {"mobile": 0, "pitch": 0, "doc": 0}
    for name, src in BOARDS.items():
        open(os.path.join(proj, name), "w", encoding="utf-8").write(src)
        pg = "pitch" if name.startswith("Pitch") else ("doc" if name.startswith("Doc") else "mobile")
        w, h = {"pitch": (1920, 1080), "doc": (794, 1123)}.get(pg) or ((120, 32) if name == "Badge.dc.html" else (390, 844))
        CANVAS["boards"][name] = {"x": x[pg], "y": 0, "w": w, "h": h, "page": pg, "is_interactive": True}
        CANVAS["order"].append(name)
        x[pg] += w + 80
    json.dump(CANVAS, open(os.path.join(proj, "canvas.json"), "w"), ensure_ascii=False, indent=1)
    open(os.path.join(out, "build", "laws.py"), "w", encoding="utf-8").write(LAWS)
    os.makedirs(os.path.join(out, "state"), exist_ok=True)
    open(os.path.join(out, "state", "do_not_translate.txt"), "w", encoding="utf-8").write("# not translated\nChurchDesk\nDSGVO\nMaria Fernanda de Albuquerque\n")
    print("fixture in", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/forja-test")
