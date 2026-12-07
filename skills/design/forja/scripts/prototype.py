# -*- coding: utf-8 -*-
"""Forja · prototype.py: navigable prototype faithful to the screens, in a single HTML, and the navigation check.

It is the LAST step of the package and only runs when the user asks (SKILL.md §12): adjustments can still change the
screens, and building and checking the prototype takes time.

Reads the published artboards (the same .dc.html of the canvas, with logic) and generates a self-contained HTML:
- each screen runs with its own logic (forja_runtime.js): taps, sheets, filters, toggles and fields work;
- the links between artboards (href="X.dc.html") navigate inside the prototype, with back/forward and an address (#/X);
- a sidebar with the screens by canvas page, search, "leads to" and "comes from" of the current screen;
- phone mode (390 with scroll, as in Play) and full-screen mode for desktop.

Usage:
  python3 scripts/prototype.py <project> [<project2> …] --out out/prototype.html
         [--only "<regex on the name>"] [--lang de]    # only the artboards of one language (suffix -EN/-PT/-DE; no suffix = base)
         [--base-lang de]                              # language of the artboards without a suffix (default: their <html lang>)
         [--fonts build/fonts] [--blobs build/blob_files.json] [--title "Product · prototype"]
         [--start Main.dc.html]
  python3 scripts/prototype.py … --check [--clicks] [--json state/prototype_check.json]

--blobs: JSON {"<blob id>": "local/path.webp"} for the images /_blob/<id> (without it, the images stay empty).
--fonts: folder of scripts/fetch_fonts.py (local.css + woff2), embedded in the HTML; without it, the Google Fonts <link> applies.

--check opens the prototype in Chromium and fails (code 1) with:
  broken-link     href to an artboard that is not in the prototype
  runtime-error   logic error when opening the screen (or, with --clicks, when tapping each control with a handler)
and lists, without failing: screens the entry does not reach, screens with no way out, and how many controls each screen has.
"""
import argparse, base64, json, os, re, sys, html as H
from collections import deque

HERE = os.path.dirname(os.path.abspath(__file__))
LANG_SUF = re.compile(r"-(EN|PT|DE)(?=(-\d+)?\.dc\.html$)")


def unesc_props(s):
    return s.replace("&amp;", "&").replace("&#39;", "'").replace("&quot;", '"')


def parse_board(path, rel):
    s = open(path, encoding="utf-8").read()
    lang = (re.search(r'<html[^>]*\blang="([^"]+)"', s) or [None, ""])[1]
    title = H.unescape((re.search(r"<title>(.*?)</title>", s, re.S) or [None, rel])[1]).strip()
    head = (re.search(r"<head>(.*?)</head>", s, re.S) or [None, ""])[1]
    head = re.sub(r'<script src="\./support\.js"></script>|<meta charset="[^"]*">|<title>.*?</title>', "", head, flags=re.S).strip()
    xdc = (re.search(r"<x-dc>(.*?)</x-dc>", s, re.S) or [None, ""])[1]
    helmet = (re.search(r"<helmet>(.*?)</helmet>", xdc, re.S) or [None, ""])[1]
    template = re.sub(r"<helmet>.*?</helmet>", "", xdc, count=1, flags=re.S).strip()
    m = re.search(r"<script type=\"text/x-dc\"[^>]*?data-props='([^']*)'[^>]*>(.*?)</script>", s, re.S)
    if not m:
        m2 = re.search(r'<script type="text/x-dc"[^>]*>(.*?)</script>', s, re.S)
        props_raw, logic = "{}", (m2.group(1) if m2 else "")
    else:
        props_raw, logic = m.group(1), m.group(2)
    try:
        dp = json.loads(unesc_props(props_raw) or "{}")
    except Exception:
        dp = {}
    prev = dp.get("$preview") or {}
    props = {k: v.get("default") for k, v in dp.items() if k != "$preview" and isinstance(v, dict) and "default" in v}
    links = sorted(set(re.findall(r'href="([^"#?:]+?\.dc\.html)', template)))
    return dict(path=rel, lang=lang, title=title, head=head, helmet=helmet, template=template, logic=logic,
                props=props, w=prev.get("width"), h=prev.get("height"), links=links)


