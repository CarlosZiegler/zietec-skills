# -*- coding: utf-8 -*-
"""Forja · imagens_check: as superfícies que pedem imagem têm imagem gerada (references/figures-and-images.md §4).

Nasceu no Heimo (v2.15.2): 0 imagens no pacote, figuras grandes desenhadas em CSS com cara de clipart.

Para cada superfície obrigatória, procura um <img> com src "/_blob/<id>" (asset publicado) no arquivo:
  landing     Main.dc.html, D-Landing*.dc.html   (o idioma-base basta; os outros usam as mesmas imagens)
  boas-vindas M-Welcome*, M-Onboard*, D-Onboard*
  vazio       E-*vazio*
  pitch       Pitch-01.dc.html (capa)
  lancamento  L-01 … L-06
Achados:
  FAIL sem-imagem       superfície sem imagem quando o Codex estava ok (state/preflight.json: codex ou codex_local ok)
  WARN sem-imagem       o mesmo quando o Codex faltou ou foi pulado (a entrega lista o que ficou para gerar)
  FAIL codex-sem-escolha Codex faltou e o pré-voo não tem a escolha do usuário (v2.16)
  FAIL figura-desenhada  corpo ou pessoa desenhados em SVG em qualquer prancha (WARN sem Codex)
  FAIL anatomia-*        figura anatômica sem o grupo destacado ou sem pontos medidos (--figures)
  FAIL imagem-local     <img src> com caminho local (./img, build/, file:) que não aparece no canvas
  WARN imagem-sem-alt   <img> sem alt (o slop_check também acusa)
Superfície que não existe no pacote (ex.: escopo só web sem M-Welcome) é ignorada; o resumo diz quantas mediu.

Uso: python3 scripts/images_check.py project [outra pasta …] [--preflight state/preflight.json] [--json saida.json]
Pacote em vários canvases: o inventário de figuras (--figures) é do pacote inteiro, então passe as pastas project de
TODOS os canvases juntas (app/project plataforma/project …). Com uma pasta só, as figuras dos outros canvases saem
num achado único, figura-de-outro-canvas, que diz isso (v2.17; antes era um FAIL por prancha).
"""
import argparse, glob, json, os, re, sys

SUPERFICIES = {
    "landing": [r"^Main\.dc\.html$", r"^D-Landing\.dc\.html$"],
    "boas-vindas": [r"^M-Welcome\.dc\.html$", r"^M-Onboard\.dc\.html$", r"^D-Onboard\.dc\.html$"],
    "vazio": [r"^E-.*vazio.*\.dc\.html$"],
    "pitch": [r"^Pitch-01\.dc\.html$"],
    "lancamento": [r"^L-0[1-6]\.dc\.html$"],
}


def codex_ok(path):
    if not path or not os.path.exists(path):
        return None
    d = json.load(open(path))
    ag = d.get("agente", {})
    if any(str(ag.get(k, "")).startswith("ok") for k in ("codex", "codex_remoto")):
        return True
    if any(i.get("chave") == "codex_local" and i.get("ok") for i in d.get("local", [])):
        return True
    return False


def escolha_do_usuario(path):
    """Sem Codex, o pré-voo registra o que o usuário escolheu (`--agent codex_escolha=chatgpt-chrome|pular|outro:<qual>`)."""
    if not path or not os.path.exists(path):
        return ""
    return str(json.load(open(path)).get("agente", {}).get("codex_escolha", ""))


