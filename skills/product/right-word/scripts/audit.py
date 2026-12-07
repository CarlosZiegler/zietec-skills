"""UI and performance audit with evidence: opens the page and names what it found.

It measures and points by the name of the lens, with the evidence and the fix request already sharpened:
  - Layout shift (CLS) and which elements jumped           → Tabular numerals / Perceived latency
  - LCP and long tasks on load                             → Doherty threshold / Response time limits
  - Repeated requests (same method and URL)                → Idempotency / Debounce vs throttle
  - Typing in the search: how many requests go out         → Debounce vs throttle   (with --search)
  - Buttons with a generic label (OK, Submit, Yes…)        → Verb-first labels
  - Numbers that change width (no tabular-nums)            → Tabular numerals
  - Images without width and height                        → Layout shift
  - More than 6 font sizes on the screen                   → Type scale
  - Spacings off the 4/8 grid                              → 8-point grid
  - Buttons and links below 44 px on the phone             → Poka-yoke (touch target)

  python3 scripts/audit.py https://localhost:3000/orders
  python3 scripts/audit.py http://localhost:5173 --search "input[type=search]" --mobile
  python3 scripts/audit.py ./build/index.html --format json

It needs Playwright with Chromium (pip install playwright && playwright install chromium).
It does not measure what it did not see: each line says how many items it examined (vacuously true).
"""
import argparse, json, os, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terms import TERMS  # noqa: E402

BY_NAME = {t["term"]: t for t in TERMS}
GENERIC = {"ok", "okay", "submit", "send", "yes", "no", "enviar", "sim", "nao", "não", "confirmar", "confirm",
             "clique aqui", "click here", "aqui", "here", "go", "ir", "continuar", "continue", "salvar", "save", "absenden", "ja", "nein"}

OBS = r"""
window.__rw = {cls: 0, shifts: [], lcp: 0, long: 0, longMs: 0};
new PerformanceObserver(l => { for (const e of l.getEntries()) { if (e.hadRecentInput) continue;
  window.__rw.cls += e.value;
  for (const s of (e.sources || [])) { const n = s.node; if (!n || !n.nodeType) continue;
    const el = n.nodeType === 1 ? n : n.parentElement; if (!el) continue;
    window.__rw.shifts.push({v: +e.value.toFixed(4), tag: el.tagName.toLowerCase(),
      cls: (el.className && el.className.baseVal === undefined ? String(el.className) : '').slice(0, 40),
      text: (el.textContent || '').trim().slice(0, 40)}); } } }).observe({type: 'layout-shift', buffered: true});
new PerformanceObserver(l => { for (const e of l.getEntries()) window.__rw.lcp = e.startTime; }).observe({type: 'largest-contentful-paint', buffered: true});
try { new PerformanceObserver(l => { for (const e of l.getEntries()) { window.__rw.long++; window.__rw.longMs += e.duration; } }).observe({type: 'longtask', buffered: true}); } catch (_) {}
"""

INSPECT = r"""
() => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const ctrls = [...document.querySelectorAll('button, a[href], [role=button], input[type=submit], input[type=button]')].filter(vis);
  const labels = ctrls.map(el => ({text: (el.innerText || el.value || el.getAttribute('aria-label') || '').trim(),
    w: Math.round(el.getBoundingClientRect().width), h: Math.round(el.getBoundingClientRect().height)}));
  const num = /^[\s$€£R¥]*[-+]?\d[\d.,\s]*(%|€|\$|k|m)?\s*$/i;
  const nums = [];
  for (const el of document.querySelectorAll('body *')) {
    if (el.children.length || !vis(el)) continue;
    const t = (el.textContent || '').trim();
    if (t.length < 2 || t.length > 18 || !num.test(t) || !/\d{2,}|\d[.,]\d/.test(t)) continue;
    const f = getComputedStyle(el).fontVariantNumeric || '';
    nums.push({text: t, tab: f.includes('tabular-nums')});
  }
  const imgs = [...document.images].filter(vis).map(i => ({src: (i.currentSrc || i.src || '').slice(-50),
    dims: i.hasAttribute('width') && i.hasAttribute('height') || !!getComputedStyle(i).aspectRatio && getComputedStyle(i).aspectRatio !== 'auto'}));
  const sizes = new Set(), spacing = [];
  for (const el of document.querySelectorAll('body *')) {
    if (!vis(el)) continue;
    const cs = getComputedStyle(el);
    const hasText = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (hasText) sizes.add(Math.round(parseFloat(cs.fontSize) * 10) / 10);
    for (const k of ['marginTop','marginBottom','marginLeft','marginRight','paddingTop','paddingBottom','paddingLeft','paddingRight','rowGap','columnGap']) {
      const v = parseFloat(cs[k]); if (v >= 4) spacing.push(Math.round(v * 10) / 10);
    }
  }
  return {labels, nums, imgs, sizes: [...sizes].sort((a, b) => a - b), spacing};
}
"""


