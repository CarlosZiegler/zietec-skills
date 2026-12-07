# -*- coding: utf-8 -*-
"""Forja · shift_check: layout shifts, on load and after a tap (based on fix-layout-shift, Emil Kowalski, MIT).

The artboards run with their own logic (forja_runtime.js), not with the frozen state of the preview, so that
"loading → data", "Save → Saving…" and an error message appearing are measured the way the user sees them.

Findings (FAIL, except where WARN is written):
  load-shift               CLS (Layout Instability API) of the artboard in the first --wait ms, with no tap: ≥ 0.01 FAIL
                           (Forja's rule is "nothing jumps"; 0.01 ≈ 10 px of text jumping on an 844 screen), ≥ 0.001 WARN.
                           Typical cause: a skeleton with a different height from the content, an image without
                           dimensions, content injected above what was already on the screen.
  control-resized          the tapped control changed width or height (> 1 px): "Save" → "Saving…", "Copy" →
                           "Copied!". The longest label sets the width; the new one sits on top.
  control-moved            the tapped control left its place (> 2 px): a validation message pushing the button, a banner
                           coming in above. Reserve the space or show the message below.
  content-above-moved      text that was entirely above the tapped control changed place (> 2 px).
Movement the user asked for (opening a sheet, an accordion below the control, switching tabs) does not count: what is
inside layers (sheet, dialog, menu, toast, popover) and what sits below the control are left out.
Declared exception: data-shift="intentional" on the element (with the reason in design_brief.py). It applies to the tap and,
since v2.17, to the shift on load: a shift in which everything that moved is inside marked elements leaves the sum and
shows up as INFO declared-shift (e.g. a long table with a narrow column, which re-wraps when the font arrives).
With --fonts, the gate checks in the browser that the fonts of the folder loaded; if not, it stops with the message (v2.17).

Usage: python3 scripts/shift_check.py project [another folder …] [--only "<regex>"] [--fonts build/fonts]
                                      [--wait 3000] [--max-controls 30] [--json out.json]
Exits with code 1 if there is a FAIL.
"""
import argparse, json, os, re, sys
_S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _S)
import prototype as PR
import preview as P
sys.path.remove(_S); sys.path.append(_S)   # the skill folder goes back to the end of the import path

HERE = os.path.dirname(os.path.abspath(__file__))
LAYER = '[role="dialog"],[role="menu"],[role="listbox"],[role="tooltip"],[role="alertdialog"],.sheet,.dlg,.sysdlg,.toast,.menu,.popover,.drawer,.scrim,[data-layer]'

BOOT = r"""
window.__errs = []; window.__shifts = []; window.__nav = null;
try { new PerformanceObserver(function (l) { l.getEntries().forEach(function (e) {
  var fs = (e.sources || []).map(function (s) { var n = s.node; return n && n.nodeType !== 1 ? n.parentElement : n; });
  window.__shifts.push({v: e.value, input: e.hadRecentInput, t: Math.round(e.startTime),
    decl: fs.length > 0 && fs.every(function (n) { return n && n.closest && !!n.closest('[data-shift="intentional"]'); }),
    src: (e.sources || []).map(function (s) { var n = s.node; if (!n || !n.tagName) return '?';
      return n.tagName.toLowerCase() + (n.className && typeof n.className === 'string' ? '.' + n.className.trim().split(/\s+/).slice(0,2).join('.') : '') + ' "' + (n.textContent || '').trim().slice(0, 24) + '"'; }) }); }); })
  .observe({type: 'layout-shift', buffered: true}); } catch (e) {}
window.addEventListener('error', function (e) { window.__errs.push(String(e.message)); });
ForjaDC.mount(document.getElementById('dc-root'), __BOARD__, {boards: __BOARDS__, onNavigate: function (p) { window.__nav = p; },
  onError: function (m) { window.__errs.push(m); }});
"""

SETTLE = r"""async (maxMs) => {
  const sig = () => { const r = document.getElementById('dc-root'); return r.innerHTML.length + ':' + document.documentElement.scrollHeight; };
  let last = sig(), stable = 0, t = 0;
  while (t < maxMs && stable < 400) { await new Promise(r => setTimeout(r, 100)); t += 100; const s = sig(); if (s === last) stable += 100; else { stable = 0; last = s; } }
  return t;
}"""