def resolve(frm, href):
    if href.startswith("/"):
        target = href[1:]
    else:
        target = "/".join(frm.split("/")[:-1] + href.split("/"))
    parts = []
    for p in target.split("/"):
        if p == "..":
            parts and parts.pop()
        elif p and p != ".":
            parts.append(p)
    return "/".join(parts)


def load(projects, only, lang, base_lang):
    boards, pages, order = {}, [], []
    for proj in projects:
        tag = "" if len(projects) == 1 else os.path.basename(os.path.dirname(os.path.abspath(proj))) + ":"
        cj = os.path.join(proj, "canvas.json")
        canvas = json.load(open(cj, encoding="utf-8")) if os.path.exists(cj) else {}
        pname = {p["id"]: p.get("name", p["id"]) for p in canvas.get("pages", [])}
        first_page = canvas.get("pages", [{}])[0].get("id") if canvas.get("pages") else None
        bmeta = canvas.get("boards", {})
        files = []
        for root, _, fs in os.walk(proj):
            for f in fs:
                if f.endswith(".dc.html"):
                    files.append(os.path.relpath(os.path.join(root, f), proj).replace(os.sep, "/"))
        rank = {p: i for i, p in enumerate(canvas.get("order", []))}
        files.sort(key=lambda p: (rank.get(p, 10 ** 6), p))
        for rel in files:
            if rel.startswith("ds/"):
                continue
            if only and not re.search(only, os.path.basename(rel)):
                continue
            b = parse_board(os.path.join(proj, rel), rel)
            suf = LANG_SUF.search(os.path.basename(rel))
            blang = (suf.group(1).lower() if suf else (base_lang or (b["lang"] or "").split("-")[0].lower()))
            if lang and blang != lang.lower():
                continue
            meta = bmeta.get(rel, {})
            b["w"] = meta.get("w") or b["w"] or 390
            b["h"] = meta.get("h") or b["h"] or 844
            b["expand"] = meta.get("expand") == "fill"
            b["page"] = pname.get(meta.get("page") or first_page, meta.get("page") or "Screens")
            b["name"] = meta.get("title") or b["title"] or rel
            key = tag + rel
            b["path"] = key
            b["links"] = [tag + resolve(rel, h) for h in b["links"]]
            boards[key] = b
            order.append(key)
            if b["page"] not in pages:
                pages.append(b["page"])
    return boards, pages, order


def fonts_css(d):
    if not d:
        return ""
    css = open(os.path.join(d, "local.css"), encoding="utf-8").read()

    def emb(m):   # any format local.css declares (woff2 from fetch_fonts; ttf, otf or woff of a font of your own)
        p = os.path.join(d, m.group(1))
        mime = {"woff2": "font/woff2", "woff": "font/woff", "ttf": "font/ttf", "otf": "font/otf"}[m.group(2).lower()]
        return f"url(data:{mime};base64," + base64.b64encode(open(p, "rb").read()).decode() + ")" if os.path.exists(p) else m.group(0)
    return re.sub(r"""url\(\s*['"]?(?!data:|https?:)([^'")]+?\.(woff2?|ttf|otf))['"]?\s*\)""", emb, css)


def blobs_js(path):
    if not path:
        return {}
    m = json.load(open(path))
    out = {}
    for k, v in m.items():
        if not os.path.exists(v):
            continue
        ext = os.path.splitext(v)[1].lower().lstrip(".")
        mime = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "webp": "image/webp", "svg": "image/svg+xml",
                "gif": "image/gif", "woff2": "font/woff2", "css": "text/css"}.get(ext, "application/octet-stream")
        out[k] = "data:" + mime + ";base64," + base64.b64encode(open(v, "rb").read()).decode()
    return out


