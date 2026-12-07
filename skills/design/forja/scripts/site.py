# -*- coding: utf-8 -*-
"""Forja · site.py: the package as a static site, to run Forja outside Claude (references/outside-claude.md).

In Claude, the package is published on the Claude Design canvas. In another agent (Codex, Antigravity with Gemini, Gemini
CLI, opencode…) there is no canvas: the same artboards come out in an HTML folder that opens in any browser and goes up
to any static hosting.

What it builds, in <out>/ (default: site/):
  index.html           the index of the package: one card per canvas, the design options, the handoff and the guide
  <canvas>.html        one viewer per canvas, made by prototype.py: every artboard, each with its logic, the sidebar by
                       page, search, back and forward (screens, states, flows, document and pitch)
  options.html         the board of the 5 options (a copy of out/options.html, if it exists)
  handoff/             DESIGN.md, PRD.md, LAWS.md, LENSES.md, CLAUDE.md and AGENTS.md (copies of build/handoff/)
  guide.html           the guide of the skill
and writes state/site.json with what was generated, for the delivery gate and for resuming.

Usage: python3 scripts/site.py --ws . --title "Product"                      # finds project/ and */project/ by itself
       python3 scripts/site.py --ws . --canvas app=app/project panel=panel/project --title "Product"
       [--out site] [--fonts build/fonts] [--blobs build/blob_files.json] [--lang de] [--check]

--check passes on to prototype.py the navigation check of each canvas (a broken link and a runtime error fail).
Images: outside Claude there is no asset upload. Use /_blob/<md5 of the file> in the artboards and the same id in
build/blob_files.json ({"<md5>": "local/path.webp"}): the gates and this script read from there.
"""
import argparse, datetime, glob, html, json, os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
e = html.escape

