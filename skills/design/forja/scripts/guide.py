# -*- coding: utf-8 -*-
"""Forja · guide.py: generates the Forja Guide (guide.html and GUIDE.md) from data, for the explain mode.

The guide says what the skill does, stage by stage: what each one does, why it exists, what it asks of the user, what
comes out and what it proves. It lists the third-party skills and sources with the way each one is used, and the scripts
with the first sentence of each. Nothing is written by hand in the HTML: change the data, run it again.

Inputs:
  references/guide.json        the 7 stages, the proof cycle and the requests
  references/third-party.json  the outside sources (license, use, what came in, where)
  scripts/*.py, *.js           the first sentence of the header of each script
  SKILL.md                     the version

The two diagrams (stages and cycle) follow the `diagram-design` skill (cathrynlavery/diagram-design, MIT): the Steps type
(one rail, one medallion per stage, one focal stage) and the Loop type (stations on a ring, a center that accumulates
state, dashed spokes that record), with the color roles of its style guide and the geometry on the 4 px grid. The icons
are those of its primitives library (Tabler Icons, MIT).

Usage: python3 scripts/guide.py                 # writes guide.html and GUIDE.md in the skill folder
       python3 scripts/guide.py --out <folder>  # writes in another folder
       python3 scripts/guide.py --diagrams <folder>   # also writes stages.html and cycle.html, one diagram per file
       python3 scripts/guide.py --check         # fails if the written guide is behind the data (use it in the tests)
"""
import argparse, html, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.normpath(os.path.join(HERE, ".."))
e = html.escape

# ---------- color roles (diagram-design: paper, ink, muted, soft, rule, accent). Light in hex for the standalone file;
#            on the guide page the same roles are CSS variables, for the dark theme.
LIGHT = {"paper": "#F3F4F1", "paper2": "#E9EBE6", "ink": "#151B19", "muted": "#46524D", "soft": "#5A6660", "rule": "rgba(21,27,25,0.12)",
         "rule-solid": "#B9C0BB", "accent": "#2447C6", "accent-tint": "rgba(36,71,198,0.08)", "seg-a": "rgba(21,27,25,0.05)", "seg-b": "rgba(21,27,25,0.09)", "dots": "rgba(21,27,25,0.10)"}
DARK = {"paper": "#121615", "paper2": "#1A201E", "ink": "#ECEEEA", "muted": "#B4BCB7", "soft": "#97A39D", "rule": "rgba(236,238,234,0.12)",
          "rule-solid": "rgba(180,188,183,0.30)", "accent": "#9DB2FF", "accent-tint": "rgba(157,178,255,0.12)", "seg-a": "rgba(236,238,234,0.05)", "seg-b": "rgba(236,238,234,0.09)", "dots": "rgba(236,238,234,0.10)"}
VARS = {k: f"var(--{k})" for k in LIGHT}
SANS, MONO, SERIF = "'Geist', system-ui, sans-serif", "'Geist Mono', ui-monospace, monospace", "'Instrument Serif', Georgia, serif"
FONTS_URL = "https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap"

ICONS = {  # diagram-design · primitive-icons.md (Tabler Icons, MIT)
    "key": '<path d="M16.555 3.843l3.602 3.602a2.877 2.877 0 0 1 0 4.069l-2.643 2.643a2.877 2.877 0 0 1 -4.069 0l-.301 -.301l-6.558 6.558a2 2 0 0 1 -1.239 .578l-.175 .008h-1.172a1 1 0 0 1 -.993 -.883l-.007 -.117v-1.172a2 2 0 0 1 .467 -1.284l.119 -.13l.414 -.414h2v-2h2v-2l2.144 -2.144l-.301 -.301a2.877 2.877 0 0 1 0 -4.069l2.643 -2.643a2.877 2.877 0 0 1 4.069 0"/><path d="M15 9h.01"/>',
    "search": '<path d="M3 10a7 7 0 1 0 14 0a7 7 0 1 0 -14 0"/><path d="M21 21l-6 -6"/>',
    "user": '<path d="M8 7a4 4 0 1 0 8 0a4 4 0 0 0 -8 0"/><path d="M6 21v-2a4 4 0 0 1 4 -4h4a4 4 0 0 1 4 4v2"/>',
    "phone": '<path d="M6 5a2 2 0 0 1 2 -2h8a2 2 0 0 1 2 2v14a2 2 0 0 1 -2 2h-8a2 2 0 0 1 -2 -2v-14"/><path d="M11 4h2"/><path d="M12 17v.01"/>',
    "file": '<path d="M14 3v4a1 1 0 0 0 1 1h4"/><path d="M17 21h-10a2 2 0 0 1 -2 -2v-14a2 2 0 0 1 2 -2h7l5 5v11a2 2 0 0 1 -2 2"/>',
    "test": '<path d="M20 8.04l-12.122 12.124a2.857 2.857 0 1 1 -4.041 -4.04l12.122 -12.124"/><path d="M7 13h8"/><path d="M19 15l1.5 1.6a2 2 0 1 1 -3 0l1.5 -1.6"/><path d="M15 3l6 6"/>',
    "pipeline": '<path d="M5 18a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/><path d="M5 6a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/><path d="M15 12a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/><path d="M7 8l0 8"/><path d="M7 8a4 4 0 0 0 4 4h4"/>',
}


