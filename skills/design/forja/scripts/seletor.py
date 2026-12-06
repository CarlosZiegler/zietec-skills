# -*- coding: utf-8 -*-
"""Forja · seletor.py: junta N variantes (as 5 opções de design ou as 3 direções) num HTML só, com duas vistas.

- Mesa (v3.1): todas as variantes lado a lado numa mesa com zoom e pan, cada uma com o nome em cima. Serve para
  comparar e para misturar ("paleta da 2 com a fonte da 4"): clicar no nome copia o nome; duplo clique ou Enter
  numa variante abre ela sozinha.
- Por peça (v3.2): quando as variantes marcam as peças com data-peca (references/pecas-das-opcoes.md), a mesa ganha uma
  segunda pílula, em cima, com "Tudo" e uma peça por botão (Tela-chave, Botões, Campos…). Escolher uma peça recorta
  cada variante naquela peça e põe as N lado a lado: compara-se o mesmo componente nas 5 opções, que é como se escolhe.
- Sozinha: uma variante por vez, em tamanho real e com o motion, como antes.

Uma pílula de vidro escura no rodapé troca entre as vistas e entre as variantes. Teclas: M mesa, 1–9 abre a
variante, R repete a entrada, Esc volta para a mesa; na mesa, 0 enquadra tudo, + e − dão zoom, as setas movem,
[ e ] trocam de peça.
Zoom com ⌘/Ctrl + rolagem ou pinça; rolagem simples ou arrastar movem a mesa.

Cada variante é um HTML completo e autocontido (a tela-chave em tamanho real, com motion). A troca é instantânea,
sem animação, e o seletor não leva os tokens do produto (SKILL.md 4.2 e 4.5). A interação da mesa segue as
convenções da `create-canvas` (ibelick/skills, MIT): nome acima da peça, clique copia, 0 enquadra, a posição
vem do arquivo. Nenhum código de lá foi copiado.

Uso: python3 scripts/seletor.py out/opcoes.html opcoes/1-vivo.html:"Vivo · coral e tinta" opcoes/2-editorial.html:"Editorial" …
     [--titulo "Empore · 5 opções de design"] [--recomendada 2]
     [--abrir mesa|sozinha]   vista inicial (padrão: mesa com 2 ou mais variantes)
     [--largura 1280] [--altura 860]   tamanho de cada variante na mesa; largura e altura crescem até o conteúdo
     [--colunas N]            colunas da mesa (padrão: até 3 numa linha; 4 em 2×2; 5 ou mais em 3 colunas)
"""
import argparse, html, json, os