SHELL = r"""<!doctype html>
<html lang="__LANG__">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>__TITLE__</title>
<style>
:root{--bg:#eef0f3;--panel:#fff;--ink:#14161a;--mut:#5d636e;--line:#e2e5ea;--hi:#14161a;--sel:rgba(20,22,26,.06)}
@media (prefers-color-scheme:dark){:root{--bg:#121316;--panel:#1b1c20;--ink:#eceef2;--mut:#9aa0aa;--line:#2b2d33;--hi:#eceef2;--sel:rgba(255,255,255,.07)}}
*{box-sizing:border-box}html,body{margin:0;height:100%}
body{font:14px/1.4 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif;background:var(--bg);color:var(--ink);display:flex;overflow:hidden}
button{font:inherit;color:inherit}
:focus-visible{outline:2px solid #2f6fed;outline-offset:2px}
#side{width:280px;flex:0 0 280px;background:var(--panel);border-right:1px solid var(--line);display:flex;flex-direction:column;min-height:0}
#side.hide{display:none}
#side header{padding:14px 14px 10px;border-bottom:1px solid var(--line)}
#side h1{font-size:14px;margin:0 0 8px;font-weight:650}
#q{width:100%;padding:8px 10px;border:1px solid var(--line);border-radius:10px;background:transparent;color:inherit;font-size:14px}
#list{overflow:auto;flex:1;padding:6px 8px 16px}
#list h2{font-size:12px;font-weight:600;color:var(--mut);margin:14px 6px 4px}
#list a{display:block;padding:6px 8px;border-radius:8px;color:inherit;text-decoration:none;white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#list a:hover{background:var(--sel)}#list a[aria-current="page"]{background:var(--sel);font-weight:600}
#list a .w{color:#b3261e;font-size:12px;margin-left:6px}
#main{flex:1;display:flex;flex-direction:column;min-width:0}
#bar{display:flex;align-items:center;gap:6px;padding:8px 12px;background:var(--panel);border-bottom:1px solid var(--line)}
#bar .b{border:1px solid var(--line);background:transparent;border-radius:9px;padding:6px 10px;cursor:pointer;min-height:34px}
#bar .b:disabled{opacity:.4;cursor:default}
#bar .b[aria-pressed="true"]{background:var(--sel)}
#name{flex:1;min-width:0;font-weight:600;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;padding:0 6px}
#stage{flex:1;min-height:0;overflow:auto;display:flex;align-items:flex-start;justify-content:center;padding:24px}
#dev{background:#fff;box-shadow:0 0 0 .5px rgba(0,0,0,.12),0 18px 50px rgba(0,0,0,.18);transform-origin:top center;flex:0 0 auto}
#dev.phone{border-radius:44px;overflow:hidden}
#dev iframe{border:0;display:block;width:100%;height:100%;background:#fff}
#info{width:260px;flex:0 0 260px;background:var(--panel);border-left:1px solid var(--line);padding:14px;overflow:auto;font-size:13px}
#info.hide{display:none}
#info h3{font-size:12px;color:var(--mut);font-weight:600;margin:14px 0 6px}
#info ul{list-style:none;margin:0;padding:0}#info li{margin:2px 0}
#info a{color:inherit}#info .err{color:#b3261e}
@media (max-width:900px){#side,#info{display:none}}
</style>
</head>
<body>
<nav id="side" aria-label="Screens">
<header><h1>__TITLE__</h1><input id="q" type="search" placeholder="Search screen (/)" aria-label="Search screen"></header>
<div id="list"></div>
</nav>
<div id="main">
<div id="bar">
<button class="b" id="tSide" aria-label="Show or hide the list of screens" aria-pressed="true">☰</button>
<button class="b" id="back" aria-label="Back (left arrow)">←</button>
<button class="b" id="fwd" aria-label="Forward (right arrow)">→</button>
<button class="b" id="home" aria-label="Back to the entry">Entry</button>
<div id="name" aria-live="polite"></div>
<button class="b" id="fit" aria-pressed="true" title="Fit to the window">Fit</button>
<button class="b" id="tInfo" aria-pressed="true" title="Links of the screen">Links</button>
</div>
<div id="stage"><div id="dev"><iframe id="fr" title="Screen"></iframe></div></div>
</div>
<aside id="info" aria-label="Links of the screen"></aside>
<script>
var D = __DATA__;
var RUNTIME = __RUNTIME__;
var FONTS = __FONTS__;
var BLOBS = __BLOBS__;
var ERR = {};
var hist = [], pos = -1, fit = true;
var incoming = {};
Object.keys(D.boards).forEach(function (k) { D.boards[k].links.forEach(function (t) { (incoming[t] = incoming[t] || []).push(k); }); });
function esc(s){return String(s).replace(/[&<>"]/g,function(c){return{'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;'}[c];});}
function list(){
  var q=(document.getElementById('q').value||'').toLowerCase(), out=[];
  D.pages.forEach(function(p){
    var items=D.order.filter(function(k){var b=D.boards[k];return b.page===p&&(!q||(b.name+' '+k).toLowerCase().indexOf(q)>=0);});
    if(!items.length)return;
    out.push('<h2>'+esc(p)+'</h2>');
    items.forEach(function(k){var b=D.boards[k];var cur=hist[pos]===k?' aria-current="page"':'';
      var w=(D.dead[k]||[]).length||ERR[k]?'<span class="w">!</span>':'';
      out.push('<a href="#/'+encodeURIComponent(k)+'"'+cur+' title="'+esc(k)+'">'+esc(b.name)+w+'</a>');});
  });
  document.getElementById('list').innerHTML=out.join('')||'<p style="padding:8px;color:var(--mut)">No screen.</p>';
}
function info(k){
  var b=D.boards[k], o=[];
  o.push('<h3>Screen</h3><div>'+esc(b.name)+'</div><div style="color:var(--mut)">'+esc(k)+' · '+b.w+'×'+b.h+'</div>');
  o.push('<h3>Leads to</h3><ul>'+(b.links.length?b.links.map(function(t){return D.boards[t]?'<li><a href="#/'+encodeURIComponent(t)+'">'+esc(D.boards[t].name)+'</a></li>':'<li class="err">'+esc(t)+' (does not exist)</li>';}).join(''):'<li style="color:var(--mut)">no screen</li>')+'</ul>');
  var inc=(incoming[k]||[]).filter(function(x){return D.boards[x];});
  o.push('<h3>Comes from</h3><ul>'+(inc.length?inc.map(function(t){return '<li><a href="#/'+encodeURIComponent(t)+'">'+esc(D.boards[t].name)+'</a></li>';}).join(''):'<li style="color:var(--mut)">'+(k===D.start?'entry':'no screen leads here')+'</li>')+'</ul>');
  if(ERR[k])o.push('<h3>Errors</h3><ul>'+ERR[k].map(function(e){return '<li class="err">'+esc(e)+'</li>';}).join('')+'</ul>');
  document.getElementById('info').innerHTML=o.join('');
}
function blob(s){return String(s||'').replace(/\/_blob\/([0-9a-zA-Z_-]+)/g,function(a,id){return BLOBS[id]||a;});}
function page(b){
  var css='<style>html,body{margin:0}'+'</style>';
  return '<!doctype html><html lang="'+esc(b.lang||'')+'"><head><meta charset="utf-8"><title>'+esc(b.title)+'</title>'
    +(FONTS?'<style>'+FONTS+'</style>':'')+blob(b.head)+blob(b.helmet)+css+'</head><body><x-dc id="dc-root"></x-dc>'
    +'<scr'+'ipt>'+RUNTIME+'</scr'+'ipt></body></html>';
}
function boot(fr,k){
  var b=D.boards[k], w=fr.contentWindow;
  w.onerror=function(m){note(k,String(m));};
  try{
    w.ForjaDC.mount(w.document.getElementById('dc-root'),b,{boards:D.boards,blobs:BLOBS,
      onNavigate:function(t){go(t);},onError:function(m){note(k,m);}});
  }catch(e){note(k,'failed to mount: '+e.message);}
  window.__forja.ready=k;
}
function note(k,m){(ERR[k]=ERR[k]||[]).push(m);if(window.console)console.error('[prototype] '+m);if(hist[pos]===k)info(k);}
function show(k){
  var b=D.boards[k]; if(!b)return;
  var dev=document.getElementById('dev'), fr=document.getElementById('fr');
  var phone=b.w<=520, vh=phone?Math.min(b.h,844):b.h;
  if(b.expand&&!phone)vh=Math.max(700,Math.min(b.h,1000));
  dev.className=phone?'phone':'';
  dev.style.width=b.w+'px';dev.style.height=vh+'px';
  var st=document.getElementById('stage');
  var s=fit?Math.min(1,(st.clientWidth-48)/b.w,(phone?(st.clientHeight-48)/vh:1)):1;
  dev.style.transform='scale('+s+')';dev.style.marginBottom=(vh*(s-1))+'px';
  window.__forja.ready=null;
  fr.onload=function(){boot(fr,k);};
  fr.srcdoc=page(b);
  document.getElementById('name').textContent=b.name;
  document.title=b.name+' · '+D.title;
  document.getElementById('back').disabled=pos<=0;document.getElementById('fwd').disabled=pos>=hist.length-1;
  list();info(k);
}
function go(k,replace){
  if(!D.boards[k]){alert('This screen is not in the prototype: '+k);return;}
  if(replace){hist[pos]=k;}else{hist=hist.slice(0,pos+1);hist.push(k);pos=hist.length-1;}
  history.replaceState(null,'','#/'+encodeURIComponent(k));
  show(k);
}
window.addEventListener('hashchange',function(){var k=decodeURIComponent(location.hash.replace(/^#\//,''));if(k&&k!==hist[pos])go(k);});
document.getElementById('back').onclick=function(){if(pos>0){pos--;history.replaceState(null,'','#/'+encodeURIComponent(hist[pos]));show(hist[pos]);}};
document.getElementById('fwd').onclick=function(){if(pos<hist.length-1){pos++;history.replaceState(null,'','#/'+encodeURIComponent(hist[pos]));show(hist[pos]);}};
document.getElementById('home').onclick=function(){go(D.start);};
document.getElementById('fit').onclick=function(){fit=!fit;this.setAttribute('aria-pressed',fit);show(hist[pos]);};
document.getElementById('tSide').onclick=function(){var s=document.getElementById('side');s.classList.toggle('hide');this.setAttribute('aria-pressed',!s.classList.contains('hide'));show(hist[pos]);};
document.getElementById('tInfo').onclick=function(){var s=document.getElementById('info');s.classList.toggle('hide');this.setAttribute('aria-pressed',!s.classList.contains('hide'));show(hist[pos]);};
document.getElementById('q').oninput=list;
document.addEventListener('keydown',function(e){
  if(e.target&&/INPUT|TEXTAREA/.test(e.target.tagName))return;
  if(e.key==='ArrowLeft')document.getElementById('back').click();
  if(e.key==='ArrowRight')document.getElementById('fwd').click();
  if(e.key==='/'){e.preventDefault();document.getElementById('q').focus();}
});
window.addEventListener('resize',function(){if(hist[pos])show(hist[pos]);});
window.__forja={go:go,errors:ERR,data:D,ready:null};
var first=decodeURIComponent(location.hash.replace(/^#\//,''));
go(D.boards[first]?first:D.start);
</script>
</body>
</html>
"""


