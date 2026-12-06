# -*- coding: utf-8 -*-
"""Forja · shift_check: saltos de layout, ao carregar e depois de um toque (base: fix-layout-shift, Emil Kowalski, MIT).

As pranchas rodam com a lógica delas (forja_runtime.js), não com o estado congelado do preview, para que o
"carregando → dados", o "Salvar → Salvando…" e a mensagem de erro aparecendo sejam medidos como o usuário vê.

Achados (FAIL, a não ser onde está escrito WARN):
  salto-ao-carregar        CLS (Layout Instability API) da prancha nos primeiros --wait ms, sem toque: ≥ 0,01 FAIL
                           (a regra da Forja é "nada pula"; 0,01 ≈ 10 px de texto pulando numa tela de 844), ≥ 0,001 WARN. Causa típica: skeleton com altura diferente do conteúdo, imagem sem dimensão,
                           conteúdo injetado por cima do que já estava na tela.
  controle-mudou-de-tamanho o controle tocado mudou de largura ou altura (> 1 px): "Salvar" → "Salvando…", "Copiar" →
                           "Copiado!". O rótulo mais longo define a largura; o novo fica por cima.
  controle-pulou           o controle tocado saiu do lugar (> 2 px): mensagem de validação empurrando o botão, banner
                           entrando acima. Reserve o espaço ou mostre a mensagem embaixo.
  conteudo-acima-pulou     texto que estava inteiro acima do controle tocado mudou de lugar (> 2 px).
Movimento pedido pelo usuário (abrir sheet, acordeão abaixo do controle, trocar aba) não conta: o que está dentro
de camadas (sheet, diálogo, menu, toast, popover) e o que fica abaixo do controle ficam de fora.
Exceção declarada: data-shift="intencional" no elemento (com o porquê no design_brief.py). Vale para o toque e, desde a
v2.17, para o salto ao carregar: um salto em que tudo o que se moveu está dentro de elementos marcados sai da soma e
aparece como INFO salto-declarado (ex.: tabela longa de coluna estreita, que troca de quebra quando a fonte chega).
Com --fonts, o gate confere no navegador que as fontes da pasta carregaram; se não, para com a mensagem (v2.17).

Uso: python3 scripts/shift_check.py project [outra pasta …] [--only "<regex>"] [--fonts build/fonts]
                                    [--wait 3000] [--max-controls 30] [--json saida.json]
Sai com código 1 se houver FAIL.
"""
import argparse, json, os, re, sys
_S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _S)
import prototipo as PR
import preview as P
sys.path.remove(_S); sys.path.append(_S)   # a pasta da skill volta para o fim do caminho de importação

HERE = os.path.dirname(os.path.abspath(__file__))
LAYER = '[role="dialog"],[role="menu"],[role="listbox"],[role="tooltip"],[role="alertdialog"],.sheet,.dlg,.sysdlg,.toast,.menu,.popover,.drawer,.scrim,[data-camada]'

BOOT = r"""
window.__errs = []; window.__shifts = []; window.__nav = null;
try { new PerformanceObserver(function (l) { l.getEntries().forEach(function (e) {
  var fs = (e.sources || []).map(function (s) { var n = s.node; return n && n.nodeType !== 1 ? n.parentElement : n; });
  window.__shifts.push({v: e.value, input: e.hadRecentInput, t: Math.round(e.startTime),
    decl: fs.length > 0 && fs.every(function (n) { return n && n.closest && !!n.closest('[data-shift="intencional"]'); }),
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
  const inLayer = (el) => !!el.closest(LAYER) || !!el.closest('[data-shift="intencional"]');
  const pathOf = (el) => { const p = []; for (let e = el; e && e !== root; e = e.parentElement) p.unshift(Array.prototype.indexOf.call(e.parentElement.children, e)); return p.join('/'); };
  const byPath = (p) => { let e = root; for (const i of p.split('/')) { if (!e) return null; e = e.children[+i]; } return e; };
  const vis = (el) => { const r = el.getBoundingClientRect(); if (r.width < 1 || r.height < 1) return false;
    for (let e = el; e && e !== document.body; e = e.parentElement) { const cs = getComputedStyle(e); if (cs.display === 'none' || cs.visibility === 'hidden' || +cs.opacity < .05) return false; } return true; };
  const ctrls = Array.from(root.querySelectorAll('[data-dc-handler="click"],button[type="submit"]')).filter(el => vis(el) && !inLayer(el));
  if (arg.mode === 'list') return ctrls.map(el => ({path: pathOf(el), label: (el.getAttribute('aria-label') || el.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40)}));
  const el = byPath(arg.path); if (!el) return null;
  const r = el.getBoundingClientRect();
  // o nó é o mesmo depois do toque (o runtime reconcilia, não recria): guardamos as referências
  window.__alvo = {el: el, rect: [r.left, r.top, r.width, r.height]};
  window.__acima = [];
  const tw = document.createTreeWalker(root, NodeFilter.SHOW_ELEMENT);
  let n; while ((n = tw.nextNode())) {
    if (n.children.length || inLayer(n) || !vis(n) || n === el || el.contains(n) || n.contains(el)) continue;
    const t = (n.textContent || '').trim().replace(/\s+/g, ' ').slice(0, 40); if (!t) continue;
    const b = n.getBoundingClientRect(); if (b.bottom <= r.top + 0.5) window.__acima.push({n: n, t: t, p: [b.left, b.top]});
  }
  window.__s0 = [window.scrollX, window.scrollY];
  return {tag: el.tagName, intencional: !!el.closest('[data-shift="intencional"]')};
}"""

