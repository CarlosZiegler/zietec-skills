# -*- coding: utf-8 -*-
"""Forja · imagens_check: as superfícies que pedem imagem têm imagem gerada (references/figuras-e-imagens.md §4).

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
  FAIL imagem-local     <img src> com caminho local (./img, build/, file:) que não aparece no canvas
  WARN imagem-sem-alt   <img> sem alt (o slop_check também acusa)
Superfície que não existe no pacote (ex.: escopo só web sem M-Welcome) é ignorada; o resumo diz quantas mediu.

Uso: python3 scripts/imagens_check.py project [outra pasta …] [--preflight state/preflight.json] [--json saida.json]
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


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projects", nargs="+")
    ap.add_argument("--preflight", default="")
    ap.add_argument("--json", default="")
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
    print(f"imagens_check · {medidas} superfícies medidas · Codex: {'ok' if ok else ('falta' if ok is False else 'desconhecido')}")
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
