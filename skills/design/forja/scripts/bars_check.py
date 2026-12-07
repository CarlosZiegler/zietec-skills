# -*- coding: utf-8 -*-
# Forja · bars_check: fixed bar and cut at the fold (a gate born in a real product, 323 findings → 0).
# Measures each artboard at the size of the standard screenshot (scroll at the top) and reports:
#   overlaps bar       content text or image crossing a tab bar, dock, composer, fixed CTA, fixed/sticky element or home indicator
#   cut at the bottom  content element cut by the bottom edge of what is visible (end of the scrollable <main> or of the artboard)
#   cut at the side    (desktop) element cut by the right edge of the artboard
# Content element = a line of text, image/video, control (button, field, chip, badge) or a box with background/border up to 200 px.
# Exceptions: layers (dialog, sheet, scrim, alert, status, [data-overlays]), lists with data-scroll="intentional" + data-fade
# and the content of a closed <details> (v2.17).
# The right fix (not hiding): the bar takes space in the flow; the scroll ends 8 px above it and the safe area (34 px);
# the last visible item ends whole (the rest starts below the fold) and no orphan title/author is left at the end.
# Usage: python3 scripts/bars_check.py <project|files.dc.html> [--fonts build/fonts] [--blobs blobmap.json] [--only regex] [--json out.json]
#        exits with code 1 if there is a failure.
import os, sys, json
_S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _S)
import _common as C
sys.path.remove(_S); sys.path.append(_S)

