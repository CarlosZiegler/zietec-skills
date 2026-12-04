"""Auditoria de UI e performance com evidência: abre a página e nomeia o que achou.

Mede e aponta pelo nome da lente, com a evidência e o pedido de correção já afiado:
  - Layout shift (CLS) e quais elementos pularam          → Tabular numerals / Perceived latency
  - LCP e tarefas longas no carregamento                  → Doherty threshold / Response time limits
  - Pedidos repetidos (mesmo método e URL)               → Idempotency / Debounce vs throttle
  - Digitação na busca: quantos pedidos saem             → Debounce vs throttle   (com --busca)
  - Botões com rótulo genérico (OK, Enviar, Sim…)        → Verb-first labels
  - Números que mudam de largura (sem tabular-nums)      → Tabular numerals
  - Imagens sem largura e altura                         → Layout shift
  - Mais de 6 tamanhos de fonte na tela                  → Type scale
  - Espaçamentos fora da grade de 4/8                    → 8-point grid
  - Botões e links abaixo de 44 px no celular            → Poka-yoke (alvo de toque)

  python3 scripts/auditar.py https://localhost:3000/pedidos
  python3 scripts/auditar.py http://localhost:5173 --busca "input[type=search]" --mobile
  python3 scripts/auditar.py ./build/index.html --formato json

Precisa de Playwright com Chromium (pip install playwright && playwright install chromium).
Não mede o que não viu: cada linha diz quantos itens examinou (vacuously true).
"""
import argparse, json, os, sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from termos import TERMOS  # noqa: E402

POR_NOME = {t["term"]: t for t in TERMOS}
GENERICOS = {"ok", "okay", "submit", "send", "yes", "no", "enviar", "sim", "nao", "não", "confirmar", "confirm",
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

INSPECAO = r"""
() => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none'; };
  const ctrls = [...document.querySelectorAll('button, a[href], [role=button], input[type=submit], input[type=button]')].filter(vis);
  const rotulos = ctrls.map(el => ({text: (el.innerText || el.value || el.getAttribute('aria-label') || '').trim(),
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
  const sizes = new Set(), esp = [];
  for (const el of document.querySelectorAll('body *')) {
    if (!vis(el)) continue;
    const cs = getComputedStyle(el);
    const temTexto = [...el.childNodes].some(n => n.nodeType === 3 && n.textContent.trim());
    if (temTexto) sizes.add(Math.round(parseFloat(cs.fontSize) * 10) / 10);
    for (const k of ['marginTop','marginBottom','marginLeft','marginRight','paddingTop','paddingBottom','paddingLeft','paddingRight','rowGap','columnGap']) {
      const v = parseFloat(cs[k]); if (v >= 4) esp.push(Math.round(v * 10) / 10);
    }
  }
  return {rotulos, nums, imgs, sizes: [...sizes].sort((a, b) => a - b), esp};
}
"""


def auditar(url, mobile=False, busca=None, esperar=2500):
    from playwright.sync_api import sync_playwright
    if os.path.exists(url):
        url = "file://" + os.path.abspath(url)
    out = {"url": url, "achados": [], "medidas": {}}
    with sync_playwright() as p:
        b = p.chromium.launch()
        vp = {"width": 390, "height": 844} if mobile else {"width": 1440, "height": 900}
        ctx = b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile)
        pg = ctx.new_page()
        pg.add_init_script(OBS)
        pedidos = []
        pg.on("request", lambda r: pedidos.append((r.method, r.url, r.resource_type)))
        erros = []
        pg.on("pageerror", lambda e: erros.append(str(e)))
        pg.goto(url, wait_until="load")
        pg.wait_for_timeout(esperar)
        rw = pg.evaluate("window.__rw")
        insp = pg.evaluate(INSPECAO)
        dados = [(m, u) for m, u, t in pedidos if t in ("xhr", "fetch")]
        dup = {k: n for k, n in Counter(dados).items() if n > 1}
        tecla = None
        if busca:
            antes = len(pedidos)
            pg.click(busca)
            pg.keyboard.type("teste busca", delay=40)
            pg.wait_for_timeout(1200)
            tecla = sum(1 for m, u, t in pedidos[antes:] if t in ("xhr", "fetch"))
        b.close()

    M = out["medidas"]
    M.update(cls=round(rw["cls"], 4), lcp_ms=round(rw["lcp"]), tarefas_longas=rw["long"], tarefas_longas_ms=round(rw["longMs"]),
             pedidos_dados=len(dados), controles=len(insp["rotulos"]), numeros=len(insp["nums"]), imagens=len(insp["imgs"]),
             erros_js=len(erros), tamanhos_fonte=len(insp["sizes"]), espacamentos=len(insp["esp"]))

    def achado(nivel, termo, evidencia, pedido=None, verify=None):
        t = POR_NOME.get(termo, {})
        out["achados"].append({"nivel": nivel, "termo": termo, "evidencia": evidencia,
                               "pedido": pedido or t["smart"], "verify": verify or t["verify"]})

    LS = ("Layout shift (CLS)",
          "Reserve space for late content: fixed-size slots, skeletons with the final geometry, width and height on every image; nothing above the fold moves after first paint.",
          "Load with a slow network and cold cache: CLS < 0.1 and no element above the fold moves.")

    if rw["cls"] >= 0.1:
        achado("FAIL", LS[0], f"CLS {rw['cls']:.3f} (meta < 0,1). Pularam: " +
               "; ".join(f"{s['tag']}“{s['text']}”" for s in rw["shifts"][:5]), LS[1], LS[2])
    elif rw["cls"] >= 0.01:
        achado("WARN", LS[0], f"CLS {rw['cls']:.3f}: há salto no carregamento. Pularam: " +
               "; ".join(f"{s['tag']}“{s['text']}”" for s in rw["shifts"][:3]), LS[1], LS[2])
    if rw["lcp"] > 2500:
        achado("FAIL", "Perceived latency", f"LCP {rw['lcp']:.0f} ms (meta ≤ 2500 ms).",
               "Bring LCP under 2.5 s: render the main content on the server, preload the hero image and font, and defer scripts that are not needed for the first screen.",
               "Lighthouse or this audit on a mid-range phone profile: LCP ≤ 2500 ms in 3 runs out of 3.")
    if rw["longMs"] > 200:
        achado("WARN", "Doherty threshold", f"{rw['long']} tarefas longas somando {rw['longMs']:.0f} ms no carregamento.",
               "Split main-thread work over 50 ms: defer non-critical scripts, move heavy parsing to a worker, and hydrate below-the-fold islands later.",
               "Performance panel on load: no task over 50 ms before the first interaction.")
    if dup:
        achado("WARN", "Single source of truth", f"{len(dup)} pedido(s) repetido(s) no carregamento: " +
               "; ".join(f"{m} {u[-60:]} ×{n}" for (m, u), n in list(dup.items())[:4]),
               "Deduplicate identical requests: one cache key per resource (TanStack Query or the router loader), never fetch the same data in both loader and component.",
               "Network panel on load: each data URL is requested once.")
    if tecla is not None and tecla > 2:
        achado("FAIL", "Debounce vs throttle", f"Digitar 11 caracteres na busca disparou {tecla} pedidos (meta: 1 ou 2).")
    gen = [r["text"] for r in insp["rotulos"] if r["text"].lower().strip(" .!") in GENERICOS]
    if gen:
        achado("WARN", "Verb-first labels", f"{len(gen)} botão(ões) com rótulo genérico: " + ", ".join(sorted(set(gen))[:8]))
    sem_tab = [n["text"] for n in insp["nums"] if not n["tab"]]
    if sem_tab:
        achado("WARN", "Tabular numerals", f"{len(sem_tab)} de {len(insp['nums'])} números sem tabular-nums: " + ", ".join(sem_tab[:6]))
    sem_dim = [i["src"] for i in insp["imgs"] if not i["dims"]]
    if sem_dim:
        achado("WARN", LS[0], f"{len(sem_dim)} imagem(ns) sem largura e altura (vão empurrar o layout): " + ", ".join(sem_dim[:3]), LS[1], LS[2])
    if len(insp["sizes"]) > 6:
        achado("WARN", "Type scale", f"{len(insp['sizes'])} tamanhos de fonte diferentes na tela (meta ≤ 5–6): " +
               ", ".join(f"{x:g}" for x in insp["sizes"][:12]) + " px")
    fora = [v for v in insp["esp"] if v % 4]
    if insp["esp"] and len(fora) >= 3 and len(fora) / len(insp["esp"]) > 0.2:
        vals = sorted(set(fora))
        achado("WARN", "8-point grid", f"{len(fora)} de {len(insp['esp'])} espaçamentos fora da grade de 4/8: " +
               ", ".join(f"{x:g}" for x in vals[:10]) + " px")
    if mobile:
        peq = [r for r in insp["rotulos"] if r["h"] < 44 or r["w"] < 44]
        if peq:
            achado("WARN", "Poka-yoke", f"{len(peq)} de {len(insp['rotulos'])} alvos de toque abaixo de 44 px: " +
                   ", ".join(f"“{r['text'][:20]}” {r['w']}×{r['h']}" for r in peq[:5]))
    if erros:
        achado("FAIL", "Graceful degradation", f"{len(erros)} erro(s) de JavaScript: {erros[0][:120]}")
    if not insp["rotulos"] and not insp["nums"]:
        achado("FAIL", "Vacuously true", "A página não tinha controles nem números visíveis: a auditoria não mediu nada. Confira a URL e o tempo de espera.")
    return out


