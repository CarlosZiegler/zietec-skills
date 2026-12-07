# -*- coding: utf-8 -*-
# Forja · deck_check: review of a Slides-type deck before publishing (born in the deck of a real product).
# For each slide in the order of deck.json it reports:
#   outside the area   element beyond the safe area (96 px from the bottom and right edges, at 1920×1080)
#   cover crops        image with object-fit: cover whose ratio (content box, without border) differs > 3 % from the image:
#                      it crops the sides or the top of the photographed screen. Fit the box height to the print's ratio.
#   clipped            image cut by an ancestor with overflow ≠ visible
#   overlaps           two images that cross each other (stacked phones). If the overlap is on purpose, data-overlays.
#   leaving the slide  image outside 1920×1080
# It also writes one PNG per slide to --shots to look at (the gate does not replace looking at each slide).
# Usage: python3 scripts/deck_check.py <folder with project/deck.json> [--blobs blobs.json (id→local file)] [--shots /tmp/deck] [ids...]
import os, re, sys, json

JS = r"""() => { const out = []; const ims = [...document.querySelectorAll('section img')].map(e => [e, e.getBoundingClientRect()]);
 document.querySelectorAll('section *').forEach(e => { if (e.closest('svg') && e.tagName != 'svg') return; const b = e.getBoundingClientRect();
   if (b.width && (b.bottom > 1080 - 96 || b.right > 1920 - 96)) out.push('outside the area: ' + e.tagName.toLowerCase() + '.' + (e.className.baseVal ?? e.className) + ' ' + Math.round(b.bottom) + '/' + Math.round(b.right)); });
 for (let i = 0; i < ims.length; i++) { const [e, a] = ims[i]; const cs = getComputedStyle(e); const n = e.alt || e.src.slice(-12);
   if (a.left < -1 || a.right > 1921 || a.bottom > 1081 || a.top < -1) out.push('leaving the slide: ' + n);
   for (let p = e.parentElement; p && p.tagName != 'SECTION'; p = p.parentElement) { if (getComputedStyle(p).overflow != 'visible') { const r = p.getBoundingClientRect();
     if (a.left < r.left - 1 || a.right > r.right + 1 || a.top < r.top - 1 || a.bottom > r.bottom + 1) { out.push('clipped: ' + n); break; } } }
   if (cs.objectFit == 'cover' && e.naturalWidth) { const bw = parseFloat(cs.borderLeftWidth) * 2, bh = parseFloat(cs.borderTopWidth) * 2;
     const rn = e.naturalWidth / e.naturalHeight, rb = (a.width - bw) / (a.height - bh); if (Math.abs(rn / rb - 1) > 0.03) out.push('cover crops: ' + n + ' ' + rn.toFixed(2) + ' vs ' + rb.toFixed(2)); }
   for (let j = i + 1; j < ims.length; j++) { const [f, b] = ims[j]; if (e.closest('[data-overlays]') || f.closest('[data-overlays]')) continue;
     const ox = Math.min(a.right, b.right) - Math.max(a.left, b.left), oy = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
     if (ox > 4 && oy > 4) out.push('overlaps: ' + n + ' × ' + (f.alt || f.src.slice(-12))); } }
 return [...new Set(out)]; }"""


def main():
    a = sys.argv[1:]
    def opt(k, d=None):
        if k in a:
            i = a.index(k); v = a[i + 1]; del a[i:i + 2]; return v
        return d
    blobs, shots = opt("--blobs"), opt("--shots", "/tmp/forja_deck")
    D = a.pop(0); ids = a
    P = os.path.join(D, "project"); deck = json.load(open(os.path.join(P, "deck.json")))
    css = "".join(open(os.path.join(D, f)).read() for f in deck.get("format", {}).get("shared", []) if os.path.exists(os.path.join(D, f)))
    bm = json.load(open(blobs)) if blobs else {}
    os.makedirs(shots, exist_ok=True); bad = 0
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for sid in ids or deck["order"]:
            s = open(os.path.join(P, "slides", sid + ".html")).read()
            s = re.sub(r"<aside>.*?</aside>", "", s, flags=re.S)
            s = re.sub(r"/_blob/([0-9a-f]{32})", lambda m: "file://" + os.path.abspath(bm[m.group(1)]) if m.group(1) in bm else m.group(0), s)
            h = f"<html><head><meta charset='utf-8'><style>body{{margin:0}}{css} section{{width:1920px;height:1080px;overflow:hidden}} .fade-up{{animation:none!important}}</style></head><body>{s}</body></html>"
            t = os.path.join(shots, "_s.html"); open(t, "w").write(h)
            pg = b.new_page(viewport={"width": 1920, "height": 1080}); pg.goto("file://" + t, wait_until="networkidle"); pg.wait_for_timeout(200)
            r = pg.evaluate(JS); pg.screenshot(path=os.path.join(shots, sid + ".png")); pg.close()
            if r:
                bad += 1; print("FAIL", sid); [print("   ", x) for x in r[:6]]
        b.close()
    print("slides:", len(ids or deck["order"]), "with problems:", bad, "· screenshots in", shots)
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
