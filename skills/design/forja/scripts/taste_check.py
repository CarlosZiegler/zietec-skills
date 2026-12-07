# -*- coding: utf-8 -*-
"""Forja · gosto_check: o bloco de gosto (Feels / Rules / Swaps / Avoid) de cada opção de design e do DESIGN.md.

O formato é o do cabeçalho de um canvas da `extract-taste` (ibelick/skills, MIT), para que o que foi medido num
concorrente, o que descreve uma opção e o que vai para o repositório do produto se leiam do mesmo jeito:

    Feels:  denso e técnico; fundo escuro, quase sem cor; motion que mal se nota
    Rules:  - Tinta #ededed / #a1a1a1 / #6e6e6e sobre #0b0b0c; nunca texto branco puro
            - Títulos 500 em 44/46, tracking -0.025em; corpo 15/24 em 400
            - Uma coluna de texto ≈ 45% da largura, à esquerda; seções 3× o espaço interno
    Swaps:  nenhuma
    Avoid:  acento saturado fora de status, sombra em fundo escuro, peso acima de 500

Regra do formato: uma regra só entra se um modelo capaz, ouvindo "faça parecido com isto", erraria sem ela. Por isso
cada regra tem número, cabe numa linha e fala de layout em proporções, nunca em coordenadas.

Lê qualquer arquivo de texto (build/taste.md, build/options.py com o bloco numa string, build/handoff/DESIGN.md).
O nome de cada bloco é o título markdown ou o campo `nome` mais próximo acima dele.

Uso: python3 scripts/taste_check.py build/taste.md --min 5          # antes de mostrar as 5 opções
     python3 scripts/taste_check.py build/handoff/DESIGN.md --min 1 # no handoff
     [--json state/taste.json]
Sai com código 1 se houver FAIL ou se nenhum bloco foi encontrado (0 FAIL sem medir não vale).
"""
import argparse, json, re, sys

CAMPO = re.compile(r"^\s*[\"'#>*\s]*\**(Feels|Rules|Swaps|Avoid)\**\s*:\s*(.*)$", re.I)
TITULO = re.compile(r"^\s*#{1,6}\s+(.+?)\s*$")
NOME = re.compile(r"""["']?nome["']?\s*[=:]\s*["']([^"']+)["']""")
COORD = re.compile(r"\b[xy]\s*=\s*-?\d|\b(?:left|top|right|bottom)\s*:\s*-?\d+(?:\.\d+)?\s*px", re.I)
LIMITE = 130
VAZIO = {"", "-", "—", "...", "…", "tbd", "todo", "a definir", "[a definir]"}


def limpa(s):
    return s.strip().strip("\"',").strip()