def md(r):
    M = r["medidas"]
    L = [f"# Auditoria right-word: {r['url']}", "",
         f"Mediu: CLS {M['cls']} · LCP {M['lcp_ms']} ms · {M['tarefas_longas']} tarefas longas ({M['tarefas_longas_ms']} ms) · "
         f"{M['pedidos_dados']} pedidos de dados · {M['controles']} controles · {M['numeros']} números · {M['imagens']} imagens · "
         f"{M['tamanhos_fonte']} tamanhos de fonte · {M['espacamentos']} espaçamentos · {M['erros_js']} erros JS", ""]
    if not r["achados"]:
        L.append("Nenhum achado nas lentes medidas. Rode também o modo revisão nas telas (estados, texto, hierarquia).")
    for a in sorted(r["achados"], key=lambda x: x["nivel"] != "FAIL"):
        L += [f"## {a['nivel']} · {a['termo']}", "", a["evidencia"], "", f"Pedido: {a['pedido']}", "", f"Verify: {a['verify']}", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--mobile", action="store_true", help="viewport 390×844 com toque")
    ap.add_argument("--busca", help="seletor do campo de busca para medir debounce")
    ap.add_argument("--esperar", type=int, default=2500, help="ms de espera depois do load")
    ap.add_argument("--formato", choices=["md", "json"], default="md")
    a = ap.parse_args()
    r = auditar(a.url, a.mobile, a.busca, a.esperar)
    print(json.dumps(r, ensure_ascii=False, indent=1) if a.formato == "json" else md(r))
    sys.exit(1 if any(x["nivel"] == "FAIL" for x in r["achados"]) else 0)


if __name__ == "__main__":
    main()
