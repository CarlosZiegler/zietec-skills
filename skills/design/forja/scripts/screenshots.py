# -*- coding: utf-8 -*-
# Forja · screenshots: photographs every artboard (2x, no margin, final state with reduced motion) and keeps
# screenshots/index.json with STABLE ids: whoever was already in the index (same canvas/file) keeps its id, even if the
# screen changes; a new screen gets a new id from its title. Deck, doc and landing point to the id, never to the file name.
# A scrolling mobile screen also gets the long version in screenshots/<canvas>/long/ (field "long").
# Entries: id, uid (canvas/file), file, title, surface, page, size, new, long.
# Usage: python3 scripts/screenshots.py <canvas>=<project folder> [...] [--out screenshots] [--fonts build/fonts] [--blobs blobmap.json] [--only regex]
#      e.g.: screenshots.py app=app/project panel=panel/project --out screenshots
#
# --flows build/scenarios.py (v2.17): the material of the blind evaluation. Instead of every artboard, it photographs the
# steps of each flow of FLOWS, in order, in <out>/<flow id>/01.png … NN.png, with one TASK.md per flow (who the person is
# and the task, with no button name) and a README.md with the table. It is the SAME list coherence_check.py checks:
# evaluation and gate read the same thing. Every step becomes a screenshot (there is no cut by quantity). Only the flow
# folders are redone: the evaluator's EVALUATION.md stays where it is. --before keeps the previous screenshots in
# <out>/before/ (for the before and after of a fix); --only-flows <id,id> redoes only some flows.
#      e.g.: screenshots.py app=app/project --flows build/scenarios.py --out out/evaluation-app --fonts build/fonts
import os, re, sys, json, tempfile, unicodedata
_S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _S)
import _common as C
import overlap_check as O
import preview as P
sys.path.remove(_S); sys.path.append(_S)   # the skill folder goes back to the end: a project's i18n.py is not shadowed by the template here

LONG_JS = """() => { const r = document.querySelector('x-dc > div'); const m = r.querySelector('main.scr') || r.querySelector('main');
  if (!m) return 0; const extra = Math.max(0, m.scrollHeight - m.clientHeight); if (!extra) return 0;
  r.style.height = (r.getBoundingClientRect().height + extra) + 'px'; m.style.overflow = 'visible'; m.style.maxHeight = 'none'; m.style.height = m.scrollHeight + 'px';
  return extra; }"""


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:40] or "screen"


def flows(pairs, opt, out, scenarios, only, keep_before):
    """Screenshots of the flows of scenarios.FLOWS, one per step, plus a TASK.md per flow and a README.md."""
    import shutil
    import coherence_check as K
    SC = K.load_module(scenarios, "scenarios")
    people = getattr(SC, "PEOPLE", {})
    projs = dict(pairs); tmp = os.path.join(tempfile.gettempdir(), "forja_shot_%d.html" % os.getpid())
    fams = P.families_of(opt["fonts"]) if opt["fonts"] else None
    if fams is None:
        P.warn_no_fonts()
    seen, rows, total = {}, [], 0
    os.makedirs(out, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for k, fx in enumerate(getattr(SC, "FLOWS", []), 1):
            fid = fx.get("id") or fx.get("folder") or f"{k:02d}"
            cv = fx.get("canvas") or (pairs[0][0] if len(pairs) == 1 else None)
            if cv not in projs or (only and fid not in only):
                continue
            d = os.path.join(out, fid); os.makedirs(d, exist_ok=True)
            stale = [f for f in os.listdir(d) if re.fullmatch(r"\d\d\.png|TASK\.md", f)]
            if keep_before and any(f.endswith(".png") for f in stale):
                os.makedirs(os.path.join(out, "before", fid), exist_ok=True)
            for f in stale:   # only what this script writes; the evaluator's report is not touched
                if keep_before and f.endswith(".png"):
                    shutil.move(os.path.join(d, f), os.path.join(out, "before", fid, f))
                else:
                    os.remove(os.path.join(d, f))
            widths, n = set(), 0
            for st in fx.get("steps", []):
                name = st.get("artboard") or st.get("id"); path = os.path.join(projs[cv], name + ".dc.html")
                if not os.path.exists(path):
                    print("MISSING", fid, name, "(coherence_check.py reports it as flow-missing-artboard)"); continue
                w, h = O.size_of(open(path).read()); widths.add(w); n += 1
                open(tmp, "w").write(C.html_of(path, opt))
                ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, reduced_motion="reduce"); pg = ctx.new_page()
                pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
                if fams is not None:
                    seen[path] = P.fonts_in_browser(pg, fams)
                pg.screenshot(path=os.path.join(d, f"{n:02d}.png"), clip={"x": 0, "y": 0, "width": w, "height": h}); ctx.close()
            person = people.get(fx.get("person"))
            who = fx.get("who") or (person.get("name", "") if isinstance(person, dict) else "") or fx.get("role") or ""
            open(os.path.join(d, "TASK.md"), "w", encoding="utf-8").write(
                f"# {who or fid}\n\n{fx.get('task', '(no task declared in scenarios.FLOWS)')}\n\nScreenshots: 01.png to {n:02d}.png, in the order the screens appear.\n")
            rows.append(f"| {len(rows) + 1} | `{fid}/` | {who} | {fx.get('task', '')} | {' and '.join(str(x) for x in sorted(widths))} | {n} |")
            total += n; print(fid, "·", n, "screenshots")
        b.close()
    if fams is not None:
        P.report_fonts(seen, opt["fonts"])
    open(os.path.join(out, "README.md"), "w", encoding="utf-8").write(
        "# Blind evaluation: material\n\nOne folder per flow, with the task (`TASK.md`) and the screenshots in order. The flows, the steps and the tasks come from "
        "`build/scenarios.py` (FLOWS): it is the same list the coherence gate checks. The evaluator did not see the build and receives only these folders; "
        "the request is in Forja's `references/blind-evaluation.md`. Their report goes in `EVALUATION.md`, in this folder.\n\n"
        "| # | Folder | Who | Task | Width | Screenshots |\n|---|---|---|---|---|---|\n" + "\n".join(rows) + f"\n\n{len(rows)} flows, {total} screenshots, final state of each screen.\n")
    print("flows:", len(rows), "· screenshots:", total, "·", out)


