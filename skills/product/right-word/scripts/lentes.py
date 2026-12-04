"""Lentes automáticas: lê o texto de uma feature e devolve as decisões que ela pede.

Detecta os traços (pagamento, offline, lista, ação destrutiva…) e aplica as lentes
de cada um com a decisão padrão e o Verify. Não pergunta: o que for irreversível e
tiver duas opções razoáveis sai em "Em aberto", já com o padrão escolhido.

  python3 scripts/lentes.py "checkout com pix e reembolso"            # plano em markdown
  python3 scripts/lentes.py -a PRD.md --formato adr --titulo "Pagamentos"
  python3 scripts/lentes.py -a flow.md --formato nota                # linhas para a nota de dev do flow
  python3 scripts/lentes.py -a feature.md --formato criterios         # critérios de aceite
  python3 scripts/lentes.py -a novo.md --antes antigo.md             # mudou a decisão: o que entra e o que sai
  python3 scripts/lentes.py "..." --tracos offline --sem texto --formato json

Formatos: plano (padrão), nota, adr, criterios, json.
"""
import argparse, json, os, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from termos import TERMOS, GATILHOS, SEMPRE_FEATURE  # noqa: E402

POR_NOME = {t["term"]: t for t in TERMOS}
# a chave é uma palavra ou um radical; aceita só as flexões comuns (pt e en), não qualquer continuação
SUFIXO = (r"(?:s|es|a|o|as|os|e|ar|er|ir|ado|ada|ados|adas|ando|endo|ao|oes|acao|acoes|cao|coes|"
          r"ia|ias|ing|ed|ion|ions|ive|ation|ations|or|ores)?")


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return " " + "".join(c for c in s if not unicodedata.combining(c)) + " "


def detectar(texto, forcar=(), tirar=()):
    t = norm(texto)
    achados = []
    for g in GATILHOS:
        if g["id"] in tirar:
            continue
        hits = sorted({k for k in g["chaves"]
                       if re.search(r"(?<![a-z0-9])" + re.escape(norm(k).strip()) + SUFIXO + r"(?![a-z0-9])", t)})
        if hits or g["id"] in forcar:
            achados.append((g, hits or ["(forçado)"]))
    return achados


def lentes_de(achados):
    """Lista ordenada e sem repetição: (termo, decisão, [traços])."""
    vistos, out = {}, []
    for g, _ in achados:
        for term, dec in g["lentes"]:
            if term in vistos:
                vistos[term][2].append(g["nome"])
                continue
            item = [term, dec, [g["nome"]]]
            vistos[term] = item
            out.append(item)
    return out


def fmt_plano(titulo, achados, lentes):
    L = [f"# Lentes: {titulo}", ""]
    if not achados:
        L += ["Nenhum traço detectado. Descreva a feature com o que ela faz (paga, lista, exclui, sincroniza…) "
              "ou force com `--tracos`. Traços: " + ", ".join(g["id"] for g in GATILHOS) + ".", ""]
        return "\n".join(L)
    L += ["**Traços:** " + "; ".join(f"{g['nome']} ({', '.join(h)})" for g, h in achados), ""]
    L += ["## Sempre", ""]
    for term, dec in SEMPRE_FEATURE:
        L.append(f"- **{term}**: {dec}")
    L.append("")
    for g, _ in achados:
        L += [f"## {g['nome']}", ""]
        for term, dec in g["lentes"]:
            t = POR_NOME[term]
            L.append(f"- **{term}**: {dec}")
            L.append(f"  - Verify: {t['verify']}")
        L.append("")
    abertos = [g for g, _ in achados if g.get("aberto")]
    if abertos:
        L += ["## Em aberto (padrão já escolhido)", ""] + [f"- {g['aberto']}" for g in abertos] + [""]
    L += ["## Ao mudar esta feature", "",
          "- Rode de novo com `--antes <versão anterior>` e aplique as lentes que entram; revise as que saem.",
          "- Invariantes e leis continuam valendo? Rode os testes de propriedade e os golden tests.",
          "- Mudou uma decisão? Atualize o ADR (decisão, porquê, data) e a nota do flow.", ""]
    return "\n".join(L)


def fmt_nota(lentes):
    out = []
    for term, dec, _ in lentes:
        out.append(f"{term}: {dec} Verify: {POR_NOME[term]['verify']}")
    return "\n".join(out)


