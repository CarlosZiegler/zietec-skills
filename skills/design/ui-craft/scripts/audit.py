"""Visual audit: opens the page and measures the ui-craft rules that can be measured.

Each finding comes out with the id of the rule (references/rules.md), the evidence and the fix.
It measures what it sees and says how much it saw: a page with no visible text fails (it does not pass empty).

  python3 scripts/audit.py http://localhost:3000
  python3 scripts/audit.py http://localhost:3000 --mobile --theme dark
  python3 scripts/audit.py ./build/index.html --format json

--theme dark puts data-theme="dark" and the class .dark on <html> before measuring (J4).
It exits with 1 if there is a FAIL. It needs Playwright with Chromium.
"""
import argparse, colorsys, json, os, re, sys
from collections import Counter, defaultdict

COLLECT = r"""
() => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0.05; };
  const rgba = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
  const background = el => { let e = el;
    while (e && e.nodeType === 1) { const s = getComputedStyle(e);
      if (s.backgroundImage && s.backgroundImage !== 'none' && /url\(/.test(s.backgroundImage)) return {img: true};
      if (s.backgroundImage && /gradient/.test(s.backgroundImage)) { const g = rgba(s.backgroundImage); if (g) return {rgb: g, grad: true}; }
      const c = rgba(s.backgroundColor); if (c && c[3] > 0.5) return {rgb: c}; e = e.parentElement; }
    return {rgb: [255, 255, 255, 1]}; };
  const texts = [], sizes = {}, spacing = [], colors = [], shadows = [], radii = [], borderShadow = [], caps = [], lines = [], centered = [], emoji = [];
  const emojiRe = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u;
  for (const el of document.querySelectorAll('body *')) {
    if (!vis(el) || ['SCRIPT','STYLE','SVG','PATH','svg','path'].includes(el.tagName)) continue;
    const s = getComputedStyle(el);
    const own = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
    const fs = parseFloat(s.fontSize);
    if (own) {
      sizes[Math.round(fs)] = (sizes[Math.round(fs)] || 0) + 1;
      const f = background(el);
      texts.push({t: own.slice(0, 40), fg: rgba(s.color), bg: f.rgb || null, img: !!f.img, fs, fw: parseInt(s.fontWeight) || 400});
      const lh = s.lineHeight === 'normal' ? fs * 1.2 : parseFloat(s.lineHeight);
      if (own.length > 60) {
        const r = el.getBoundingClientRect(); const nl = Math.max(1, Math.round(r.height / lh));
        lines.push({t: own.slice(0, 40), cpl: Math.round(own.length / nl), nl, fs, lh: +(lh / fs).toFixed(2)});
        if (s.textAlign === 'center' && nl > 3) centered.push(own.slice(0, 40));
      } else lines.push({t: own.slice(0, 40), cpl: 0, nl: 1, fs, lh: +(lh / fs).toFixed(2)});
      if (s.textTransform === 'uppercase') { const ls = s.letterSpacing === 'normal' ? 0 : parseFloat(s.letterSpacing) / fs; caps.push({t: own.slice(0, 30), ls: +ls.toFixed(3), len: own.length}); }
      if (/^(BUTTON|A|H1|H2|H3|H4|LI)$/.test(el.tagName) && emojiRe.test(own)) emoji.push(own.slice(0, 30));
    }
    for (const k of ['marginTop','marginBottom','marginLeft','marginRight','paddingTop','paddingBottom','paddingLeft','paddingRight','rowGap','columnGap']) {
      const v = parseFloat(s[k]); if (v >= 4) spacing.push(Math.round(v * 10) / 10); }
    for (const k of ['color','backgroundColor','borderTopColor']) { const c = rgba(s[k]); if (c && c[3] > 0.5 && (k !== 'borderTopColor' || parseFloat(s.borderTopWidth) > 0)) colors.push(c); }
    if (s.boxShadow && s.boxShadow !== 'none') shadows.push(s.boxShadow);
    const rad = parseFloat(s.borderTopLeftRadius); if (rad > 0 && rad < 200) radii.push(Math.round(rad));
    const border = ['Top','Right','Bottom','Left'].some(x => parseFloat(s['border' + x + 'Width']) > 0);
    if (border && s.boxShadow !== 'none' && el.getBoundingClientRect().width > 120) borderShadow.push(el.tagName.toLowerCase() + '.' + String(el.className).slice(0, 30));
  }
  const buttons = [...document.querySelectorAll('button, a[role=button], [role=button], input[type=submit], a.btn, a.button')].filter(vis).map(b => {
    const s = getComputedStyle(b); const r = b.getBoundingClientRect();
    return {t: (b.innerText || b.value || '').trim().slice(0, 24), bg: rgba(s.backgroundColor), w: Math.round(r.width), h: Math.round(r.height),
            group: b.parentElement ? (b.parentElement.tagName + '#' + [...document.querySelectorAll('*')].indexOf(b.parentElement)) : ''}; });
  const inputs = [...document.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]), select, textarea')].filter(vis)
    .map(i => ({fs: parseFloat(getComputedStyle(i).fontSize), label: !!(i.labels && i.labels.length) || !!i.getAttribute('aria-label'), name: i.name || i.id || i.type}));
  const imgs = [...document.images].filter(vis).map(i => ({src: (i.currentSrc || i.src).slice(-40), fit: getComputedStyle(i).objectFit,
    ar: getComputedStyle(i).aspectRatio !== 'auto' || (i.hasAttribute('width') && i.hasAttribute('height'))}));
  return {texts, sizes, spacing, colors, shadows, radii, borderShadow, caps, lines, centered, emoji, buttons, inputs, imgs};
}
"""


