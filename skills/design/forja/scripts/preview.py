# -*- coding: utf-8 -*-
# Forja · renderizador mínimo de pré-visualização local para .dc.html (holes, sc-for, sc-if) — só para medir e revisar.
# Uso como módulo: from preview import fill, localize, Browser, natural_height, overflow_report
# - fill(html, ctx): preenche holes/sc-for/sc-if com o estado padrão (ctx = Component().renderVals() serializado)
# - localize(html, fonts_dir): troca o <link> do Google Fonts pelo local.css baixado (scripts/fetch_fonts.py)
#   e remove support.js e o bloco de lógica.
# - fontes_dir(pasta): confere a pasta de fontes antes de medir (existe, tem local.css, todo arquivo declarado existe)
#   e devolve o caminho absoluto; fontes_no_navegador(pg, familias): confere com document.fonts se carregaram.
#   Um gate de layout que mede com a fonte de reserva dá resultado errado sem avisar (v2.17: caminho relativo em
#   --fonts virava url(file://build/fonts/…), que não carrega). Agora a falta de fonte para o gate, com mensagem.
# FORJA_FONTS (variável de ambiente) ou o argumento fonts_dir apontam a pasta das fontes (padrão: ./fonts ao lado do build).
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
    """Índice do fechamento correspondente (com aninhamento) de <tag ...> que abre em start."""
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
        # o runtime escapa todo hole: HTML num valor aparece como código na tela; aqui também
        return _html.escape(str(v), quote=True)
    html = re.sub(r"\{\{\s*([^}]+?)\s*\}\}", rep_hole, html)
    html = re.sub(r'\sonClick="[^"]*"', "", html)
    return html


_FONTES_OK = {}
_URL_FONTE = re.compile(r"""url\(\s*['"]?(?!data:|https?:|file:)([^'")]+?\.(?:woff2?|ttf|otf))['"]?\s*\)""")


def _sem_fonte(msg):
    """Para o gate: medir com a fonte de reserva dá largura, quebra de linha e altura erradas."""
    print("FONTES  " + msg)
    print("FONTES  gate interrompido: o resultado só vale com as fontes do produto carregadas "
          "(baixe com scripts/fetch_fonts.py ou corrija --fonts / FORJA_FONTS).")
    sys.exit(2)


def fontes_dir(fonts_dir):
    """Caminho absoluto da pasta de fontes, conferida: existe, tem local.css e todo arquivo que o local.css declara."""
    d = os.path.abspath(fonts_dir)
    if d in _FONTES_OK:
        return d
    if not os.path.isdir(d):
        _sem_fonte(f"a pasta de fontes não existe: {d} (recebi “{fonts_dir}”, resolvido a partir de {os.getcwd()})")
    css = os.path.join(d, "local.css")
    if not os.path.isfile(css):
        _sem_fonte(f"a pasta {d} não tem local.css (é a saída do scripts/fetch_fonts.py)")
    falta = sorted({m for m in _URL_FONTE.findall(open(css, encoding="utf-8").read()) if not os.path.isfile(os.path.join(d, m))})
    if falta:
        _sem_fonte(f"{len(falta)} arquivo(s) de fonte declarados em {css} não existem: {', '.join(falta[:5])}")
    _FONTES_OK[d] = True
    return d


def familias_de(fonts_dir):
    """Famílias que o local.css da pasta declara (as que os gates exigem carregadas quando a prancha usa)."""
    css = open(os.path.join(fontes_dir(fonts_dir), "local.css"), encoding="utf-8").read()
    return sorted({m.strip().strip("'\"") for m in re.findall(r"font-family\s*:\s*([^;}]+)", css)})


