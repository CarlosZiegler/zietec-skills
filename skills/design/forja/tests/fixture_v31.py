# -*- coding: utf-8 -*-
"""Forja · test products of v3.1 and v3.2, each in its own folder:

  taste/         build/taste.md with 5 good blocks; one with a defect of each kind; an options.py with the block in a string
  board/         5 design options in HTML, one of them taller, for the picker with the board
  par31/         two versions of a canvas and the parity map, for the 1:1 comparison
  pieces/bad/    two options as pieces with a defect of each kind (v3.2)
  third-party/   a local git source with one commit outside and another inside the watched path, and the registry

Usage: python3 tests/fixture_v31.py <folder>
"""
import json, os, subprocess, sys

W = sys.argv[1]
w = lambda p, t: (os.makedirs(os.path.dirname(os.path.join(W, p)) or ".", exist_ok=True), open(os.path.join(W, p), "w", encoding="utf-8").write(t))

BLOCK = """## {n} · {name}
Feels:  {feels}
Rules:  - {r1}
        - {r2}
        - {r3}
Swaps:  {swaps}
Avoid:  {avoid}
"""
GOOD = [
    ("Coral and ink", "warm and direct; coral in blocks, almost black ink", "Primary #FF5A3C only in blocks and the hero number; text in #101418",
     "Titles 700 at 34/38, tracking -0.02em; body 16/24 at 400", "Radius 12 on controls, 20 on cards; 1px outline at 8%", "none", "wash gradient, coral in text"),
    ("Two-tone", "electric and clean; blue and lime as a duotone", "Blue #2B59FF on whole surfaces; lime #C6F432 in 1 highlight per screen",
     "Titles 600 at 32/36; numbers at 56/56 in 700", "Borderless cards, radius 16; sections at 3× the inner spacing", "Söhne → Inter", "lime in text, colored shadow"),
    ("Light editorial", "calm, magazine-like; warm paper and a serif display", "Background #F7F3EC, ink #1C1A17 and #6B655C; wine #7A2E2E in 1 element",
     "Serif display 500 at 40/44; interface in a grotesque at 15/22", "1px rules at 12% instead of cards; column ≈ 60% of the width", "Tiempos → Source Serif 4", "card with a shadow, uppercase"),
    ("Nocturne", "premium and quiet; truly dark, discreet gold", "Background #0E0F12, panels #16181D; text #F3EFE6 / #A6A29A",
     "Gold #C9A35A only on the hero number and focus; 0 gradients", "Radius 10; white rules at 8%; color-only hover in 120ms", "none", "shadow on a dark background"),
    ("House style", "native and airy; glass on the bars, cool gray", "Primary #0A7D5A; cool grays from #F6F7F8 to #111; 1 accent per screen",
     "Inter 600 at 28/32 for titles; body 17/24 on mobile", "Glass only on bar and sheet: blur 20, saturate 1.4, 1px rim at 10%", "none", "glass on content, emoji"),
]
w("taste/good.md", "# Options\n\n" + "\n".join(BLOCK.format(n=i + 1, name=b[0], feels=b[1], r1=b[2], r2=b[3], r3=b[4], swaps=b[5], avoid=b[6]) for i, b in enumerate(GOOD)))
w("taste/bad.md", """## 1 · Vague
Feels:  modern
Rules:  - Heavy titles and plenty of breathing room
        - Button at x = 752 with radius 12
Swaps:  none

## 2 · Copy
Feels:  another
Rules:  - Primary #FF5A3C only in blocks; text in #101418
        - Titles 700 at 34/38
        - Radius 12 on controls
Avoid:  nothing much

## 3 · Copy again
Feels:  one more
Rules:  - Primary #FF5A3C only in blocks; text in #101418
        - Titles 700 at 34/38
        - Radius 12 on controls
Swaps:  none
Avoid:  everything
""")
w("taste/options.py", '''OPTIONS = [
    dict(name="Coral and ink", family="vivid", taste="""
        Feels:  warm and direct; coral in blocks
        Rules:  - Primary #FF5A3C only in blocks; text in #101418
                - Titles 700 at 34/38, tracking -0.02em
                - Radius 12 on controls, 20 on cards
        Swaps:  none
        Avoid:  wash gradient
    """),
]
''')
w("taste/no-block.md", "# DESIGN.md\n\n## Brand\nwithout the taste block\n")

for i, (name, color, ink, bg) in enumerate([("Coral", "#ff5a3c", "#101418", "#fff8f4"), ("Two-tone", "#2b59ff", "#0b1020", "#f2f5ff"),
                                            ("Editorial", "#7a2e2e", "#1c1a17", "#f7f3ec"), ("Nocturne", "#c9a35a", "#f3efe6", "#0e0f12"), ("House", "#0a7d5a", "#111", "#f6f7f8")], 1):
    height = 1700 if i == 3 else 820
    w(f"board/{i}.html", f"<!doctype html><html><head><meta charset=utf-8><style>body{{margin:0;background:{bg};color:{ink};font:16px/1.4 system-ui;"
                         f"min-height:{height}px;padding:48px;box-sizing:border-box}}b{{color:{color};font-size:72px}}</style></head><body><h1>{name}</h1><b>1,248</b>"
                         "<p>markers inside the variant must not break the picker: __R__ __C__ __V__ </script></p></body></html>")