INDEX = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__T__</title>
<style>
:root{--bg:#f3f4f1;--ink:#151b19;--soft:#5a6660;--line:rgba(21,27,25,.14);--panel:#fff;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#121615;--ink:#eceeea;--soft:#97a39d;--line:rgba(236,238,234,.14);--panel:#1a201e;color-scheme:dark}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:980px;margin:0 auto;padding:56px 24px 96px;display:grid;gap:40px}
h1{font-size:2.2rem;line-height:1.1;margin:0;letter-spacing:-.02em} h2{font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:var(--soft);font-weight:600;margin:0 0 12px}
p{margin:0;color:var(--soft);max-width:68ch} a{color:inherit}
.grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.card{display:grid;gap:4px;padding:18px;border:1px solid var(--line);border-radius:10px;background:var(--panel);text-decoration:none}
.card:hover{border-color:var(--ink)} .card:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
.card b{font-size:1.05rem} .card span{color:var(--soft);font-size:.9rem}
ul{margin:0;padding:0;list-style:none;display:grid;gap:0} li{padding:10px 0;border-top:1px solid var(--line)} li a{font-weight:600}
.note{font-size:.88rem}
</style></head><body><main>
<header style="display:grid;gap:10px"><h1>__T__</h1><p>__SUB__</p></header>
__BLOCKS__
<p class="note">Generated on __DATE__ by Forja v__V__, outside Claude Design: it is a static site. The artboards run with their own logic, but there are no comments and no editing on a canvas here; ask the agent for a change and it regenerates the folder.</p>
</main></body></html>"""


def version():
    m = re.search(r"\*\*Version ([\d.]+)\*\*", open(os.path.join(HERE, "..", "SKILL.md"), encoding="utf-8").read())
    return m.group(1) if m else "?"


def find_canvases(ws):
    out = []
    if os.path.isdir(os.path.join(ws, "project")):
        out.append(("package", "project"))
    for d in sorted(glob.glob(os.path.join(ws, "*", "project"))):
        rel = os.path.relpath(d, ws)
        name = rel.split(os.sep)[0]
        if name not in ("build", "out", "state", "site", "tmp", "node_modules") and glob.glob(os.path.join(d, "*.dc.html")):
            out.append((name, rel))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ws", default=".")
    ap.add_argument("--canvas", nargs="*", default=[], help="name=folder/project (default: project/ and */project/ of the workspace)")
    ap.add_argument("--out", default="site")
    ap.add_argument("--title", default="Forja package")
    ap.add_argument("--fonts", default="")
    ap.add_argument("--blobs", default="")
    ap.add_argument("--lang", default="")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    ws = os.path.abspath(a.ws); out = os.path.join(ws, a.out)
    canv = [tuple(x.split("=", 1)) for x in a.canvas if "=" in x] or find_canvases(ws)
    if not canv:
        print("site.py: no project/ folder with .dc.html artboards in", ws); sys.exit(1)
    os.makedirs(out, exist_ok=True)
    done, failed = [], False
    for name, rel in canv:
        proj = os.path.join(ws, rel)
        boards = sorted(os.path.basename(p) for p in glob.glob(os.path.join(proj, "*.dc.html")))
        if not boards:
            print(f"warning · {name}: {rel} has no artboards, skipped"); continue
        cmd = [sys.executable, os.path.join(HERE, "prototype.py"), proj, "--out", os.path.join(out, name + ".html"), "--title", f"{a.title} · {name}"]
        if "Main.dc.html" not in boards:
            cmd += ["--start", boards[0]]
        for k in ("fonts", "blobs", "lang"):
            v = getattr(a, k)
            if v:
                cmd += ["--" + k, v if k == "lang" else os.path.join(ws, v)]
        if a.check:
            cmd += ["--check", "--json", os.path.join(ws, "state", f"site_check-{name}.json")]
        os.makedirs(os.path.join(ws, "state"), exist_ok=True)
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=ws)
        last = (r.stdout.strip().splitlines() or [""])
        print(f"{name:14} {len(boards):4} artboards · " + (last[-1] if r.returncode == 0 else "FAILED"))
        if r.returncode != 0:
            failed = True
            print("\n".join("    " + l for l in (r.stdout + r.stderr).strip().splitlines()[-12:]))
        if os.path.exists(os.path.join(out, name + ".html")):
            done.append(dict(name=name, file=name + ".html", artboards=len(boards), source=rel))
    extras = []
    op = os.path.join(ws, "out", "options.html")
    if os.path.exists(op):
        shutil.copyfile(op, os.path.join(out, "options.html")); extras.append(("options.html", "The 5 design options", "the board with the options side by side and the comparison piece by piece"))
    ho = sorted(glob.glob(os.path.join(ws, "build", "handoff", "*.md")))
    if ho:
        os.makedirs(os.path.join(out, "handoff"), exist_ok=True)
        for f in ho:
            shutil.copyfile(f, os.path.join(out, "handoff", os.path.basename(f)))
    guide = os.path.join(HERE, "..", "guide.html")
    if os.path.exists(guide):
        shutil.copyfile(guide, os.path.join(out, "guide.html")); extras.append(("guide.html", "Forja guide", "what each stage did, asks for and proves"))

    blocks = ['<section><h2>The package</h2><div class="grid">' + "".join(
        f'<a class="card" href="{e(c["file"])}"><b>{e(c["name"].capitalize())}</b><span>{c["artboards"]} artboards · screens, states, flows, document and pitch of this canvas</span></a>' for c in done) + "</div></section>"]
    if extras:
        blocks.append('<section><h2>Also here</h2><div class="grid">' + "".join(f'<a class="card" href="{e(f)}"><b>{e(t)}</b><span>{e(d)}</span></a>' for f, t, d in extras) + "</div></section>")
    if ho:
        blocks.append('<section><h2>Handoff for the coding agent</h2><ul>' + "".join(
            f'<li><a href="handoff/{e(os.path.basename(f))}">{e(os.path.basename(f))}</a></li>' for f in ho) + "</ul></section>")
    v = version(); today = datetime.date.today().isoformat()
    sub = f"{sum(c['artboards'] for c in done)} artboards in {len(done)} canvas(es). Open a canvas to walk through the screens; the sidebar lists the pages and the search finds any artboard."
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(
        INDEX.replace("__T__", e(a.title)).replace("__SUB__", e(sub)).replace("__BLOCKS__", "\n".join(blocks)).replace("__DATE__", today).replace("__V__", v))
    json.dump(dict(generated=today, forja=v, folder=os.path.relpath(out, ws), title=a.title, canvases=done, extras=[x[0] for x in extras],
                   handoff=[os.path.basename(f) for f in ho], checked=bool(a.check), failed=failed),
              open(os.path.join(ws, "state", "site.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nsite in {os.path.relpath(out, ws)}/index.html · {len(done)} canvas(es) · {sum(c['artboards'] for c in done)} artboards"
          + (f" · handoff: {len(ho)} files" if ho else "") + " · record in state/site.json")
    print("open: index.html in the browser. publish: the whole folder, on a static hosting, only with the user's ok (references/outside-claude.md §4).")
    sys.exit(1 if failed or not done else 0)


if __name__ == "__main__":
    main()
