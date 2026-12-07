# -*- coding: utf-8 -*-
"""Forja · guide.py: gera o Guia da Forja (guide.html e GUIDE.md) a partir de dados, para o modo de explicação.

O guia diz o que a skill faz, etapa por etapa: o que cada uma faz, por que existe, o que pede de quem usa, o que sai
e o que prova. Lista as skills e fontes de terceiros com o jeito como cada uma é usada, e os scripts com a primeira
frase de cada um. Nada é escrito à mão no HTML: muda o dado, roda de novo.

Entradas:
  references/guide.json        as 7 etapas, o ciclo de prova e os pedidos
  references/third-party.json   as origens de fora (licença, uso, o que entrou, onde)
  scripts/*.py, *.js          a primeira frase do cabeçalho de cada script
  SKILL.md                    a versão

Os dois diagramas (etapas e ciclo) seguem a skill `diagram-design` (cathrynlavery/diagram-design, MIT): o tipo Steps
(um trilho, um medalhão por etapa, uma etapa focal) e o tipo Loop (estações em anel, um centro que acumula estado,
raios tracejados de gravação), com os papéis de cor do guia de estilo dela e a geometria na grade de 4 px. Os ícones
são os da biblioteca de primitivas dela (Tabler Icons, MIT).

Uso: python3 scripts/guide.py                 # grava guide.html e GUIDE.md na pasta da skill
     python3 scripts/guide.py --out <pasta>   # grava em outra pasta
     python3 scripts/guide.py --diagrams <pasta>   # grava também fases.html e ciclo.html, um diagrama por arquivo
     python3 scripts/guide.py --check         # falha se o guia gravado está atrás dos dados (use nos testes)
"""
import argparse, html, json, os, re, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.normpath(os.path.join(AQUI, ".."))
e = html.escape

# ---------- papéis de cor (diagram-design: paper, ink, muted, soft, rule, accent). Claro em hex para o arquivo solto;
#            na página do guia os mesmos papéis são variáveis CSS, para o tema escuro.
CLARO = {"paper": "#F3F4F1", "paper2": "#E9EBE6", "ink": "#151B19", "muted": "#46524D", "soft": "#5A6660", "rule": "rgba(21,27,25,0.12)",
         "rule-solid": "#B9C0BB", "accent": "#2447C6", "accent-tint": "rgba(36,71,198,0.08)", "seg-a": "rgba(21,27,25,0.05)", "seg-b": "rgba(21,27,25,0.09)", "dots": "rgba(21,27,25,0.10)"}
ESCURO = {"paper": "#121615", "paper2": "#1A201E", "ink": "#ECEEEA", "muted": "#B4BCB7", "soft": "#97A39D", "rule": "rgba(236,238,234,0.12)",
          "rule-solid": "rgba(180,188,183,0.30)", "accent": "#9DB2FF", "accent-tint": "rgba(157,178,255,0.12)", "seg-a": "rgba(236,238,234,0.05)", "seg-b": "rgba(236,238,234,0.09)", "dots": "rgba(236,238,234,0.10)"}
VARS = {k: f"var(--{k})" for k in CLARO}
SANS, MONO, SERIF = "'Geist', system-ui, sans-serif", "'Geist Mono', ui-monospace, monospace", "'Instrument Serif', Georgia, serif"
FONTES = "https://fonts.googleapis.com/css2?family=Instrument+Serif:ital@0;1&family=Geist:wght@400;500;600&family=Geist+Mono:wght@400;500;600&display=swap"

ICONES = {  # diagram-design · primitive-icons.md (Tabler Icons, MIT)
    "key": '<path d="M16.555 3.843l3.602 3.602a2.877 2.877 0 0 1 0 4.069l-2.643 2.643a2.877 2.877 0 0 1 -4.069 0l-.301 -.301l-6.558 6.558a2 2 0 0 1 -1.239 .578l-.175 .008h-1.172a1 1 0 0 1 -.993 -.883l-.007 -.117v-1.172a2 2 0 0 1 .467 -1.284l.119 -.13l.414 -.414h2v-2h2v-2l2.144 -2.144l-.301 -.301a2.877 2.877 0 0 1 0 -4.069l2.643 -2.643a2.877 2.877 0 0 1 4.069 0"/><path d="M15 9h.01"/>',
    "search": '<path d="M3 10a7 7 0 1 0 14 0a7 7 0 1 0 -14 0"/><path d="M21 21l-6 -6"/>',
    "user": '<path d="M8 7a4 4 0 1 0 8 0a4 4 0 0 0 -8 0"/><path d="M6 21v-2a4 4 0 0 1 4 -4h4a4 4 0 0 1 4 4v2"/>',
    "phone": '<path d="M6 5a2 2 0 0 1 2 -2h8a2 2 0 0 1 2 2v14a2 2 0 0 1 -2 2h-8a2 2 0 0 1 -2 -2v-14"/><path d="M11 4h2"/><path d="M12 17v.01"/>',
    "file": '<path d="M14 3v4a1 1 0 0 0 1 1h4"/><path d="M17 21h-10a2 2 0 0 1 -2 -2v-14a2 2 0 0 1 2 -2h7l5 5v11a2 2 0 0 1 -2 2"/>',
    "test": '<path d="M20 8.04l-12.122 12.124a2.857 2.857 0 1 1 -4.041 -4.04l12.122 -12.124"/><path d="M7 13h8"/><path d="M19 15l1.5 1.6a2 2 0 1 1 -3 0l1.5 -1.6"/><path d="M15 3l6 6"/>',
    "pipeline": '<path d="M5 18a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/><path d="M5 6a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/><path d="M15 12a2 2 0 1 0 4 0a2 2 0 1 0 -4 0"/><path d="M7 8l0 8"/><path d="M7 8a4 4 0 0 0 4 4h4"/>',
}