SNAP = r"""(arg) => {
  const LAYER = arg.layer, root = document.getElementById('dc-root');
  const inLayer = (el) => !!el.closest(LAYER) || !!el.closest('[data-shift="intentional"]');
  const pathOf = (el) => { const p = []; for (let e = el; e && e !== root; e = e.parentElement) p.unshift(Array.prototype.indexOf.call(e.parentElement.children, e)); return p.join('/'); };
  const byPath = (p) => { let e = root; for (const i of p.split('/')) { if (!e) return null; e = e.children[+i]; } return e; };
  const vis = (el) => { const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false;
    for (let e = el; e && e !== document.body; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < .05) return false; } return true; };
  const ctrls = Array.from(root.querySelectorAll('[data-dc-handler="click"],button[type="submit"]')).filter(el => vis(el) && !inLayer(el));
  if (arg.mode === 'list') return ctrls.map(el => ({path: pathOf(el), label: (el.getAttribute('aria-label') || el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40)}));
  const el = byPath(arg.path); if (!el) return null;
  const r = el.getBoundingClientRect();
  // the node is the same after the tap (the runtime reconciles, it does not recreate): we keep the references
  window.__target = {el: el, rect: [r.left, r.top, r.width, r.height]};
  window.__above = [];
  const tw = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT);
  let n; while ((n = tw.nextNode())) {
    if (n.children.length || inLayer(n) || !vis(n) || n === el || el.contains(n) || n.contains(el)) continue;
    const t = (n.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40); if (!t) continue;
    const b = n.getBoundingClientRect(); if (b.bottom <= r.top + 0.5) window.__above.push({n: n, t: t, p: [b.left, b.top]});
  }
  window.__s0 = [window.scrollX, window.scrollY];
  return {tag: el.tagName, intentional: !!el.closest('[data-shift="intentional"]')};
}"""

AFTER = r"""(arg) => {
  const LAYER = arg.layer;
  const inLayer = (el) => !!el.closest(LAYER) || !!el.closest('[data-shift="intentional"]');
  const dx = window.scrollX - window.__s0[0], dy = window.scrollY - window.__s0[1];
  const a = window.__target, el = a.el; let ctl = null;
  if (el.isConnected) { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    ctl = {before: a.rect, rect: [r.left + dx, r.top + dy, r.width, r.height], hidden: r.width < 1 || cs.display === 'none' || cs.visibility === 'hidden', layer: inLayer(el)}; }
  const moved = [];
  for (const x of window.__above) { if (!x.n.isConnected || inLayer(x.n)) continue; const b = x.n.getBoundingClientRect();
    if (Math.abs(b.left + dx - x.p[0]) > 2 || Math.abs(b.top + dy - x.p[1]) > 2) moved.push(x.t); }
  return {ctl: ctl, moved: moved, nav: window.__nav, errs: window.__errs};
}"""


