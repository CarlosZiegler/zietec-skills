"""Gera os tokens de um produto a partir da cor da marca: nada de valor inventado na hora.

Saída: escalas de cor em OKLCH (50…950) para a marca, cinzas com a temperatura da marca
e cores de estado; escala tipográfica com altura de linha e tracking por tamanho; escala de
espaço; raios pela personalidade; 5 sombras em duas camadas; tema claro e escuro. Confere
contraste dos pares que importam e falha se algum não passa.

  python3 scripts/tokens.py --marca "#2563eb"                       # CSS (variáveis) no stdout
  python3 scripts/tokens.py --marca "#e11d48" --personalidade amigavel --formato tailwind
  python3 scripts/tokens.py --marca "#0f766e" --formato json > tokens.json
  python3 scripts/tokens.py --marca "#7c3aed" --html preview.html  # página com as amostras e o contraste
  python3 scripts/tokens.py --marca "#0f766e" --formato designmd --nome "Vilonio" > DESIGN.md

Personalidades: formal (raio 2/4), neutra (6/8, padrão), amigavel (12/16).
Temperatura dos cinzas: segue a matiz da marca; --cinza-matiz força outra (ex.: 60 = quente).
"""
import argparse, json, math, sys

PASSOS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
# luminosidade OKLCH por passo: pontas claras usáveis como fundo, 900 como texto
LUZ = [0.975, 0.94, 0.885, 0.81, 0.715, 0.625, 0.545, 0.47, 0.395, 0.33, 0.255]
# fator de croma por passo (relativo ao croma da marca): pontas com croma relativo maior que a luz sugere
CROMA = [0.20, 0.38, 0.62, 0.85, 1.0, 1.0, 0.97, 0.88, 0.76, 0.62, 0.50]
ESTADOS = {"sucesso": 150, "aviso": 75, "erro": 25, "info": 245}
ESPACO = [0, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128]
TIPO = [12, 14, 16, 18, 20, 24, 30, 36, 48, 60]
RAIOS = {"formal": (2, 4, 6), "neutra": (6, 8, 12), "amigavel": (12, 16, 24)}