# ---------- diagrama 1: Steps (type-steps.md)
def svg_fases(g, P, pre="fases"):
    fs = g["fases"]; n = len(fs)
    assert 3 <= n <= 7 and sum(1 for f in fs if f.get("focal")) == 1, "Steps: 3 a 7 etapas e exatamente uma focal"
    W, outer = 1280, 80
    sw = min(224, 4 * ((W - 2 * outer) // (4 * n))); x0 = (W - n * sw) // 2
    cx = lambda i: x0 + i * sw + sw // 2
    foc = next(i for i, f in enumerate(fs) if f.get("focal"))
    titulo = "As sete etapas da Forja"
    desc = ("Sete etapas em ordem: " + ", ".join(f["nome"] for f in fs) + f". A etapa em destaque é {fs[foc]['nome']}, onde quem usa escolhe a opção de design.")
    o = [f'<svg viewBox="0 128 {W} 408" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{pre}-title {pre}-desc">',
         f'<title id="{pre}-title">{e(titulo)}</title><desc id="{pre}-desc">{e(desc)}</desc>',
         f'<defs><pattern id="{pre}-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.9" fill="{P["dots"]}"/></pattern></defs>',
         f'<rect x="0" y="128" width="{W}" height="408" fill="{P["paper"]}"/><rect x="0" y="128" width="{W}" height="408" fill="url(#{pre}-dots)" opacity="0.55"/>', '<g aria-hidden="true">']
    for i, f in enumerate(fs):
        x = x0 + i * sw
        fill = P["accent-tint"] if i == foc else (P["seg-a"] if i % 2 == 0 else P["seg-b"])
        o.append(f'<rect x="{x}" y="240" width="{sw}" height="48" fill="{fill}" data-role="rail" data-step="{f["id"]}" data-index="{i + 1}"' + (' data-focal="true"' if i == foc else "") + "/>")
        if i == foc:
            o.append(f'<line x1="{x}" y1="240" x2="{x + sw}" y2="240" stroke="{P["accent"]}" stroke-width="1"/><line x1="{x}" y1="288" x2="{x + sw}" y2="288" stroke="{P["accent"]}" stroke-width="1"/>')
    o.append(f'</g><g font-family="{MONO}" font-size="8" font-weight="600" letter-spacing="0.14em" text-anchor="middle">')
    for i, f in enumerate(fs):
        c = P["accent"] if i == foc else P["muted"]
        o.append(f'<text x="{cx(i)}" y="164" fill="{c}" data-role="number" data-step="{f["id"]}">{i + 1:02d}</text>'
                 f'<line x1="{cx(i)}" y1="184" x2="{cx(i)}" y2="220" stroke="{P["accent"] if i == foc else P["rule-solid"]}"/>')
    o.append(f'</g><g aria-hidden="true" stroke-width="1">')
    for i, f in enumerate(fs):
        o.append(f'<circle cx="{cx(i)}" cy="264" r="36" fill="{P["paper"]}" stroke="none"/>')
        if i == foc:
            o.append(f'<circle cx="{cx(i)}" cy="264" r="36" fill="{P["accent-tint"]}" stroke="{P["accent"]}" data-role="medallion" data-step="{f["id"]}" data-focal="true"/>')
        else:
            o.append(f'<circle cx="{cx(i)}" cy="264" r="36" fill="none" stroke="{P["ink"]}" data-role="medallion" data-step="{f["id"]}"/>')
    o.append('</g><g aria-hidden="true" fill="none" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round">')
    for i, f in enumerate(fs):
        o.append(f'<g transform="translate({cx(i) - 12} 252)" stroke="{P["accent"] if i == foc else P["ink"]}">{ICONES[f["icone"]]}</g>')
    o.append(f'</g><g font-family="{SANS}" text-anchor="middle">')
    for i, f in enumerate(fs):
        assert all(len(l) <= 26 for l in f["linhas"]) and len(f["linhas"]) <= 2, f"Steps: descrição de {f['nome']} com mais de 2 linhas ou de 26 caracteres"
        o.append(f'<text x="{cx(i)}" y="360" fill="{P["accent"] if i == foc else P["ink"]}" font-size="12" font-weight="600">{e(f["nome"])}</text>')
        for k, l in enumerate(f["linhas"]):
            o.append(f'<text x="{cx(i)}" y="{388 + 20 * k}" fill="{P["muted"]}" font-size="9" font-family="{MONO}">{e(l)}</text>')
    o.append("</g>")
    o.append(f'<line x1="40" y1="456" x2="1240" y2="456" stroke="{P["rule"]}" stroke-width="0.8"/>'
             f'<text x="40" y="476" fill="{P["muted"]}" font-size="8" font-family="{MONO}" letter-spacing="0.18em">LEGENDA</text>'
             f'<circle cx="52" cy="496" r="8" fill="{P["paper"]}" stroke="{P["ink"]}"/><text x="68" y="500" fill="{P["muted"]}" font-size="8.5" font-family="{SANS}">Etapa</text>'
             f'<circle cx="124" cy="496" r="8" fill="{P["accent-tint"]}" stroke="{P["accent"]}"/><text x="140" y="500" fill="{P["muted"]}" font-size="8.5" font-family="{SANS}">Onde você escolhe</text>'
             f'<text x="264" y="500" fill="{P["muted"]}" font-size="8.5" font-family="{SANS}" font-style="italic">O espaço igual mostra a ordem, não o tempo de cada etapa.</text></svg>')
    return "".join(o), titulo


# ---------- diagrama 2: Loop (type-loop.md), seis estações em r=240, centro 520,340
def svg_ciclo(g, P, pre="ciclo"):
    c = g["ciclo"]; est = c["estacoes"]
    assert len(est) == 6, "a geometria deste Loop é a de seis estações"
    pos = [(440, 68), (648, 188), (648, 428), (440, 548), (232, 428), (232, 188)]   # x, y de cada estação (160 × 64), sentido horário a partir do topo
    aneis = ["M600 113.726 A240 240 0 0 1 704.969 187.073", "M743.285 252 A240 240 0 0 1 743.722 426.882", "M705.731 492 A240 240 0 0 1 601.130 565.871",
             "M440 566.274 A240 240 0 0 1 335.031 492.927", "M296.715 428 A240 240 0 0 1 296.278 253.118", "M334.269 188 A240 240 0 0 1 438.870 114.129"]
    raios = ["M520 132 V280", "M672 252 L616 284", "M672 428 L616 396", "M520 548 V400", "M368 428 L424 396", "M368 252 L424 284"]
    titulo = c["titulo"]
    desc = ("Seis passos em sentido horário: " + ", ".join(n for n, _ in est) + f", e de volta a {est[0][0]}. Cada passo grava um arquivo no centro, {c['hub'][0]}. "
            f"O passo em destaque é {est[c['focal']][0]}: {est[c['focal']][1]}.")
    mk = lambda i, cor: f'<marker id="{pre}-{i}" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0, 8 3, 0 6" fill="{cor}"/></marker>'
    o = [f'<svg viewBox="0 0 1040 680" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{pre}-title {pre}-desc">',
         f'<title id="{pre}-title">{e(titulo)}</title><desc id="{pre}-desc">{e(desc)}</desc>',
         f'<defs><pattern id="{pre}-dots" width="22" height="22" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="0.9" fill="{P["dots"]}"/></pattern>{mk("arrow", P["muted"])}{mk("arrow-soft", P["soft"])}</defs>',
         f'<rect width="1040" height="680" fill="{P["paper"]}"/><rect width="1040" height="680" fill="url(#{pre}-dots)" opacity="0.55"/>']
    # as classes ring, spoke, station e hub são os nomes do tipo Loop: o verificador de geometria da diagram-design reconhece
    # por elas o raio radial, que é a exceção do tipo à regra de conectores ortogonais
    o += [f'<path class="ring" d="{d}" fill="none" stroke="{P["muted"]}" stroke-width="1.2" marker-end="url(#{pre}-arrow)"/>' for d in aneis]
    o += [f'<path class="spoke" d="{d}" fill="none" stroke="{P["soft"]}" stroke-width="1" stroke-dasharray="5 4" marker-end="url(#{pre}-arrow-soft)"/>' for d in raios]
    r1, r2 = c["rotulos"]
    assert len(r1) <= 14 and len(r2) <= 14, "rótulo de seta: 14 caracteres no máximo"
    w1, w2 = 4 * ((len(r1) * 6 + 19) // 4), 4 * ((len(r2) * 6 + 19) // 4)
    o.append(f'<rect x="532" y="200" width="{w1}" height="16" rx="4" fill="{P["paper"]}"/><text x="{532 + w1 / 2}" y="212" fill="{P["soft"]}" font-family="{MONO}" font-size="8" letter-spacing="0.06em" text-anchor="middle">{e(r1)}</text>')
    o.append(f'<rect x="{508 - w2}" y="464" width="{w2}" height="16" rx="4" fill="{P["paper"]}"/><text x="{508 - w2 / 2}" y="476" fill="{P["soft"]}" font-family="{MONO}" font-size="8" letter-spacing="0.06em" text-anchor="middle">{e(r2)}</text>')
    for i, ((x, y), (nome, sub)) in enumerate(zip(pos, est)):
        foc = i == c["focal"]
        o.append(f'<rect x="{x}" y="{y}" width="160" height="64" rx="6" fill="{P["paper"]}"/>'
                 f'<rect class="station{" focal" if foc else ""}" x="{x}" y="{y}" width="160" height="64" rx="6" fill="{P["accent-tint"] if foc else P["paper"]}" stroke="{P["accent"] if foc else P["ink"]}" stroke-width="{1.2 if foc else 1}"/>'
                 f'<text x="{x + 80}" y="{y + 28}" fill="{P["accent"] if foc else P["ink"]}" font-family="{SANS}" font-size="12" font-weight="600" text-anchor="middle">{e(nome)}</text>'
                 f'<text x="{x + 80}" y="{y + 48}" fill="{P["soft"]}" font-family="{MONO}" font-size="8" text-anchor="middle">{e(sub)}</text>')
    o.append(f'<rect class="hub" x="420" y="288" width="200" height="104" rx="8" fill="{P["ink"]}"/>'
             f'<text x="520" y="336" fill="{P["paper"]}" font-family="{SANS}" font-size="16" font-weight="600" text-anchor="middle">{e(c["hub"][0])}</text>'
             f'<text x="520" y="360" fill="{P["paper"]}" opacity="0.72" font-family="{MONO}" font-size="8" text-anchor="middle">{e(c["hub"][1])}</text></svg>')
    return "".join(o), titulo


def solto(svg, titulo, tipo, largura):
    """Um diagrama por arquivo, no molde mínimo claro da diagram-design."""
    P = CLARO
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
  <meta charset="UTF-8">
  <meta name="viewport" content="width=device-width, initial-scale=1.0">
  <title>{e(titulo)} · {tipo}</title>
  <link href="{FONTES}" rel="stylesheet">
  <style>
    *, *::before, *::after {{ box-sizing: border-box; margin: 0; padding: 0; }}
    body {{ font-family:{SANS}; background:{P['paper']}; color:{P['ink']}; min-height:100vh; display:flex; align-items:center; justify-content:center; padding:3rem 2rem; }}
    .frame {{ max-width:{largura}px; width:100%; }}
    .eyebrow {{ font-family:{MONO}; font-size:.66rem; font-weight:500; letter-spacing:.18em; text-transform:uppercase; color:{P['muted']}; margin-bottom:.5rem; }}
    h1 {{ font-family:{SERIF}; font-size:clamp(1.5rem,2.4vw + .75rem,2rem); font-weight:400; letter-spacing:-.02em; line-height:1.15; color:{P['ink']}; margin-bottom:1.5rem; }}
    .diagram-container {{ width:100%; overflow-x:auto; }}
    svg {{ width:100%; min-width:{largura}px; display:block; }}
    @media print {{ .diagram-container {{ overflow-x:visible; }} svg {{ min-width:0; }} }}
  </style>
</head>
<body>
  <div class="frame">
    <p class="eyebrow">{tipo} · Forja</p>
    <h1>{e(titulo)}</h1>
    <div class="diagram-container">
      {svg}
    </div>
  </div>
</body>
</html>
"""


# ---------- o que cada script faz: a primeira frase do cabeçalho
def frase_de(path):
    linhas = open(path, encoding="utf-8").read().splitlines()
    linhas = [l for l in linhas if not (l.startswith("#") and "coding" in l) and not l.startswith("#!")]
    while linhas and not linhas[0].strip():
        linhas.pop(0)
    if not linhas:
        return ""
    if linhas[0].lstrip().startswith(('"""', "'''")):
        txt = re.search(r'("""|\'\'\')(.*?)\1', "\n".join(linhas), re.S).group(2)
        txt = txt.strip().split("\n\n")[0]
    elif linhas[0].lstrip().startswith("/*"):
        txt = re.search(r"/\*+(.*?)\*/", "\n".join(linhas), re.S).group(1)
        txt = " ".join(l.strip(" *") for l in txt.strip().split("\n\n")[0].splitlines())
    else:
        pre = "//" if path.endswith(".js") else "#"
        bloco = []
        for l in linhas:
            if l.startswith(pre) and l.strip(pre + " "):
                bloco.append(l.lstrip(pre).strip())
            elif bloco or not l.startswith(pre):
                break
        txt = " ".join(bloco)
    txt = re.sub(r"\s+", " ", txt)
    txt = re.sub(r"^Forja\s*·\s*", "", txt)
    txt = re.sub(r"^[\w.]+(\.py|\.js)?\s*:\s*", "", txt, count=1)
    m = re.match(r"(.{20,220}?[.!?])(\s|$)", txt)
    txt = (m.group(1) if m else txt[:200]).strip()
    return txt[0].upper() + txt[1:] if txt else ""


def scripts():
    d = os.path.join(SKILL, "scripts")
    out = []
    for f in sorted(os.listdir(d)):
        if f.endswith((".py", ".js")) and not f.startswith("_"):
            out.append((f, frase_de(os.path.join(d, f))))
    return out


def versao():
    m = re.search(r"\*\*Versão ([\d.]+)\*\* \((\d{4}-\d\d-\d\d)", open(os.path.join(SKILL, "SKILL.md"), encoding="utf-8").read())
    return (m.group(1), m.group(2)) if m else ("?", "?")


USO = {"copia": "copiada, com a licença", "destilada": "regras reescritas, nada copiado", "citada": "recomendada; quem roda é o agente de código ou você"}


def dados():
    g = json.load(open(os.path.join(SKILL, "references", "guide.json"), encoding="utf-8"))
    t = json.load(open(os.path.join(SKILL, "references", "third-party.json"), encoding="utf-8"))
    ids = {o["id"] for o in t["origens"]}
    for f in g["fases"]:
        falta = [x for x in f["terceiros"] if x not in ids]
        assert not falta, f"guide.json · etapa {f['id']}: origem que não está no third-party.json: {falta}"
        for p in f["prova"]:
            nome = p.split()[0]
            if nome.endswith((".py", ".js")):
                assert os.path.exists(os.path.join(SKILL, "scripts", nome)), f"guide.json · etapa {f['id']}: script que não existe: {nome}"
    return g, t


# ---------- GUIDE.md
def markdown(g, t, v):
    L = [f"# {g['titulo']}", "", f"> Forja v{v[0]} ({v[1]}). Gerado por `scripts/guide.py` a partir de `references/guide.json` e `references/third-party.json`: não edite à mão. A versão para abrir no navegador, com os dois diagramas, é o `guide.html` desta pasta.", "",
         g["frase"], "", "## O que entra", ""] + [f"- {x}" for x in g["entra"]] + ["", "## O que sai", ""] + [f"- **{a}**: {b}" for a, b in g["sai"]]
    L += ["", "## As sete etapas", "", "| # | Etapa | Em uma linha | Seções do SKILL.md |", "|---|---|---|---|"]
    L += [f"| {i + 1:02d} | {f['nome']}{' (onde você escolhe)' if f.get('focal') else ''} | {' '.join(f['linhas'])} | {f['secoes']} |" for i, f in enumerate(g["fases"])]
    nomes = {o["id"]: o["repo"] for o in t["origens"]}
    for i, f in enumerate(g["fases"]):
        L += ["", f"### {i + 1:02d} · {f['nome']}", "", f"**O que faz.** {f['o_que']}", "", f"**Por que existe.** {f['por_que']}", "", "**O que pede de você.**"] + [f"- {x}" for x in f["pede"]]
        L += ["", "**O que sai.**"] + [f"- {x}" for x in f["sai"]] + ["", "**O que prova.** " + "; ".join(f"`{x}`" if x.split()[0].endswith((".py", ".js")) else x for x in f["prova"]) + "."]
        if f["terceiros"]:
            L += ["", "**De fora, usado aqui.** " + ", ".join(nomes[x] for x in f["terceiros"]) + "."]
    c = g["ciclo"]
    L += ["", f"## {c['titulo']}", "", " → ".join(f"**{n}** ({s})" for n, s in c["estacoes"]) + f" → de volta a **{c['estacoes'][0][0]}**.", "", c["legenda"]]
    L += ["", "## Como pedir", "", "| Você diz | A Forja faz |", "|---|---|"] + [f"| {a} | {b} |" for a, b in g["pedidos"]]
    fase_de = {}
    for i, f in enumerate(g["fases"]):
        for x in f["terceiros"]:
            fase_de.setdefault(x, []).append(f["nome"])
    L += ["", "## Skills e fontes de terceiros", "", "A Forja não instala nem roda código de fora sem o seu ok. Quase tudo abaixo entrou como regra reescrita; o que é cópia leva a licença junto.", "",
          "| Origem | Licença | Como é usada | O que entrou | Etapas | Onde na Forja |", "|---|---|---|---|---|---|"]
    L += [f"| [{o['repo']}](https://github.com/{o['repo']}) | {o['licenca']} | {USO[o['uso']]} | {o['o_que']} | {', '.join(fase_de.get(o['id'], [])) or '—'} | {', '.join(o['onde'])} |" for o in t["origens"]]
    for s in t.get("sem_versao", []):
        L += ["", f"**{s['nome'].capitalize()}**: {', '.join(s['itens'])}. {s['nota'].capitalize()}."]
    L += ["", "## Os scripts", "", "| Script | O que faz |", "|---|---|"] + [f"| `{n}` | {d} |" for n, d in scripts()]
    return "\n".join(L) + "\n"


# ---------- guide.html
def pagina(g, t, v):
    fases_svg, t1 = svg_fases(g, VARS)
    ciclo_svg, t2 = svg_ciclo(g, VARS)
    nomes = {o["id"]: o for o in t["origens"]}
    fase_de = {}
    for f in g["fases"]:
        for x in f["terceiros"]:
            fase_de.setdefault(x, []).append(f["nome"])
    css_vars = lambda P: "".join(f"--{k}:{val};" for k, val in P.items())
    lis = lambda xs: "".join(f"<li>{e(x)}</li>" for x in xs)
    prova = lambda xs: "".join(f"<li>{'<code>' + e(x) + '</code>' if x.split()[0].endswith(('.py', '.js')) else e(x)}</li>" for x in xs)
    cards = []
    for i, f in enumerate(g["fases"]):
        fora = "".join(f'<li><a href="https://github.com/{nomes[x]["repo"]}">{e(nomes[x]["repo"])}</a></li>' for x in f["terceiros"])
        cards.append(f"""<article class="etapa{' focal' if f.get('focal') else ''}" id="{f['id']}">
<header><span class="n">{i + 1:02d}</span><h3>{e(f['nome'])}</h3><span class="sec">SKILL.md · seção {e(f['secoes'])}</span></header>
<div class="cols"><div><h4>O que faz</h4><p>{e(f['o_que'])}</p><h4>Por que existe</h4><p>{e(f['por_que'])}</p></div>
<div><h4>O que pede de você</h4><ul>{lis(f['pede'])}</ul><h4>O que sai</h4><ul>{lis(f['sai'])}</ul></div>
<div><h4>O que prova</h4><ul class="prova">{prova(f['prova'])}</ul>{'<h4>De fora, usado aqui</h4><ul class="fora">' + fora + '</ul>' if fora else ''}</div></div></article>""")
    terc = "".join(f"""<tr><td><a href="https://github.com/{o['repo']}">{e(o['repo'])}</a><small>{e(o['licenca'])}</small></td><td>{e(USO[o['uso']])}</td><td>{e(o['o_que'])}</td>
<td>{e(', '.join(fase_de.get(o['id'], [])) or '—')}</td><td>{''.join('<code>' + e(x) + '</code> ' for x in o['onde'])}</td></tr>""" for o in t["origens"])
    semv = "".join(f"<p><b>{e(s['nome'].capitalize())}.</b> {e(', '.join(s['itens']))}. {e(s['nota'].capitalize())}.</p>" for s in t.get("sem_versao", []))
    scr = "".join(f"<tr><td><code>{e(n)}</code></td><td>{e(d)}</td></tr>" for n, d in scripts())
    ped = "".join(f"<tr><td>{e(a)}</td><td>{e(b)}</td></tr>" for a, b in g["pedidos"])
    sai = "".join(f"<li><b>{e(a)}</b><span>{e(b)}</span></li>" for a, b in g["sai"])
    return f"""<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{e(g['titulo'])}</title>
<link href="{FONTES}" rel="stylesheet">
<style>
/* plano: papel frio, tinta verde-escura e um azul-cobalto só para o que é decisão de quem usa; serifa só nos títulos;
   uma coluna de leitura, com os diagramas e as tabelas mais largos que o texto. */
:root{{{css_vars(CLARO)}--sans:{SANS};--mono:{MONO};--serif:{SERIF};color-scheme:light}}
@media (prefers-color-scheme:dark){{:root:not([data-theme="light"]){{{css_vars(ESCURO)}color-scheme:dark}}}}
:root[data-theme="dark"]{{{css_vars(ESCURO)}color-scheme:dark}}
*,*::before,*::after{{box-sizing:border-box}}
html{{-webkit-text-size-adjust:100%}}
body{{margin:0;background:var(--paper);color:var(--ink);font:16px/1.6 var(--sans);-webkit-font-smoothing:antialiased}}
main{{max-width:1330px;margin:0 auto;padding:56px 24px 96px;display:grid;gap:56px}}
h1,h2{{font-family:var(--serif);font-weight:400;letter-spacing:-.02em;line-height:1.1;margin:0;text-wrap:balance}}
h1{{font-size:clamp(2.4rem,5vw,3.6rem)}} h2{{font-size:clamp(1.6rem,3vw,2.2rem)}}
h3{{font:600 1.15rem/1.3 var(--sans);margin:0}} h4{{font:500 .72rem/1.4 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--soft);margin:18px 0 6px}}
h4:first-child{{margin-top:0}}
p{{margin:0;max-width:68ch}} a{{color:var(--accent);text-underline-offset:3px}} a:focus-visible{{outline:2px solid var(--accent);outline-offset:2px}}
code{{font:.86em var(--mono);background:var(--paper2);padding:1px 5px;border-radius:4px;white-space:nowrap}}
small{{display:block;color:var(--soft);font-size:.8rem}}
section{{display:grid;gap:20px}}
.lead{{font-size:1.25rem;line-height:1.5;max-width:60ch}}
.meta{{font:500 .74rem/1.4 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--soft)}}
.dois{{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,2fr);gap:32px;align-items:start}}
.entra,.saida{{list-style:none;margin:0;padding:0;display:grid;gap:8px}}
.entra li{{padding:10px 0;border-top:1px solid var(--rule)}}
.saida{{grid-template-columns:repeat(auto-fit,minmax(240px,1fr));gap:0 24px}}
.saida li{{padding:10px 0;border-top:1px solid var(--rule);display:grid;gap:2px}} .saida span{{color:var(--muted);font-size:.92rem;line-height:1.45}}
figure{{margin:0;display:grid;gap:10px}}
.diagram-container{{width:100%;overflow-x:auto;border:1px solid var(--rule);border-radius:8px}}
.diagram-container svg{{display:block;width:100%}}
figcaption{{color:var(--muted);font-size:.92rem;max-width:80ch}}
.indice{{display:flex;flex-wrap:wrap;gap:6px 14px;font:500 .8rem/1.4 var(--mono)}}
.etapa{{border-top:1px solid var(--rule-solid);padding-top:20px;display:grid;gap:16px;scroll-margin-top:16px}}
.etapa header{{display:flex;gap:14px;align-items:baseline;flex-wrap:wrap}}
.etapa .n{{font:600 .8rem var(--mono);letter-spacing:.14em;color:var(--muted)}} .etapa .sec{{margin-left:auto;font:.74rem var(--mono);color:var(--soft)}}
.etapa.focal .n,.etapa.focal h3{{color:var(--accent)}}
.cols{{display:grid;grid-template-columns:minmax(0,1.5fr) minmax(0,1.1fr) minmax(0,.9fr);gap:28px}}
.cols p{{color:var(--ink)}} .cols ul{{margin:0;padding-left:18px;display:grid;gap:4px}} .cols li{{line-height:1.45}}
.prova,.fora{{list-style:none;padding-left:0!important}} .fora a{{font:.84rem var(--mono)}}
.tab{{overflow-x:auto;border:1px solid var(--rule);border-radius:8px}}
table{{border-collapse:collapse;width:100%;font-size:.9rem;line-height:1.45}}
th,td{{text-align:left;vertical-align:top;padding:10px 14px;border-top:1px solid var(--rule)}}
thead th{{border-top:0;font:500 .72rem/1.4 var(--mono);letter-spacing:.08em;text-transform:uppercase;color:var(--soft);background:var(--paper2)}}
td code{{white-space:normal}} .terc{{min-width:980px}} .terc td:first-child{{min-width:230px}}
.nota{{color:var(--muted);font-size:.95rem}} .rodape{{color:var(--soft);font:.78rem/1.5 var(--mono)}}
@media (max-width:860px){{.dois,.cols{{grid-template-columns:1fr}} .etapa .sec{{margin-left:0;width:100%}}}}
@media (prefers-reduced-motion:reduce){{*,*::before,*::after{{animation:none!important;transition:none!important}}}}
</style>
</head>
<body>
<main>
<header style="display:grid;gap:16px">
<p class="meta">Forja v{v[0]} · {v[1]}</p>
<h1>{e(g['titulo'])}</h1>
<p class="lead">{e(g['frase'])}</p>
<nav class="indice" aria-label="Nesta página"><a href="#etapas">As sete etapas</a><a href="#ciclo">O ciclo de prova</a><a href="#pedir">Como pedir</a><a href="#terceiros">Skills de terceiros</a><a href="#scripts">Os scripts</a></nav>
</header>

<section class="dois" aria-label="O que entra e o que sai">
<div><h4>O que entra</h4><ul class="entra">{lis(g['entra'])}</ul></div>
<div><h4>O que sai</h4><ul class="saida">{sai}</ul></div>
</section>

<section id="etapas">
<h2>As sete etapas</h2>
<figure><div class="diagram-container" style="min-width:0"><div style="min-width:1280px">{fases_svg}</div></div>
<figcaption>Da ideia à entrega em sete etapas, sempre nesta ordem. A terceira é a única em destaque: é onde você escolhe a opção de design, e tudo o que vem depois sai dela.</figcaption></figure>
<nav class="indice" aria-label="Etapas">{''.join(f'<a href="#{f["id"]}">{i + 1:02d} {e(f["nome"])}</a>' for i, f in enumerate(g['fases']))}</nav>
{''.join(cards)}
</section>

<section id="ciclo">
<h2>{e(t2)}</h2>
<figure><div class="diagram-container"><div style="min-width:900px;max-width:1040px;margin:0 auto">{ciclo_svg}</div></div>
<figcaption>{e(g['ciclo']['legenda'])}</figcaption></figure>
</section>

<section id="pedir">
<h2>Como pedir</h2>
<div class="tab"><table><thead><tr><th>Você diz</th><th>A Forja faz</th></tr></thead><tbody>{ped}</tbody></table></div>
</section>

<section id="terceiros">
<h2>Skills e fontes de terceiros</h2>
<p class="nota">A Forja não instala nem roda código de fora sem o seu ok. Quase tudo abaixo entrou como regra reescrita; o que é cópia leva a licença junto. O commit conferido de cada origem está em <code>references/third-party.json</code>, e <code>third_party_check.py</code> diz qual andou.</p>
<div class="tab"><table class="terc"><thead><tr><th>Origem</th><th>Como é usada</th><th>O que entrou</th><th>Etapas</th><th>Onde na Forja</th></tr></thead><tbody>{terc}</tbody></table></div>
{semv}
</section>

<section id="scripts">
<h2>Os scripts</h2>
<p class="nota">A primeira frase do cabeçalho de cada um. Os que terminam em <code>_check</code> são gates: saem com erro quando acham um defeito, e dizem quantos itens mediram.</p>
<div class="tab"><table><thead><tr><th>Script</th><th>O que faz</th></tr></thead><tbody>{scr}</tbody></table></div>
</section>

<p class="rodape">Gerado por scripts/guide.py a partir de references/guide.json e references/third-party.json. Diagramas no método da skill diagram-design (cathrynlavery/diagram-design, MIT); ícones Tabler (MIT).</p>
</main>
</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=SKILL)
    ap.add_argument("--diagrams")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    g, t = dados(); v = versao()
    saidas = {"guide.html": pagina(g, t, v), "GUIDE.md": markdown(g, t, v)}
    if a.check:
        atras = [n for n, c in saidas.items() if not os.path.exists(os.path.join(a.out, n)) or open(os.path.join(a.out, n), encoding="utf-8").read() != c]
        print("guia em dia" if not atras else "guia atrás dos dados: " + ", ".join(atras) + " · rode python3 scripts/guide.py")
        sys.exit(1 if atras else 0)
    os.makedirs(a.out, exist_ok=True)
    for n, c in saidas.items():
        open(os.path.join(a.out, n), "w", encoding="utf-8").write(c)
    print(f"gravado {os.path.join(a.out, 'guide.html')} e GUIDE.md · Forja v{v[0]} · {len(g['fases'])} etapas · {len(t['origens'])} origens · {len(scripts())} scripts")
    if a.diagrams:
        os.makedirs(a.diagrams, exist_ok=True)
        s1, t1 = svg_fases(g, CLARO); s2, t2 = svg_ciclo(g, CLARO)
        open(os.path.join(a.diagrams, "fases.html"), "w", encoding="utf-8").write(solto(s1, t1, "Steps", 1280))
        open(os.path.join(a.diagrams, "ciclo.html"), "w", encoding="utf-8").write(solto(s2, t2, "Loop", 900))
        print("diagramas soltos em", a.diagrams)


if __name__ == "__main__":
    main()