# ---------- diagram 1: Steps (type-steps.md)
def svg_stages(g, P, pre="stages"):
    fs = g["stages"]; n = len(fs)
    assert 3 <= n <= 7 and sum(1 for f in fs if f.get("focal")) == 1, "Steps: 3 to 7 stages and exactly one focal"
    W, outer = 1280, 80
    sw = min(224, 4 * ((W - 2 * outer) // (4 * n))); x0 = (W - n * sw) // 2
    cx = lambda i: x0 + i * sw + sw // 2
    foc = next(i for i, f in enumerate(fs) if f.get("focal"))
    title = "The seven stages of Forja"
    desc = ("Seven stages in order: " + ", ".join(f["name"] for f in fs) + f". The highlighted stage is {fs[foc]['name']}, where the user chooses the design option.")
    o = [f'<svg viewBox="0 128 {W} 408" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{pre}-title {pre}-desc">',
         f'<title id="{pre}-title">{e(title)}</title><desc id="{pre}-desc">{e(desc)}</desc>',
         f'<defs><pattern id="{pre}-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.9" fill="{P["dots"]}"/></pattern></defs>',
         f'<rect x="0" y="128" width="{W}" height="408" fill="{P["paper"]}"/><rect x="0" y="128" width="{W}" height="408" fill="url(#{pre}-dots)" opacity="0.55"/>', '<g aria-hidden="true">']
    for i, f in enumerate(fs):
        x = x0 + i * sw
        fill = P["accent-tint"] if i == foc else (P["seg-a"] if i % 2 == 0 else P["seg-b"])
        o.append(f'<rect x="{x}" y="240" width="{sw}" height="48" fill="{fill}" data-role="rail" data-step="{f["id"]}" data-index="{i + 1}"' + (' data-focal="true"' if i == foc else "") + "/>")
        if i == foc:
            o.append(f'<line x1="{x}" y1="240" x2="{x + sw}" y2="240" stroke="{P["accent"]}" stroke-width="1"/><line x1="{x}" y1="288" x2="{x + sw}" y2="288" stroke="{P["accent"]}" stroke-width="1"/>')
    o.append(f'</g><g font-family="{MONO}" font-size="8" font-weight="600" letter-spacing="0.14em" text-anchor="middle">')
    for i, f in enumerate(fs):
        c = P["accent"] if i == foc else P["muted"]
        o.append(f'<text x="{cx(i)}" y="164" fill="{c}" data-role="number" data-step="{f["id"]}">{i + 1:02d}</text>'
                 f'<line x1="{cx(i)}" y1="184" x2="{cx(i)}" y2="220" stroke="{P["accent"] if i == foc else P["rule-solid"]}"/>')
    o.append(f'</g><g aria-hidden="true" stroke-width="1">')
    for i, f in enumerate(fs):
        o.append(f'<circle cx="{cx(i)}" cy="264" r="36" fill="{P["paper"]}" stroke="none"/>')
        if i == foc:
            o.append(f'<circle cx="{cx(i)}" cy="264" r="36" fill="{P["accent-tint"]}" stroke="{P["accent"]}" data-role="medallion" data-step="{f["id"]}" data-focal="true"/>')
        else:
            o.append(f'<circle cx="{cx(i)}" cy="264" r="36" fill="none" stroke="{P["ink"]}" data-role="medallion" data-step="{f["id"]}"/>')
    o.append('</g><g aria-hidden="true" fill="none" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">')
    for i, f in enumerate(fs):
        o.append(f'<g transform="translate({cx(i) - 12} 252)" stroke="{P["accent"] if i == foc else P["ink"]}">{ICONS[f["icon"]]}</g>')
    o.append(f'</g><g font-family="{SANS}" text-anchor="middle">')
    for i, f in enumerate(fs):
        assert all(len(l) <= 26 for l in f["lines"]) and len(f["lines"]) <= 2, f"Steps: description of {f['name']} with more than 2 lines or 26 characters"
        o.append(f'<text x="{cx(i)}" y="360" fill="{P["accent"] if i == foc else P["ink"]}" font-size="12" font-weight="600">{e(f["name"])}</text>')
        for k, l in enumerate(f["lines"]):
            o.append(f'<text x="{cx(i)}" y="{388 + 20 * k}" fill="{P["muted"]}" font-size="9" font-family="{MONO}">{e(l)}</text>')
    o.append("</g>")
    o.append(f'<line x1="40" y1="456" x2="1240" y2="456" stroke="{P["rule"]}" stroke-width="0.8"/>'
             f'<text x="40" y="476" fill="{P["muted"]}" font-size="8" font-family="{MONO}" letter-spacing="0.18em">LEGEND</text>'
             f'<circle cx="52" cy="496" r="8" fill="{P["paper"]}" stroke="{P["ink"]}"/><text x="68" y="500" fill="{P["muted"]}" font-size="8.5" font-family="{SANS}">Stage</text>'
             f'<circle cx="124" cy="496" r="8" fill="{P["accent-tint"]}" stroke="{P["accent"]}"/><text x="140" y="500" fill="{P["muted"]}" font-size="8.5" font-family="{SANS}">Where you choose</text>'
             f'<text x="264" y="500" fill="{P["muted"]}" font-size="8.5" font-family="{SANS}" font-style="italic">The equal spacing shows the order, not the time each stage takes.</text></svg>')
    return "".join(o), title


# ---------- diagram 2: Loop (type-loop.md), six stations at r=240, center 520,340
def svg_cycle(g, P, pre="cycle"):
    c = g["cycle"]; stations_ = c["stations"]
    assert len(stations_) == 6, "the geometry of this Loop is for six stations"
    pos = [(440, 68), (648, 188), (648, 428), (440, 548), (232, 428), (232, 188)]   # x, y of each station (160 × 64), clockwise from the top
    rings = ["M600 113.726 A240 240 0 0 1 704.969 187.073", "M743.285 252 A240 240 0 0 1 743.722 426.882", "M705.731 492 A240 240 0 0 1 601.130 565.871",
             "M440 566.274 A240 240 0 0 1 335.031 492.927", "M296.715 428 A240 240 0 0 1 296.278 253.118", "M334.269 188 A240 240 0 0 1 438.870 114.129"]
    spokes = ["M520 132 V280", "M672 252 L616 284", "M672 428 L616 396", "M520 548 V400", "M368 428 L424 396", "M368 252 L424 284"]
    title = c["title"]
    desc = ("Six steps clockwise: " + ", ".join(n for n, _ in stations_) + f", and back to {stations_[0][0]}. Each step writes a file to the center, {c['hub'][0]}. "
            f"The highlighted step is {stations_[c['focal']][0]}: {stations_[c['focal']][1]}.")
    mk = lambda i, cor: f'<marker id="{pre}-{i}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{cor}"/></marker>'
    o = [f'<svg viewBox="0 0 1040 680" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{pre}-title {pre}-desc">',
         f'<title id="{pre}-title">{e(title)}</title><desc id="{pre}-desc">{e(desc)}</desc>',
         f'<defs><pattern id="{pre}-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.9" fill="{P["dots"]}"/></pattern>{mk("arrow", P["muted"])}{mk("arrow-soft", P["soft"])}</defs>',
         f'<rect width="1040" height="680" fill="{P["paper"]}"/><rect width="1040" height="680" fill="url(#{pre}-dots)" opacity="0.55"/>']
    # the classes ring, spoke, station and hub are the names of the Loop type: diagram-design's geometry checker recognizes
    # the radial spoke by them, which is the type's exception to the rule of orthogonal connectors
    o += [f'<path class="ring" d="{d}" fill="none" stroke="{P["muted"]}" stroke-width="1.2" marker-end="url(#{pre}-arrow)"/>' for d in rings]
    o += [f'<path class="spoke" d="{d}" fill="none" stroke="{P["soft"]}" stroke-width="1" stroke-dasharray="5 4" marker-end="url(#{pre}-arrow-soft)"/>' for d in spokes]
    r1, r2 = c["labels"]
    assert len(r1) <= 14 and len(r2) <= 14, "arrow label: 14 characters at most"
    w1, w2 = 4 * ((len(r1) * 6 + 19) // 4), 4 * ((len(r2) * 6 + 19) // 4)
    o.append(f'<rect x="532" y="200" width="{w1}" height="16" rx="4" fill="{P["paper"]}"/><text x="{532 + w1 / 2}" y="212" fill="{P["soft"]}" font-family="{MONO}" font-size="8" letter-spacing="0.06em" text-anchor="middle">{e(r1)}</text>')
    o.append(f'<rect x="{508 - w2}" y="464" width="{w2}" height="16" rx="4" fill="{P["paper"]}"/><text x="{508 - w2 / 2}" y="476" fill="{P["soft"]}" font-family="{MONO}" font-size="8" letter-spacing="0.06em" text-anchor="middle">{e(r2)}</text>')
    for i, ((x, y), (name, sub)) in enumerate(zip(pos, stations_)):
        foc = i == c["focal"]
        o.append(f'<rect x="{x}" y="{y}" width="160" height="64" rx="6" fill="{P["paper"]}"/>'
                 f'<rect class="station{" focal" if foc else ""}" x="{x}" y="{y}" width="160" height="64" rx="6" fill="{P["accent-tint"] if foc else P["paper"]}" stroke="{P["accent"] if foc else P["ink"]}" stroke-width="{1.2 if foc else 1}"/>'
                 f'<text x="{x + 80}" y="{y + 28}" fill="{P["accent"] if foc else P["ink"]}" font-family="{SANS}" font-size="12" font-weight="600" text-anchor="middle">{e(name)}</text>'
                 f'<text x="{x + 80}" y="{y + 48}" fill="{P["soft"]}" font-family="{MONO}" font-size="8" text-anchor="middle">{e(sub)}</text>')
    o.append(f'<rect class="hub" x="420" y="288" width="200" height="104" rx="8" fill="{P["ink"]}"/>'
             f'<text x="520" y="336" fill="{P["paper"]}" font-family="{SANS}" font-size="16" font-weight="600" text-anchor="middle">{e(c["hub"][0])}</text>'
             f'<text x="520" y="360" fill="{P["paper"]}" opacity="0.72" font-family="{MONO}" font-size="8" text-anchor="middle">{e(c["hub"][1])}</text></svg>')
    return "".join(o), title


def standalone(svg, title, kind, width):
    """One diagram per file, in diagram-design's minimal light template."""
    P = LIGHT
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(title)} · {kind}</title>
  <link href="{FONTS_URL}" rel="stylesheet">
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family:{SANS}; background:{P['paper']}; color:{P['ink']}; min-height:100vh; display:flex; align-items:center; justify-content:center; padding:3rem 2rem; }}
    .frame {{ max-width:{width}px; width:100%; }}
    .eyebrow {{ font-family:{MONO}; font-size:.66rem; font-weight:500; letter-spacing:.18em; text-transform:uppercase; color:{P['muted']}; margin-bottom:.5rem; }}
    h1 {{ font-family:{SERIF}; font-size:clamp(1.5rem,2.4vw + .75rem,2rem); font-weight:400; letter-spacing:-.02em; line-height:1.15; color:{P['ink']}; margin-bottom:1.5rem; }}
    .diagram-container {{ width:100%; overflow-x:auto; }}
    svg {{ width:100%; min-width:{width}px; display:block; }}
    @media print {{ .diagram-container {{ overflow-x:visible; }} svg {{ min-width:0; }} }}
  </style>