# ── conversões ──────────────────────────────────────────────────────────────
def hex_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02x}" for c in rgb)


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def rgb_oklch(rgb):
    r, g, b = (_lin(c) for c in rgb)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (x ** (1 / 3) for x in (l, m, s))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    bb = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def oklch_rgb(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bl = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return tuple(_gam(c) if c >= 0 else -_gam(-c) for c in (r, g, bl))


def no_gamut(rgb):
    return all(-0.0005 <= c <= 1.0005 for c in rgb)


def oklch_hex(L, C, H):
    """Reduz o croma até caber no sRGB (mantém luz e matiz)."""
    lo, hi = 0.0, C
    if no_gamut(oklch_rgb(L, C, H)):
        return rgb_hex(oklch_rgb(L, C, H))
    for _ in range(30):
        mid = (lo + hi) / 2
        if no_gamut(oklch_rgb(L, mid, H)):
            lo = mid
        else:
            hi = mid
    return rgb_hex(oklch_rgb(L, lo, H))


def luminancia(hexcor):
    r, g, b = (_lin(c) for c in hex_rgb(hexcor))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contraste(a, b):
    la, lb = sorted((luminancia(a), luminancia(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ── escalas ─────────────────────────────────────────────────────────────────
def escala(H, Cbase, giro=0.0):
    """11 tons; o giro leva os escuros para matiz vizinha (mais ricos que só escurecer)."""
    out = {}
    for i, (p, L, k) in enumerate(zip(PASSOS, LUZ, CROMA)):
        h = H + giro * max(0, (i - 5) / 5)        # só os escuros giram
        out[p] = oklch_hex(L, Cbase * k, h % 360)
    return out


def cinzas(H, croma=0.012):
    return {p: oklch_hex(L, croma * (0.6 if p == 50 else 1.2 if p == 950 else 1), H) for p, L in zip(PASSOS, LUZ)}


def tipo():
    out = {}
    for px in TIPO:
        lh = 1.6 if px <= 14 else 1.5 if px <= 18 else 1.35 if px <= 24 else 1.2 if px <= 36 else 1.1
        tr = 0 if px < 24 else -0.01 if px < 36 else -0.02 if px < 60 else -0.03
        out[px] = {"size": f"{px / 16:g}rem", "line": lh, "tracking": f"{tr}em"}
    return out


def sombras(H):
    tinta = oklch_rgb(0.25, 0.03, H)
    rgb = " ".join(str(round(max(0, min(1, c)) * 255)) for c in tinta)
    c = lambda a: f"rgb({rgb} / {a})"
    return {
        1: f"0 1px 2px {c(0.06)}, 0 1px 3px {c(0.10)}",
        2: f"0 2px 4px {c(0.06)}, 0 4px 8px {c(0.10)}",
        3: f"0 4px 6px {c(0.05)}, 0 10px 20px {c(0.10)}",
        4: f"0 8px 12px {c(0.05)}, 0 20px 40px {c(0.14)}",
        5: f"0 24px 64px {c(0.22)}",
    }


def montar(marca, personalidade="neutra", cinza_matiz=None, giro=None):
    L, C, H = rgb_oklch(hex_rgb(marca))
    C = max(C, 0.04)
    if giro is None:
        # escuros vão para a matiz vizinha mais "profunda": azul-violeta para frios, vermelho para quentes
        giro = -6 if 30 < H < 200 else 6
    t = {
        "marca": marca,
        "cor": {"primaria": escala(H, C, giro), "cinza": cinzas(cinza_matiz if cinza_matiz is not None else H)},
        "espaco": ESPACO, "tipo": tipo(), "sombra": sombras(H),
        "raio": dict(zip(("sm", "md", "lg"), RAIOS[personalidade]), full=9999),
    }
    for nome, hue in ESTADOS.items():
        t["cor"][nome] = escala(hue, 0.16 if nome != "aviso" else 0.15, 0)
    g, p = t["cor"]["cinza"], t["cor"]["primaria"]
    t["tema"] = {
        "claro": {"fundo": g[50], "superficie": "#ffffff", "superficie-2": g[100], "borda": g[200],
                  "texto": g[900], "texto-2": g[600], "texto-3": g[500], "acao": p[600], "acao-texto": "#ffffff",
                  "acao-suave": p[100], "acao-suave-texto": p[800], "marca-texto": p[700], "foco": p[500]},
        "escuro": {"fundo": oklch_hex(0.17, 0.012, H), "superficie": oklch_hex(0.215, 0.013, H),
                   "superficie-2": oklch_hex(0.26, 0.014, H), "borda": oklch_hex(0.32, 0.015, H),
                   "texto": oklch_hex(0.94, 0.008, H), "texto-2": oklch_hex(0.78, 0.012, H),
                   "texto-3": oklch_hex(0.66, 0.014, H), "acao": p[400], "acao-texto": g[950],
                   "acao-suave": oklch_hex(0.27, C * 0.35, H), "acao-suave-texto": p[200], "marca-texto": p[300], "foco": p[400]},
    }
    t["checagens"] = checar(t)
    return t


PARES = [("texto", "fundo", 7.0), ("texto", "superficie", 7.0), ("texto-2", "superficie", 4.5),
         ("texto-3", "superficie", 3.0), ("acao-texto", "acao", 4.5), ("acao-suave-texto", "acao-suave", 4.5),
         ("marca-texto", "fundo", 4.5)]


def checar(t):
    out = []
    for tema, cores in t["tema"].items():
        for fg, bg, minimo in PARES:
            r = contraste(cores[fg], cores[bg])
            out.append({"tema": tema, "par": f"{fg} / {bg}", "contraste": round(r, 2), "minimo": minimo, "ok": r >= minimo})
    for nome, esc in t["cor"].items():
        r = contraste(esc[900], esc[50])
        out.append({"tema": "escala", "par": f"{nome} 900 / 50", "contraste": round(r, 2), "minimo": 7.0, "ok": r >= 7.0})
    return out


# ── saídas ──────────────────────────────────────────────────────────────────
def css(t):
    L = [":root {"]
    for nome, esc in t["cor"].items():
        L += [f"  --{nome}-{p}: {v};" for p, v in esc.items()]
    L += [f"  --espaco-{i}: {v}px;" for i, v in enumerate(t["espaco"])]
    for px, d in t["tipo"].items():
        L += [f"  --texto-{px}: {d['size']}; --texto-{px}-linha: {d['line']}; --texto-{px}-tracking: {d['tracking']};"]
    L += [f"  --raio-{k}: {v}px;" for k, v in t["raio"].items()]
    L += [f"  --sombra-{k}: {v};" for k, v in t["sombra"].items()]
    L += [f"  --{k}: {v};" for k, v in t["tema"]["claro"].items()]
    L += ["}", "", ':root[data-theme="dark"], .dark {']
    L += [f"  --{k}: {v};" for k, v in t["tema"]["escuro"].items()]
    L += ["  --sombra-1: 0 0 0 1px rgb(255 255 255 / 0.06); --sombra-2: 0 0 0 1px rgb(255 255 255 / 0.08);", "}"]
    return "\n".join(L) + "\n"


def tailwind(t):
    L = ["@theme {"]
    for nome, esc in t["cor"].items():
        L += [f"  --color-{nome}-{p}: {v};" for p, v in esc.items()]
    L += [f"  --text-{px}: {d['size']}; --text-{px}--line-height: {d['line']}; --text-{px}--letter-spacing: {d['tracking']};" for px, d in t["tipo"].items()]
    L += [f"  --radius-{k}: {v}px;" for k, v in t["raio"].items() if k != "full"]
    L += [f"  --shadow-{k}: {v};" for k, v in t["sombra"].items()]
    L += ["  --spacing: 4px; /* use só 1,2,3,4,6,8,12,16,24,32 */", "}"]
    return "\n".join(L) + "\n"


def designmd(t, nome="Produto"):
    """DESIGN.md no formato aberto para agentes: front matter YAML com os tokens + seções em ordem fixa."""
    c, cl, es = t["cor"], t["tema"]["claro"], t["tema"]["escuro"]
    y = ["---", 'version: "alpha"', f"name: {nome}", "description: Tokens gerados pela ui-craft a partir da cor da marca.", "colors:"]
    y += [f"  primary: \"{c['primaria'][600]}\"", f"  on-primary: \"{cl['acao-texto']}\"",
          f"  primary-soft: \"{c['primaria'][100]}\"", f"  background: \"{cl['fundo']}\"", f"  surface: \"{cl['superficie']}\"",
          f"  surface-2: \"{cl['superficie-2']}\"", f"  border: \"{cl['borda']}\"", f"  text: \"{cl['texto']}\"",
          f"  text-muted: \"{cl['texto-2']}\"", f"  success: \"{c['sucesso'][600]}\"", f"  warning: \"{c['aviso'][500]}\"",
          f"  danger: \"{c['erro'][600]}\"", f"  dark-background: \"{es['fundo']}\"", f"  dark-surface: \"{es['superficie']}\"",
          f"  dark-text: \"{es['texto']}\""]
    y.append("typography:")
    papeis = {"display": 48, "h1": 36, "h2": 24, "h3": 20, "body": 16, "small": 14, "caption": 12}
    for papel, px in papeis.items():
        d = t["tipo"][px]
        y += [f"  {papel}:", f"    fontSize: {px}px", f"    lineHeight: {d['line']}", f"    letterSpacing: {d['tracking']}",
              f"    fontWeight: {700 if papel in ('display', 'h1') else 600 if papel in ('h2', 'h3') else 400}"]
    y.append("rounded:")
    y += [f"  {k}: {v}px" for k, v in t["raio"].items()]
    y.append("spacing:")
    y += [f"  s{v}: {v}px" for v in t["espaco"] if v]
    y += ["components:", "  button-primary:", "    background: \"{colors.primary}\"", "    color: \"{colors.on-primary}\"",
          "    rounded: \"{rounded.md}\"", "    height: 40px", "    paddingX: 16px", "---", ""]
    md = [f"# {nome}", "",
          "## Overview", "", "[Personalidade em uma frase: para quem, que sensação. Ex.: calmo e confiável para quem cuida de dinheiro.]", "",
          "## Colors", "", f"Uma cor de ação ({c['primaria'][600]}) e cinzas com a mesma temperatura. Escalas completas 50–950 no CSS gerado pela ui-craft. Contraste checado: texto/fundo ≥ 7:1, texto secundário ≥ 4,5:1.", "",
          "## Typography", "", "Uma família sans para a interface, 400 e 600 no texto, 700 só em títulos. No máximo 6 tamanhos por tela; largura de linha 45–75 caracteres.", "",
          "## Layout", "", "Espaço só da escala 4/8/12/16/24/32/48/64/96/128. Entre seções, pelo menos 2× o espaço interno dos cards. Formulários até 560 px.", "",
          "## Elevation & Depth", "", "Cinco níveis de sombra em duas camadas, tingidas pela marca; no escuro, elevação por superfície mais clara.", "",
          "## Shapes", "", f"Raio-base {t['raio']['md']} px; raio interno = externo − padding.", "",
          "## Components", "", "Um botão primário por área de ação; secundário em contorno ou tom suave; terciário só texto. Alvos de toque ≥ 44 px.", "",
          "## Do's and Don'ts", "", "- Faça: hierarquia em cinza antes da cor; estados vazio, erro e carregando desenhados.",
          "- Não faça: gradiente roxo genérico, cinza puro, borda e sombra juntas, emoji como ícone, texto cinza sobre fundo colorido.", ""]
    return "\n".join(y + md)


def html(t):
    def sw(esc):
        return "".join(f'<div class="sw" style="background:{v};color:{"#fff" if luminancia(v) < 0.35 else "#111"}"><b>{p}</b><span>{v}</span></div>' for p, v in esc.items())
    linhas = "".join(f'<section><h3>{n}</h3><div class="row">{sw(e)}</div></section>' for n, e in t["cor"].items())
    chk = "".join(f'<tr><td>{c["tema"]}</td><td>{c["par"]}</td><td class="n">{c["contraste"]}</td><td class="n">{c["minimo"]}</td><td>{"ok" if c["ok"] else "FALHA"}</td></tr>' for c in t["checagens"])
    tipos = "".join(f'<p style="font-size:{d["size"]};line-height:{d["line"]};letter-spacing:{d["tracking"]};margin:0 0 8px">{px}px · Aa Bb Cc 0123</p>' for px, d in t["tipo"].items())
    sombras_ = "".join(f'<div class="sh" style="box-shadow:{v}">nível {k}</div>' for k, v in t["sombra"].items())
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Tokens {t['marca']}</title>
<style>body{{font:16px/1.5 Inter,system-ui,sans-serif;margin:0;padding:32px;background:{t['tema']['claro']['fundo']};color:{t['tema']['claro']['texto']}}}
h1{{font-size:30px;margin:0 0 24px}}h3{{font-size:14px;margin:24px 0 8px;color:{t['tema']['claro']['texto-2']}}}
.row{{display:grid;grid-template-columns:repeat(11,minmax(0,1fr));gap:4px}}.sw{{border-radius:8px;padding:8px;font-size:12px;min-height:64px;display:flex;flex-direction:column;justify-content:space-between}}
.sw span{{font-family:ui-monospace,monospace;font-size:11px}}table{{border-collapse:collapse;margin-top:24px;font-size:14px}}td{{padding:6px 12px;border-bottom:1px solid {t['tema']['claro']['borda']}}}.n{{text-align:right;font-variant-numeric:tabular-nums}}
.shs{{display:flex;gap:24px;flex-wrap:wrap;margin-top:16px}}.sh{{background:#fff;border-radius:{t['raio']['md']}px;padding:24px 32px;font-size:14px}}</style></head>
<body><h1>Tokens · {t['marca']}</h1>{linhas}<h3>Tipografia</h3>{tipos}<h3>Sombras</h3><div class="shs">{sombras_}</div>
<h3>Contraste</h3><table><tr><td>tema</td><td>par</td><td class="n">contraste</td><td class="n">mínimo</td><td></td></tr>{chk}</table></body></html>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--marca", required=True, help="cor da marca em hex")
    ap.add_argument("--personalidade", choices=list(RAIOS), default="neutra")
    ap.add_argument("--cinza-matiz", type=float, default=None, help="matiz OKLCH dos cinzas (padrão: a da marca)")
    ap.add_argument("--giro", type=float, default=None, help="graus de giro de matiz nos tons escuros")
    ap.add_argument("--formato", choices=["css", "tailwind", "json", "designmd"], default="css")
    ap.add_argument("--nome", default="Produto", help="nome do produto (para o DESIGN.md)")
    ap.add_argument("--html", help="grava uma página de amostras e contraste")
    a = ap.parse_args()
    try:
        hex_rgb(a.marca)
    except ValueError:
        ap.error("cor inválida; use hex, ex.: #2563eb")
    t = montar(a.marca, a.personalidade, a.cinza_matiz, a.giro)
    if a.html:
        open(a.html, "w", encoding="utf-8").write(html(t))
    print({"css": css, "tailwind": tailwind, "json": lambda x: json.dumps(x, indent=1, ensure_ascii=False),
           "designmd": lambda x: designmd(x, a.nome)}[a.formato](t))
    falhas = [c for c in t["checagens"] if not c["ok"]]
    for c in falhas:
        print(f"FALHA contraste {c['tema']} {c['par']}: {c['contraste']} < {c['minimo']}", file=sys.stderr)
    sys.exit(1 if falhas else 0)


if __name__ == "__main__":
    main()