def audit(url, mobile=False, search=None, wait=2500):
    from playwright.sync_api import sync_playwright
    if os.path.exists(url):
        url = "file://" + os.path.abspath(url)
    out = {"url": url, "findings": [], "measures": {}}
    with sync_playwright() as p:
        b = p.chromium.launch()
        vp = {"width": 390, "height": 844} if mobile else {"width": 1440, "height": 900}
        ctx = b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile)
        pg = ctx.new_page()
        pg.add_init_script(OBS)
        requests = []
        pg.on("request", lambda r: requests.append((r.method, r.url, r.resource_type)))
        errors = []
        pg.on("pageerror", lambda e: errors.append(str(e)))
        pg.goto(url, wait_until="load")
        pg.wait_for_timeout(wait)
        rw = pg.evaluate("window.__rw")
        insp = pg.evaluate(INSPECT)
        data = [(m, u) for m, u, t in requests if t in ("xhr", "fetch")]
        dup = {k: n for k, n in Counter(data).items() if n > 1}
        typed = None
        if search:
            before = len(requests)
            pg.click(search)
            pg.keyboard.type("search test", delay=40)
            pg.wait_for_timeout(1200)
            typed = sum(1 for m, u, t in requests[before:] if t in ("xhr", "fetch"))
        b.close()

    M = out["measures"]
    M.update(cls=round(rw["cls"], 4), lcp_ms=round(rw["lcp"]), long_tasks=rw["long"], long_tasks_ms=round(rw["longMs"]),
             data_requests=len(data), controls=len(insp["labels"]), numbers=len(insp["nums"]), images=len(insp["imgs"]),
             js_errors=len(errors), font_sizes=len(insp["sizes"]), spacings=len(insp["spacing"]))

    def finding(level, term, evidence, request=None, verify=None):
        t = BY_NAME.get(term, {})
        out["findings"].append({"level": level, "term": term, "evidence": evidence,
                               "request": request or t["smart"], "verify": verify or t["verify"]})

    LS = ("Layout shift (CLS)",
          "Reserve space for late content: fixed-size slots, skeletons with the final geometry, width and height on every image; nothing above the fold moves after first paint.",
          "Load with a slow network and cold cache: CLS < 0.1 and no element above the fold moves.")

    if rw["cls"] >= 0.1:
        finding("FAIL", LS[0], f"CLS {rw['cls']:.3f} (target < 0.1). These jumped: " +
               "; ".join(f"{s['tag']}“{s['text']}”" for s in rw["shifts"][:5]), LS[1], LS[2])
    elif rw["cls"] >= 0.01:
        finding("WARN", LS[0], f"CLS {rw['cls']:.3f}: there is a shift on load. These jumped: " +
               "; ".join(f"{s['tag']}“{s['text']}”" for s in rw["shifts"][:3]), LS[1], LS[2])
    if rw["lcp"] > 2500:
        finding("FAIL", "Perceived latency", f"LCP {rw['lcp']:.0f} ms (target ≤ 2500 ms).",
               "Bring LCP under 2.5 s: render the main content on the server, preload the hero image and font, and defer scripts that are not needed for the first screen.",
               "Lighthouse or this audit on a mid-range phone profile: LCP ≤ 2500 ms in 3 runs out of 3.")
    if rw["longMs"] > 200:
        finding("WARN", "Doherty threshold", f"{rw['long']} long tasks adding up to {rw['longMs']:.0f} ms on load.",
               "Split main-thread work over 50 ms: defer non-critical scripts, move heavy parsing to a worker, and hydrate below-the-fold islands later.",
               "Performance panel on load: no task over 50 ms before the first interaction.")
    if dup:
        finding("WARN", "Single source of truth", f"{len(dup)} repeated request(s) on load: " +
               "; ".join(f"{m} {u[-60:]} ×{n}" for (m, u), n in list(dup.items())[:4]),
               "Deduplicate identical requests: one cache key per resource (TanStack Query or the router loader), never fetch the same data in both loader and component.",
               "Network panel on load: each data URL is requested once.")
    if typed is not None and typed > 2:
        finding("FAIL", "Debounce vs throttle", f"Typing 11 characters in the search fired {typed} requests (target: 1 or 2).")
    gen = [r["text"] for r in insp["labels"] if r["text"].lower().strip(" .!") in GENERIC]
    if gen:
        finding("WARN", "Verb-first labels", f"{len(gen)} button(s) with a generic label: " + ", ".join(sorted(set(gen))[:8]))
    no_tab = [n["text"] for n in insp["nums"] if not n["tab"]]
    if no_tab:
        finding("WARN", "Tabular numerals", f"{len(no_tab)} of {len(insp['nums'])} numbers without tabular-nums: " + ", ".join(no_tab[:6]))
    no_dim = [i["src"] for i in insp["imgs"] if not i["dims"]]
    if no_dim:
        finding("WARN", LS[0], f"{len(no_dim)} image(s) without width and height (they will push the layout): " + ", ".join(no_dim[:3]), LS[1], LS[2])
    if len(insp["sizes"]) > 6:
        finding("WARN", "Type scale", f"{len(insp['sizes'])} different font sizes on the screen (target ≤ 5–6): " +
               ", ".join(f"{x:g}" for x in insp["sizes"][:12]) + " px")
    off = [v for v in insp["spacing"] if v % 4]
    if insp["spacing"] and len(off) >= 3 and len(off) / len(insp["spacing"]) > 0.2:
        vals = sorted(set(off))
        finding("WARN", "8-point grid", f"{len(off)} of {len(insp['spacing'])} spacings off the 4/8 grid: " +
               ", ".join(f"{x:g}" for x in vals[:10]) + " px")
    if mobile:
        small = [r for r in insp["labels"] if r["h"] < 44 or r["w"] < 44]
        if small:
            finding("WARN", "Poka-yoke", f"{len(small)} of {len(insp['labels'])} touch targets below 44 px: " +
                   ", ".join(f"“{r['text'][:20]}” {r['w']}×{r['h']}" for r in small[:5]))
    if errors:
        finding("FAIL", "Graceful degradation", f"{len(errors)} JavaScript error(s): {errors[0][:120]}")
    if not insp["labels"] and not insp["nums"]:
        finding("FAIL", "Vacuously true", "The page had no visible controls or numbers: the audit measured nothing. Check the URL and the wait time.")
    return out