</head>
<body>
  <div class="frame">
    <p class="eyebrow">{kind} · Forja</p>
    <h1>{e(title)}</h1>
    <div class="diagram-container">
      {svg}
    </div>
  </div>
</body>
</html>
"""


# ---------- what each script does: the first sentence of its header
def sentence_of(path):
    lines = open(path, encoding="utf-8").read().splitlines()
    lines = [l for l in lines if not (l.startswith("#") and "coding" in l) and not l.startswith("#!")]
    while lines and not lines[0].strip():
        lines.pop(0)
    if not lines:
        return ""
    if lines[0].lstrip().startswith(('"""', "'''")):
        txt = re.search(r'("""|\'\'\')(.*?)\1', "\n".join(lines), re.S).group(2)
        txt = txt.strip().split("\n\n")[0]
    elif lines[0].lstrip().startswith("/*"):
        txt = re.search(r"/\*+(.*?)\*/", "\n".join(lines), re.S).group(1)
        txt = " ".join(l.strip(" *") for l in txt.strip().split("\n\n")[0].splitlines())
    else:
        pre = "//" if path.endswith(".js") else "#"
        block = []
        for l in lines:
            if l.startswith(pre) and l.strip(pre + " "):
                block.append(l.lstrip(pre).strip())
            elif block or not l.startswith(pre):
                break
        txt = " ".join(block)
    txt = re.sub(r"\s+", " ", txt)
    txt = re.sub(r"^Forja\s*·\s*", "", txt)
    txt = re.sub(r"^[\w.]+(\.py|\.js)?\s*:\s*", "", txt, count=1)
    m = re.match(r"(.{20,220}?[.!?])(\s|$)", txt)
    txt = (m.group(1) if m else txt[:200]).strip()
    return txt[0].upper() + txt[1:] if txt else ""