def page_html(b, fonts, runtime, boards=None):
    pick = lambda x: {k: x[k] for k in ("template", "logic", "props", "path")}
    js = json.dumps(pick(b), ensure_ascii=False).replace("</", "<\\/")
    allb = json.dumps({k: pick(v) for k, v in (boards or {}).items()}, ensure_ascii=False).replace("</", "<\\/")
    return ("<!doctype html><html lang=\"%s\"><head><meta charset=\"utf-8\"><title>%s</title>%s%s%s<style>html,body{margin:0}</style></head>"
            "<body><x-dc id=\"dc-root\"></x-dc><script>%s</script><script>%s</script></body></html>") % (
        b["lang"], b["title"], ("<style>" + fonts + "</style>") if fonts else "", b["head"], b["helmet"], runtime,
        BOOT.replace("__BOARDS__", allb).replace("__BOARD__", js))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projects", nargs="+")
    ap.add_argument("--only", default="")
    ap.add_argument("--fonts", default=os.environ.get("FORJA_FONTS", ""))
    ap.add_argument("--wait", type=int, default=3000)
    ap.add_argument("--max-controls", type=int, default=30)
    ap.add_argument("--json", default="")
    ap.add_argument("--part", default="", help="i/n: measures only slice i of n (run the n slices in parallel; 400 artboards take more than 8 min in one go)")
    a = ap.parse_args()
    boards, _, order = PR.load(a.projects, a.only, "", "")
    total = len(order)
    if a.part:
        i, n = (int(x) for x in a.part.split("/"))
        order = order[i - 1::n]
        print(f"shift_check · part {i}/{n}: {len(order)} of {total} artboards (the gate only counts with all {n} parts run)")
    fams, seen = None, {}
    if a.fonts:
        a.fonts = P.check_fonts_dir(a.fonts); fams = P.families_of(a.fonts)   # checks the folder before the browser opens
    else:
        P.warn_no_fonts()
    fonts = PR.fonts_css(a.fonts) if a.fonts else ""
    runtime = open(os.path.join(HERE, "forja_runtime.js"), encoding="utf-8").read()
    finds = []
    tmp = f"/tmp/forja_shift_{os.getpid()}.html"   # one per process: the --part slices run in parallel
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
        br = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()
        for k in order:
            b = boards[k]
            open(tmp, "w", encoding="utf-8").write(page_html(b, fonts, runtime, boards))
            w, h = int(b["w"]), int(min(b["h"], 1000))
            # 1) on load, with normal motion (the shift of a skeleton shows up here)
            ctx = br.new_context(viewport={"width": w, "height": h})
            pg = ctx.new_page(); pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(a.wait)
            sh = pg.evaluate("() => window.__shifts"); errs = pg.evaluate("() => window.__errs")
            if fams is not None:
                seen[k] = P.fonts_in_browser(pg, fams)
            decl = [s for s in sh if not s["input"] and s.get("decl")]
            if decl:
                finds.append(("INFO", "declared-shift", k, f"{len(decl)} shift(s) on load inside data-shift=\"intentional\" (CLS {round(sum(s['v'] for s in decl), 4)}), left out of the sum"))
            sh = [s for s in sh if not s.get("decl")]
            cls = round(sum(s["v"] for s in sh if not s["input"]), 4)
            if cls >= 0.001:
                src = "; ".join(sorted({x for s in sh for x in s["src"]}))[:150]
                finds.append(("FAIL" if cls >= 0.01 else "WARN", "load-shift", k, f"CLS {cls} · moved: {src}"))
            for e in errs:
                finds.append(("WARN", "runtime-error", k, e[:150]))
            ctx.close()
            # 2) after each tap, in reduced motion (final position, no animation midway)
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = ctx.new_page(); pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.evaluate(SETTLE, a.wait)
            ctrls = pg.evaluate(SNAP, {"layer": LAYER, "mode": "list"})[: a.max_controls]
            for c in ctrls:
                pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.evaluate(SETTLE, a.wait)
                before = pg.evaluate(SNAP, {"layer": LAYER, "mode": "one", "path": c["path"]})
                if not before or before["intentional"]:
                    continue
                pg.evaluate("p => { let e = document.getElementById('dc-root'); for (const i of p.split('/')) e = e.children[+i]; e.click(); }", c["path"])
                pg.wait_for_timeout(350)
                aft = pg.evaluate(AFTER, {"layer": LAYER})
                if aft["nav"]:
                    continue
                lbl = c["label"] or c["path"]
                ctl = aft["ctl"]
                if ctl and not ctl["hidden"] and not ctl["layer"]:
                    bx, by_, bw, bh = ctl["before"]; ax, ay, aw, ah = ctl["rect"]
                    if abs(aw - bw) > 1 or abs(ah - bh) > 1:
                        finds.append(("FAIL", "control-resized", k, f"“{lbl}”: {bw:.0f}×{bh:.0f} → {aw:.0f}×{ah:.0f}"))
                    elif abs(ax - bx) > 2 or abs(ay - by_) > 2:
                        finds.append(("FAIL", "control-moved", k, f"“{lbl}”: ({bx:.0f},{by_:.0f}) → ({ax:.0f},{ay:.0f})"))
                if aft["moved"]:
                    finds.append(("FAIL", "content-above-moved", k, f"tap on “{lbl}” moved: " + "; ".join(aft["moved"][:3])))
                for e in aft["errs"]:
                    finds.append(("WARN", "runtime-error", k, f"tap on “{lbl}”: {e[:120]}"))
            ctx.close()
        br.close()
    # report (one finding per file + id + example)
    uniq = []
    for f in finds:
        if f not in uniq:
            uniq.append(f)
    if fams is not None:
        P.report_fonts(seen, a.fonts)
    print(f"shift_check · {len(order)} artboards")
    for lvl, fid, f, ex in sorted(uniq, key=lambda x: (("FAIL", "WARN", "INFO").index(x[0]), x[1], x[2])):
        print(f"{lvl:4} {fid:26} {f}: {ex}")
    nf = sum(1 for x in uniq if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in uniq if x[0] == 'WARN')} WARN")
    if a.json:
        json.dump([dict(level=l, id=i, file=f, example=e) for l, i, f, e in uniq], open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