def build(a):
    boards, pages, order = load(a.projects, a.only, a.lang, a.base_lang)
    if not boards:
        sys.exit("no artboard found (check the folders, --only and --lang)")
    start = a.start if a.start in boards else next((k for k in order if os.path.basename(k).startswith("Main")), order[0])
    dead = {k: [t for t in b["links"] if t not in boards] for k, b in boards.items()}
    dead = {k: v for k, v in dead.items() if v}
    data = dict(title=a.title, boards=boards, pages=pages, order=order, start=start, dead=dead)
    runtime = open(os.path.join(HERE, "forja_runtime.js"), encoding="utf-8").read()
    js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    lang = (boards[start].get("lang") or "en")
    page = (SHELL.replace("__TITLE__", H.escape(a.title)).replace("__LANG__", H.escape(lang))
            .replace("__FONTS__", js(fonts_css(a.fonts))).replace("__BLOBS__", js(blobs_js(a.blobs)))
            .replace("__RUNTIME__", js(runtime)).replace("__DATA__", js(data)))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write(page)
    return boards, order, start, dead


def reach(boards, start):
    seen, q = {start}, deque([start])
    while q:
        k = q.popleft()
        for t in boards[k]["links"]:
            if t in boards and t not in seen:
                seen.add(t); q.append(t)
    return seen