def scripts():
    d = os.path.join(SKILL, "scripts")
    out = []
    for f in sorted(os.listdir(d)):
        if f.endswith((".py", ".js")) and not f.startswith("_"):
            out.append((f, sentence_of(os.path.join(d, f))))
    return out


def version():
    m = re.search(r"\*\*Version ([\d.]+)\*\* \((\d{4}-\d\d-\d\d)", open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8").read())
    return (m.group(1), m.group(2)) if m else ("?", "?")


USE = {"copy": "copied, with the license", "distilled": "rules rewritten, nothing copied", "cited": "recommended; the coding agent or you run it"}


def data():
    g = json.load(open(os.path.join(SKILL, "references", "guide.json"), encoding="utf-8"))
    t = json.load(open(os.path.join(SKILL, "references", "third-party.json"), encoding="utf-8"))
    ids = {o["id"] for o in t["sources"]}
    for f in g["stages"]:
        missing = [x for x in f["third_party"] if x not in ids]
        assert not missing, f"guide.json · stage {f['id']}: source that is not in third-party.json: {missing}"
        for p in f["proof"]:
            name = p.split()[0]
            if name.endswith((".py", ".js")):
                assert os.path.exists(os.path.join(SKILL, "scripts", name)), f"guide.json · stage {f['id']}: script that does not exist: {name}"
    return g, t


# ---------- GUIDE.md
def markdown(g, t, v):
    L = [f"# {g['title']}", "", f"> Forja v{v[0]} ({v[1]}). Generated by `scripts/guide.py` from `references/guide.json` and `references/third-party.json`: do not edit by hand. The version to open in the browser, with the two diagrams, is `guide.html` in this folder.", "",
         g["sentence"], "", "## What goes in", ""] + [f"- {x}" for x in g["inputs"]] + ["", "## What comes out", ""] + [f"- **{a}**: {b}" for a, b in g["outputs"]]
    L += ["", "## The seven stages", "", "| # | Stage | In one line | Sections of SKILL.md |", "|---|---|---|---|"]
    L += [f"| {i + 1:02d} | {f['name']}{' (where you choose)' if f.get('focal') else ''} | {' '.join(f['lines'])} | {f['sections']} |" for i, f in enumerate(g["stages"])]
    names = {o["id"]: o["repo"] for o in t["sources"]}
    for i, f in enumerate(g["stages"]):
        L += ["", f"### {i + 1:02d} · {f['name']}", "", f"**What it does.** {f['what']}", "", f"**Why it exists.** {f['why']}", "", "**What it asks of you.**"] + [f"- {x}" for x in f["asks"]]
        L += ["", "**What comes out.**"] + [f"- {x}" for x in f["outputs"]] + ["", "**What it proves.** " + "; ".join(f"`{x}`" if x.split()[0].endswith((".py", ".js")) else x for x in f["proof"]) + "."]
        if f["third_party"]:
            L += ["", "**From outside, used here.** " + ", ".join(names[x] for x in f["third_party"]) + "."]
    c = g["cycle"]
    L += ["", f"## {c['title']}", "", " → ".join(f"**{n}** ({s})" for n, s in c["stations"]) + f" → back to **{c['stations'][0][0]}**.", "", c["caption"]]
    L += ["", "## How to ask", "", "| You say | Forja does |", "|---|---|"] + [f"| {a} | {b} |" for a, b in g["requests"]]
    stage_of = {}
    for i, f in enumerate(g["stages"]):
        for x in f["third_party"]:
            stage_of.setdefault(x, []).append(f["name"])
    L += ["", "## Third-party skills and sources", "", "Forja does not install or run outside code without your ok. Almost everything below came in as rewritten rules; what is a copy carries its license.", "",
          "| Source | License | How it is used | What came in | Stages | Where in Forja |", "|---|---|---|---|---|---|"]
    L += [f"| [{o['repo']}](https://github.com/{o['repo']}) | {o['license']} | {USE[o['use']]} | {o['what']} | {', '.join(stage_of.get(o['id'], [])) or '—'} | {', '.join(o['where'])} |" for o in t["sources"]]
    for s in t.get("unversioned", []):
        L += ["", f"**{s['name'].capitalize()}**: {', '.join(s['items'])}. {s['note'].capitalize()}."]
    L += ["", "## The scripts", "", "| Script | What it does |", "|---|---|"] + [f"| `{n}` | {d} |" for n, d in scripts()]
    return "\n".join(L) + "\n"


# ---------- guide.html
def page(g, t, v):
    stages_svg, t1 = svg_stages(g, VARS)
    cycle_svg, t2 = svg_cycle(g, VARS)
    names = {o["id"]: o for o in t["sources"]}
    stage_of = {}
    for f in g["stages"]:
        for x in f["third_party"]:
            stage_of.setdefault(x, []).append(f["name"])
    css_vars = lambda P: "".join(f"--{k}:{val};" for k, val in P.items())
    lis = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    proof = lambda xs: "".join(f"<li>{'<code>' + e(x) + '</code>' if x.split()[0].endswith(('.py', '.js')) else e(x)}</li>" for x in xs)
    cards = []
    for i, f in enumerate(g["stages"]):
        outside = "".join(f'<li><a href="https://github.com/{names[x]["repo"]}">{e(names[x]["repo"])}</a></li>' for x in f["third_party"])
        cards.append(f"""<article class="stage{' focal' if f.get('focal') else ''}" id="{f['id']}">
<header><span class="n">{i + 1:02d}</span><h3>{e(f['name'])}</h3><span class="sec">SKILL.md · section {e(f['sections'])}</span></header>
<div class="cols"><div><h4>What it does</h4><p>{e(f['what'])}</p><h4>Why it exists</h4><p>{e(f['why'])}</p></div>
<div><h4>What it asks of you</h4><ul>{lis(f['asks'])}</ul><h4>What comes out</h4><ul>{lis(f['outputs'])}</ul></div>
<div><h4>What it proves</h4><ul class="proof">{proof(f['proof'])}</ul>{'<h4>From outside, used here</h4><ul class="outside">' + outside + '</ul>' if outside else ''}</div></div></article>""")
    third = "".join(f"""<tr><td><a href="https://github.com/{o['repo']}">{e(o['repo'])}</a><small>{e(o['license'])}</small></td><td>{e(USE[o['use']])}</td><td>{e(o['what'])}</td>
<td>{e(', '.join(stage_of.get(o['id'], [])) or '—')}</td><td>{''.join('<code>' + e(x) + '</code> ' for x in o['where'])}</td></tr>""" for o in t["sources"])
    unv = "".join(f"<p><b>{e(s['name'].capitalize())}.</b> {e(', '.join(s['items']))}. {e(s['note'].capitalize())}.</p>" for s in t.get("unversioned", []))
    scr = "".join(f"<tr><td><code>{e(n)}</code></td><td>{e(d)}</td></tr>" for n, d in scripts())
    req = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in g["requests"])
    outputs = "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in g["outputs"])
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(g['title'])}</title>
<link href="{FONTS_URL}" rel="stylesheet">
<style>
/* plan: cool paper, dark-green ink and a cobalt blue only for what is the user's decision; serif only in the titles;
   one reading column, with the diagrams and tables wider than the text. */
