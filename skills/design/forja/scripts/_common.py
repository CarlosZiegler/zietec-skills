# -*- coding: utf-8 -*-
# Forja · shared base of the per-artboard gates: lists the .dc.html files, builds the preview (holes filled and escaped,
# local fonts, /_blob/<id> swapped for the local file when --blobs is given) and runs a measuring JS on each artboard.
import os, re, sys, json, tempfile
_S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _S)
import preview as P
import overlap_check as O
sys.path.remove(_S); sys.path.append(_S)   # the skill folder goes back to the end: the i18n.py here (a template) must not shadow the project's


def parse(argv):
    """Returns (files, options). Takes project folders or .dc.html files; --fonts, --blobs, --json, --only <regex>."""
    a = list(argv); opt = {"fonts": os.environ.get("FORJA_FONTS"), "blobs": None, "json": None, "only": "."}
    for k in ("fonts", "blobs", "json", "only"):
        if "--" + k in a:
            i = a.index("--" + k); opt[k] = a[i + 1]; del a[i:i + 2]
    files = []
    for x in a:
        if os.path.isdir(x):
            files += sorted(os.path.join(x, f) for f in os.listdir(x) if f.endswith(".dc.html"))
        elif x.endswith(".dc.html"):
            files.append(x)
    files = [f for f in files if re.search(opt["only"], os.path.basename(f))]
    if opt["fonts"]:
        opt["fonts"] = P.check_fonts_dir(opt["fonts"])   # absolute and checked before the browser opens
    return files, opt


def html_of(path, opt):
    js = os.path.join(tempfile.gettempdir(), "forja_ctx_%d.js" % os.getpid())
    if not os.path.exists(js):
        open(js, "w").write(O.CTX_JS)
    html = O.prev(path, js, opt["fonts"])
    if opt["blobs"]:
        bm = json.load(open(opt["blobs"]))
        html = re.sub(r"/_blob/([0-9a-f]{32})", lambda m: "file://" + os.path.abspath(bm[m.group(1)]) if m.group(1) in bm else m.group(0), html)
    return html


def run(files, opt, js, arg=None, scale=1, wait=150):
    """Runs js on each artboard; returns {file: result}. With --fonts, checks in the browser (document.fonts) that the
    fonts of the folder loaded; if any artboard rendered with the fallback font, stops with the message (nothing counts)."""
    out, no_font = {}, {}
    tmp = os.path.join(tempfile.gettempdir(), "forja_gate_prev_%d.html" % os.getpid())   # one per process: gates run in parallel
    fams = P.families_of(opt["fonts"]) if opt["fonts"] else None
    if fams is None:
        P.warn_no_fonts()
    with P.Browser() as br:
        for f in files:
            w, h = O.size_of(open(f).read())
            ctx = br.b.new_context(viewport={"width": w, "height": h}, device_scale_factor=scale, reduced_motion="reduce")
            pg = ctx.new_page(); open(tmp, "w").write(html_of(f, opt))
            pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(wait)
            if fams is not None:
                no_font[f] = P.fonts_in_browser(pg, fams)
            out[f] = pg.evaluate(js, arg) if arg is not None else pg.evaluate(js); ctx.close()
    if fams is not None:
        P.report_fonts(no_font, opt["fonts"])
    return out