def lum(rgb):
    def lin(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(x) for x in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def blend(fg, bg):
    a = fg[3] if len(fg) > 3 else 1
    return [fg[i] * a + bg[i] * (1 - a) for i in range(3)]


def contrast(fg, bg):
    fg = blend(fg, bg)
    a, b = sorted((lum(fg), lum(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def hsl(rgb):
    h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in rgb[:3]))
    return h * 360, s, l


def audit(url, mobile=False, theme=None, wait=1200):
    from playwright.sync_api import sync_playwright
    if os.path.exists(url):
        url = "file://" + os.path.abspath(url)
    with sync_playwright() as p:
        b = p.chromium.launch()
        vp = {"width": 390, "height": 844} if mobile else {"width": 1440, "height": 900}
        pg = b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile).new_page()
        pg.goto(url, wait_until="load")
        if theme == "dark":
            pg.evaluate("document.documentElement.setAttribute('data-theme','dark');document.documentElement.classList.add('dark')")
        pg.wait_for_timeout(wait)
        d = pg.evaluate(COLLECT)
        b.close()

    A = []
    def finding(level, rule, evidence, fix):
        A.append({"level": level, "rule": rule, "evidence": evidence, "fix": fix})

    # E6 contrast
    bad = []
    for t in d["texts"]:
        if t["img"] or not t["fg"] or not t["bg"]:
            continue
        r = contrast(t["fg"], t["bg"])
        large = t["fs"] >= 24 or (t["fs"] >= 18.66 and t["fw"] >= 700)
        if r < (3.0 if large else 4.5):
            bad.append(f"“{t['t'][:24]}” {r:.1f}:1")
    if bad:
        finding("FAIL", "E6", f"{len(bad)} of {len(d['texts'])} texts below the minimum contrast: " + "; ".join(bad[:5]),
               "Normal text ≥ 4.5:1 and large text ≥ 3:1. Darken the text within the same hue, or invert: light background of the hue and dark text.")
    # B4 gray on a colored background
    gray_on_color = []
    for t in d["texts"]:
        if not t["fg"] or not t["bg"] or t["img"]:
            continue
        _, sf, lf = hsl(t["fg"]); _, sb, lb = hsl(t["bg"])
        if sb > 0.35 and 0.15 < lb < 0.9 and sf < 0.15 and 0.25 < lf < 0.85:
            gray_on_color.append(t["t"][:24])
    if gray_on_color:
        finding("WARN", "B4", f"{len(gray_on_color)} gray text(s) on a colored background: " + ", ".join(gray_on_color[:5]),
               "Use the hue of the background in a lighter or darker tone for the secondary text.")
    # D1 type scale
    if len(d["sizes"]) > 6:
        finding("WARN", "D1", f"{len(d['sizes'])} font sizes: " + ", ".join(f"{k}" for k in sorted(map(int, d["sizes"]))) + " px",
               "Close the scale at 5–6 sizes (e.g. 12, 14, 16, 20, 24, 36) and replace the in-between ones.")
    # D3 line width
    long_lines = [l for l in d["lines"] if l["cpl"] > 80 and l["nl"] >= 2]
    if long_lines:
        finding("WARN", "D3", f"{len(long_lines)} block(s) with more than 80 characters per line (e.g. {long_lines[0]['cpl']} in “{long_lines[0]['t'][:24]}”)",
               "max-width: 65ch on running text.")
    # D4 line height
    bad_lh = [l for l in d["lines"] if (l["fs"] <= 18 and l["nl"] >= 2 and l["lh"] < 1.35) or (l["fs"] >= 32 and l["lh"] > 1.4)]
    if bad_lh:
        finding("WARN", "D4", f"{len(bad_lh)} block(s) with line height out of range (e.g. {bad_lh[0]['fs']:.0f}px with {bad_lh[0]['lh']})",
               "Body 1.5–1.6; large titles 1.1–1.25.")
    # D7 long centered text
    if d["centered"]:
        finding("WARN", "D7", f"{len(d['centered'])} centered paragraph(s) with more than 3 lines: “{d['centered'][0][:30]}”",
               "Align left; center only for up to 3 lines.")
    # D8 uppercase
    caps = [c for c in d["caps"] if c["ls"] < 0.03]
    if caps:
        finding("WARN", "D8", f"{len(caps)} uppercase text(s) without tracking: " + ", ".join(c["t"] for c in caps[:5]),
               "letter-spacing: 0.06em to 0.1em and weight ≥ 500.")
    # C2 spacing scale
    off = [v for v in d["spacing"] if v % 4]
    if d["spacing"] and len(off) >= 3 and len(off) / len(d["spacing"]) > 0.1:
        finding("WARN", "C2", f"{len(off)} of {len(d['spacing'])} spacings off the scale of 4: " + ", ".join(f"{x:g}" for x in sorted(set(off))[:10]) + " px",
               "Use only 4, 8, 12, 16, 24, 32, 48, 64, 96, 128.")
    # E2/E8 number of hues
    hues = set()
    for c in d["colors"]:
        h, s, l = hsl(c)
        if s > 0.25 and 0.12 < l < 0.92:
            hues.add(int(h // 30))
    if len(hues) > 4:
        finding("WARN", "E2", f"{len(hues)} saturated hue families on the screen (target ≤ 3 besides the grays and states)",
               "One brand color, tinted grays and state colors; the rest goes.")
    # F2 shadows
    shadow_count = Counter(d["shadows"])
    if len(shadow_count) > 5:
        finding("WARN", "F2", f"{len(shadow_count)} different shadows (target ≤ 5 levels)", "Define 5 levels and use them by the role of the element.")
    # A4 radii
    rad = Counter(d["radii"])
    if len([r for r in rad if r < 9999]) > 4:
        finding("WARN", "A4", f"{len(rad)} different radii: " + ", ".join(str(r) for r in sorted(rad)[:10]) + " px",
               "One base radius (+ sm/lg and pill); inner radius = outer − padding.")
    # G1 border + shadow
    if len(d["borderShadow"]) >= 3:
        finding("WARN", "G1", f"{len(d['borderShadow'])} blocks with border and shadow at the same time", "Choose one separator: level 1 shadow, or background in another tone, or border.")
    # I1 / B8 more than one primary per group
    groups = defaultdict(list)
    for bt in d["buttons"]:
        if bt["bg"] and bt["bg"][3] > 0.8:
            _, s, l = hsl(bt["bg"])
            if s > 0.35 and 0.2 < l < 0.75:
                groups[bt["group"]].append(bt["t"])
    dup = {g: v for g, v in groups.items() if len(v) > 1}
    if dup:
        ex = next(iter(dup.values()))
        finding("WARN", "I1", f"{len(dup)} group(s) with more than one solid primary button (e.g. {', '.join(ex[:3])})",
               "One primary per area; the others in outline, soft tone or text only.")
    # H5 emoji
    if d["emoji"]:
        finding("WARN", "H5", f"{len(d['emoji'])} emoji in a button, menu or title: " + ", ".join(d["emoji"][:4]), "Replace them with icons from a single family.")
    # H4 images
    loose = [i["src"] for i in d["imgs"] if not i["ar"]]
    if loose:
        finding("WARN", "H4", f"{len(loose)} image(s) without a fixed proportion: " + ", ".join(loose[:3]), "aspect-ratio (or width/height) and object-fit: cover.")
    # I3 inputs
    no_label = [i["name"] for i in d["inputs"] if not i["label"]]
    if no_label:
        finding("FAIL", "I3", f"{len(no_label)} field(s) without a label: " + ", ".join(no_label[:5]), "<label for> visible above the field; a placeholder is not a label.")
    if mobile:
        small = [i["name"] for i in d["inputs"] if i["fs"] < 16]
        if small:
            finding("FAIL", "I3", f"{len(small)} field(s) with font < 16 px on the phone (iOS zooms in): " + ", ".join(small[:5]), "font-size: 16px on the inputs.")
        targets = [b for b in d["buttons"] if b["h"] < 44 or b["w"] < 44]
        if targets:
            finding("WARN", "I2", f"{len(targets)} of {len(d['buttons'])} targets below 44 px: " + ", ".join(f"“{b['t']}” {b['w']}×{b['h']}" for b in targets[:4]),
                   "Minimum height 44 px for touch; enlarge the clickable area if the visual is smaller.")
    if not d["texts"]:
        finding("FAIL", "—", "No visible text: the audit measured nothing (wrong URL, empty page or short wait).", "Check the URL and use --wait.")
    measures = {"texts": len(d["texts"]), "font_sizes": len(d["sizes"]), "spacings": len(d["spacing"]), "buttons": len(d["buttons"]),
               "fields": len(d["inputs"]), "images": len(d["imgs"]), "shadows": len(shadow_count), "radii": len(rad), "hues": len(hues)}
    return {"url": url, "theme": theme or "default", "mobile": mobile, "measures": measures, "findings": A}


def md(r):
    M = r["measures"]
    L = [f"# ui-craft audit: {r['url']} ({'phone' if r['mobile'] else 'desktop'}, theme {r['theme']})", "",
         "Measured: " + " · ".join(f"{v} {k.replace('_', ' ')}" for k, v in M.items()), ""]
    if not r["findings"]:
        L.append("No findings in the measured rules. Review by hand the ones about taste (B1, C1, F5, G2–G6) with references/rules.md.")
    for a in sorted(r["findings"], key=lambda x: x["level"] != "FAIL"):
        L += [f"## {a['level']} · {a['rule']}", "", a["evidence"], "", f"Fix: {a['fix']}", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--mobile", action="store_true")
    ap.add_argument("--theme", choices=["dark"], default=None)
    ap.add_argument("--wait", type=int, default=1200)
    ap.add_argument("--format", choices=["md", "json"], default="md")
    a = ap.parse_args()
    r = audit(a.url, a.mobile, a.theme, a.wait)
    print(json.dumps(r, ensure_ascii=False, indent=1) if a.format == "json" else md(r))
    sys.exit(1 if any(x["level"] == "FAIL" for x in r["findings"]) else 0)


if __name__ == "__main__":
    main()