CLICK_JS = r"""async () => {
  const fr = document.getElementById('fr'); const d = fr.contentDocument; const w = fr.contentWindow;
  const els = Array.from(d.querySelectorAll('[data-dc-handler]'));
  let n = 0;
  for (let i = 0; i < els.length; i++) {
    const all = Array.from(d.querySelectorAll('[data-dc-handler]'));
    const el = all[i]; if (!el || !el.isConnected) continue;
    const ev = el.getAttribute('data-dc-handler');
    try {
      if (ev === 'click') el.click();
      else if (ev === 'input' || ev === 'change') { if ('value' in el && el.type !== 'checkbox') el.value = (el.value || '') + 'a'; else el.click(); el.dispatchEvent(new w.Event(ev, {bubbles: true})); }
      else if (ev === 'submit') el.dispatchEvent(new w.Event('submit', {bubbles: true, cancelable: true}));
      else el.dispatchEvent(new w.Event(ev, {bubbles: true}));
      n++;
    } catch (e) { w.onerror && w.onerror('tap on ' + ev + ': ' + e.message); }
    await new Promise(r => setTimeout(r, 30));
    if (window.__forja.ready === null) break;   // navigated to another screen
  }
  return n;
}"""


def check(a, boards, order, start, dead):
    from playwright.sync_api import sync_playwright
    errs, ctrls = {}, {}
    with sync_playwright() as p:
        exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
        b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()
        pg = b.new_page(viewport={"width": 1500, "height": 1000})
        console = []
        pg.on("console", lambda m: console.append(m.text) if m.type == "error" else None)
        pg.goto("file://" + os.path.abspath(a.out))
        pg.wait_for_function("window.__forja && window.__forja.ready", timeout=15000)
        for k in order:
            pg.evaluate("k => window.__forja.go(k)", k)
            try:
                pg.wait_for_function("k => window.__forja.ready === k", arg=k, timeout=8000)
            except Exception:
                errs.setdefault(k, []).append("the screen did not mount in 8 s")
                continue
            pg.wait_for_timeout(60)
            ctrls[k] = pg.evaluate("() => document.getElementById('fr').contentDocument.querySelectorAll('[data-dc-handler]').length")
            if a.clicks and ctrls[k]:
                pg.evaluate(CLICK_JS)
                pg.wait_for_timeout(60)
        found = pg.evaluate("() => window.__forja.errors")
        b.close()
    for k, v in found.items():
        errs.setdefault(k, []).extend(v)
    seen = reach(boards, start)
    unreachable = [k for k in order if k not in seen]
    noexit = [k for k in order if not boards[k]["links"]]
    nfail = sum(len(v) for v in dead.values()) + sum(len(v) for v in errs.values())
    print(f"prototype · {len(order)} screens · entry {start}")
    for k, v in dead.items():
        for t in v:
            print(f"FAIL broken-link    {k} → {t}")
    for k, v in errs.items():
        for e in sorted(set(v)):
            print(f"FAIL runtime-error  {k}: {e[:160]}")
    print(f"INFO {len(unreachable)} screen(s) the entry does not reach" + (": " + ", ".join(unreachable[:12]) + (" …" if len(unreachable) > 12 else "") if unreachable else ""))
    print(f"INFO {len(noexit)} screen(s) with no link to another screen (check whether it is the end of a flow)")
    print(f"INFO controls with a handler: {sum(ctrls.values())} on {sum(1 for v in ctrls.values() if v)} screens" + (" (all tapped)" if a.clicks else ""))
    print(f"\n{nfail} FAIL")
    if a.json:
        json.dump(dict(start=start, screens=len(order), broken_links=dead, errors={k: sorted(set(v)) for k, v in errs.items()},
                       unreachable=unreachable, no_exit=noexit, controls=ctrls), open(a.json, "w"), ensure_ascii=False, indent=1)
    return nfail


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projects", nargs="+")
    ap.add_argument("--out", default="out/prototype.html")
    ap.add_argument("--only", default="")
    ap.add_argument("--lang", default="")
    ap.add_argument("--base-lang", default="")
    ap.add_argument("--fonts", default=os.environ.get("FORJA_FONTS", ""))
    ap.add_argument("--blobs", default="")
    ap.add_argument("--title", default="Prototype")
    ap.add_argument("--start", default="Main.dc.html")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--clicks", action="store_true")
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    boards, order, start, dead = build(a)
    size = os.path.getsize(a.out)
    print(f"written {a.out} · {len(order)} screens · {size / 1e6:.1f} MB" + ("  (above 16 MB it does not publish: use --lang or --only)" if size > 16e6 else ""))
    if a.check:
        sys.exit(1 if check(a, boards, order, start, dead) else 0)


if __name__ == "__main__":
    main()
