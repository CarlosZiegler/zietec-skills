# -*- coding: utf-8 -*-
"""Forja · delivery_check: the workflow gate. The other gates measure the artboards; this one measures whether the steps happened (v2.16).

Born in the review of a real product (2026-12-05): every per-artboard gate gave 0 FAIL and still the visual analysis of
competitors, the simplify pass, the closed alignment, the handoff actually sent and half of the landing were missing.
A step that only exists in the text of the skill gets skipped under pressure; here each step leaves a file, and the
missing file is a failure.

Usage (from the build folder, the one with build/, state/ and project/):
  python3 scripts/delivery_check.py --ws . --phase start                     # before the first canvas of screens (v2.17)
  python3 scripts/delivery_check.py --ws . --project project                 # before publishing
  python3 scripts/delivery_check.py --ws . --project project --phase final   # before the delivery message
  … --canvas app --project app/project                                       # package split over several canvases: one at a time
  … --render                                                                 # also measures an almost empty doc page and a half-empty slide
  … --history                                                                # product with previous versions: requires sources, parity and features
  … --sections hero,plans,faq                                                # sections required on the landing; no value = the default list; "" = none
  … --mode fast                                                              # fast package (v4.1); without the flag it is read from state/mode.json

Modes (v4.1, references/fast-mode.md). `full` is everything below. `fast` is the first pass of an idea: one language,
about 15 screens, a few basic flows, 3 directions, a short doc and a 6-slide pitch. In fast mode the gate requires
only what that package has (preflight, log, progress, timing, 3 competitors, design brief, lenses), skips the records
of the steps fast mode does not run (5 options, taste, laws, single source of truth, simplify, gridlines, anti-slop,
coherence, blind evaluation, handoff) and warns when the package grows past the size of a fast one. Promoting the
package to full (state/mode.json) brings all of them back.

Phases. `start` checks what belongs to the first stage and holds for the whole product: preflight, log, progress,
visual references, design brief, laws, lenses and the single source of truth (build/scenarios.py with people and flows).
It runs before any canvas of screens: research left for the end shows up as the same FAIL at every following stage, and
a FAIL that repeats stops being read. `pre` re-reads those records in the workspace (nothing is repeated per canvas) and
adds the ones of the canvas: simplify, gridlines, anti-slop, coherence and blind evaluation. `final` adds the delivery,
once per workspace, even with several canvases.

What it checks:
  steps        visual_references.py (>= 3 outside competitors), build/taste.md (taste block of the options, v3.1),
               state/pieces.json (the options as real pieces, v3.2),
               simplify (counts before and after), gridlines
               (0 deviations or each one with a reason), anti_slop.md, blind evaluation, approved laws, lenses,
               scenarios.py, state/coherence.json (output of coherence_check.py, with 0 FAIL), state/progress.md
  landing      sections marked with data-sec: hero, proof, how-it-works, differentiator, plans, faq, final-cta;
               every menu item points to a section that exists
  sample       the sample screens of the app (M-*) tell a single story: the same data-scenario, or a visible data-scenario-note
  draft        no draft marker and no backstage sentence in the visible text of the screens ([TBD], "price to be
               confirmed", TODO, "sample value", "to be confirmed with")
  height       no artboard above --max-height (8000 px, the limit of the Design type): it is split in two, not cut
  languages    how many artboards exist in a single language (the delivery has to say so)
  doc & pitch  (--render) doc page with less than 12 % used; slide with more than 30 % empty at the bottom
  final phase  state/delivery.json: handoff_sent, product_list, sources_listed, prototype_question, saved_at
Exits with code 1 if there is a FAIL.
"""
import argparse, glob, json, os, re, sys

SECTIONS = ["hero", "proof", "how-it-works", "differentiator", "plans", "faq", "final-cta"]
FAST_STEPS = {"preflight", "log", "progress", "timing", "visual-references", "design-brief", "lenses"}
FAST_MAX_SCREENS, FAST_MAX_ARTBOARDS = 20, 60
FINAL_FAST = {
    "mode_stated": "the message says this is a fast package and lists what it left out (the list is in references/fast-mode.md §5)",
    "time_stated": "the total time and the time per stage (timing.py report) are in the message",
    "promote_offer": "the offer to complete the package (same workspace, same link) was made",
    "sources_listed": "the Sources list with links is in the message",
    "saved_at": "the build was saved outside the session (repository or the user's folder): say where",
}
FINAL = {
    "handoff_sent": "the handoff files reached the user (sent, or copied to their folder with the copy confirmed), not just generated",
    "product_list": "the list of all the Forja products, with links, is in the message",
    "sources_listed": "the Sources list with links is in the message",
    "prototype_question": "the question about the navigable prototype was asked",
    "saved_at": "the build was saved outside the session (repository or the user's folder): say where",
}


