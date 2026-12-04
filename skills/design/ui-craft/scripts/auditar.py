"""Auditoria visual: abre a página e mede as regras da ui-craft que dão para medir.

Cada achado sai com o id da regra (references/regras.md), a evidência e a correção.
Mede o que vê e diz quanto viu: uma página sem texto visível falha (não passa vazia).

  python3 scripts/auditar.py http://localhost:3000
  python3 scripts/auditar.py http://localhost:3000 --mobile --tema dark
  python3 scripts/auditar.py ./build/index.html --formato json

--tema dark põe data-theme="dark" e a classe .dark no <html> antes de medir (J4).
Sai com 1 se houver FAIL. Precisa de Playwright com Chromium.
"""
import argparse, colorsys, json, os, re, sys
from collections import Counter, defaultdict

COLETA = r"""
() => {
  const vis = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el);
    return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && parseFloat(s.opacity) > 0.05; };
  const rgba = s => { const m = s.match(/rgba?\(([^)]+)\)/); if (!m) return null;
    const p = m[1].split(/[ ,/]+/).filter(Boolean).map(Number); return [p[0], p[1], p[2], p.length > 3 ? p[3] : 1]; };
  const fundo = el => { let e = el;
    while (e && e.nodeType === 1) { const s = getComputedStyle(e);
      if (s.backgroundImage && s.backgroundImage !== 'none' && /url\(/.test(s.backgroundImage)) return {img: true};
      if (s.backgroundImage && /gradient/.test(s.backgroundImage)) { const g = rgba(s.backgroundImage); if (g) return {rgb: g, grad: true}; }
      const c = rgba(s.backgroundColor); if (c && c[3] > 0.5) return {rgb: c}; e = e.parentElement; }
    return {rgb: [255, 255, 255, 1]}; };
  const textos = [], sizes = {}, esp = [], cores = [], sombras = [], raios = [], borSom = [], caps = [], linhas = [], centro = [], emoji = [];
  const emojiRe = /[\u{1F300}-\u{1FAFF}\u{2600}-\u{27BF}]/u;
  for (const el of document.querySelectorAll('body *')) {
    if (!vis(el) || ['SCRIPT','STYLE','SVG','PATH','svg','path'].includes(el.tagName)) continue;
    const s = getComputedStyle(el);
    const proprio = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent).join('').trim();
    const fs = parseFloat(s.fontSize);
    if (proprio) {
      sizes[Math.round(fs)] = (sizes[Math.round(fs)] || 0) + 1;
      const f = fundo(el);
      textos.push({t: proprio.slice(0, 40), fg: rgba(s.color), bg: f.rgb || null, img: !!f.img, fs, fw: parseInt(s.fontWeight) || 400});
      const lh = s.lineHeight === 'normal' ? fs * 1.2 : parseFloat(s.lineHeight);
      if (proprio.length > 60) {
        const r = el.getBoundingClientRect(); const nl = Math.max(1, Math.round(r.height / lh));
        linhas.push({t: proprio.slice(0, 40), cpl: Math.round(proprio.length / nl), nl, fs, lh: +(lh / fs).toFixed(2)});
        if (s.textAlign === 'center' && nl > 3) centro.push(proprio.slice(0, 40));
      } else linhas.push({t: proprio.slice(0, 40), cpl: 0, nl: 1, fs, lh: +(lh / fs).toFixed(2)});
      if (s.textTransform === 'uppercase') { const ls = s.letterSpacing === 'normal' ? 0 : parseFloat(s.letterSpacing) / fs; caps.push({t: proprio.slice(0, 30), ls: +ls.toFixed(3), len: proprio.length}); }
      if (/^(BUTTON|A|H1|H2|H3|H4|LI)$/.test(el.tagName) && emojiRe.test(proprio)) emoji.push(proprio.slice(0, 30));
    }
    for (const k of ['marginTop','marginBottom','marginLeft','marginRight','paddingTop','paddingBottom','paddingLeft','paddingRight','rowGap','columnGap']) {
      const v = parseFloat(s[k]); if (v >= 4) esp.push(Math.round(v * 10) / 10); }
    for (const k of ['color','backgroundColor','borderTopColor']) { const c = rgba(s[k]); if (c && c[3] > 0.5 && (k !== 'borderTopColor' || parseFloat(s.borderTopWidth) > 0)) cores.push(c); }
    if (s.boxShadow && s.boxShadow !== 'none') sombras.push(s.boxShadow);
    const rad = parseFloat(s.borderTopLeftRadius); if (rad > 0 && rad < 200) raios.push(Math.round(rad));
    const borda = ['Top','Right','Bottom','Left'].some(x => parseFloat(s['border' + x + 'Width']) > 0);
    if (borda && s.boxShadow !== 'none' && el.getBoundingClientRect().width > 120) borSom.push(el.tagName.toLowerCase() + '.' + String(el.className).slice(0, 30));
  }
  const botoes = [...document.querySelectorAll('button, a[role=button], [role=button], input[type=submit], a.btn, a.button')].filter(vis).map(b => {
    const s = getComputedStyle(b); const r = b.getBoundingClientRect();
    return {t: (b.innerText || b.value || '').trim().slice(0, 24), bg: rgba(s.backgroundColor), w: Math.round(r.width), h: Math.round(r.height),
            grupo: b.parentElement ? (b.parentElement.tagName + '#' + [...document.querySelectorAll('*')].indexOf(b.parentElement)) : ''}; });
  const inputs = [...document.querySelectorAll('input:not([type=hidden]):not([type=checkbox]):not([type=radio]), select, textarea')].filter(vis)
    .map(i => ({fs: parseFloat(getComputedStyle(i).fontSize), label: !!(i.labels && i.labels.length) || !!i.getAttribute('aria-label'), name: i.name || i.id || i.type}));
  const imgs = [...document.images].filter(vis).map(i => ({src: (i.currentSrc || i.src).slice(-40), fit: getComputedStyle(i).objectFit,
    ar: getComputedStyle(i).aspectRatio !== 'auto' || (i.hasAttribute('width') && i.hasAttribute('height'))}));
  return {textos, sizes, esp, cores, sombras, raios, borSom, caps, linhas, centro, emoji, botoes, inputs, imgs};
}
"""


