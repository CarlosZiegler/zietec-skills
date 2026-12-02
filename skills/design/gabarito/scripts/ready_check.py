# -*- coding: utf-8 -*-
# Gabarito · ready_check: o pacote está pronto para um agente implementar sem perguntar nada?
#
# Falha (saída 1) quando:
#   - algum passo de flow tem campo da ficha do desenvolvedor em branco. Os 12 campos: acao, dados, estados, limites,
#     arquivos, erros, concorrencia, performance, acessibilidade, evento, privacidade, aceite. Cada um aceita texto,
#     {"na": "motivo"} (não se aplica) ou {"padrao": "<id>", "difere": "…"} (aponta para um padrão transversal);
#   - há marcador de pendência ([A DEFINIR], [TBD], TODO, ???) em feature must ou nos flows dela;
#   - há pergunta "aberta", ou "bloqueio" sem dono;
#   - a tela do passo marca "carregando" como estado que vale e a ficha não diz como carrega (skeleton e amostra).
# Avisa quando a ficha de um passo de erro (linha "ramo") não descreve a saída em "erros".
#
# Uso: python3 scripts/ready_check.py <produto>/spec [--json state/ready.json]
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gab_spec as G


def main():
    a = sys.argv[1:]
    out = None
    if "--json" in a:
        i = a.index("--json"); out = a[i + 1]; del a[i:i + 2]
    if not a:
        print("uso: ready_check.py <spec> [--json arquivo]"); sys.exit(2)
    s = G.load(a[0])
    erros, avisos = [], []
    telas = {t.get("id"): t for t in s["telas"]}
    flows = {f.get("id"): f for f in s["flows"]}
    flows_must = set()
    for f in s["features"]:
        if f.get("prioridade") == "must":
            flows_must |= set(f.get("flows", []))
            m = G.PLACEHOLDER.search(G.texto({k: v for k, v in f.items() if k != "id"}))
            if m:
                erros.append("feature %s: pendência no texto (%s)" % (f.get("id"), m.group(0)))

    passos = fichas_ok = 0
    for fid, fl in flows.items():
        for p in fl.get("passos", []):
            passos += 1
            onde = "%s/%s" % (fid, p.get("id"))
            ficha = p.get("ficha") or {}
            falta = []
            for campo in G.FICHA:
                ok, motivo = G.campo_ok(ficha.get(campo), s["padroes"])
                if not ok:
                    falta.append("%s (%s)" % (campo, motivo))
            if falta:
                erros.append("%s: ficha incompleta: %s" % (onde, ", ".join(falta)))
            else:
                fichas_ok += 1
            if fid in flows_must:
                m = G.PLACEHOLDER.search(G.texto(p))
                if m:
                    erros.append("%s: pendência no passo (%s)" % (onde, m.group(0)))
            t = telas.get(p.get("tela"), {})
            carrega = G.estado_tipo((t.get("estados") or {}).get("carregando")) == "vale"
            est = G.texto(ficha.get("estados")).lower()
            if carrega and isinstance(ficha.get("estados"), str) and "skeleton" not in est and "carregando" not in est:
                erros.append("%s: a tela %s carrega dados e a ficha não diz como (skeleton e amostra)" % (onde, t.get("id")))
            if p.get("linha") == "ramo" and isinstance(ficha.get("erros"), dict) and "na" in ficha["erros"]:
                avisos.append("%s: passo de ramo com \"erros\" marcado como não se aplica" % onde)

    for q in s["perguntas"]:
        st = q.get("status")
        if st == "aberta":
            erros.append("pergunta %s em aberto: %s" % (q.get("id"), str(q.get("texto", ""))[:80]))
        elif st == "bloqueio" and not str(q.get("dono", "")).strip():
            erros.append("pergunta %s é bloqueio e não tem dono" % q.get("id"))
        elif st == "bloqueio":
            avisos.append("bloqueio %s com %s: %s" % (q.get("id"), q.get("dono"), str(q.get("texto", ""))[:80]))
        elif st != "resolvida":
            erros.append("pergunta %s com status inválido (%s)" % (q.get("id"), st))

    pronto = not erros
    print("fichas completas: %d de %d passos" % (fichas_ok, passos))
    for x in avisos[:40]:
        print("AVISO", x)
    for x in erros[:80]:
        print("FALHA", x)
    print("pronto para o agente:", "SIM" if pronto else "NÃO", "· falhas: %d · avisos: %d" % (len(erros), len(avisos)))
    if out:
        os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
        json.dump({"pronto": pronto, "passos": passos, "fichas_completas": fichas_ok, "falhas": erros, "avisos": avisos},
                  open(out, "w"), ensure_ascii=False, indent=1)
    sys.exit(0 if pronto else 1)


if __name__ == "__main__":
    main()