# figura de corpo desenhada à mão em SVG (o "boneco"): viewBox alto, grande, com traço. A moldura de enquadramento da
# câmera é interface e fica de fora com data-figure="guia-de-camera".
def bonecos(src):
    out = []
    for m in re.finditer(r"<svg\b([^>]*)>(.*?)</svg>", src, flags=re.S | re.I):
        at, corpo = m.group(1), m.group(2)
        if 'data-figure="guia-de-camera"' in at or "data-figure='guia-de-camera'" in at:
            continue
        vb = re.search(r'viewBox="\s*[-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', at)
        if not vb:
            continue
        w, h = float(vb.group(1)), float(vb.group(2))
        if w >= 60 and h >= 150 and h / w >= 1.8 and len(re.findall(r"<(path|ellipse|circle)\b", corpo)) >= 2:
            out.append(f"svg {int(w)}×{int(h)}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projects", nargs="+")
    ap.add_argument("--preflight", default="")
    ap.add_argument("--json", default="")
    ap.add_argument("--figures", default="", help="state/figures.json: toda superfície com pessoa, corpo ou objeto central e a imagem dela")
    a = ap.parse_args()
    ok = codex_ok(a.preflight)
    files = {}
    for p in a.projects:
        for f in glob.glob(os.path.join(p, "*.dc.html")):
            files[os.path.basename(f)] = f
    finds, medidas = [], 0
    for sup, pats in SUPERFICIES.items():
        alvo = sorted(n for n in files if any(re.search(x, n) for x in pats))
        for n in alvo:
            medidas += 1
            src = open(files[n], encoding="utf-8").read()
            if "data-index-page" in src:   # índice do canvas: não é landing nem superfície de imagem
                medidas -= 1
                continue
            imgs = re.findall(r"<img\b[^>]*>", src, flags=re.I)
            blobs = [i for i in imgs if re.search(r'src="/_blob/[0-9A-Za-z_-]+"', i)]
            for i in imgs:
                if re.search(r'src="(\./|img/|build/|file:|/home/|/tmp/)', i):
                    finds.append(("FAIL", "imagem-local", n, i[:90]))
                if "alt=" not in i.lower():
                    finds.append(("WARN", "imagem-sem-alt", n, i[:90]))
            if not blobs:
                lvl = "FAIL" if ok else "WARN"
                why = "o Codex estava ok no pré-voo" if ok else ("Codex faltou ou foi pulado" if ok is False else "sem state/preflight.json")
                finds.append((lvl, "sem-imagem", n, f"{sup}: nenhum <img src=\"/_blob/…\"> ({why})"))
    # Codex faltando sem a escolha do usuário registrada: o corte foi do agente, não dele
    if ok is False and not escolha_do_usuario(a.preflight):
        finds.append(("FAIL", "codex-sem-escolha", "state/preflight.json",
                      "Codex faltou e não há `codex_escolha` do usuário: tente a rota da nuvem (preflight: codex_nuvem) e pergunte antes de trocar de rota"))
    # boneco em SVG em qualquer prancha
    nb = 0
    for n, path in sorted(files.items()):
        b = bonecos(open(path, encoding="utf-8").read())
        if b:
            nb += 1
            finds.append(("FAIL" if ok else "WARN", "figura-desenhada", n,
                          f"{len(b)} figura(s) de corpo em SVG ({b[0]}): use imagem gerada; moldura de câmera leva data-figure=\"guia-de-camera\""))
    # inventário de figuras: cada uma com imagem; anatomia com o grupo destacado e os pontos medidos
    nfig = 0
    if a.figures and os.path.exists(a.figures):
        base = os.path.dirname(os.path.dirname(os.path.abspath(a.figures)))
        figs = json.load(open(a.figures, encoding="utf-8")).get("figuras", [])
        fora = [(g.get("id", "?"), pr) for g in figs for pr in g.get("pranchas", []) if pr + ".dc.html" not in files]
        todas = sum(len(g.get("pranchas", [])) for g in figs)
        # muitas pranchas do inventário fora das pastas passadas = o inventário é do pacote e veio um canvas só
        outro_canvas = len(fora) > 5 and len(fora) * 4 > todas
        if outro_canvas:
            finds.append(("FAIL", "figura-de-outro-canvas", a.figures,
                          f"{len(fora)} de {todas} pranchas do inventário não estão nas pastas passadas (ex.: {', '.join(p for _, p in fora[:3])}): "
                          "o inventário é do pacote inteiro; passe as pastas project de todos os canvases juntas"))
        for g in figs:
            nfig += 1
            gid = g.get("id", "?")
            for pr in g.get("pranchas", []):
                src = open(files[pr + ".dc.html"], encoding="utf-8").read() if pr + ".dc.html" in files else None
                if src is None:
                    if not outro_canvas:
                        finds.append(("FAIL", "figura-sem-prancha", pr, f"{gid}: prancha não existe"))
                elif not re.search(r'<img\b[^>]*src="/_blob/', src):
                    finds.append(("FAIL", "figura-sem-imagem", pr, f"{gid} ({g.get('tipo')}): sem imagem gerada"))
                elif g.get("tipo") == "anatomia" and "data-highlight" not in src:
                    finds.append(("FAIL", "anatomia-sem-destaque", pr, f"{gid}: o grupo muscular trabalhado precisa aparecer destacado sobre o corpo (data-highlight)"))
            if g.get("tipo") == "anatomia" and not os.path.exists(os.path.join(base, g.get("pontos", "build/images/points.json"))):
                finds.append(("FAIL", "anatomia-sem-pontos", gid, "falta o arquivo de pontos medidos sobre a imagem"))
            if not g.get("olhada"):
                finds.append(("FAIL", "figura-nao-olhada", gid, "abra a imagem e julgue (anatomia, mãos, rosto, cara de app premium) antes de usar: `olhada` com o veredito"))
    elif a.figures:
        finds.append(("FAIL", "sem-inventario-de-figuras", a.figures, "liste as superfícies com pessoa, corpo ou objeto central"))
    print(f"imagens_check · {medidas} superfícies medidas · {len(files)} pranchas varridas ({nb} com figura em SVG) · {nfig} figuras no inventário · Codex: {'ok' if ok else ('falta' if ok is False else 'desconhecido')}")
    for lvl, fid, n, ex in sorted(finds, key=lambda x: (x[0] != "FAIL", x[1], x[2])):
        print(f"{lvl:4} {fid:15} {n}: {ex}")
    nf = sum(1 for x in finds if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in finds if x[0] == 'WARN')} WARN")
    if medidas == 0:
        print("AVISO: nenhuma superfície medida (vacuamente verdadeiro): confira as pastas")
    if a.json:
        json.dump([dict(nivel=l, id=i, arquivo=n, exemplo=e) for l, i, n, e in finds], open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