def main():
    a = sys.argv[1:]
    out = "screenshots"
    if "--out" in a:
        i = a.index("--out"); out = a[i + 1]; del a[i:i + 2]
    scenarios = only = None
    if "--flows" in a:
        i = a.index("--flows"); scenarios = a[i + 1]; del a[i:i + 2]
    if "--only-flows" in a:
        i = a.index("--only-flows"); only = set(a[i + 1].split(",")); del a[i:i + 2]
    keep_before = "--before" in a
    a = [x for x in a if x != "--before"]
    pairs = [x.split("=", 1) for x in a if "=" in x and not x.startswith("--")]
    _, opt = C.parse([x for x in a if "=" not in x])
    if scenarios:
        return flows(pairs, opt, out, scenarios, only, keep_before)
    idx_path = os.path.join(out, "index.json")
    old = {}
    for e in (json.load(open(idx_path)) if os.path.exists(idx_path) else []):
        u = e.get("uid") or e["file"]
        old[u] = e; old[u[:-4] if u.endswith(".png") else u + ".png"] = e  # accepts a uid with or without .png
    used = {e["id"] for e in old.values()}
    index = list({id(e): e for e in old.values() if e.get("canvas") not in {c for c, _ in pairs}}.values())
    tmp = os.path.join(tempfile.gettempdir(), "forja_shot_%d.html" % os.getpid())
    fams = P.families_of(opt["fonts"]) if opt["fonts"] else None
    seen = {}
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for cv, proj in pairs:
            os.makedirs(os.path.join(out, cv, "long"), exist_ok=True)
            cj = os.path.join(proj, "canvas.json"); c = json.load(open(cj)) if os.path.exists(cj) else {}
            order = c.get("order") or sorted(f for f in os.listdir(proj) if f.endswith(".dc.html"))
            pages = {x["id"]: x["name"] for x in c.get("pages", [])}
            for f in order:
                if not re.search(opt["only"], f):
                    continue
                path = os.path.join(proj, f); bd = c.get("boards", {}).get(f, {})
                w, h = (bd["w"], bd["h"]) if "w" in bd else O.size_of(open(path).read())
                title = bd.get("name") or f[:-8]; uid = cv + "/" + f[:-8] + ".png"
                e = old.get(uid) or old.get(cv + "/" + f[:-8])
                if e:
                    pid = e["id"]
                else:
                    pid = slug(title); k = 2
                    while pid in used:
                        pid = f"{slug(title)}-{k}"; k += 1
                    used.add(pid)
                open(tmp, "w").write(C.html_of(path, opt))
                ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, reduced_motion="reduce"); pg = ctx.new_page()
                pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
                if fams is not None:
                    seen[path] = P.fonts_in_browser(pg, fams)
                png = os.path.join(out, cv, f[:-8] + ".png")
                pg.screenshot(path=png, clip={"x": 0, "y": 0, "width": w, "height": h})
                long = None
                if w <= 430:
                    extra = pg.evaluate(LONG_JS)
                    if extra:
                        long = os.path.join(cv, "long", f[:-8] + ".png")
                        pg.screenshot(path=os.path.join(out, long), clip={"x": 0, "y": 0, "width": w, "height": h + extra})
                ctx.close()
                index.append({"id": pid, "uid": uid, "canvas": cv, "file": os.path.join(cv, f[:-8] + ".png"), "title": title,
                              "surface": "mobile" if w <= 430 else "tablet" if w < 1100 else "desktop",
                              "page": pages.get(bd.get("page"), bd.get("page", "")), "size": [w, h], "new": not e, "long": long})
                print(pid, "←", f)
        b.close()
    if fams is not None:
        P.report_fonts(seen, opt["fonts"])
    json.dump(index, open(idx_path, "w"), ensure_ascii=False, indent=1)
    print("screenshots:", len(index), "· new:", sum(1 for e in index if e.get("new")))


if __name__ == "__main__":
    main()
