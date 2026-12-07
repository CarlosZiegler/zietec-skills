"""ui-craft tests. python3 tests/run.py"""
import json, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "scripts")
failures = []


def ok(name, cond, extra=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  {extra[:300]}" if extra and not cond else ""))
    if not cond:
        failures.append(name)


def run(*args):
    r = subprocess.run([sys.executable, *args], capture_output=True, text=True, cwd=ROOT)
    return r.returncode, r.stdout, r.stderr


# tokens: the contrast passes for varied brands, in both themes
for color in ["#2563eb", "#e11d48", "#0f766e", "#7c3aed", "#f59e0b", "#111827", "#84cc16", "#06b6d4", "#ec4899", "#ffffff"]:
    c, o, e = run(os.path.join(S, "tokens.py"), "--brand", color, "--format", "json")
    ok(f"tokens {color}: every contrast pair passes", c == 0, e)
c, o, e = run(os.path.join(S, "tokens.py"), "--brand", "#2563eb", "--format", "json")
t = json.loads(o)
ok("11 tones per scale and 6 scales", all(len(v) == 11 for v in t["color"].values()) and len(t["color"]) == 6)
ok("tinted grays (not pure gray)", len({t["color"]["gray"]["500"][1:3], t["color"]["gray"]["500"][3:5], t["color"]["gray"]["500"][5:7]}) > 1)
c, o, e = run(os.path.join(S, "tokens.py"), "--brand", "#2563eb")
ok("CSS with a valid shadow (rgb with spaces and slash)", "/ 0.06)" in o and not __import__("re").search(r"rgb\(\d+,\d+,\d+ /", o), o[:200])
ok("CSS variables in English", "--primary-600:" in o and "--space-4:" in o and "--radius-md:" in o and "--shadow-1:" in o and "--background:" in o, o[:200])
c, o, e = run(os.path.join(S, "tokens.py"), "--brand", "#0f766e", "--format", "designmd", "--name", "Test")
try:
    import yaml
    fm = yaml.safe_load(o.split("---")[1])
    ok("DESIGN.md: front matter with colors, typography, rounded, spacing, components",
       all(k in fm for k in ["colors", "typography", "rounded", "spacing", "components"]))
except ImportError:
    ok("DESIGN.md: front matter present", o.startswith("---") and "colors:" in o)
ok("DESIGN.md: sections in the order of the format",
   [l for l in o.splitlines() if l.startswith("## ")] == ["## Overview", "## Colors", "## Typography", "## Layout", "## Elevation & Depth", "## Shapes", "## Components", "## Do's and Don'ts"])
c, o, e = run(os.path.join(S, "tokens.py"), "--brand", "blue")
ok("an invalid color is an error", c != 0)

# catalog (queries in English and in Portuguese)
for dom, q in [("palette", "fintech banking"), ("palette", "fintech banco"), ("font", "elegant editorial"), ("ux", "form error"), ("ux", "formulário erro"),
               ("product", "clinic booking"), ("chart", "time series")]:
    c, o, e = run(os.path.join(S, "search.py"), dom, q, "--json")
    ok(f"search {dom} “{q}” finds something", c == 0 and len(json.loads(o)) > 0, e)
ok("MIT license next to the catalog", os.path.exists(os.path.join(ROOT, "references", "data", "LICENSE")))
ok("MIT license next to the web guide", os.path.exists(os.path.join(ROOT, "references", "web-guide", "LICENSE")))

# examples: one pair per rule
import re, shutil
if shutil.which("node"):
    r = subprocess.run(["node", "-e", "const {BANK}=require('./assets/examples/bank.js');console.log(JSON.stringify(BANK.map(b=>[b.id,!!b.before,!!b.after,!!b.change])))"], capture_output=True, text=True, cwd=ROOT)
    pairs = json.loads(r.stdout)
    rule_ids = re.findall(r"^\*\*([A-J]\d+) · ", open(os.path.join(ROOT, "references", "rules.md"), encoding="utf-8").read(), re.M)
    ok("one before and after for each rule", sorted(p[0] for p in pairs) == sorted(rule_ids) and all(all(p[1:]) for p in pairs),
       str(set(rule_ids) ^ {p[0] for p in pairs}))

# the explainer page builds from the references
import tempfile
with tempfile.TemporaryDirectory() as d:
    c, o, e = run(os.path.join(S, "page.py"), d)
    html = open(os.path.join(d, "index.html"), encoding="utf-8").read() if c == 0 else ""
    ok("page.py builds the page with the 66 rules and the bank", c == 0 and "66 rules" in o and "__DATA__" not in html and "__BANK__" not in html
       and "var BANK" in html and os.path.exists(os.path.join(d, "good.jpg")), o + e)

# audit
try:
    import playwright  # noqa: F401
    c, o, e = run(os.path.join(S, "audit.py"), os.path.join(HERE, "bad.html"), "--mobile", "--format", "json")
    r = json.loads(o)
    rules = {a["rule"] for a in r["findings"]}
    for rg in ["E6", "B4", "D1", "D3", "D4", "D8", "C2", "A4", "G1", "I1", "H5", "H4", "I3", "I2"]:
        ok(f"the audit catches {rg} on the bad page", rg in rules, str(sorted(rules)))
    ok("the bad page exits with 1", c == 1)
    for extra in ([], ["--mobile"], ["--theme", "dark"]):
        c, o, e = run(os.path.join(S, "audit.py"), os.path.join(HERE, "good.html"), *extra, "--format", "json")
        r = json.loads(o)
        ok(f"the good page is clean {' '.join(extra) or 'desktop'}", c == 0 and not r["findings"], str(r["findings"])[:300])
        ok(f"the good page measured something {' '.join(extra) or 'desktop'}", r["measures"]["texts"] > 5)
    empty = os.path.join(HERE, "_empty.html")
    open(empty, "w").write("<!DOCTYPE html><html><body></body></html>")
    c, o, e = run(os.path.join(S, "audit.py"), empty, "--format", "json")
    os.remove(empty)
    ok("an empty page fails (it does not pass empty)", c == 1)
except ImportError:
    print("skip audit: Playwright not installed")

print("\nALL OK" if not failures else f"\n{len(failures)} FAILURE(S)")
sys.exit(1 if failures else 0)