def rd(p):
    try:
        return open(p, encoding="utf-8").read()
    except OSError:
        return None


def first(ws, *cands):
    for c in cands:
        p = os.path.join(ws, c)
        if os.path.exists(p) and os.path.getsize(p) > 0:
            return p
    return None


def report(header, fails, warns):
    print(header)
    for i, m in fails:
        print(f"FAIL {i:30} {m}")
    for i, m in warns:
        print(f"WARN {i:30} {m}")
    print(f"\n{len(fails)} FAIL, {len(warns)} WARN")
    sys.exit(1 if fails else 0)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ws", default=".")
    ap.add_argument("--project", nargs="+", default=["project"])
    ap.add_argument("--phase", choices=["start", "pre", "final"], default="pre")
    ap.add_argument("--canvas", default="", help="package split over several canvases: the name of this one (app, platform…); the per-canvas records are looked up with the suffix -<canvas> before the common name")
    ap.add_argument("--history", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--sections", nargs="?", const=",".join(SECTIONS), default=",".join(SECTIONS),
                    help="sections required on the landing, comma-separated; no value = the default list (%(const)s); \"\" = none")
    ap.add_argument("--max-height", type=int, default=8000, help="maximum height of an artboard in px (the Design type accepts up to 8000)")
    ap.add_argument("--fonts", default=os.environ.get("FORJA_FONTS", ""), help="folder with local.css (default: <ws>/build/fonts)")
    ap.add_argument("--mode", choices=["fast", "full"], default=None, help="default: the mode in <ws>/state/mode.json; without that file, full")
    a = ap.parse_args()
    ws = a.ws
    mode = a.mode
    if not mode:
        try:
            mode = json.load(open(os.path.join(ws, "state/mode.json"), encoding="utf-8")).get("mode", "full")
        except (OSError, ValueError):
            mode = "full"
    if mode not in ("fast", "full"):
        sys.exit(f"delivery_check: state/mode.json says mode “{mode}”; it has to be fast or full")
    fast = mode == "fast"
    fails, warns, measured = [], [], 0
    F = lambda i, m: fails.append((i, m))
    W = lambda i, m: warns.append((i, m))
    cv = a.canvas
    per_canvas = lambda *names: tuple(x for n in names for x in ((re.sub(r"(\.\w+)$", rf"-{cv}\1", n), n) if cv else (n,)))

    # ---------- steps of the workflow
    # (id, candidates, what it is, does it belong to the first stage?)
    steps = [
        ("preflight", ("state/preflight.json",), "preflight recorded", True),
        ("log", ("state/forja-log.md", "FORJA-LOG.md"), "process log: deviations, cost, cause and fix", True),
        ("progress", ("state/progress.md",), "what is done and what is left, per stage: it is where a resume starts", True),
        ("timing", ("state/timing.json",), "how long each stage took, written by timing.py (start it at the first minute)", True),
        ("visual-references", ("build/visual_references.py",), "visual analysis of the competitors (design-options.md §1)", True),
        ("design-brief", ("build/design_brief.py",), "design brief with the decisions", True),
        ("pieces", ("state/pieces.json",), "the 5 options as real pieces, checked with pieces_check.py --json (references/option-pieces.md); product started before v3.2: waive it with state/pieces.json {\"waived\": \"reason\"}", True),
        ("taste", ("build/taste.md",), "taste block (Feels / Rules / Swaps / Avoid) of the design options, checked with taste_check.py; product started before v3.1: the block of the chosen option", True),
        ("laws", ("build/laws.py",), "product laws", True),
        ("lenses", ("build/lenses.md",), "feature lenses (right-word)", True),
        ("single-source", ("build/scenarios.py",), "example people, facts and flows in one file (references/coherence.md)", True),
        ("simplify", per_canvas("state/simplify.md", "build/simplify.md"), "simplify pass with the counts before and after", False),
        ("gridlines", per_canvas("state/gridlines.json"), "measured alignment (deviations per screen)", False),
        ("anti-slop", per_canvas("build/anti_slop.md"), "the 6 answers of the anti-slop gate", False),
        ("coherence", ("state/coherence.json",), "output of coherence_check.py --json (flows, facts per person, sums, role × data)", False),
    ]
    for sid, cands, what, first_stage in steps:
        if a.phase == "start" and not first_stage:
            continue
        if fast and sid not in FAST_STEPS:
            continue
        if sid == "timing" and not fast:   # full mode: products started before v4.1 have no timing; it is a warning at the end
            if a.phase == "final" and not first(ws, *cands):
                W("no-timing", "state/timing.json does not exist: timing.py records how long each stage took (the delivery states the time)")
            continue
        measured += 1
        if not first(ws, *cands):
            after = " · belongs to the first stage: run --phase start before the first canvas of screens" if first_stage and a.phase != "start" else ""
            F("step-without-record", f"{sid}: {' or '.join(cands)} is missing ({what}){after}")
    rv = rd(os.path.join(ws, "build/visual_references.py")) or ""
    if rv and len(re.findall(r"https?://", rv)) < 3:
        F("shallow-references", "visual_references.py has fewer than 3 competitors with a URL: the analysis is of outside products, not of the client's internal tools")
    sc = rd(os.path.join(ws, "build/scenarios.py")) or ""
    if sc and not (re.search(r"^PEOPLE\s*=", sc, re.M) and re.search(r"^FLOWS\s*(=|\+=)", sc, re.M)):
        F("single-source-without-contract", "build/scenarios.py has no PEOPLE or no FLOWS: the coherence gate and the evaluation screenshots read from there (references/coherence.md)")
    lw = rd(os.path.join(ws, "build/laws.py")) or ""
    if lw and re.search(r'status\s*=\s*"proposed"', lw):
        W("proposed-laws", f"{len(re.findall(r'status\s*=\s*\"proposed\"', lw))} laws still proposed: list them at delivery")
    pj = first(ws, "state/pieces.json")
    if pj:
        c = json.load(open(pj, encoding="utf-8"))
        if c.get("waived"):
            W("pieces-waived", f"state/pieces.json waives the pieces of the options: {str(c['waived'])[:80]}")
        elif c.get("fail", 1) > 0:
            F("pieces-open", f"state/pieces.json with {c.get('fail', '?')} FAIL: fix the options and run pieces_check.py --json again")
        elif not c.get("measured"):
            F("pieces-empty", "state/pieces.json measured nothing (0 FAIL without measuring does not count)")
    if a.history:
        for n, what in (("state/sources.json", "inventory of sources"), ("state/parity.json", "destination of each old artboard"),
                        ("state/features.json", "feature map")):
            measured += 1
            if not first(ws, n):
                F("history-without-record", f"{n}: {what} (run sources_check.py)")
    if a.phase == "start":
        report(f"delivery_check · phase start · {mode} mode · {measured} items measured (what holds for the whole product, before the screens)", fails, warns)
    sp = rd(first(ws, *per_canvas("state/simplify.md", "build/simplify.md")) or "") or ""
    if sp and not (re.search(r"before", sp, re.I) and re.search(r"after", sp, re.I) and re.search(r"\d", sp)):
        F("simplify-without-count", "simplify: the counts before and after are missing (elements, primary actions, colors, sizes)")
    gl = first(ws, *per_canvas("state/gridlines.json"))
    if gl:
        g = json.load(open(gl))
        dv = g.get("deviations", None)
        if dv is None:
            F("gridlines-without-total", "gridlines.json has no `deviations`")
        elif dv > 0 and len(g.get("justified", [])) < dv:
            F("gridlines-open", f"{dv} deviations above 1 px and {len(g.get('justified', []))} justified: fix them in the padding of the container")
    cj = first(ws, "state/coherence.json")
    if cj:
        c = json.load(open(cj, encoding="utf-8"))
        if c.get("fail", 1) > 0:
            F("coherence-open", f"state/coherence.json with {c.get('fail', '?')} FAIL: fix it in the single source of truth and run coherence_check.py again")
        elif not c.get("measured"):
            F("coherence-empty", "state/coherence.json measured nothing (0 FAIL without measuring does not count)")
    # blind evaluation: material (README), the evaluator's report (EVALUATION.md) and the record finding by finding
    folders = [f"out/evaluation-{cv}"] if cv else sorted({os.path.relpath(os.path.dirname(x), ws) for x in glob.glob(os.path.join(ws, "out/evaluation*/README.md"))}) or ["out/evaluation"]
    material = [d for d in folders if first(ws, d + "/README.md")]
    reports = [d for d in folders if first(ws, d + "/EVALUATION.md")]
    record = first(ws, "state/evaluation.md")
    measured += 0 if fast else 1
    if fast:
        pass   # fast mode has no blind evaluation: the delivery says so (mode_stated)
    elif not material and not record:
        F("no-evaluation", f"blind evaluator: {folders[0]}/README.md is missing (screenshots.py --flows generates the material; template in references/blind-evaluation.md) or state/evaluation.md saying who evaluated")
    elif material and not reports and not record:
        W("evaluation-not-done", f"{', '.join(material)}: material ready and no report (EVALUATION.md): the evaluation has not happened yet; say so at delivery")
    elif reports and not record:
        (F if a.phase == "final" else W)("evaluation-without-record", f"{', '.join(reports)}/EVALUATION.md exists and state/evaluation.md does not: record it finding by finding (fixed, partly, open with the reason)")

    # ---------- artboards
    files = {}
    for p in a.project:
        for f in glob.glob(os.path.join(ws, p, "*.dc.html")) + glob.glob(os.path.join(p, "*.dc.html")):
            files[os.path.basename(f)] = f
    sections = [x.strip() for x in a.sections.split(",") if x.strip()]
    # height: the Design type accepts an artboard of up to 8000 px; above that it does not publish, and cutting content to fit is a loss
    for n in sorted(files):
        m = re.search(r'"\$preview": ?\{"width": ?(\d+), ?"height": ?(\d+)\}', open(files[n], encoding="utf-8").read())
        if m:
            measured += 1
            if int(m.group(2)) > a.max_height:
                F("artboard-too-tall", f"{n}: {m.group(2)} px (limit {a.max_height}): split it in two artboards with the seam said in the note (“continues in …”); do not cut content to fit")
    for n in sorted(files):
        if not re.fullmatch(r"(Main|D-Landing|S-Landing)(-[A-Z]{2})?\.dc\.html", n):
            continue
        src = open(files[n], encoding="utf-8").read()
        if "data-index-page" in src:   # the Main of a canvas without a landing is an index
            continue
        measured += 1
        has = set(re.findall(r'data-sec="([^"]+)"', src))
        missing = [x for x in sections if x not in has]
        if missing:
            F("landing-incomplete", f"{n}: missing the section {', '.join(missing)} (mark each section with data-sec)")
        ids = set(re.findall(r'\bid="([^"]+)"', src)) | has
        orphans = [h for h in set(re.findall(r'<a\b[^>]*href="#([^"]+)"', src)) if h not in ids]
        if orphans:
            F("menu-without-section", f"{n}: the menu points to #{', #'.join(sorted(orphans)[:4])}, which does not exist on the page")
        photos = re.findall(r'src="(/_blob/[^"]+)"', src)
        rep = sorted({f for f in photos if photos.count(f) > 1})
        if rep:
            W("repeated-photo", f"{n}: the same image appears {max(photos.count(f) for f in rep)} times on the page")
    # draft marker in the visible text of a screen (does not apply to doc and pitch, where "[TBD]" may be a pending decision said to the reader)
    DRAFT = re.compile(r"\[(TBD|TBC)\]|\[[A-ZÁÉÍÓÚÂÊÔÃÕÇ][A-ZÁÉÍÓÚÂÊÔÃÕÇ ]{3,}\]|\[[^\]<]{0,80}(to be confirmed|to be defined|a confirmar|a definir)[^\]<]{0,20}\]"
                       r"|\b(price|value|text|copy) to be (confirmed|defined)\b|\b(preço|valor|texto) a (confirmar|definir)\b|lorem ipsum", re.I)
    TODO = re.compile(r"\bTODO\b|\bFIXME\b")   # uppercase only: "todo mês" (PT) and "Todo" (ES) are normal text
    # backstage sentence: what the builder would say to the approver, written on the user's screen (v2.17)
    BACKSTAGE = re.compile(r"\b(sample|example) (value|price|rule)s?\b|\bto be (confirmed|defined|validated) with\b|\bnot yet (defined|decided)\b|\bquestion for (the )?(client|team|legal)\b"
                           r"|\b(valor|valores|regra|regras|preço|preços) de exemplo\b|\ba (confirmar|definir|validar) com\b|\bainda não (definid|decidid)[oa]s?\b|\bpergunta para (o|a) (cliente|time|jurídico)\b", re.I)
    nscreens = 0
    for n in sorted(files):
        if re.match(r"(Doc|Pitch|L-|Dir-|DS-|MAP|PAR-)", n):
            continue
        src = open(files[n], encoding="utf-8").read()
        if "data-index-page" in src or "data-internal" in src:
            continue
        vis = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", src, flags=re.S)
        vis = re.sub(r"<[^>]+>", " ", vis)
        m = DRAFT.search(vis) or TODO.search(vis)
        nscreens += 1
        if m:
            F("draft-on-screen", f"{n}: “{m.group(0)[:50]}” shows to the person; use a sample value and say so in the note of the artboard")
        elif BACKSTAGE.search(vis):
            F("draft-on-screen", f"{n}: backstage sentence on the screen (“{BACKSTAGE.search(vis).group(0)[:50]}”): whoever uses the product does not read a message from the builder; the notice goes in the note of the artboard, off the screen (an internal page of the package, such as decisions or a flow with notes, carries data-internal on the root)")
    measured += nscreens
    if fast:   # a fast package that keeps growing is a full one without its gates
        nsc = sum(1 for n in files if re.match(r"[MD]-", n) and not re.match(r"[MD]-Landing", n))
        if nsc > FAST_MAX_SCREENS:
            W("fast-over-size", f"{nsc} screens in a fast package (it is about 15, at most {FAST_MAX_SCREENS}): promote it to full (references/fast-mode.md §6) before adding more")
        if len(files) > FAST_MAX_ARTBOARDS:
            W("fast-over-size", f"{len(files)} artboards in a fast package (at most {FAST_MAX_ARTBOARDS}): promote it to full before adding more")
    # app sample: a single story
    by_lang = {}
    for n in sorted(files):
        m = re.fullmatch(r"M-[A-Za-z0-9]+?(-[A-Z]{2})?\.dc\.html", n)
        if not m:
            continue
        src = open(files[n], encoding="utf-8").read()
        c = re.search(r'data-scenario="([^"]+)"', src)
        by_lang.setdefault(m.group(1) or "", []).append((n, c.group(1) if c else None, "data-scenario-note" in src))
    for lang, lst in by_lang.items():
        measured += len(lst)
        without = [n for n, c, _ in lst if c is None]
        if without:
            F("sample-without-scenario", f"{len(without)} sample screens without data-scenario (e.g. {without[0]}): each screen says whose data it shows")
            continue
        base = lst[0][1]
        others = [n for n, c, note in lst if c != base and not note]
        if others:
            F("sample-mixes-scenarios", f"{', '.join(others[:4])}: a person other than {base}, without a data-scenario-note visible on the screen")
    # languages
    single = [n for n in files if not re.fullmatch(r"(Main|[MD]-[A-Za-z0-9]+?|Pitch|Doc)(-[A-Z]{2})?(-\d\d)?\.dc\.html", n)]
    if files and len(single) > len(files) / 2:
        W("single-language", f"{len(single)} of {len(files)} artboards exist in a single language: say so at delivery")

    # ---------- how full doc and pitch are
    if a.render:
        _S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _S)
        from preview import localize, warn_no_fonts
        sys.path.remove(_S); sys.path.append(_S)
        from playwright.sync_api import sync_playwright
        fd = a.fonts or os.path.join(ws, "build", "fonts")
        with_fonts = bool(a.fonts) or os.path.exists(os.path.join(fd, "local.css"))   # --fonts given and broken: localize stops with the message
        if not with_fonts:
            warn_no_fonts()
        targets = sorted(n for n in files if re.fullmatch(r"(Doc|Pitch)(-[A-Z]{2})?-\d\d\.dc\.html", n))
        last = {}
        for n in targets:
            last[re.sub(r"\d\d\.dc\.html$", "", n)] = n
        with sync_playwright() as p:
            exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
            b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()
            for n in targets:
                raw = open(files[n], encoding="utf-8").read()
                m = re.search(r'"\$preview": ?\{"width": ?(\d+), ?"height": ?(\d+)\}', raw)
                if not m:
                    continue
                w, h = int(m.group(1)), int(m.group(2))
                tmp = f"/tmp/forja_delivery_{os.getpid()}.html"
                if with_fonts:
                    html = localize(raw, fd)
                else:   # no local fonts: measures with the system font (how full the page is changes little)
                    html = re.sub(r'<script type="text/x-dc".*?</script>', "", raw.replace('<script src="./support.js"></script>', ""), flags=re.S)
                open(tmp, "w", encoding="utf-8").write(html)
                pg = b.new_page(viewport={"width": w, "height": h}, reduced_motion="reduce")
                pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
                r = pg.evaluate("""() => {
                  const root = document.querySelector('x-dc > div') || document.body;
                  const area = root.querySelector('main') || root.children[1] || root;
                  const ar = area.getBoundingClientRect(); let top = 1e9, bot = -1e9, n = 0;
                  const tw = document.createTreeWalker(area, NodeFilter.SHOW_TEXT); let t;
                  while ((t = tw.nextNode())) { if (!t.textContent.trim()) continue; const el = t.parentElement;
                    if (!el || el.closest('header,footer,[data-footer],[data-skip]')) continue;
                    const rg = document.createRange(); rg.selectNodeContents(t);
                    for (const q of rg.getClientRects()) { if (q.height < 2 || q.top > ar.top + 0.9 * ar.height) continue;   // the slide footer does not count
                      top = Math.min(top, q.top); bot = Math.max(bot, q.bottom); n++; } }
                  area.querySelectorAll('img,svg,table,figure,.phbox,.phwrap,[data-mock]').forEach(e => { const q = e.getBoundingClientRect();
                    if (q.height > 24 && !e.closest('header,footer')) { top = Math.min(top, q.top); bot = Math.max(bot, q.bottom); } });
                  return {h: ar.height, used: n ? Math.max(0, bot - Math.max(top, ar.top)) : 0, below: n ? Math.max(0, ar.bottom - bot) : ar.height, cover: !!root.querySelector('[data-cover]') || root.querySelectorAll('h1').length > 0 && n < 14};
                }""")
                pg.close()
                measured += 1
                cover = ("data-cover" in raw or n.endswith("-01.dc.html")) if n.startswith("Pitch") else r["cover"]
                if cover or n in last.values():
                    continue
                if n.startswith("Doc") and r["used"] < 0.12 * r["h"]:
                    F("almost-empty-page", f"{n}: {round(100 * r['used'] / r['h'])} % of the page used: merge it with the previous one")
                elif n.startswith("Pitch") and r["below"] > 0.30 * r["h"]:
                    W("half-empty-slide", f"{n}: {round(100 * r['below'] / r['h'])} % of the slide empty at the bottom: compose the whole slide")
            b.close()

    # ---------- final phase
    if a.phase == "final":
        dj = {}
        dp = os.path.join(ws, "state/delivery.json")
        if os.path.exists(dp):
            dj = json.load(open(dp))
        for k, what in (FINAL_FAST if fast else FINAL).items():
            measured += 1
            if not dj.get(k):
                F("delivery-incomplete", f"{k}: {what}")
        for hf in () if fast else ("DESIGN.md", "PRD.md", "CLAUDE.md"):
            if not first(ws, f"build/handoff/{hf}"):
                F("handoff-missing", f"build/handoff/{hf}")
        if not first(ws, "state/published.json"):
            W("no-published", "state/published.json does not exist: batch.py --mark records canvas, batch, version and sha of each file (it is what says what is live without listing the canvas)")

    report(f"delivery_check · phase {a.phase} · {mode} mode · {measured} items measured · {len(files)} artboards", fails, warns)


if __name__ == "__main__":
    main()
