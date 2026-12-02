# -*- coding: utf-8 -*-
# Gabarito · spec_check: a spec do produto está inteira e coerente? Roda antes de desenhar e a cada mudança.
#
# Falha (saída 1) quando:
#   - há id repetido (tela, feature, critério de aceite, flow, passo dentro do flow);
#   - feature sem história, sem critério de aceite completo (dado/quando/então), sem flow ou sem tela (must = erro;
#     should/could = aviso), ou apontando para flow/tela que não existe;
#   - tela sem superfície válida, sem o catálogo de estados marcado (vale / não vale / aberto), ou que não pertence a
#     nenhuma feature (a não ser com "apoio": true);
#   - flow sem início, com passo que aponta para passo inexistente, passo inalcançável, passo não terminal sem próximo,
#     ou passo de onde não se chega a nenhum fim (beco sem saída);
#   - critério de aceite de feature must que nenhum passo prova (ficha.aceite), ou ficha citando critério inexistente.
# Com --root <project> [<project>…] confere também os arquivos: tela.arquivo e passo.arquivo existem como .dc.html, e a
# prancha de cada passo tem link de protótipo para o arquivo de cada próximo passo (aviso; "sem_link": motivo dispensa).
#
# Uso: python3 scripts/spec_check.py <produto>/spec [--root app/project painel/project]
import os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gab_spec as G


def dup(itens, tipo, erros):
    visto = set()
    for i in itens:
        if not i:
            erros.append("%s sem id" % tipo)
        elif i in visto:
            erros.append("%s repetido: %s" % (tipo, i))
        visto.add(i)
    return visto


def checar_flow(fl, telas, erros, avisos):
    fid = fl.get("id", "?")
    passos = {p.get("id"): p for p in fl.get("passos", [])}
    dup([p.get("id") for p in fl.get("passos", [])], "passo em %s" % fid, erros)
    for campo in ("nome", "gatilho", "resultado"):
        if not str(fl.get(campo, "")).strip():
            erros.append("%s: sem %s" % (fid, campo))
    inicio = fl.get("inicio") or (fl["passos"][0]["id"] if fl.get("passos") else None)
    if inicio not in passos:
        erros.append("%s: início inexistente (%s)" % (fid, inicio))
        return
    for pid, p in passos.items():
        if p.get("linha", "principal") not in G.LINHAS:
            erros.append("%s/%s: linha inválida (%s)" % (fid, pid, p.get("linha")))
        if p.get("tela") not in telas:
            erros.append("%s/%s: tela inexistente (%s)" % (fid, pid, p.get("tela")))
        for n in p.get("proximos", []):
            if n not in passos:
                erros.append("%s/%s: próximo inexistente (%s)" % (fid, pid, n))
        if not p.get("terminal") and not p.get("proximos"):
            erros.append("%s/%s: passo sem próximo e sem \"terminal\": true (beco sem saída)" % (fid, pid))
    # alcançável a partir do início
    visto, fila = set(), [inicio]
    while fila:
        x = fila.pop()
        if x in visto or x not in passos:
            continue
        visto.add(x)
        fila += passos[x].get("proximos", [])
    for pid in passos:
        if pid not in visto:
            erros.append("%s/%s: passo inalcançável a partir de %s" % (fid, pid, inicio))
    # de todo passo se chega a um fim
    chega = {pid for pid, p in passos.items() if p.get("terminal")}
    mudou = True
    while mudou:
        mudou = False
        for pid, p in passos.items():
            if pid not in chega and any(n in chega for n in p.get("proximos", [])):
                chega.add(pid); mudou = True
    for pid in passos:
        if pid not in chega:
            erros.append("%s/%s: daqui não se chega a nenhum fim (laço sem saída)" % (fid, pid))
    if not any(p.get("linha") == "ramo" for p in passos.values()):
        avisos.append("%s: nenhum passo na linha \"ramo\" (só o caminho feliz?)" % fid)