for v in ("v1", "v2"):
    for n in ("A", "B", "C", "D"):
        w(f"par31/{v}/project/{n}.dc.html", f"<title>{n}</title>")
rows = [dict(source="v1", file=n, title=n, key="v1/" + n, new=n, status="kept", reason="") for n in ("A", "B", "C", "D")]
w("par31/state/none.json", json.dumps(rows, ensure_ascii=False, indent=1))
for l, c in zip(rows, ("same", "improvement: title from 28 to 34 to fit the long name in DE", "loss", "outside the sample")):
    l["compared"] = c
w("par31/state/bad.json", json.dumps(rows, ensure_ascii=False, indent=1))
rows[2]["compared"] = "loss fixed: the hero photo came back"
w("par31/state/good.json", json.dumps(rows, ensure_ascii=False, indent=1))

# options as pieces: two options with a defect of each kind (v3.2)
S = lambda pid, name, body: f'<section data-piece="{pid}" data-piece-name="{name}">{body}</section>'
OKP = lambda pid, name: S(pid, name, "<div><b>Pothos</b><small>Living room, every 7 days</small><span>250 ml</span></div>")
NAV = S("navigation", "Navigation · top bar and tab bar", '<nav><a href="#today">Today</a><a href="#plants">Plants</a><a href="#settings">Settings</a></nav>')
BAD = "".join([
    OKP("screen", "Key screen · Today, with the day's waterings"),
    S("palette", "palette", "<div><i></i><i></i><span>#157A43 primary action</span></div>"),
    S("type", "Fonts and scale · from the number to the support text", "<b>Aa</b>"),
    S("actions", "Buttons · water and postpone", '<div><button data-state="rest">Button</button><button>Water now</button><span>Postpone to tomorrow</span></div>'),
    S("fields", "Fields · name and amount", '<div data-state="empty"><span>Plant name</span></div><div data-state="focus"><span>Living room pothos</span></div><div data-state="error"><span>Enter at least 20 ml</span></div>'),
    S("selection", "Selection · period and room", '<div><button data-state="selected">Today</button><button data-state="rest">Week</button><span>Month</span></div>'),
    S("list", "List · plant to water and watered", '<div data-state="rest"><b>Pothos</b><small>Living room</small></div><div data-state="done"><b>Monstera</b><small>Watered</small></div>'),
    S("card", "Data card · today's waterings", '<div><b>3</b><small>waterings today</small><img src="https://placehold.co/80x80"></div>'),
    NAV,
])
w("pieces/bad/1-a.html", "<!doctype html><html><head><style>.x{animation:spin 1s infinite}@keyframes spin{to{opacity:1}}</style></head><body>" + BAD + "</body></html>")
w("pieces/bad/2-b.html", "<!doctype html><html><head><style>.x{color:red}</style></head><body>" + BAD.replace(NAV, "")
  .replace("<b>Monstera</b><small>Watered</small>", "<b>Fern</b><small>Watered yesterday</small>") + S("signature", "Signature moment · the ring closes", "<div><b>3</b><small>of 3 waterings</small><span>done</span></div>") + "</body></html>")

T = os.path.join(W, "third-party"); O = os.path.join(T, "orig")
os.makedirs(O, exist_ok=True)
g = lambda *a: subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "-c", "commit.gpgsign=false"] + list(a), cwd=O, check=True, capture_output=True, text=True).stdout.strip()
g("init", "-q", ".")
w("third-party/orig/skills/x/SKILL.md", "a\n"); w("third-party/orig/docs/a.md", "d\n")
g("add", "-A"); g("commit", "-qm", "start"); c0 = g("rev-parse", "HEAD")
w("third-party/orig/docs/a.md", "d\nb\n"); g("commit", "-qam", "docs: outside the paths"); c1 = g("rev-parse", "HEAD")
o = lambda i, commit, paths, **k: dict(dict(id=i, repo="local/" + i, url=O, commit=commit, reviewed="2026-12-01", license="MIT", use="distilled", paths=paths, what="x", where=["a.md"]), **k)
reg = dict(reviewed_on="2026-12-01", sources=[o("outside", c0, ["skills/x"]), o("uptodate", c1, []), o("gone", c0, [], url=os.path.join(T, "does-not-exist")),
                                              o("muted", c0, [], url=os.path.join(T, "does-not-exist"), watch=False)])
w("third-party/reg.json", json.dumps(reg, ensure_ascii=False, indent=1))
w("third-party/inside.sh", f"cd {O} && echo c >> skills/x/SKILL.md && git -c user.email=t@t -c user.name=t -c commit.gpgsign=false commit -qam 'x: new rule'\n")
print("fixture v3.1 in", W)
