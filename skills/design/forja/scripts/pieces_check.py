# -*- coding: utf-8 -*-
"""Forja · pecas_check: as 5 opções de design são mostradas em peças reais, as mesmas nas 5 (references/option-pieces.md).

Escolhe-se uma opção vendo os componentes do produto naquele estilo, não uma paleta. Este gate lê o HTML de cada opção
(sem navegador) e confere:
  peca-faltando            falta uma peça obrigatória (tela, paleta, tipo, acoes, campos, selecao, lista, cartao, navegacao,
                           assinatura; com --web, também web)
  conjunto-diferente       as opções não têm as mesmas peças na mesma ordem (a comparação por peça deixa de ser justa)
  peca-sem-nome            data-piece-name ausente ou fora do formato "Tipo · o que mostra"
  peca-vazia               peça com menos de 3 elementos ou menos de 12 caracteres de texto
  estados-faltando         acoes com menos de 4 estados distintos (data-state), campos com menos de 3, selecao e lista com menos de 2
  sem-controle-real        acoes sem <button>, campos sem <input>/<select>/<textarea>, selecao sem controle, navegacao sem <a> ou <button>
  texto-generico           rótulo de exemplo no lugar do texto do produto ("Button", "Botão", "Label", "Lorem ipsum", "Título"…)
  imagem-de-reserva        <img> sem src ou com src de serviço de imagem de reserva
  motion-sem-reducao       a opção anima e não trata prefers-reduced-motion
  dados-diferentes  (WARN) a mesma peça tem textos diferentes entre opções: a comparação pede os mesmos dados
  peca-extra        (INFO) peça fora do conjunto padrão (tudo bem, se estiver nas 5)

Uso: python3 scripts/pieces_check.py build/options/*.html [--web] [--min 5] [--json state/pieces.json]
Sai com código 1 se houver FAIL ou se nenhuma opção foi lida.
"""
import argparse, json, os, re, sys
from html.parser import HTMLParser

OBRIG = ["tela", "paleta", "tipo", "acoes", "campos", "selecao", "lista", "cartao", "navegacao", "assinatura"]
OPC = ["sheet", "feedback", "aplicacao", "web", "grafico", "vazio"]
MIN_ESTADOS = {"acoes": 4, "campos": 3, "selecao": 2, "lista": 2}
CONTROLE = {"acoes": {"button"}, "campos": {"input", "select", "textarea"}, "selecao": {"button", "input", "select"}, "navegacao": {"a", "button"}}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
GENERICO = re.compile(r"^(button|bot[aã]o|label|r[oó]tulo|t[ií]tulo|title|texto|text|placeholder|lorem ipsum.*|click here|clique aqui|item \d+|card title|heading|subtitle|subt[ií]tulo|primary|secondary|primário|secundário)$", re.I)
RESERVA = re.compile(r"placehold|placekitten|picsum|dummyimage|via\.placeholder|unsplash\.it", re.I)