:root{{{css_vars(LIGHT)}--sans:{SANS};--mono:{MONO};--serif:{SERIF};color-scheme:light}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{{css_vars(DARK)}color-scheme:dark}}}}
:root[data-theme="dark"]{{{css_vars(DARK)}color-scheme:dark}}
*,*::before,*::after{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%}}
body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 var(--sans);-webkit-font-smoothing:antialiased}}
main{{max-width:1330px;margin:0 auto;padding:56px 24px 96px;display:grid;gap:56px}}
h1,h2{{font-family:var(--serif);font-weight:400;letter-spacing:-.02em;line-height:1.1;margin:0;text-wrap:balance}}
h1{{font-size:clamp(2.4rem,5vw,3.6rem)}} h2{{font-size:clamp(1.6rem,3vw,2.2rem)}}
h3{{font:600 1.15rem/1.3 var(--sans);margin:0}} h4{{font:500 .72rem/1.4 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--soft);margin:18px 0 6px}}
h4:first-child{{margin-top:0}}
p{{margin:0;max-width:68ch}} a{{color:var(--accent);text-underline-offset:3px}} a:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}
code{{font:.86em var(--mono);background:var(--paper2);padding:1px 5px;border-radius:4px;white-space:nowrap}}
small{{display:block;color:var(--soft);font-size:.8rem}}
section{{display:grid;gap:20px}}
.lead{{font-size:1.25rem;line-height:1.5;max-width:60ch}}
.meta{{font:500 .74rem/1.4 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--soft)}}
.two{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:32px;align-items:start}}
.inputs,.outputs{{list-style:none;margin:0;padding:0;display:grid;gap:8px}}
.inputs li{{padding:10px 0;border-top:1px solid var(--rule)}}
.outputs{{grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:0 24px}}
.outputs li{{padding:10px 0;border-top:1px solid var(--rule);display:grid;gap:2px}} .outputs span{{color:var(--muted);font-size:.92rem;line-height:1.45}}
figure{{margin:0;display:grid;gap:10px}}
.diagram-container{{width:100%;overflow-x:auto;border:1px solid var(--rule);border-radius:8px}}
.diagram-container svg{{display:block;width:100%}}
figcaption{{color:var(--muted);font-size:.92rem;max-width:80ch}}
.index{{display:flex;flex-wrap:wrap;gap:6px 14px;font:500 .8rem/1.4 var(--mono)}}
.stage{{border-top:1px solid var(--rule-solid);padding-top:20px;display:grid;gap:16px;scroll-margin-top:16px}}
.stage header{{display:flex;gap:14px;align-items:baseline;flex-wrap:wrap}}
.stage .n{{font:600 .8rem var(--mono);letter-spacing:.14em;color:var(--muted)}} .stage .sec{{margin-left:auto;font:.74rem var(--mono);color:var(--soft)}}
.stage.focal .n,.stage.focal h3{{color:var(--accent)}}
.cols{{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1.1fr) minmax(0,.9fr);gap:28px}}
.cols p{{color:var(--ink)}} .cols ul{{margin:0;padding-left:18px;display:grid;gap:4px}} .cols li{{line-height:1.45}}
.proof,.outside{{list-style:none;padding-left:0!important}} .outside a{{font:.84rem var(--mono)}}
.tab{{overflow-x:auto;border:1px solid var(--rule);border-radius:8px}}
table{{border-collapse:collapse;width:100%;font-size:.9rem;line-height:1.45}}
th,td{{text-align:left;vertical-align:top;padding:10px 14px;border-top:1px solid var(--rule)}}
thead th{{border-top:0;font:500 .72rem/1.4 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--soft);background:var(--paper2)}}
td code{{white-space:normal}} .third{{min-width:980px}} .third td:first-child{{min-width:230px}}
.note{{color:var(--muted);font-size:.95rem}} .footer{{color:var(--soft);font:.78rem/1.5 var(--mono)}}
@media (max-width:860px){{.two,.cols{{grid-template-columns:1fr}} .stage .sec{{margin-left:0;width:100%}}}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
</style>
</head>
<body>
<main>
<header style="display:grid;gap:16px">
<p class="meta">Forja v{v[0]} · {v[1]}</p>
<h1>{e(g['title'])}</h1>
<p class="lead">{e(g['sentence'])}</p>
<nav class="index" aria-label="On this page"><a href="#stages">The seven stages</a><a href="#cycle">The proof cycle</a><a href="#asking">How to ask</a><a href="#third-party">Third-party skills</a><a href="#scripts">The scripts</a></nav>
</header>

<section class="two" aria-label="What goes in and what comes out">
<div><h4>What goes in</h4><ul class="inputs">{lis(g['inputs'])}</ul></div>
<div><h4>What comes out</h4><ul class="outputs">{outputs}</ul></div>
</section>

<section id="stages">
<h2>The seven stages</h2>
<figure><div class="diagram-container" style="min-width:0"><div style="min-width:1280px">{stages_svg}</div></div>
<figcaption>From the idea to the delivery in seven stages, always in this order. The third is the only one highlighted: it is where you choose the design option, and everything that comes after follows from it.</figcaption></figure>
<nav class="index" aria-label="Stages">{''.join(f'<a href="#{f["id"]}">{i + 1:02d} {e(f["name"])}</a>' for i, f in enumerate(g['stages']))}</nav>
{''.join(cards)}
</section>

<section id="cycle">
<h2>{e(t2)}</h2>
<figure><div class="diagram-container"><div style="min-width:900px;max-width:1040px;margin:0 auto">{cycle_svg}</div></div>
<figcaption>{e(g['cycle']['caption'])}</figcaption></figure>
</section>

<section id="asking">
<h2>How to ask</h2>
<div class="tab"><table><thead><tr><th>You say</th><th>Forja does</th></tr></thead><tbody>{req}</tbody></table></div>
</section>

<section id="third-party">
<h2>Third-party skills and sources</h2>
<p class="note">Forja does not install or run outside code without your ok. Almost everything below came in as rewritten rules; what is a copy carries its license. The checked commit of each source is in <code>references/third-party.json</code>, and <code>third_party_check.py</code> says which one moved.</p>
<div class="tab"><table class="third"><thead><tr><th>Source</th><th>How it is used</th><th>What came in</th><th>Stages</th><th>Where in Forja</th></tr></thead><tbody>{third}</tbody></table></div>
{unv}
</section>

<section id="scripts">
<h2>The scripts</h2>
<p class="note">The first sentence of the header of each one. Those ending in <code>_check</code> are gates: they exit with an error when they find a defect, and say how many items they measured.</p>
<div class="tab"><table><thead><tr><th>Script</th><th>What it does</th></tr></thead><tbody>{scr}</tbody></table></div>
</section>

<p class="footer">Generated by scripts/guide.py from references/guide.json and references/third-party.json. Diagrams in the method of the diagram-design skill (cathrynlavery/diagram-design, MIT); Tabler icons (MIT).</p>
</main>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=SKILL)
    ap.add_argument("--diagrams")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    g, t = data(); v = version()
    generated = {"guide.html": page(g, t, v), "GUIDE.md": markdown(g, t, v)}
    if a.check:
        behind = [n for n, c in generated.items() if not os.path.exists(os.path.join(a.out, n)) or open(os.path.join(a.out, n), encoding="utf-8").read() != c]
        print("guide up to date" if not behind else "guide behind the data: " + ", ".join(behind) + " · run python3 scripts/guide.py")
        sys.exit(1 if behind else 0)
    os.makedirs(a.out, exist_ok=True)
    for n, c in generated.items():
        open(os.path.join(a.out, n), "w", encoding="utf-8").write(c)
    print(f"written {os.path.join(a.out, 'guide.html')} and GUIDE.md · Forja v{v[0]} · {len(g['stages'])} stages · {len(t['sources'])} sources · {len(scripts())} scripts")
    if a.diagrams:
        os.makedirs(a.diagrams, exist_ok=True)
        s1, t1 = svg_stages(g, LIGHT); s2, t2 = svg_cycle(g, LIGHT)
        open(os.path.join(a.diagrams, "stages.html"), "w", encoding="utf-8").write(standalone(s1, t1, "Steps", 1280))
        open(os.path.join(a.diagrams, "cycle.html"), "w", encoding="utf-8").write(standalone(s2, t2, "Loop", 900))
        print("standalone diagrams in", a.diagrams)


if __name__ == "__main__":
    main()