def md(r):
    M = r["measures"]
    L = [f"# right-word audit: {r['url']}", "",
         f"Measured: CLS {M['cls']} · LCP {M['lcp_ms']} ms · {M['long_tasks']} long tasks ({M['long_tasks_ms']} ms) · "
         f"{M['data_requests']} data requests · {M['controls']} controls · {M['numbers']} numbers · {M['images']} images · "
         f"{M['font_sizes']} font sizes · {M['spacings']} spacings · {M['js_errors']} JS errors", ""]
    if not r["findings"]:
        L.append("No findings in the measured lenses. Also run review mode on the screens (states, text, hierarchy).")
    for a in sorted(r["findings"], key=lambda x: x["level"] != "FAIL"):
        L += [f"## {a['level']} · {a['term']}", "", a["evidence"], "", f"Request: {a['request']}", "", f"Verify: {a['verify']}", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--mobile", action="store_true", help="viewport 390×844 with touch")
    ap.add_argument("--search", help="selector of the search field, to measure debounce")
    ap.add_argument("--wait", type=int, default=2500, help="ms of wait after load")
    ap.add_argument("--format", choices=["md", "json"], default="md")
    a = ap.parse_args()
    r = audit(a.url, a.mobile, a.search, a.wait)
    print(json.dumps(r, ensure_ascii=False, indent=1) if a.format == "json" else md(r))
    sys.exit(1 if any(x["level"] == "FAIL" for x in r["findings"]) else 0)


if __name__ == "__main__":
    main()