class Leitor(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pecas, self.pilha, self.atual, self.fora = [], [], None, 0
        self.anima = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.fora += 1
        if self.atual is None and "data-piece" in a:
            self.atual = dict(id=a["data-piece"], nome=a.get("data-piece-name", ""), tags=[], estados=set(), textos=[], imgs=[], prof=len(self.pilha))
            self.pecas.append(self.atual)
        elif self.atual is not None:
            self.atual["tags"].append(tag)
            if a.get("data-state"):
                self.atual["estados"].add(a["data-state"])
            if tag == "img":
                self.atual["imgs"].append(a.get("src") or "")
            for k in ("placeholder", "value", "aria-label"):
                if a.get(k) and tag in ("input", "textarea", "button"):
                    self.atual["textos"].append((tag + "@" + k, a[k].strip()))
        if tag not in VOID:
            self.pilha.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.fora = max(0, self.fora - 1)
        if tag in self.pilha:
            while self.pilha and self.pilha.pop() != tag:
                pass
        if self.atual is not None and len(self.pilha) <= self.atual["prof"]:
            self.atual = None

    def handle_data(self, data):
        t = data.strip()
        if t and self.atual is not None and not self.fora:
            self.atual["textos"].append((self.pilha[-1] if self.pilha else "", t))


def le(path):
    raw = open(path, encoding="utf-8").read()
    L = Leitor(); L.feed(raw)
    anima = bool(re.search(r"@keyframes|animation\s*:|transition\s*:", raw))
    return dict(arquivo=os.path.basename(path), pecas=L.pecas, anima=anima, reduz="prefers-reduced-motion" in raw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivos", nargs="*")
    ap.add_argument("--web", action="store_true", help="o escopo tem web: a peça `web` (a tela em 1440) é obrigatória")
    ap.add_argument("--min", type=int, default=5, help="número mínimo de opções (padrão 5)")
    ap.add_argument("--json")
    a = ap.parse_args()
    ops = [le(f) for f in a.arquivos if os.path.isfile(f)]
    finds, medidos = [], 0
    F = lambda fid, onde, msg: finds.append(("FAIL", fid, onde, msg))
    W = lambda fid, onde, msg: finds.append(("WARN", fid, onde, msg))
    N = lambda fid, onde, msg: finds.append(("INFO", fid, onde, msg))
    obrig = OBRIG + (["web"] if a.web else [])
    if len(ops) < a.min:
        F("opcoes-faltando", "-", f"{len(ops)} opção(ões) lida(s), esperado pelo menos {a.min}")
    for o in ops:
        ids = [p["id"] for p in o["pecas"]]
        for need in obrig:
            medidos += 1
            if need not in ids:
                F("peca-faltando", o["arquivo"], f"sem a peça `{need}` (data-piece=\"{need}\")")
        for p in o["pecas"]:
            onde = f"{o['arquivo']} · {p['id']}"
            medidos += 4
            if not re.match(r"^\S.{1,40}\s·\s\S.{3,}$", p["nome"]):
                F("peca-sem-nome", onde, f"data-piece-name=\"{p['nome'][:40]}\": use \"Tipo · o que mostra\" (ex.: \"Botões · salvar, cancelar e excluir, estado por estado\")")
            txt = " ".join(t for _, t in p["textos"])
            if len(p["tags"]) < 3 or len(txt) < 12:
                F("peca-vazia", onde, f"{len(p['tags'])} elemento(s) e {len(txt)} caracteres: a peça mostra o componente de verdade, com o conteúdo do produto")
            need = MIN_ESTADOS.get(p["id"])
            if need and len(p["estados"]) < need:
                F("estados-faltando", onde, f"{len(p['estados'])} estado(s) ({', '.join(sorted(p['estados'])) or 'nenhum'}), mínimo {need}: ponha os estados lado a lado, cada um com data-state")
            ctl = CONTROLE.get(p["id"])
            if ctl and not ctl & set(p["tags"]):
                F("sem-controle-real", onde, f"sem <{'>, <'.join(sorted(ctl))}>: o controle é de verdade (foco, hover e pressionado funcionam), não um <div> pintado")
            for tag, t in p["textos"]:
                if GENERICO.match(t):
                    F("texto-generico", onde, f"“{t}”: use o rótulo que o produto usa para essa ação ou esse campo (verdade única)")
            for src in p["imgs"]:
                if not src or RESERVA.search(src):
                    F("imagem-de-reserva", onde, f"<img src=\"{src[:40]}\">: imagem gerada, desenhada no padrão de figuras, ou nenhuma")
            if p["id"] not in obrig and p["id"] not in OPC:
                N("peca-extra", onde, "fora do conjunto padrão: mantenha se estiver nas outras opções também")
        medidos += 1
        if o["anima"] and not o["reduz"]:
            F("motion-sem-reducao", o["arquivo"], "há animação ou transição e nenhum @media (prefers-reduced-motion): mostre o estado final parado")
    if len(ops) > 1:
        ref = ops[0]
        ids0 = [p["id"] for p in ref["pecas"]]
        for o in ops[1:]:
            ids = [p["id"] for p in o["pecas"]]
            medidos += 1
            if ids != ids0:
                so0, so1 = [i for i in ids0 if i not in ids], [i for i in ids if i not in ids0]
                det = (f"só em {ref['arquivo']}: {', '.join(so0)}; " if so0 else "") + (f"só em {o['arquivo']}: {', '.join(so1)}; " if so1 else "") or "mesmas peças, ordem diferente"
                F("conjunto-diferente", o["arquivo"], f"{det.rstrip('; ')}: as 5 opções mostram as mesmas peças na mesma ordem")
        # mesmos dados: os textos de cada peça (sem os nomes de fonte e hex, que são da opção)
        limpa = lambda p: sorted({re.sub(r"\s+", " ", t.lower()) for tag, t in p["textos"] if "@" not in tag and not re.search(r"#[0-9a-f]{3,8}\b|\d+/\d+|≈", t.lower())})
        for p0 in ref["pecas"]:
            if p0["id"] in ("paleta", "tipo", "assinatura"):
                continue
            for o in ops[1:]:
                p1 = next((p for p in o["pecas"] if p["id"] == p0["id"]), None)
                if p1 and limpa(p1) != limpa(p0):
                    dif = sorted(set(limpa(p1)) ^ set(limpa(p0)))
                    W("dados-diferentes", f"{o['arquivo']} · {p0['id']}", f"texto diferente de {ref['arquivo']} (“{dif[0][:50]}”…): com dados diferentes compara-se o conteúdo, não o estilo")

    print(f"pecas_check · {len(ops)} opção(ões) · peças por opção: " + (", ".join(str(len(o['pecas'])) for o in ops) or "0") + (" · escopo com web" if a.web else ""))
    ordem = {"FAIL": 0, "WARN": 1, "INFO": 2}
    for lvl, fid, onde, msg in sorted(finds, key=lambda x: (ordem[x[0]], x[1], x[2])):
        print(f"{lvl:4} {fid:19} {onde}: {msg}")
    nf = sum(1 for x in finds if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in finds if x[0] == 'WARN')} WARN · itens medidos: {medidos}")
    if a.json:
        json.dump(dict(opcoes=[dict(arquivo=o["arquivo"], pecas=[p["id"] for p in o["pecas"]]) for o in ops], medidos=medidos, fail=nf,
                       achados=[dict(nivel=x[0], id=x[1], onde=x[2], msg=x[3]) for x in finds]), open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf or not ops else 0)


if __name__ == "__main__":
    main()