def lum(rgb):
    def lin(c):
        c = c / 255
        return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4
    r, g, b = (lin(x) for x in rgb[:3])
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def misturar(fg, bg):
    a = fg[3] if len(fg) > 3 else 1
    return [fg[i] * a + bg[i] * (1 - a) for i in range(3)]


def contraste(fg, bg):
    fg = misturar(fg, bg)
    a, b = sorted((lum(fg), lum(bg)), reverse=True)
    return (a + 0.05) / (b + 0.05)


def hsl(rgb):
    h, l, s = colorsys.rgb_to_hls(*(x / 255 for x in rgb[:3]))
    return h * 360, s, l


def auditar(url, mobile=False, tema=None, esperar=1200):
    from playwright.sync_api import sync_playwright
    if os.path.exists(url):
        url = "file://" + os.path.abspath(url)
    with sync_playwright() as p:
        b = p.chromium.launch()
        vp = {"width": 390, "height": 844} if mobile else {"width": 1440, "height": 900}
        pg = b.new_context(viewport=vp, is_mobile=mobile, has_touch=mobile).new_page()
        pg.goto(url, wait_until="load")
        if tema == "dark":
            pg.evaluate("document.documentElement.setAttribute('data-theme','dark');document.documentElement.classList.add('dark')")
        pg.wait_for_timeout(esperar)
        d = pg.evaluate(COLETA)
        b.close()

    A = []
    def achado(nivel, regra, evidencia, correcao):
        A.append({"nivel": nivel, "regra": regra, "evidencia": evidencia, "correcao": correcao})

    # E6 contraste
    ruins = []
    for t in d["textos"]:
        if t["img"] or not t["fg"] or not t["bg"]:
            continue
        r = contraste(t["fg"], t["bg"])
        grande = t["fs"] >= 24 or (t["fs"] >= 18.66 and t["fw"] >= 700)
        if r < (3.0 if grande else 4.5):
            ruins.append(f"“{t['t'][:24]}” {r:.1f}:1")
    if ruins:
        achado("FAIL", "E6", f"{len(ruins)} de {len(d['textos'])} textos abaixo do contraste mínimo: " + "; ".join(ruins[:5]),
               "Texto normal ≥ 4,5:1 e grande ≥ 3:1. Escureça o texto dentro da mesma matiz, ou inverta: fundo claro da matiz e texto escuro.")
    # B4 cinza sobre colorido
    cinza_cor = []
    for t in d["textos"]:
        if not t["fg"] or not t["bg"] or t["img"]:
            continue
        _, sf, lf = hsl(t["fg"]); _, sb, lb = hsl(t["bg"])
        if sb > 0.35 and 0.15 < lb < 0.9 and sf < 0.15 and 0.25 < lf < 0.85:
            cinza_cor.append(t["t"][:24])
    if cinza_cor:
        achado("WARN", "B4", f"{len(cinza_cor)} texto(s) cinza sobre fundo colorido: " + ", ".join(cinza_cor[:5]),
               "Use a matiz do fundo num tom mais claro ou mais escuro para o texto secundário.")
    # D1 escala tipográfica
    if len(d["sizes"]) > 6:
        achado("WARN", "D1", f"{len(d['sizes'])} tamanhos de fonte: " + ", ".join(f"{k}" for k in sorted(map(int, d["sizes"]))) + " px",
               "Feche a escala em 5–6 tamanhos (ex.: 12, 14, 16, 20, 24, 36) e troque os intermediários.")
    # D3 largura de linha
    longas = [l for l in d["linhas"] if l["cpl"] > 80 and l["nl"] >= 2]
    if longas:
        achado("WARN", "D3", f"{len(longas)} bloco(s) com mais de 80 caracteres por linha (ex.: {longas[0]['cpl']} em “{longas[0]['t'][:24]}”)",
               "max-width: 65ch no texto corrido.")
    # D4 altura de linha
    lh_ruim = [l for l in d["linhas"] if (l["fs"] <= 18 and l["nl"] >= 2 and l["lh"] < 1.35) or (l["fs"] >= 32 and l["lh"] > 1.4)]
    if lh_ruim:
        achado("WARN", "D4", f"{len(lh_ruim)} bloco(s) com altura de linha fora da faixa (ex.: {lh_ruim[0]['fs']:.0f}px com {lh_ruim[0]['lh']})",
               "Corpo 1,5–1,6; títulos grandes 1,1–1,25.")
    # D7 centralizado longo
    if d["centro"]:
        achado("WARN", "D7", f"{len(d['centro'])} parágrafo(s) centralizado(s) com mais de 3 linhas: “{d['centro'][0][:30]}”",
               "Alinhe à esquerda; centro só para até 3 linhas.")
    # D8 caixa alta
    caps = [c for c in d["caps"] if c["ls"] < 0.03]
    if caps:
        achado("WARN", "D8", f"{len(caps)} texto(s) em caixa alta sem tracking: " + ", ".join(c["t"] for c in caps[:5]),
               "letter-spacing: 0.06em a 0.1em e peso ≥ 500.")
    # C2 escala de espaço
    fora = [v for v in d["esp"] if v % 4]
    if d["esp"] and len(fora) >= 3 and len(fora) / len(d["esp"]) > 0.1:
        achado("WARN", "C2", f"{len(fora)} de {len(d['esp'])} espaçamentos fora da escala de 4: " + ", ".join(f"{x:g}" for x in sorted(set(fora))[:10]) + " px",
               "Use só 4, 8, 12, 16, 24, 32, 48, 64, 96, 128.")
    # E2/E8 número de matizes
    matizes = set()
    for c in d["cores"]:
        h, s, l = hsl(c)
        if s > 0.25 and 0.12 < l < 0.92:
            matizes.add(int(h // 30))
    if len(matizes) > 4:
        achado("WARN", "E2", f"{len(matizes)} famílias de matiz saturadas na tela (meta ≤ 3 além dos cinzas e estados)",
               "Uma cor de marca, cinzas tingidos e cores de estado; o resto sai.")
    # F2 sombras
    som = Counter(d["sombras"])
    if len(som) > 5:
        achado("WARN", "F2", f"{len(som)} sombras diferentes (meta ≤ 5 níveis)", "Defina 5 níveis e use pelo papel do elemento.")
    # A4 raios
    rad = Counter(d["raios"])
    if len([r for r in rad if r < 9999]) > 4:
        achado("WARN", "A4", f"{len(rad)} raios diferentes: " + ", ".join(str(r) for r in sorted(rad)[:10]) + " px",
               "Um raio-base (+ sm/lg e pill); raio interno = externo − padding.")
    # G1 borda + sombra
    if len(d["borSom"]) >= 3:
        achado("WARN", "G1", f"{len(d['borSom'])} blocos com borda e sombra ao mesmo tempo", "Escolha um separador: sombra de nível 1, ou fundo de outro tom, ou borda.")
    # I1 / B8 mais de um primário por grupo
    grupos = defaultdict(list)
    for bt in d["botoes"]:
        if bt["bg"] and bt["bg"][3] > 0.8:
            _, s, l = hsl(bt["bg"])
            if s > 0.35 and 0.2 < l < 0.75:
                grupos[bt["grupo"]].append(bt["t"])
    dup = {g: v for g, v in grupos.items() if len(v) > 1}
    if dup:
        ex = next(iter(dup.values()))
        achado("WARN", "I1", f"{len(dup)} grupo(s) com mais de um botão primário sólido (ex.: {', '.join(ex[:3])})",
               "Um primário por área; os outros em contorno, tom suave ou só texto.")
    # H5 emoji
    if d["emoji"]:
        achado("WARN", "H5", f"{len(d['emoji'])} emoji em botão, menu ou título: " + ", ".join(d["emoji"][:4]), "Troque por ícones de uma família só.")
    # H4 imagens
    soltas = [i["src"] for i in d["imgs"] if not i["ar"]]
    if soltas:
        achado("WARN", "H4", f"{len(soltas)} imagem(ns) sem proporção fixa: " + ", ".join(soltas[:3]), "aspect-ratio (ou width/height) e object-fit: cover.")
    # I3 inputs
    sem_label = [i["name"] for i in d["inputs"] if not i["label"]]
    if sem_label:
        achado("FAIL", "I3", f"{len(sem_label)} campo(s) sem rótulo: " + ", ".join(sem_label[:5]), "<label for> visível acima do campo; placeholder não é rótulo.")
    if mobile:
        peq = [i["name"] for i in d["inputs"] if i["fs"] < 16]
        if peq:
            achado("FAIL", "I3", f"{len(peq)} campo(s) com fonte < 16 px no celular (o iOS dá zoom): " + ", ".join(peq[:5]), "font-size: 16px nos inputs.")
        alvo = [b for b in d["botoes"] if b["h"] < 44 or b["w"] < 44]
        if alvo:
            achado("WARN", "I2", f"{len(alvo)} de {len(d['botoes'])} alvos abaixo de 44 px: " + ", ".join(f"“{b['t']}” {b['w']}×{b['h']}" for b in alvo[:4]),
                   "Altura mínima 44 px no toque; aumente a área clicável se o visual for menor.")
    if not d["textos"]:
        achado("FAIL", "—", "Nenhum texto visível: a auditoria não mediu nada (URL errada, página vazia ou espera curta).", "Confira a URL e use --esperar.")
    medidas = {"textos": len(d["textos"]), "tamanhos_fonte": len(d["sizes"]), "espacamentos": len(d["esp"]), "botoes": len(d["botoes"]),
               "campos": len(d["inputs"]), "imagens": len(d["imgs"]), "sombras": len(som), "raios": len(rad), "matizes": len(matizes)}
    return {"url": url, "tema": tema or "padrão", "mobile": mobile, "medidas": medidas, "achados": A}


def md(r):
    M = r["medidas"]
    L = [f"# Auditoria ui-craft: {r['url']} ({'celular' if r['mobile'] else 'desktop'}, tema {r['tema']})", "",
         "Mediu: " + " · ".join(f"{v} {k.replace('_', ' ')}" for k, v in M.items()), ""]
    if not r["achados"]:
        L.append("Nenhum achado nas regras medidas. Revise à mão as de gosto (B1, C1, F5, G2–G6) com references/regras.md.")
    for a in sorted(r["achados"], key=lambda x: x["nivel"] != "FAIL"):
        L += [f"## {a['nivel']} · {a['regra']}", "", a["evidencia"], "", f"Correção: {a['correcao']}", ""]
    return "\n".join(L)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("url")
    ap.add_argument("--mobile", action="store_true")
    ap.add_argument("--tema", choices=["dark"], default=None)
    ap.add_argument("--esperar", type=int, default=1200)
    ap.add_argument("--formato", choices=["md", "json"], default="md")
    a = ap.parse_args()
    r = auditar(a.url, a.mobile, a.tema, a.esperar)
    print(json.dumps(r, ensure_ascii=False, indent=1) if a.formato == "json" else md(r))
    sys.exit(1 if any(x["nivel"] == "FAIL" for x in r["achados"]) else 0)


if __name__ == "__main__":
    main()
