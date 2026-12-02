# -*- coding: utf-8 -*-
# Gabarito · budget: orçamento de conteúdo. Mostra ANTES → DEPOIS de uma mudança e reprova qualquer coisa que some sem
# aprovação. Substitui o status "equivalente" da paridade antiga: aqui cada tela, estado, critério, flow e passo tem id,
# e um id que deixa de existir precisa de uma linha em aprovacoes.json com o motivo e quem aprovou.
#
# Roda duas vezes por mudança:
#   1. ANTES de construir, com a spec proposta: a tabela vai para o usuário aprovar (--so-tabela não reprova);
#   2. DEPOIS de construir, como gate: saída 1 se houver remoção sem aprovação.
#
# aprovacoes.json: [{"item": "passo:FL-03/P4", "motivo": "…", "aprovado_por": "Carlos", "data": "2026-12-02"}]
#   itens: feature:<id> · tela:<id> · estado:<tela>/<estado> · aceite:<id> · flow:<id> · passo:<flow>/<passo> ·
#          pagina:<canvas>/<página> (queda de pranchas numa página do canvas)
#
# Uso: python3 scripts/budget.py --antes <spec antiga> --depois <spec nova> [--aprovacoes mudancas/<id>/aprovacoes.json]
#        [--canvas-antes <project…>] [--canvas-depois <project…>] [--so-tabela] [--json state/orcamento.json]
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gab_spec as G


def take(a, flag, many=False):
    if flag not in a:
        return [] if many else None
    i = a.index(flag); j = i + 1
    if many:
        while j < len(a) and not a[j].startswith("--"):
            j += 1
        v = a[i + 1:j]; del a[i:j]; return v
    v = a[i + 1]; del a[i:i + 2]; return v


def paginas(dirs):
    """{"<canvas>/<página>": nº de pranchas} a partir dos canvas.json."""
    out = {}
    for d in dirs:
        cj = os.path.join(d, "canvas.json")
        if not os.path.exists(cj):
            continue
        c = json.load(open(cj, encoding="utf-8"))
        nome = {p["id"]: p.get("name", p["id"]) for p in c.get("pages", [])}
        canvas = c.get("title") or os.path.basename(os.path.dirname(os.path.abspath(d)))
        for b in c.get("boards", {}).values():
            k = "%s/%s" % (canvas, nome.get(b.get("page"), b.get("page")))
            out[k] = out.get(k, 0) + 1
    return out


def main():
    a = sys.argv[1:]
    so_tabela = "--so-tabela" in a
    if so_tabela:
        a.remove("--so-tabela")
    antes, depois = take(a, "--antes"), take(a, "--depois")
    apr_file, out = take(a, "--aprovacoes"), take(a, "--json")
    ca, cd = take(a, "--canvas-antes", True), take(a, "--canvas-depois", True)
    if not antes or not depois:
        print("uso: budget.py --antes <spec> --depois <spec> [--aprovacoes arq] [--canvas-antes …] [--canvas-depois …]")
        sys.exit(2)
    A, ids_a = G.contagens(G.load(antes))
    D, ids_d = G.contagens(G.load(depois))
    aprov = {}
    if apr_file and os.path.exists(apr_file):
        for x in json.load(open(apr_file, encoding="utf-8")):
            if str(x.get("motivo", "")).strip() and str(x.get("aprovado_por", "")).strip():
                aprov[x.get("item")] = x

    print("%-22s %7s %7s %7s" % ("Orçamento de conteúdo", "antes", "depois", "dif"))
    for k in A:
        dif = D[k] - A[k]
        print("%-22s %7d %7d %+7d%s" % (k.replace("_", " "), A[k], D[k], dif, "  ← caiu" if dif < 0 else ""))

    removidos = sorted(ids_a - ids_d)
    novos = sorted(ids_d - ids_a)
    # um flow/tela/feature aprovado para sair cobre os filhos (passos do flow, estados da tela, critérios não)
    def coberto(item):
        if item in aprov:
            return True
        tipo, _, resto = item.partition(":")
        if tipo == "passo":
            return "flow:" + resto.split("/")[0] in aprov
        if tipo == "estado":
            return "tela:" + resto.split("/")[0] in aprov
        return False
    sem = [r for r in removidos if not coberto(r)]

    quedas = []
    if ca or cd:
        pa, pd = paginas(ca), paginas(cd)
        print("\n%-58s %6s %6s" % ("Pranchas por página do canvas", "antes", "depois"))
        for k in sorted(set(pa) | set(pd)):
            x, y = pa.get(k, 0), pd.get(k, 0)
            print("%-58s %6d %6d%s" % (k[:58], x, y, "  ← caiu" if y < x else ""))
            if y < x and "pagina:" + k not in aprov:
                quedas.append("pagina:%s (%d → %d)" % (k, x, y))

    print("\nentram: %d · saem: %d (aprovados: %d, sem aprovação: %d)" % (len(novos), len(removidos), len(removidos) - len(sem), len(sem)))
    for r in sem[:60]:
        print("%s %s saiu sem aprovação" % ("PEDE OK" if so_tabela else "FALHA", r))
    for q in quedas[:40]:
        print("%s %s sem aprovação" % ("PEDE OK" if so_tabela else "FALHA", q))
    if out:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        json.dump({"antes": A, "depois": D, "entram": novos, "saem": removidos, "sem_aprovacao": sem, "quedas_de_pagina": quedas},
                  open(out, "w"), ensure_ascii=False, indent=1)
    if so_tabela:
        sys.exit(0)
    sys.exit(1 if (sem or quedas) else 0)


if __name__ == "__main__":
    main()