def fmt_adr(titulo, achados, lentes, num):
    tr = ", ".join(g["nome"].lower() for g, _ in achados) or "nenhum traço detectado"
    L = [f"## ADR-{num}: {titulo}", "",
         f"**Contexto.** A feature envolve: {tr}.", "",
         "**Decisão.**", ""]
    L += [f"- {term}: {dec}" for term, dec, _ in lentes]
    abertos = [g["aberto"] for g, _ in achados if g.get("aberto")]
    if abertos:
        L += ["", "**Em aberto (padrão adotado).**", ""] + [f"- {a}" for a in abertos]
    L += ["", "**Consequências.**", "",
          "- (+) " + ", ".join(term for term, _, _ in lentes) + " ficam garantidos por teste.",
          "- (−) [completar: custo de cada decisão, ex.: tabela de chaves de idempotência, fila local]", "",
          "**Verificação.**", ""]
    L += [f"- {term}: {POR_NOME[term]['verify']}" for term, _, _ in lentes]
    return "\n".join(L) + "\n"


def fmt_criterios(lentes):
    return "\n".join(f"- [ ] **{term}**: {POR_NOME[term]['verify']}" for term, _, _ in lentes)


def ler(arg_texto, arquivo):
    if arquivo:
        return open(arquivo, encoding="utf-8").read()
    return arg_texto or ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("texto", nargs="?", help="descrição da feature")
    ap.add_argument("-a", "--arquivo", help="ler a feature de um arquivo (PRD, flow, ticket)")
    ap.add_argument("--antes", help="versão anterior da feature, para ver o que muda")
    ap.add_argument("--formato", default="plano", choices=["plano", "nota", "adr", "criterios", "json"])
    ap.add_argument("--titulo", default=None)
    ap.add_argument("--adr", default="XX", help="número do ADR")
    ap.add_argument("--tracos", default="", help="forçar traços (ids separados por vírgula)")
    ap.add_argument("--sem", default="", help="ignorar traços (ids separados por vírgula)")
    a = ap.parse_args()

    texto = ler(a.texto, a.arquivo)
    if not texto.strip() and not a.tracos:
        ap.error("passe o texto da feature, -a arquivo ou --tracos")
    forcar = [x.strip() for x in a.tracos.split(",") if x.strip()]
    tirar = [x.strip() for x in a.sem.split(",") if x.strip()]
    ids = {g["id"] for g in GATILHOS}
    for x in forcar + tirar:
        if x not in ids:
            ap.error(f"traço desconhecido: {x}. Traços: {', '.join(sorted(ids))}")
    if a.titulo:
        titulo = a.titulo
    elif a.arquivo:
        titulo = os.path.splitext(os.path.basename(a.arquivo))[0]
    else:
        primeira = re.split(r"(?<=[.;!?])\s", texto.strip())[0].rstrip(".;")
        titulo = primeira if len(primeira) <= 70 else primeira[:70].rsplit(" ", 1)[0] + "…"
    achados = detectar(texto, forcar, tirar)
    lentes = lentes_de(achados)

    if a.antes:
        antes = detectar(open(a.antes, encoding="utf-8").read(), (), tirar)
        ia, ib = {g["id"] for g, _ in antes}, {g["id"] for g, _ in achados}
        la = {t for t, _, _ in lentes_de(antes)}
        lb = {t for t, _, _ in lentes}
        print(f"# Mudança: {titulo}\n")
        print("Traços novos: " + (", ".join(sorted(ib - ia)) or "nenhum"))
        print("Traços que saíram: " + (", ".join(sorted(ia - ib)) or "nenhum") + "\n")
        for term, dec, tr in lentes:
            if term in lb - la:
                print(f"- APLICAR **{term}**: {dec} Verify: {POR_NOME[term]['verify']}")
        for term in sorted(la - lb):
            print(f"- REVISAR **{term}**: a feature não pede mais esta lente; confirme antes de remover o teste ou a garantia.")
        if lb == la:
            print("As lentes não mudam. Confirme que os Verify continuam passando.")
        return

    if a.formato == "json":
        print(json.dumps({"titulo": titulo,
                          "tracos": [{"id": g["id"], "nome": g["nome"], "evidencia": h} for g, h in achados],
                          "sempre": [{"term": t, "decisao": d} for t, d in SEMPRE_FEATURE],
                          "lentes": [{"term": t, "decisao": d, "tracos": tr, "verify": POR_NOME[t]["verify"],
                                      "ask": POR_NOME[t]["ask"]} for t, d, tr in lentes],
                          "aberto": [g["aberto"] for g, _ in achados if g.get("aberto")]},
                         ensure_ascii=False, indent=1))
    elif a.formato == "nota":
        print(fmt_nota(lentes))
    elif a.formato == "adr":
        print(fmt_adr(titulo, achados, lentes, a.adr))
    elif a.formato == "criterios":
        print(fmt_criterios(lentes))
    else:
        print(fmt_plano(titulo, achados, lentes))


if __name__ == "__main__":
    main()