def localize(html, fonts_dir=None):
    fonts_dir = fontes_dir(fonts_dir or os.environ.get("FORJA_FONTS") or os.path.join(HERE, "fonts"))
    local = open(os.path.join(fonts_dir, "local.css"), encoding="utf-8").read()
    # caminho absoluto, como URI: com caminho relativo o navegador lia "build" como nome de máquina e nenhuma fonte carregava
    local = _URL_FONTE.sub(lambda m: "url(" + pathlib.Path(os.path.join(fonts_dir, m.group(1))).as_uri() + ")", local)
    estilo = "<style>" + local + "</style>"
    link = re.compile(r'<link\b[^>]*fonts\.(?:googleapis|gstatic)\.com[^>]*>')
    if link.search(html):   # o primeiro <link> vira o estilo local; os outros (preconnect) saem
        html = link.sub(lambda m: estilo, html, count=1)
        html = link.sub("", html)
    elif "</head>" in html:   # prancha sem <link>: as faces locais entram do mesmo jeito (só carregam se a prancha usar)
        html = html.replace("</head>", estilo + "</head>", 1)
    else:
        html = estilo + html
    html = html.replace('<script src="./support.js"></script>', "")
    # remove o bloco de lógica (não roda localmente)
    html = re.sub(r'<script type="text/x-dc".*?</script>', "", html, flags=re.S)
    return html


FONTES_JS = r"""async (fams) => {
  try { await document.fonts.ready; } catch (e) {}
  const norm = s => String(s).replace(/^['"]|['"]$/g, '').trim().toLowerCase();
  const alvo = new Set(fams.map(norm)); const faces = [...document.fonts].filter(f => alvo.has(norm(f.family)));
  const out = [];
  const err = faces.filter(f => f.status === 'error');
  if (err.length) out.push('não carregou: ' + [...new Set(err.map(f => norm(f.family) + ' ' + f.weight + (f.style !== 'normal' ? ' ' + f.style : '')))].slice(0, 4).join(', '));
  // família da pasta que algum texto desenhado usa como primeira opção, sem nenhuma face carregada
  const usadas = new Set(); const tw = document.createTreeWalker(document.body, NodeFilter.SHOW_TEXT); let n, k = 0;
  while ((n = tw.nextNode()) && k < 6000) { if (!n.textContent.trim()) continue; const p = n.parentElement; if (!p || !p.getClientRects().length) continue; k++;
    usadas.add(norm(getComputedStyle(p).fontFamily.split(',')[0])); }
  for (const f of usadas) { if (!alvo.has(f)) continue; const fs = faces.filter(x => norm(x.family) === f);
    if (!fs.some(x => x.status === 'loaded')) out.push('“' + f + '” é usada na prancha e nenhuma face dela carregou'); }
  return {declaradas: faces.length, carregadas: faces.filter(f => f.status === 'loaded').length, usadas: [...usadas].filter(f => alvo.has(f)), problemas: out};
}"""


def fontes_no_navegador(pg, familias):
    """Depois de carregar a prancha: {declaradas, carregadas, usadas, problemas}. `problemas` vazio = as fontes da pasta
    que a prancha usa estão carregadas."""
    return pg.evaluate(FONTES_JS, list(familias))


def relata_fontes(vistos, fonts_dir):
    """vistos = {prancha: resultado de fontes_no_navegador}. Diz quantas pranchas usam as fontes da pasta e, com qualquer
    falha, para o gate: a medida feita com a fonte de reserva não vale."""
    ruins = {f: r["problemas"] for f, r in vistos.items() if r["problemas"]}
    usam = sum(1 for r in vistos.values() if r["usadas"])
    if not ruins:
        print(f"fontes  {os.path.abspath(fonts_dir)}: carregadas nas {usam} pranchas que as usam (de {len(vistos)})")
        return
    for f, ms in list(ruins.items())[:12]:
        print("FONTES  " + os.path.basename(f) + ": " + " ; ".join(ms))
    _sem_fonte(f"{len(ruins)} de {len(vistos)} pranchas renderizaram sem uma fonte declarada em {os.path.abspath(fonts_dir)}")


def aviso_sem_fontes():
    print("AVISO   sem --fonts nem FORJA_FONTS: medindo com a fonte que o navegador tiver; para o gate valer, passe a pasta do fetch_fonts.py")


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
