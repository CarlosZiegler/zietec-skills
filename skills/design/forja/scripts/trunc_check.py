# -*- coding: utf-8 -*-
# Forja · trunc_check: clipped text (a gate born in a real product, 27 findings → 0: ellipsis in the "Later" list, chips and
# carousels cut off, a payment code, Before/After labels under the divider, a "Week 2 of 4" pill glued to the top).
# Reports, on elements with overflow hidden/clip, text-overflow: ellipsis or line-clamp:
#   width              text wider than its box
#   height             text with ellipsis/line-clamp that does not fit
#   outside the clip   a line of text that passes the edge of the clipping ancestor (card, pill, flow node)
# Ignores the natural scroll of the screen (root, <main class="scr">, .scr, .r and the [data-viewport] frame), text that is
# only for screen readers (.sr, .sr-only or a box of up to 2 px with clipping: hidden on purpose, not clipped) and the
# content of a closed <details> (v2.17).
# Ellipsis by design is no excuse: if the real text does not fit, the box grows, the line wraps or the text gets shorter.
# Usage: python3 scripts/trunc_check.py <project|files.dc.html> [--fonts build/fonts] [--blobs blobmap.json] [--only regex]
import os, sys
_S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _S)
import _common as C
sys.path.remove(_S); sys.path.append(_S)

JS = r"""() => {
 const root = document.querySelector('x-dc > div'); const out = new Set();
 const skipAnc = e => e === root || e.matches('main.scr, .scr, .r, [data-viewport], x-dc, body, html');
 const clips = e => { const cs = getComputedStyle(e); return /(hidden|clip)/.test(cs.overflowX + cs.overflowY) };
 // hidden on purpose: screen-reader-only text and the content of a closed <details>
 const hidden = e => { for (let a = e; a && a !== root; a = a.parentElement) {
     if (a.matches('.sr,.sr-only,.visually-hidden')) return true;
     const r = a.getBoundingClientRect(); if (r.width <= 2 && r.height <= 2 && clips(a)) return true;
     const d = a.parentElement; if (d && d.tagName === 'DETAILS' && !d.open && a.tagName !== 'SUMMARY') return true; } return false; };
 for (const e of root.querySelectorAll('*')) {
   const cs = getComputedStyle(e); if (!e.textContent.trim() || e.closest('[aria-hidden="true"],svg') || hidden(e)) continue;
   const r = e.getBoundingClientRect(); if (!r.width || cs.visibility === 'hidden') continue;
   const ell = cs.textOverflow === 'ellipsis' || cs.webkitLineClamp !== 'none' && cs.webkitLineClamp !== '';
   if ((ell || clips(e)) && !skipAnc(e) && !e.matches('img,video,input')) {
     if (e.scrollWidth > e.clientWidth + 1 && [...e.childNodes].some(n => n.nodeType === 3 && n.textContent.trim())) out.add('width: ' + e.textContent.trim().slice(0, 40));
     if (ell && e.scrollHeight > e.clientHeight + 1) out.add('height: ' + e.textContent.trim().slice(0, 40));
   }
 }
 const w = document.createTreeWalker(root, NodeFilter.SHOW_TEXT); let n;
 while ((n = w.nextNode())) { const t = n.textContent.trim(); if (!t) continue; const p = n.parentElement; if (!p || p.closest('[aria-hidden="true"],svg') || hidden(p)) continue;
   const cs = getComputedStyle(p); if (cs.visibility === 'hidden' || cs.textOverflow === 'ellipsis') continue;
   let a = p; while (a && a !== root && !(clips(a) && !skipAnc(a))) a = a.parentElement; if (!a || a === root) continue;
   const A = a.getBoundingClientRect(); const rg = document.createRange(); rg.selectNodeContents(n);
   for (const b of rg.getClientRects()) { if (!b.width) continue; if (b.right > A.right + 1.5 || b.left < A.left - 1.5 || b.bottom > A.bottom + 1.5) { out.add('outside the clip (' + (a.className || a.tagName) + '): ' + t.slice(0, 40)); break; } } }
 return [...out];
}"""


def main():
    files, opt = C.parse(sys.argv[1:])
    res = C.run(files, opt, JS)
    bad = 0
    for f, o in res.items():
        if o:
            bad += 1; print("CLIPPED", os.path.basename(f), "|", " ; ".join(o[:4]))
    print("artboards:", len(files), "clipped:", bad)
    if not files:
        print("WARNING: no artboard measured (check the folder and --only)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