AFTER = r"""(arg) => {
  const LAYER = arg.layer;
  const inLayer = (el) => !!el.closest(LAYER) || !!el.closest('[data-shift="intencional"]');
  const dx = window.scrollX - window.__s0[0], dy = window.scrollY - window.__s0[1];
  const a = window.__alvo, el = a.el; let ctl = null;
  if (el.isConnected) { const r = el.getBoundingClientRect(); const cs = getComputedStyle(el);
    ctl = {before: a.rect, rect: [r.left + dx, r.top + dy, r.width, r.height], hidden: r.width < 1 || cs.display === 'none' || cs.visibility === 'hidden', layer: inLayer(el)}; }
  const moved = [];
  for (const x of window.__acima) { if (!x.n.isConnected || inLayer(x.n)) continue; const b = x.n.getBoundingClientRect();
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
    ap.add_argument("--parte", default="", help="i/n: mede só a fatia i de n (rode as n fatias em paralelo; 400 pranchas levam mais de 8 min numa só)")
    a = ap.parse_args()
    boards, _, order = PR.load(a.projects, a.only, "", "")
    total = len(order)
    if a.parte:
        i, n = (int(x) for x in a.parte.split("/"))
        order = order[i - 1::n]
        print(f"shift_check · parte {i}/{n}: {len(order)} de {total} pranchas (o gate só vale com as {n} partes rodadas)")
    fams, vistos = None, {}
    if a.fonts:
        a.fonts = P.fontes_dir(a.fonts); fams = P.familias_de(a.fonts)   # confere a pasta antes de abrir o navegador
    else:
        P.aviso_sem_fontes()
    fonts = PR.fonts_css(a.fonts) if a.fonts else ""
    runtime = open(os.path.join(HERE, "forja_runtime.js"), encoding="utf-8").read()
    finds = []
    tmp = f"/tmp/forja_shift_{os.getpid()}.html"   # um por processo: as fatias de --parte rodam em paralelo
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
        br = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()
        for k in order:
            b = boards[k]
            open(tmp, "w", encoding="utf-8").write(page_html(b, fonts, runtime, boards))
            w, h = int(b["w"]), int(min(b["h"], 1000))
            # 1) ao carregar, com motion normal (o salto de um skeleton aparece aqui)
            ctx = br.new_context(viewport={"width": w, "height": h})
            pg = ctx.new_page(); pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(a.wait)
            sh = pg.evaluate("() => window.__shifts"); errs = pg.evaluate("() => window.__errs")
            if fams is not None:
                vistos[k] = P.fontes_no_navegador(pg, fams)
            decl = [s for s in sh if not s["input"] and s.get("decl")]
            if decl:
                finds.append(("INFO", "salto-declarado", k, f"{len(decl)} salto(s) ao carregar dentro de data-shift=\"intencional\" (CLS {round(sum(s['v'] for s in decl), 4)}), fora da soma"))
            sh = [s for s in sh if not s.get("decl")]
            cls = round(sum(s["v"] for s in sh if not s["input"]), 4)
            if cls >= 0.001:
                src = "; ".join(sorted({x for s in sh for x in s["src"]}))[:150]
                finds.append(("FAIL" if cls >= 0.01 else "WARN", "salto-ao-carregar", k, f"CLS {cls} · moveu: {src}"))
            for e in errs:
                finds.append(("WARN", "erro-de-runtime", k, e[:150]))
            ctx.close()
            # 2) depois de cada toque, em reduced motion (posição final, sem animação no meio)
            ctx = br.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
            pg = ctx.new_page(); pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.evaluate(SETTLE, a.wait)
            ctrls = pg.evaluate(SNAP, {"layer": LAYER, "mode": "list"})[: a.max_controls]
            for c in ctrls:
                pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.evaluate(SETTLE, a.wait)
                before = pg.evaluate(SNAP, {"layer": LAYER, "mode": "one", "path": c["path"]})
                if not before or before["intencional"]:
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
                        finds.append(("FAIL", "controle-mudou-de-tamanho", k, f"“{lbl}”: {bw:.0f}×{bh:.0f} → {aw:.0f}×{ah:.0f}"))
                    elif abs(ax - bx) > 2 or abs(ay - by_) > 2:
                        finds.append(("FAIL", "controle-pulou", k, f"“{lbl}”: ({bx:.0f},{by_:.0f}) → ({ax:.0f},{ay:.0f})"))
                if aft["moved"]:
                    finds.append(("FAIL", "conteudo-acima-pulou", k, f"toque em “{lbl}” moveu: " + "; ".join(aft["moved"][:3])))
                for e in aft["errs"]:
                    finds.append(("WARN", "erro-de-runtime", k, f"toque em “{lbl}”: {e[:120]}"))
            ctx.close()
        br.close()
    # relatório (um achado por arquivo + id + exemplo)
    uniq = []
    for f in finds:
        if f not in uniq:
            uniq.append(f)
    if fams is not None:
        P.relata_fontes(vistos, a.fonts)
    print(f"shift_check · {len(order)} pranchas")
    for lvl, fid, f, ex in sorted(uniq, key=lambda x: (("FAIL", "WARN", "INFO").index(x[0]), x[1], x[2])):
        print(f"{lvl:4} {fid:26} {f}: {ex}")
    nf = sum(1 for x in uniq if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in uniq if x[0] == 'WARN')} WARN")
    if a.json:
        json.dump([dict(nivel=l, id=i, arquivo=f, exemplo=e) for l, i, f, e in uniq], open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