def blocos(texto):
    """Devolve [{nome, linha, feels, rules[], swaps, avoid, tem[]}], um por `Feels:` encontrado."""
    linhas = texto.splitlines()
    out, cur, campo, ultimo_nome = [], None, None, ""
    for i, bruta in enumerate(linhas):
        t = TITULO.match(bruta)
        if t:
            ultimo_nome = t.group(1).strip("# ").strip()
        n = NOME.search(bruta)
        if n:
            ultimo_nome = n.group(1)
        m = CAMPO.match(bruta)
        if m:
            k, v = m.group(1).lower(), limpa(m.group(2))
            if k == "feels":
                cur = dict(nome=ultimo_nome or f"bloco {len(out) + 1}", linha=i + 1, feels=v, rules=[], swaps=None, avoid=None, tem=["feels"])
                out.append(cur); campo = "feels"; continue
            if cur is None:
                continue
            cur["tem"].append(k); campo = k
            if k == "rules":
                if v.startswith(("-", "•", "*")):
                    cur["rules"].append(limpa(v.lstrip("-•* ")))
            elif k == "swaps":
                cur["swaps"] = v
            elif k == "avoid":
                cur["avoid"] = v
            continue
        if cur is None or campo is None:
            continue
        s = bruta.strip()
        if not s or t:
            if campo == "avoid" or t:
                campo = None            # o bloco acabou
            continue
        if campo == "rules" and s.lstrip("\"'").startswith(("-", "•", "*")):
            cur["rules"].append(limpa(limpa(s).lstrip("-•* ")))
        elif campo == "rules" and cur["rules"]:
            cur["rules"][-1] += " " + limpa(s)   # regra quebrada em duas linhas: conta como uma só (e estoura o limite)
        elif campo == "avoid" and not CAMPO.match(bruta):
            campo = None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("arquivo")
    ap.add_argument("--min", type=int, default=1, help="número mínimo de blocos (5 para as opções de design)")
    ap.add_argument("--json")
    a = ap.parse_args()
    try:
        bs = blocos(open(a.arquivo, encoding="utf-8").read())
    except OSError as e:
        print(f"gosto_check · {a.arquivo}\nFAIL sem-arquivo          {e}"); sys.exit(1)
    finds, medidos = [], 0
    F = lambda fid, nome, msg: finds.append(("FAIL", fid, nome, msg))
    W = lambda fid, nome, msg: finds.append(("WARN", fid, nome, msg))
    if len(bs) < a.min:
        F("blocos-faltando", a.arquivo, f"{len(bs)} bloco(s) de gosto, esperado pelo menos {a.min}: cada opção de design (e o DESIGN.md) leva o seu Feels / Rules / Swaps / Avoid")
    for b in bs:
        n = b["nome"]
        medidos += 4 + len(b["rules"])
        if b["feels"].lower() in VAZIO:
            F("feels-vazio", n, "Feels sem texto: diga em uma linha como a opção se sente (densidade, cor, motion)")
        elif len(b["feels"]) > LIMITE:
            W("feels-longo", n, f"Feels com {len(b['feels'])} caracteres (limite {LIMITE}): uma linha")
        if not 3 <= len(b["rules"]) <= 6:
            F("regras-contagem", n, f"{len(b['rules'])} regra(s): são de 3 a 6, só as que um modelo capaz erraria sem elas")
        for r in b["rules"]:
            curta = r if len(r) <= 70 else r[:67] + "…"
            if not re.search(r"\d", r):
                F("regra-sem-numero", n, f"“{curta}”: regra sem número não orienta quem constrói (peso, tamanho, hex, ms, proporção)")
            if len(r) > LIMITE:
                F("regra-longa", n, f"“{curta}”: {len(r)} caracteres, limite {LIMITE} (uma linha por regra)")
            if COORD.search(r):
                F("regra-com-coordenada", n, f"“{curta}”: layout se escreve em proporção e relação (“coluna ≈ 45% da largura”), nunca em coordenada; a regra precisa caber numa página que a referência nunca teve")
        if b["swaps"] is None:
            F("swaps-ausente", n, "falta a linha Swaps: diga a fonte aberta que substitui cada fonte paga, ou “nenhuma”")
        if b["avoid"] is None or b["avoid"].lower() in VAZIO:
            F("avoid-vazio", n, "falta o Avoid: o que esta opção nunca faz (é o que impede o desvio na construção)")
    # opções que só mudam de nome
    chave = lambda b: tuple(sorted(re.sub(r"\s+", " ", r.lower()) for r in b["rules"]))
    vistos = {}
    for b in bs:
        k = chave(b)
        if b["rules"] and k in vistos:
            F("opcoes-iguais", b["nome"], f"mesmas regras de “{vistos[k]}”: duas opções com as mesmas regras são uma opção só")
        vistos.setdefault(k, b["nome"])
    if len(bs) >= 3:
        em_todos = set.intersection(*[set(re.sub(r"\s+", " ", r.lower()) for r in b["rules"]) for b in bs]) if all(b["rules"] for b in bs) else set()
        for r in sorted(em_todos):
            W("regra-em-todas", a.arquivo, f"“{r[:70]}” aparece em todos os blocos: é piso da casa, não o que diferencia a opção; tire daqui")

    print(f"gosto_check · {a.arquivo} · {len(bs)} bloco(s)" + (": " + " | ".join(b["nome"][:28] for b in bs) if bs else ""))
    for lvl, fid, nome, msg in sorted(finds, key=lambda x: x[0] != "FAIL"):
        print(f"{lvl:4} {fid:20} {nome[:32]}: {msg}")
    nf = sum(1 for x in finds if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in finds if x[0] == 'WARN')} WARN · itens medidos: {medidos}")
    if a.json:
        json.dump(dict(arquivo=a.arquivo, blocos=len(bs), medidos=medidos, fail=nf,
                       achados=[dict(nivel=x[0], id=x[1], bloco=x[2], msg=x[3]) for x in finds],
                       nomes=[b["nome"] for b in bs]), open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf or not bs else 0)


if __name__ == "__main__":
    main()
