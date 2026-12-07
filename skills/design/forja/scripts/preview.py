# -*- coding: utf-8 -*-
# Forja · minimal local preview renderer for .dc.html (holes, sc-for, sc-if) — only for measuring and reviewing.
# Use as a module: from preview import fill, localize, Browser, natural_height, overflow_report
# - fill(html, ctx): fills holes/sc-for/sc-if with the default state (ctx = serialized Component().renderVals())
# - localize(html, fonts_dir): swaps the Google Fonts <link> for the downloaded local.css (scripts/fetch_fonts.py)
#   and removes support.js and the logic block.
# - check_fonts_dir(folder): checks the fonts folder before measuring (it exists, has local.css, every declared file exists)
#   and returns the absolute path; fonts_in_browser(pg, families): checks with document.fonts whether they loaded.
#   A layout gate that measures with the fallback font gives a wrong result without saying so (v2.17: a relative path in
#   --fonts became url(file://build/fonts/…), which does not load). Now a missing font stops the gate, with a message.
# FORJA_FONTS (environment variable) or the fonts_dir argument point to the fonts folder (default: ./fonts next to the build).
import re, os, sys, pathlib
import html as _html
from playwright.sync_api import sync_playwright

HERE = os.environ.get("FORJA_BUILD", os.getcwd())


def lookup(ctx, path):
    path = path.strip()
    if path in ("true", "false"):
        return path == "true"
    cur = ctx
    for part in path.split("."):
        if isinstance(cur, dict):
            cur = cur.get(part, "")
        else:
            return ""
    return cur


def _match(html, start, tag):
    """Index of the matching close (with nesting) of the <tag ...> that opens at start."""
    depth, pos = 0, start
    op, cl = "<" + tag, "</" + tag + ">"
    while True:
        a = html.find(op, pos)
        b = html.find(cl, pos)
        if b < 0:
            raise ValueError("unclosed " + tag)
        if 0 <= a < b:
            depth += 1; pos = a + len(op)
        else:
            depth -= 1
            if depth == 0:
                return b
            pos = b + len(cl)


def fill(html, ctx):
    out, pos = [], 0
    rx = re.compile(r'<(sc-for|sc-if)\s([^>]*)>')
    while True:
        m = rx.search(html, pos)
        if not m:
            out.append(html[pos:]); break
        out.append(html[pos:m.start()])
        tag, attrs = m.group(1), m.group(2)
        end = _match(html, m.start(), tag)
        body = html[m.end():end]
        if tag == "sc-for":
            lst = lookup(ctx, re.search(r'list="\{\{\s*([^}]+?)\s*\}\}"', attrs).group(1))
            var = re.search(r'as="([^"]+)"', attrs).group(1)
            for k, it in enumerate(lst or []):
                c = dict(ctx); c[var] = it; c["$index"] = k
                out.append(fill(body, c))
        else:
            v = lookup(ctx, re.search(r'value="\{\{\s*([^}]+?)\s*\}\}"', attrs).group(1))
            if v:
                out.append(fill(body, ctx))
        pos = end + len("</" + tag + ">")
    html = "".join(out)

    def rep_hole(m):
        v = lookup(ctx, m.group(1))
        if callable(v) or isinstance(v, dict):
            return ""
        if isinstance(v, bool):
            return "true" if v else "false"
        # the runtime escapes every hole: HTML in a value shows up as code on the screen; here too
        return _html.escape(str(v), quote=True)
    html = re.sub(r"\{\{\s*([^}]+?)\s*\}\}", rep_hole, html)
    html = re.sub(r'\sonClick="[^"]*"', "", html)
    return html


_FONTS_OK = {}
_FONT_URL = re.compile(r"""url\(\s*['"]?(?!data:|https?:|file:)([^'")]+?\.(?:woff2?|ttf|otf))['"]?\s*\)""")


def _no_font(msg):
    """Stops the gate: measuring with the fallback font gives wrong width, line breaks and height."""
    print("FONTS   " + msg)
    print("FONTS   gate stopped: the result only counts with the product fonts loaded "
          "(download them with scripts/fetch_fonts.py or fix --fonts / FORJA_FONTS).")
    sys.exit(2)


def check_fonts_dir(fonts_dir):
    """Absolute path of the fonts folder, checked: it exists, has local.css and every file local.css declares."""
    d = os.path.abspath(fonts_dir)
    if d in _FONTS_OK:
        return d
    if not os.path.isdir(d):
        _no_font(f"the fonts folder does not exist: {d} (got “{fonts_dir}”, resolved from {os.getcwd()})")
    css = os.path.join(d, "local.css")
    if not os.path.isfile(css):
        _no_font(f"the folder {d} has no local.css (it is the output of scripts/fetch_fonts.py)")
    missing = sorted({m for m in _FONT_URL.findall(open(css, encoding="utf-8").read()) if not os.path.isfile(os.path.join(d, m))})
    if missing:
        _no_font(f"{len(missing)} font file(s) declared in {css} do not exist: {', '.join(missing[:5])}")
    _FONTS_OK[d] = True
    return d


def families_of(fonts_dir):
    """Families declared by local.css in the folder (the ones the gates require loaded when the artboard uses them)."""
    css = open(os.path.join(check_fonts_dir(fonts_dir), "local.css"), encoding="utf-8").read()
    return sorted({m.strip().strip("'\"") for m in re.findall(r"font-family\s*:\s*([^;}]+)", css)})