def main():
    a = sys.argv[1:]
    roots = []
    if "--root" in a:
        i = a.index("--root"); roots = a[i + 1:]; a = a[:i]
    if not a:
        print(__doc__ or "uso: spec_check.py <spec> [--root project…]"); sys.exit(2)
    s = G.load(a[0])
    erros, avisos = [], []
    if not s["produto"].get("nome"):
        erros.append("produto.json: sem nome")
    superficies = {x.get("id") for x in s["produto"].get("superficies", [])}

    telas = {t.get("id"): t for t in s["telas"]}
    dup([t.get("id") for t in s["telas"]], "tela", erros)
    for tid, t in telas.items():
        if t.get("superficie") not in superficies:
            erros.append("tela %s: superfície inexistente (%s)" % (tid, t.get("superficie")))
        est = t.get("estados") or {}
        for k in G.ESTADOS_TODOS:
            if G.estado_tipo(est.get(k)) is None:
                erros.append("tela %s: estado \"%s\" sem marcação (vale / não vale / aberto)" % (tid, k))
        for k, v in est.items():
            if G.estado_tipo(v) == "aberto":
                avisos.append("tela %s: estado \"%s\" em aberto" % (tid, k))

    flows = {f.get("id"): f for f in s["flows"]}
    dup([f.get("id") for f in s["flows"]], "flow", erros)
    for fl in s["flows"]:
        checar_flow(fl, telas, erros, avisos)

    dup([f.get("id") for f in s["features"]], "feature", erros)
    acs = {}
    for f in s["features"]:
        for ac in f.get("aceite", []):
            if ac.get("id") in acs:
                erros.append("critério de aceite repetido: %s" % ac.get("id"))
            acs[ac.get("id")] = f.get("id")
    provados = set()
    for fl in s["flows"]:
        for p in fl.get("passos", []):
            ac = (p.get("ficha") or {}).get("aceite")
            for x in (ac if isinstance(ac, list) else []):
                if x not in acs:
                    erros.append("%s/%s: ficha cita critério inexistente (%s)" % (fl.get("id"), p.get("id"), x))
                provados.add(x)
    telas_em_feature = set()
    for f in s["features"]:
        fid, must = f.get("id", "?"), f.get("prioridade") == "must"
        diz = erros if must else avisos
        if f.get("prioridade") not in G.PRIORIDADES:
            erros.append("feature %s: prioridade inválida (%s)" % (fid, f.get("prioridade")))
        if not str(f.get("origem", "")).strip():
            avisos.append("feature %s: sem origem (quem pediu, quando)" % fid)
        if not f.get("historias"):
            diz.append("feature %s: sem história" % fid)
        if not f.get("aceite"):
            diz.append("feature %s: sem critério de aceite" % fid)
        for ac in f.get("aceite", []):
            if not all(str(ac.get(k, "")).strip() for k in ("dado", "quando", "entao")):
                erros.append("feature %s: critério %s incompleto (dado / quando / então)" % (fid, ac.get("id")))
            if ac.get("id") not in provados:
                diz.append("feature %s: critério %s não é provado por nenhum passo de flow" % (fid, ac.get("id")))
        if not f.get("flows"):
            diz.append("feature %s: sem flow" % fid)
        for x in f.get("flows", []):
            if x not in flows:
                erros.append("feature %s: flow inexistente (%s)" % (fid, x))
        if not f.get("telas"):
            diz.append("feature %s: sem tela (feature pedida sem tela é falha)" % fid)
        for x in f.get("telas", []):
            if x not in telas:
                erros.append("feature %s: tela inexistente (%s)" % (fid, x))
            telas_em_feature.add(x)
    telas_em_flow = {p.get("tela") for fl in s["flows"] for p in fl.get("passos", [])}
    for tid, t in telas.items():
        if tid not in telas_em_feature and not t.get("apoio"):
            erros.append("tela %s: não pertence a nenhuma feature (marque \"apoio\": true se for de apoio)" % tid)
        if tid not in telas_em_flow and not t.get("apoio"):
            avisos.append("tela %s: não aparece em nenhum flow" % tid)

    if roots:
        arquivos = {}
        for r in roots:
            for n in os.listdir(r):
                if n.endswith(".dc.html"):
                    arquivos[n[:-8]] = os.path.join(r, n)
        for tid, t in telas.items():
            if t.get("arquivo") and t["arquivo"] not in arquivos:
                erros.append("tela %s: arquivo não encontrado (%s.dc.html)" % (tid, t["arquivo"]))
        for fl in s["flows"]:
            pas = {p.get("id"): p for p in fl.get("passos", [])}
            for pid, p in pas.items():
                arq = p.get("arquivo")
                if not arq:
                    avisos.append("%s/%s: passo sem prancha (arquivo)" % (fl.get("id"), pid)); continue
                if arq not in arquivos:
                    erros.append("%s/%s: prancha não encontrada (%s.dc.html)" % (fl.get("id"), pid, arq)); continue
                sl = p.get("sem_link")
                if sl and not isinstance(sl, dict):
                    continue
                raw = open(arquivos[arq], encoding="utf-8").read()
                for n in p.get("proximos", []):
                    if isinstance(sl, dict) and sl.get(n):
                        continue
                    alvo = pas.get(n, {}).get("arquivo")
                    if alvo and not re.search(r'href="(\./)?' + re.escape(alvo) + r'\.dc\.html', raw):
                        avisos.append("%s/%s: sem link de protótipo para %s (%s.dc.html)" % (fl.get("id"), pid, n, alvo))

    c, _ = G.contagens(s)
    print("spec:", ", ".join("%s %d" % (k.replace("_", " "), v) for k, v in c.items()))
    for x in avisos[:60]:
        print("AVISO", x)
    for x in erros[:80]:
        print("FALHA", x)
    print("avisos: %d · falhas: %d" % (len(avisos), len(erros)))
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