PAGE = r"""<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__T__</title>
<style>
html,body{margin:0;height:100%;background:#fff;overflow:hidden}
#f{border:0;width:100%;height:100%;display:block}
#mesa{position:fixed;inset:0;background:#efefec;overflow:hidden;touch-action:none;cursor:grab;font:13px/1.2 ui-sans-serif,system-ui,-apple-system,sans-serif;color:#1c1c1a}
#mesa.pan{cursor:grabbing}
#palco{position:absolute;left:0;top:0;transform-origin:0 0;will-change:transform}
.peca{position:absolute}
.peca .nome{position:absolute;left:0;bottom:100%;margin-bottom:10px;display:flex;gap:8px;align-items:center;white-space:nowrap;
  font:inherit;font-size:var(--rot,13px);color:#55554f;background:transparent;border:0;padding:4px 6px;margin-left:-6px;border-radius:6px;cursor:copy}
.peca .nome:hover{color:#1c1c1a;background:rgba(0,0,0,.06)}
.peca .nome:focus-visible,.peca .abre:focus-visible{outline:2px solid #1c1c1a;outline-offset:2px}
.peca .nome .rec{opacity:.7}
.peca .nome .ok{color:#0a6b3d}
.peca .janela{position:absolute;inset:0;overflow:hidden;border-radius:4px;box-shadow:0 0 0 1px rgba(0,0,0,.08);background:#fff}
.peca iframe{border:0;display:block;position:absolute;background:#fff}
.peca .abre{position:absolute;inset:0;background:transparent;border:0;padding:0;border-radius:4px;cursor:inherit}
.peca .falta{position:absolute;inset:0;display:grid;place-items:center;text-align:center;padding:12px;color:#77776f;background:#e6e6e2;font-size:var(--rot,13px)}
#pecas{position:fixed;left:50%;top:16px;transform:translateX(-50%);display:flex;gap:2px;align-items:center;padding:5px;border-radius:999px;
  background:rgba(255,255,255,.86);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);box-shadow:0 0 0 1px rgba(0,0,0,.08),0 6px 20px rgba(0,0,0,.08);
  font:13px/1 ui-sans-serif,system-ui,-apple-system,sans-serif;color:#1c1c1a;z-index:9;max-width:calc(100vw - 24px);overflow-x:auto}
#pecas button{font:inherit;color:#55554f;background:transparent;border:0;border-radius:999px;padding:7px 11px;cursor:pointer;white-space:nowrap;min-height:30px}
#pecas button[aria-pressed="true"]{background:#1c1c1a;color:#fff}
#pecas button:focus-visible{outline:2px solid #1c1c1a;outline-offset:1px}
#pill{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);display:flex;gap:4px;align-items:center;padding:6px;border-radius:999px;
  background:rgba(10,10,10,.82);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);font:13px/1 ui-sans-serif,system-ui,-apple-system,sans-serif;color:#fff;z-index:9;max-width:calc(100vw - 24px);overflow-x:auto}
#pill button{font:inherit;color:inherit;background:transparent;border:0;border-radius:999px;padding:8px 12px;cursor:pointer;white-space:nowrap;min-height:34px}
#pill button[aria-pressed="true"]{background:rgba(255,255,255,.12)}
#pill button:focus-visible{outline:2px solid #fff;outline-offset:1px}
#pill .rec{opacity:.7;margin-left:4px}
#pill .sep{width:1px;height:18px;background:rgba(255,255,255,.2);margin:0 4px;flex:none}
[hidden]{display:none!important}
</style></head><body>
<iframe id="f" title="Variante"></iframe>
<main id="mesa" aria-label="Mesa: todas as variantes lado a lado" hidden><div id="palco"></div></main>
<nav id="pecas" aria-label="Peças" hidden></nav>
<nav id="pill" aria-label="Variantes"></nav>
<script>
var V = __V__, REC = __R__, CFG = __C__, cur = 0, vista = '';
var pill = document.getElementById('pill'), f = document.getElementById('f');
var mesa = document.getElementById('mesa'), palco = document.getElementById('palco');
var esc = function (s) { return s.replace(/[&<>]/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c]; }); };
var cam = {x: 0, y: 0, z: 1}, pecas = [], montada = false;
var navPecas = document.getElementById('pecas'), LISTA = [], pecaAtual = null, alvo = null;
var ZMIN = 0.05, ZMAX = 3, FOLGA = 96, ROTULO = 44;

// ---------- pílula
var bMesa = document.createElement('button'); bMesa.type = 'button'; bMesa.textContent = 'Mesa'; bMesa.title = 'Todas lado a lado (M)';
bMesa.onclick = function () { abrirMesa(); }; pill.appendChild(bMesa);
var sep = document.createElement('span'); sep.className = 'sep'; sep.setAttribute('aria-hidden', 'true'); pill.appendChild(sep);
var bots = V.map(function (v, i) {
  var b = document.createElement('button'); b.type = 'button';
  b.innerHTML = (i + 1) + ' · ' + esc(v.n) + (REC === i + 1 ? '<span class="rec">(recomendada)</span>' : '');
  b.onclick = function () { show(i); }; pill.appendChild(b); return b;
});
if (V.length < 2) { bMesa.hidden = true; sep.hidden = true; }
function marca() {
  bMesa.setAttribute('aria-pressed', vista === 'mesa');
  bots.forEach(function (b, k) { b.setAttribute('aria-pressed', vista === 'sozinha' && k === cur); });
}

// ---------- sozinha
function show(i, peca) { cur = i; vista = 'sozinha'; alvo = peca || null; mesa.hidden = true; navPecas.hidden = true; f.hidden = false; f.srcdoc = V[i].h; marca(); }

// ---------- mesa
function aplica() { palco.style.transform = 'translate(' + cam.x + 'px,' + cam.y + 'px) scale(' + cam.z + ')'; palco.style.setProperty('--rot', Math.min(40, Math.max(13, 13 / cam.z)) + 'px'); }
function colunas() { var n = V.length; return CFG.colunas || (n <= 3 ? n : n === 4 ? 2 : 3); }
function mede(p) {
  // o que desta variante aparece: tudo, ou só a peça escolhida (recorte, sem mexer no layout dela)
  p.falta = false;
  if (!pecaAtual) { p.vw = p.w; p.vh = p.h; p.ox = 0; p.oy = 0; return; }
  var el = null;
  try { el = p.fr.contentDocument.querySelector('[data-peca="' + pecaAtual + '"]'); } catch (err) {}
  if (!el) { p.falta = true; p.vw = 320; p.vh = 120; p.ox = 0; p.oy = 0; return; }
  var r = el.getBoundingClientRect(), w = p.fr.contentWindow, m = 6;
  p.ox = Math.max(0, r.left + w.scrollX - m); p.oy = Math.max(0, r.top + w.scrollY - m);
  p.vw = Math.ceil(r.width + 2 * m); p.vh = Math.ceil(r.height + 2 * m);
}
function arruma() {
  pecas.forEach(mede);
  var larg = Math.max.apply(null, pecas.map(function (p) { return p.vw; }));
  var c = pecaAtual && larg <= 760 ? pecas.length : colunas(), y = ROTULO, i = 0;
  while (i < pecas.length) {
    var linha = pecas.slice(i, i + c), alt = 0, x = 0;
    linha.forEach(function (p) { p.x = x; p.y = y; x += (pecaAtual ? p.vw : larg) + FOLGA; alt = Math.max(alt, p.vh); });
    y += alt + FOLGA + ROTULO; i += c;
  }
  pecas.forEach(function (p) {
    p.el.style.left = p.x + 'px'; p.el.style.top = p.y + 'px'; p.el.style.width = p.vw + 'px'; p.el.style.height = p.vh + 'px';
    p.fr.style.width = p.w + 'px'; p.fr.style.height = p.h + 'px'; p.fr.style.left = -p.ox + 'px'; p.fr.style.top = -p.oy + 'px';
    p.aviso.hidden = !p.falta; p.fr.style.visibility = p.falta ? 'hidden' : '';
  });
}
function limites() {
  var w = 0, h = 0;
  pecas.forEach(function (p) { w = Math.max(w, p.x + p.vw); h = Math.max(h, p.y + p.vh); });
  return {w: w, h: h};
}
function rotuloDe(d) { var n = d.nome || d.id; return n.split(' · ')[0]; }
function listaPecas() {
  // união das peças das variantes, na ordem em que aparecem primeiro
  var vistos = {}, novas = [];
  pecas.forEach(function (p) {
    try { Array.prototype.forEach.call(p.fr.contentDocument.querySelectorAll('[data-peca]'), function (e) {
      var id = e.getAttribute('data-peca'); if (!vistos[id]) { vistos[id] = 1; novas.push({id: id, nome: e.getAttribute('data-peca-nome') || ''}); }
    }); } catch (err) {}
  });
  LISTA = novas; navPecas.innerHTML = '';
  if (!LISTA.length) { navPecas.hidden = true; return; }
  var bt = function (txt, id, tit) {
    var b = document.createElement('button'); b.type = 'button'; b.textContent = txt; if (tit) b.title = tit;
    b.setAttribute('aria-pressed', pecaAtual === id); b.onclick = function () { escolhe(id); }; navPecas.appendChild(b);
  };
  bt('Tudo', null, 'A opção inteira');
  LISTA.forEach(function (d) { bt(rotuloDe(d), d.id, d.nome); });
  navPecas.hidden = vista !== 'mesa';
}
function escolhe(id) {
  pecaAtual = id; mexeu = false; arruma(); enquadra();
  Array.prototype.forEach.call(navPecas.children, function (b, k) { b.setAttribute('aria-pressed', k === 0 ? id === null : LISTA[k - 1].id === id); });
}
function vizinha(d) {
  if (!LISTA.length) return;
  var ids = [null].concat(LISTA.map(function (x) { return x.id; })), k = ids.indexOf(pecaAtual);
  escolhe(ids[(k + d + ids.length) % ids.length]);
}
function enquadra() {
  var b = limites(), mw = mesa.clientWidth, mh = mesa.clientHeight - 72, m = 40;
  if (!b.w || !mw) return;
  cam.z = Math.max(ZMIN, Math.min(1, (mw - 2 * m) / b.w, (mh - 2 * m) / b.h));
  cam.x = (mw - b.w * cam.z) / 2; cam.y = Math.max(m, (mh - b.h * cam.z) / 2); aplica();
}
function zoomEm(px, py, fator) {
  var z = Math.max(ZMIN, Math.min(ZMAX, cam.z * fator)), k = z / cam.z;
  cam.x = px - (px - cam.x) * k; cam.y = py - (py - cam.y) * k; cam.z = z; aplica();
}
function monta() {
  montada = true;
  V.forEach(function (v, i) {
    var el = document.createElement('section'); el.className = 'peca'; el.setAttribute('aria-label', (i + 1) + ' · ' + v.n);
    var nome = document.createElement('button'); nome.type = 'button'; nome.className = 'nome'; nome.title = 'Copiar o nome';
    var rot = (i + 1) + ' · ' + esc(v.n) + (REC === i + 1 ? ' <span class="rec">(recomendada)</span>' : '');
    nome.innerHTML = rot;
    nome.onclick = function (e) {
      e.stopPropagation();
      var feito = function () { nome.innerHTML = rot + ' <span class="ok">copiado</span>'; setTimeout(function () { nome.innerHTML = rot; }, 1200); };
      try { navigator.clipboard.writeText((i + 1) + ' · ' + v.n).then(feito, function () {}); } catch (err) {}
    };
    var jan = document.createElement('div'); jan.className = 'janela';
    var fr = document.createElement('iframe'); fr.title = v.n; fr.setAttribute('tabindex', '-1');
    var abre = document.createElement('button'); abre.type = 'button'; abre.className = 'abre';
    abre.setAttribute('aria-label', 'Abrir ' + (i + 1) + ' · ' + v.n + ' sozinha');
    abre.onkeydown = function (e) { if (e.key === 'Enter') { e.preventDefault(); show(i, pecaAtual); } };
    var aviso = document.createElement('div'); aviso.className = 'falta'; aviso.textContent = 'Esta opção não tem esta peça'; aviso.hidden = true;
    var p = {el: el, fr: fr, aviso: aviso, x: 0, y: 0, w: CFG.largura, h: CFG.altura, vw: CFG.largura, vh: CFG.altura, ox: 0, oy: 0};
    fr.style.width = p.w + 'px'; fr.style.height = p.h + 'px';
    fr.addEventListener('load', function () {
      try {
        var d = fr.contentDocument, h = Math.max(d.documentElement.scrollHeight, d.body ? d.body.scrollHeight : 0);
        var w = Math.max(d.documentElement.scrollWidth, d.body ? d.body.scrollWidth : 0);
        p.h = Math.max(CFG.altura, Math.min(6000, h)); p.w = Math.max(CFG.largura, Math.min(2400, w));
        fr.style.height = p.h + 'px'; fr.style.width = p.w + 'px';
        listaPecas(); arruma(); if (!mexeu) enquadra();
      } catch (err) {}
    });
    jan.appendChild(fr); jan.appendChild(aviso); jan.appendChild(abre);
    el.appendChild(nome); el.appendChild(jan); palco.appendChild(el); pecas.push(p);
    fr.srcdoc = v.h;
  });
  arruma();
}
var mexeu = false;
function abrirMesa() {
  if (V.length < 2) return show(0);
  vista = 'mesa'; f.hidden = true; f.srcdoc = ''; mesa.hidden = false; navPecas.hidden = !LISTA.length;
  if (!montada) monta();
  if (!mexeu) enquadra();
  marca();
}

// ---------- gestos da mesa: rolagem move, ⌘/Ctrl + rolagem e pinça dão zoom, arrastar move
mesa.addEventListener('wheel', function (e) {
  e.preventDefault(); mexeu = true;
  if (e.ctrlKey || e.metaKey) zoomEm(e.clientX, e.clientY, Math.exp(-Math.max(-50, Math.min(50, e.deltaY)) * 0.01));  // um degrau da roda ≈ 1,6×
  else { cam.x -= e.deltaX; cam.y -= e.deltaY; aplica(); }
}, {passive: false});
var dedos = {}, pinca = 0;
function nDedos() { return Object.keys(dedos).length; }
mesa.addEventListener('pointerdown', function (e) {
  if (e.target.closest && e.target.closest('.nome')) return;
  dedos[e.pointerId] = {x: e.clientX, y: e.clientY}; pinca = 0;
  try { mesa.setPointerCapture(e.pointerId); } catch (err) {}
  mesa.classList.add('pan');
});
mesa.addEventListener('pointermove', function (e) {
  var d = dedos[e.pointerId]; if (!d) return;
  var ids = Object.keys(dedos);
  if (ids.length === 1) {
    var dx = e.clientX - d.x, dy = e.clientY - d.y;
    if (Math.abs(dx) + Math.abs(dy) > 0) { cam.x += dx; cam.y += dy; mexeu = true; aplica(); }
  }
  d.x = e.clientX; d.y = e.clientY;
  if (ids.length === 2) {
    var a = dedos[ids[0]], b = dedos[ids[1]], dist = Math.hypot(a.x - b.x, a.y - b.y);
    if (pinca) { mexeu = true; zoomEm((a.x + b.x) / 2, (a.y + b.y) / 2, dist / pinca); }
    pinca = dist;
  }
});
mesa.addEventListener('dblclick', function (e) {
  // com a captura do ponteiro o duplo clique chega na mesa, não no botão da peça: acha a peça pela posição
  var sx = (e.clientX - cam.x) / cam.z, sy = (e.clientY - cam.y) / cam.z;
  for (var i = 0; i < pecas.length; i++) { var p = pecas[i]; if (sx >= p.x && sx <= p.x + p.vw && sy >= p.y && sy <= p.y + p.vh) return show(i, pecaAtual); }
});
function solta(e) { delete dedos[e.pointerId]; pinca = 0; if (!nDedos()) mesa.classList.remove('pan'); }
mesa.addEventListener('pointerup', solta); mesa.addEventListener('pointercancel', solta); mesa.addEventListener('lostpointercapture', solta);
window.addEventListener('blur', function () { dedos = {}; pinca = 0; mesa.classList.remove('pan'); });
window.addEventListener('resize', function () { if (vista === 'mesa' && !mexeu) enquadra(); });

// ---------- teclas
function tecla(e) {
  var k = e.key, n = parseInt(k, 10);
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  if (n >= 1 && n <= V.length) return show(n - 1);
  if (k === 'm' || k === 'M') return abrirMesa();
  if (vista === 'sozinha') {
    if (k === 'r' || k === 'R') show(cur);
    if (k === 'Escape' && V.length > 1) abrirMesa();
    return;
  }
  var cx = mesa.clientWidth / 2, cy = mesa.clientHeight / 2, passo = 80;
  if (k === '0') { mexeu = false; enquadra(); }
  else if (k === '+' || k === '=') { mexeu = true; zoomEm(cx, cy, 1.2); }
  else if (k === '-' || k === '_') { mexeu = true; zoomEm(cx, cy, 1 / 1.2); }
  else if (k === ']') vizinha(1);
  else if (k === '[') vizinha(-1);
  else if (k === 'ArrowLeft') { mexeu = true; cam.x += passo; aplica(); }
  else if (k === 'ArrowRight') { mexeu = true; cam.x -= passo; aplica(); }
  else if (k === 'ArrowUp') { mexeu = true; cam.y += passo; aplica(); }
  else if (k === 'ArrowDown') { mexeu = true; cam.y -= passo; aplica(); }
  else return;
  if (k.indexOf('Arrow') === 0) e.preventDefault();
}
document.addEventListener('keydown', tecla);
f.addEventListener('load', function () {
  try {
    f.contentDocument.addEventListener('keydown', function (e) { tecla(e); });
    if (alvo) { var e = f.contentDocument.querySelector('[data-peca="' + alvo + '"]'); if (e) e.scrollIntoView({block: 'center'}); }
  } catch (e) {}
});

window.__seletor = {cam: cam, pecas: pecas, vista: function () { return vista; }, peca: function () { return pecaAtual; }, lista: function () { return LISTA; }, escolhe: escolhe};
if (CFG.abrir === 'mesa' && V.length > 1) abrirMesa(); else show(0);
</script></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("variantes", nargs="+", help="arquivo.html:Nome descritivo")
    ap.add_argument("--titulo", default="Variantes")
    ap.add_argument("--recomendada", type=int, default=0)
    ap.add_argument("--abrir", choices=("mesa", "sozinha"), default="mesa", help="vista inicial (padrão: mesa com 2 ou mais variantes)")
    ap.add_argument("--largura", type=int, default=1280, help="largura de cada variante na mesa, em px")
    ap.add_argument("--altura", type=int, default=860, help="altura mínima de cada variante na mesa, em px; cresce até o conteúdo")
    ap.add_argument("--colunas", type=int, default=0, help="colunas da mesa (padrão: automático)")
    a = ap.parse_args()
    vs = []
    for x in a.variantes:
        path, _, nome = x.partition(":")
        vs.append({"n": nome or os.path.splitext(os.path.basename(path))[0], "h": open(path, encoding="utf-8").read()})
    js = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    cfg = dict(abrir=a.abrir, largura=max(320, a.largura), altura=max(320, a.altura), colunas=max(0, a.colunas))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    # as variantes entram por último: o HTML delas pode conter qualquer texto, inclusive os marcadores
    page = PAGE.replace("__T__", html.escape(a.titulo)).replace("__R__", str(a.recomendada)).replace("__C__", js(cfg))
    open(a.out, "w", encoding="utf-8").write(page.replace("__V__", js(vs)))
    vista = a.abrir if len(vs) > 1 else "sozinha"
    print("gravado", a.out, "·", len(vs), "variantes", "· abre em:", vista)


if __name__ == "__main__":
    main()