JS = r"""() => {
 const root = document.querySelector('x-dc > div'); const RR = root.getBoundingClientRect(); const W = RR.width, H = RR.height; const mob = W <= 430;
 const out = []; const T = 1.5;
 const vis = e => { for (let a = e; a && a !== root; a = a.parentElement) { const cs = getComputedStyle(a); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity === 0) return false;
     const d = a.parentElement; if (d && d.tagName === 'DETAILS' && !d.open && a.tagName !== 'SUMMARY') return false; } return true; };   // closed <details>: the browser keeps the content boxes, but nobody sees them
 const isOverlay = e => !!e.closest('[role="dialog"],.sheet,.scrim,[role="alert"],[role="status"],[data-overlays]');
 // bars
 const bars = [];
 for (const e of root.querySelectorAll('*')) {
   if (!vis(e) || isOverlay(e)) continue; const cs = getComputedStyle(e); const r = e.getBoundingClientRect(); if (!r.width || !r.height) continue;
   const named = e.matches('.tabbar,.dock,.cdock,.composer,.home-ind');
   const fixed = cs.position === 'fixed' || cs.position === 'sticky';
   const bottomBar = cs.position === 'absolute' && !e.closest('main') && r.bottom - RR.top >= H - 140 && r.top - RR.top >= H * .55 && r.width >= W * .5 && e.parentElement === root;
   if (named || fixed || bottomBar) bars.push(e);
 }
 const inBar = n => bars.some(b => b.contains(n));
 // visible vertical/side clip of a node
 const clipOf = e => { let L = RR.left, Rt = RR.right, Tp = RR.top, Bt = RR.bottom, edge = 'artboard';
   for (let a = e.parentElement; a && a !== root; a = a.parentElement) { const cs = getComputedStyle(a);
     if (/(hidden|clip|auto|scroll)/.test(cs.overflowY + cs.overflowX)) { const r = a.getBoundingClientRect();
       if (/(auto|scroll)/.test(cs.overflowY) || /(hidden|clip)/.test(cs.overflowY)) { if (r.bottom < Bt) { Bt = r.bottom; edge = a.matches('main') ? 'end of scroll' : /(auto|scroll)/.test(cs.overflowY) ? 'scroll' : 'clip'; } if (r.top > Tp) Tp = r.top; }
       if (/(auto|scroll|hidden|clip)/.test(cs.overflowX)) { if (r.right < Rt) Rt = r.right; if (r.left > L) L = r.left; } } }
   return {L, Rt, Tp, Bt, edge}; };
 const intentional = e => { const l = e.closest('[data-scroll="intentional"]'); return !!(l && (l.hasAttribute('data-fade') || l.querySelector('[data-fade]'))); };
 const rectsOf = n => { if (n.nodeType === 3) { const g = document.createRange(); g.selectNodeContents(n); return [...g.getClientRects()].filter(b => b.width > 1 && b.height > 1); } const r = n.getBoundingClientRect(); return r.width && r.height ? [r] : []; };
 const label = n => (n.nodeType === 3 ? n.textContent : (n.getAttribute('alt') || n.getAttribute('aria-label') || n.textContent || n.tagName)).trim().replace(/\s+/g, ' ').slice(0, 50);
 // content
 const items = [];
 const tw = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n;
 while ((n = tw.nextNode())) { if (!n.textContent.trim()) continue; const p = n.parentElement; if (!p || p.closest('[aria-hidden="true"],svg,style,script') || !vis(p) || inBar(p) || isOverlay(p)) continue; items.push([n, p, 'text']); }
 for (const e of root.querySelectorAll('img,video,svg[role="img"],button,input,select,textarea,.btn,.btn2,.chip,.selo,.inp,.ib,*')) {
   if (e.closest('[aria-hidden="true"]') && !e.matches('img') || !vis(e) || inBar(e) || isOverlay(e)) continue;
   const media = e.matches('img,video,svg[role="img"]'); const ctrl = e.matches('button,input,select,textarea,.btn,.btn2,.chip,.selo,.inp,.ib');
   let box = false;
   if (!media && !ctrl) { const cs = getComputedStyle(e); const r = e.getBoundingClientRect();
     box = r.height <= 200 && r.height > 8 && (cs.borderTopWidth !== '0px' && cs.borderTopStyle !== 'none' && cs.borderBottomWidth !== '0px' || (cs.backgroundColor !== 'rgba(0, 0, 0, 0)' && cs.backgroundColor !== getComputedStyle(e.parentElement).backgroundColor)) && !e.matches('main,.r,.sb,.nav,i,hr') && e.parentElement !== root; }
   if (media || ctrl || box) items.push([e, e, media ? 'image' : ctrl ? 'control' : 'box']);
 }
 const seen = new Set();
 for (const [nd, el, kind] of items) {
   const c = clipOf(el);
   for (const b of rectsOf(nd)) {
     // visible part
     const vt = Math.max(b.top, c.Tp), vb = Math.min(b.bottom, c.Bt), vl = Math.max(b.left, c.L), vr = Math.min(b.right, c.Rt);
     if (vb - vt <= T || vr - vl <= T) continue;
     // (a) overlap with a bar
     if (kind === 'text' || kind === 'image') for (const bar of bars) { if (bar.contains(el) || el.contains(bar)) continue; const q = bar.getBoundingClientRect();
       if (vl < q.right - T && vr > q.left + T && vt < q.bottom - T && vb > q.top + T) { const k = 'a|' + label(nd) + '|' + (bar.className || bar.tagName); if (!seen.has(k)) { seen.add(k); out.push({type: 'overlaps bar', bar: String(bar.className || bar.tagName).split(' ')[0], item: kind, text: label(nd), y: Math.round(vt - RR.top)}); } break; } }
     // (b) cut by the bottom edge
     if (b.top < c.Bt - T && b.bottom > c.Bt + T && c.edge !== 'clip' && !intentional(el)) { const k = 'b|' + label(nd); if (!seen.has(k)) { seen.add(k); out.push({type: 'cut at the bottom', edge: c.edge, item: kind, text: label(nd), y: Math.round(c.Bt - RR.top)}); } }
     if (!mob && b.left < c.Rt - T && b.right > c.Rt + T && c.edge !== 'clip' && !intentional(el) && Math.abs(c.Rt - RR.right) < 2) { const k = 'c|' + label(nd); if (!seen.has(k)) { seen.add(k); out.push({type: 'cut at the side', item: kind, text: label(nd)}); } }
     break;
   }
 }
 return out;
}"""


def main():
    files, opt = C.parse(sys.argv[1:])
    res = C.run(files, opt, JS)
    fails = [dict(x, artboard=os.path.basename(f)) for f, o in res.items() for x in (o or [])]
    for f, o in res.items():
        if o:
            print("FAIL", os.path.basename(f))
            for x in o[:6]:
                print("   ", x["type"], "|", x.get("bar", x.get("edge", "")), "|", x["text"])
    if opt["json"]:
        json.dump({"artboards": len(files), "failures": fails}, open(opt["json"], "w"), ensure_ascii=False, indent=1)
    print("artboards:", len(files), "with failures:", sum(1 for o in res.values() if o), "failures:", len(fails))
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