def localize(html, fonts_dir=None):
    fonts_dir = check_fonts_dir(fonts_dir or os.environ.get("FORJA_FONTS") or os.path.join(HERE, "fonts"))
    local = open(os.path.join(fonts_dir, "local.css"), encoding="utf-8").read()
    # absolute path, as a URI: with a relative path the browser read "build" as a host name and no font loaded
    local = _FONT_URL.sub(lambda m: "url(" + pathlib.Path(os.path.join(fonts_dir, m.group(1))).as_uri() + ")", local)
    style = "<style>" + local + "</style>"
    link = re.compile(r'<link\b[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>')
    if link.search(html):   # the first <link> becomes the local style; the others (preconnect) go away
        html = link.sub(lambda m: style, html, count=1)
        html = link.sub("", html)
    elif "</head>" in html:   # artboard without a <link>: the local faces go in anyway (they only load if the artboard uses them)
        html = html.replace("</head>", style + "</head>", 1)
    else:
        html = style + html
    html = html.replace('<script src="./support.js"></script>', "")
    # remove the logic block (it does not run locally)
    html = re.sub(r'<script type="text/x-dc".*?</script>', "", html, flags=re.S)
    return html


FONTS_JS = r"""async (fams) => {
  try { await document.fonts.ready; } catch (e) {}
  const norm = s => String(s).replace(/^['"]|['"]$/g, '').trim().toLowerCase();
  const target = new Set(fams.map(norm)); const faces = [...document.fonts].filter(f => target.has(norm(f.family)));
  const out = [];
  const err = faces.filter(f => f.status === 'error');
  if (err.length) out.push('did not load: ' + [...new Set(err.map(f => norm(f.family) + ' ' + f.weight + (f.style !== 'normal' ? ' ' + f.style : '')))].slice(0, 4).join(', '));
  // a family of the folder that some drawn text uses as its first choice, with no face loaded
  const used = new Set(); const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n, k = 0;
  while ((n = tw.nextNode()) && k < 6000) { if (!n.textContent.trim()) continue; const p = n.parentElement; if (!p || !p.getClientRects().length) continue; k++;
    used.add(norm(getComputedStyle(p).fontFamily.split(',')[0])); }
  for (const f of used) { if (!target.has(f)) continue; const fs = faces.filter(x => norm(x.family) === f);
    if (!fs.some(x => x.status === 'loaded')) out.push('“' + f + '” is used on the artboard and none of its faces loaded'); }
  return {declared: faces.length, loaded: faces.filter(f => f.status === 'loaded').length, used: [...used].filter(f => target.has(f)), problems: out};
}"""


def fonts_in_browser(pg, families):
    """After loading the artboard: {declared, loaded, used, problems}. Empty `problems` = the fonts of the folder
    that the artboard uses are loaded."""
    return pg.evaluate(FONTS_JS, list(families))


def report_fonts(seen, fonts_dir):
    """seen = {artboard: result of fonts_in_browser}. Says how many artboards use the fonts of the folder and, on any
    failure, stops the gate: a measurement made with the fallback font does not count."""
    bad = {f: r["problems"] for f, r in seen.items() if r["problems"]}
    using = sum(1 for r in seen.values() if r["used"])
    if not bad:
        print(f"fonts   {os.path.abspath(fonts_dir)}: loaded on the {using} artboards that use them (of {len(seen)})")
        return
    for f, ms in list(bad.items())[:12]:
        print("FONTS   " + os.path.basename(f) + ": " + " ; ".join(ms))
    _no_font(f"{len(bad)} of {len(seen)} artboards rendered without a font declared in {os.path.abspath(fonts_dir)}")


def warn_no_fonts():
    print("WARNING no --fonts and no FORJA_FONTS: measuring with whatever font the browser has; for the gate to count, pass the fetch_fonts.py folder")


class Browser:
    def __enter__(self):
        self.p = sync_playwright().start()
        self.b = self.p.chromium.launch()
        return self

    def __exit__(self, *a):
        self.b.close(); self.p.stop()

    def page(self, w, h, reduced=False):
        ctx = self.b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce" if reduced else "no-preference")
        return ctx.new_page()

    def load(self, html, w, h, reduced=False, wait=200):
        pg = self.page(w, h, reduced)
        os.makedirs(os.path.join(HERE, "verify"), exist_ok=True)
        path = os.path.join(HERE, "verify", "_prev.html")
        open(path, "w").write(html)
        pg.goto("file://" + path)
        pg.evaluate("document.fonts.ready")
        pg.wait_for_timeout(wait)
        return pg


def natural_height(pg):
    return pg.evaluate("""() => {
      const root = document.querySelector('x-dc > div');
      const rt = root.getBoundingClientRect().top; let b = 0;
      for (const c of root.children) { const cs = getComputedStyle(c); if (cs.position === 'absolute' || cs.position === 'fixed') continue; b = Math.max(b, c.getBoundingClientRect().bottom); }
      return b - rt;
    }""")


def overflow_report(pg):
    return pg.evaluate("""() => {
      const root = document.querySelector('x-dc > div'); const rr = root.getBoundingClientRect(); const out = [];
      root.querySelectorAll('*').forEach(e => {
        if (e.ownerSVGElement) return;
        if (e.closest('[style*="overflow-x: auto"]') && e.closest('[style*="overflow-x: auto"]') !== e) return;
        const b = e.getBoundingClientRect(); if (b.width === 0) return;
        if (b.right > rr.right + 1 || b.left < rr.left - 1) out.push(e.tagName + ':' + (e.textContent || '').trim().slice(0, 30) + ' r=' + Math.round(b.right));
      });
      return out.slice(0, 6);
    }""")
