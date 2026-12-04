# -*- coding: utf-8 -*-
"""Forja · seletor.py: junta N variantes (as 5 opções de design ou as 3 direções) num HTML só, com uma pílula de
vidro escura no rodapé para trocar entre elas (botões numerados, teclas 1–9, R repete a entrada).

Cada variante é um HTML completo e autocontido (a tela-chave em tamanho real, com motion). A troca é instantânea,
sem animação, e o seletor não leva os tokens do produto (SKILL.md 4.2 e 4.5).

Uso: python3 scripts/seletor.py out/opcoes.html opcoes/1-vivo.html:"Vivo · coral e tinta" opcoes/2-editorial.html:"Editorial" …
     [--titulo "Empore · 5 opções de design"] [--recomendada 2]
"""
import argparse, html, json, os

PAGE = r"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__T__</title>
<style>
html,body{margin:0;height:100%;background:#fff}
iframe{border:0;width:100%;height:100%;display:block}
#pill{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);display:flex;gap:4px;align-items:center;padding:6px;border-radius:999px;
  background:rgba(10,10,10,.82);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);font:13px/1 ui-sans-serif,system-ui,-apple-system,sans-serif;color:#fff;z-index:9;max-width:calc(100vw - 24px);overflow-x:auto}
#pill button{font:inherit;color:inherit;background:transparent;border:0;border-radius:999px;padding:8px 12px;cursor:pointer;white-space:nowrap;min-height:34px}
#pill button[aria-pressed="true"]{background:rgba(255,255,255,.12)}
#pill button:focus-visible{outline:2px solid #fff;outline-offset:1px}
#pill .rec{opacity:.7;margin-left:4px}
</style></head><body>
<iframe id="f" title="Variante"></iframe>
<nav id="pill" aria-label="Variantes"></nav>
<script>
var V = __V__, REC = __R__, cur = 0;
var pill = document.getElementById('pill'), f = document.getElementById('f');
V.forEach(function (v, i) {
  var b = document.createElement('button'); b.type = 'button';
  b.innerHTML = (i + 1) + ' · ' + v.n.replace(/[&<>]/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c]; }) + (REC === i + 1 ? '<span class="rec">(recomendada)</span>' : '');
  b.onclick = function () { show(i); }; pill.appendChild(b);
});
function show(i) { cur = i; f.srcdoc = V[i].h; Array.prototype.forEach.call(pill.children, function (b, k) { b.setAttribute('aria-pressed', k === i); }); }
document.addEventListener('keydown', function (e) { var n = parseInt(e.key, 10); if (n >= 1 && n <= V.length) show(n - 1); if (e.key === 'r' || e.key === 'R') show(cur); });
f.addEventListener('load', function () { try { f.contentDocument.addEventListener('keydown', function (e) { document.dispatchEvent(new KeyboardEvent('keydown', {key: e.key})); }); } catch (e) {} });
show(0);
</script></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("variantes", nargs="+", help="arquivo.html:Nome descritivo")
    ap.add_argument("--titulo", default="Variantes")
    ap.add_argument("--recomendada", type=int, default=0)
    a = ap.parse_args()
    vs = []
    for x in a.variantes:
        path, _, nome = x.partition(":")
        vs.append({"n": nome or os.path.splitext(os.path.basename(path))[0], "h": open(path, encoding="utf-8").read()})
    js = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    open(a.out, "w", encoding="utf-8").write(PAGE.replace("__T__", html.escape(a.titulo)).replace("__V__", js(vs)).replace("__R__", str(a.recomendada)))
    print("gravado", a.out, "·", len(vs), "variantes")


if __name__ == "__main__":
    main()
