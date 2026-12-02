# -*- coding: utf-8 -*-
# Gabarito · flow_replay: percorre cada flow da spec no protótipo, do início a cada fim, como uma pessoa faria.
# Para cada passo: abre a prancha renderizada, guarda um print, anota erro de console e, para cada "próximo", toca no
# link de protótipo e confere que chegou na prancha certa. Nasceu do harness da Têmpera (reproduzir, instrumentar,
# corrigir, repetir, prevenir): um passo que não pôde rodar fica "não verificado", nunca "ok".
#
# Resultado por passo: ok · falhou (motivos) · nao-verificado (sem prancha, ou transição com "sem_link").
# Resultado por feature (state/provas.json, lido pelo Hub):
#   provada         todos os passos dos flows dela ok e todos os critérios de aceite citados por passos ok
#   parcial         parte ok
#   nao-verificada  nada rodou
# Saída 1 se algum passo falhou. "Não verificado" não reprova, mas entra na entrega com o motivo.
#
# O que este gate NÃO prova: backend, pagamento real, push, permissão do sistema. Isso fica marcado "só no app real".
#
# Uso: python3 scripts/flow_replay.py <produto>/spec --root app/project [painel/project] [--fonts build/fonts]
#        [--out verify/flows] [--provas state/provas.json] [--only FL-03]
import json, os, re, shutil, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gab_spec as G
import _common as C
import preview as P
import overlap_check as O


def main():
    a = sys.argv[1:]
    def take(flag, d=None):
        if flag in a:
            i = a.index(flag); v = a[i + 1]; del a[i:i + 2]; return v
        return d
    out, provas_f, only = take("--out", "verify/flows"), take("--provas", "state/provas.json"), take("--only", ".")
    fonts = take("--fonts", os.environ.get("FORJA_FONTS"))
    roots = []
    if "--root" in a:
        i = a.index("--root"); roots = a[i + 1:]; a = a[:i]
    if not a or not roots:
        print("uso: flow_replay.py <spec> --root <project…> [--fonts …] [--out …] [--provas …] [--only FL-xx]"); sys.exit(2)
    s = G.load(a[0])
    arquivos = {}
    for r in roots:
        for n in os.listdir(r):
            if n.endswith(".dc.html"):
                arquivos[n[:-8]] = os.path.join(r, n)
    opt = {"fonts": fonts, "blobs": None}
    palco = os.path.join(out, "_palco")
    shutil.rmtree(palco, ignore_errors=True); os.makedirs(palco)
    usados = {p.get("arquivo") for fl in s["flows"] for p in fl.get("passos", []) if p.get("arquivo") in arquivos}
    for arq in usados:
        open(os.path.join(palco, arq + ".dc.html"), "w", encoding="utf-8").write(C.html_of(arquivos[arq], opt))

    res = {}
    with P.Browser() as br:
        for fl in s["flows"]:
            fid = fl.get("id")
            if not re.search(only, str(fid)):
                continue
            pas = {p.get("id"): p for p in fl.get("passos", [])}
            pasta = os.path.join(out, str(fid)); os.makedirs(pasta, exist_ok=True)
            for n, (pid, p) in enumerate(pas.items(), 1):
                r = {"status": "ok", "motivos": [], "print": None}
                res["%s/%s" % (fid, pid)] = r
                arq = p.get("arquivo")
                if not arq or arq not in arquivos:
                    r["status"] = "nao-verificado"; r["motivos"].append("sem prancha"); continue
                w, h = O.size_of(open(arquivos[arq], encoding="utf-8").read())
                ctx = br.b.new_context(viewport={"width": w, "height": h}, reduced_motion="reduce")
                pg = ctx.new_page()
                erros_js = []
                pg.on("pageerror", lambda e, L=erros_js: L.append(str(e)[:160]))
                pg.on("console", lambda m, L=erros_js: L.append(m.text[:160]) if m.type == "error" else None)
                url = "file://" + os.path.abspath(os.path.join(palco, arq + ".dc.html"))
                pg.goto(url); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(150)
                shot = os.path.join(pasta, "%02d-%s.png" % (n, pid)); pg.screenshot(path=shot); r["print"] = shot
                if erros_js:
                    r["status"] = "falhou"; r["motivos"] += ["erro de console: " + x for x in erros_js[:3]]
                sl = p.get("sem_link")  # texto: vale para todos os próximos; dict {próximo: motivo}: só para aquele
                for prox in p.get("proximos", []):
                    alvo = pas.get(prox, {}).get("arquivo")
                    motivo = sl.get(prox) if isinstance(sl, dict) else sl
                    if motivo or not alvo:
                        if r["status"] == "ok":
                            r["status"] = "nao-verificado"
                        r["motivos"].append("transição para %s não verificada (%s)" % (prox, motivo or "próximo sem prancha"))
                        continue
                    if pg.url != url:
                        pg.goto(url); pg.wait_for_timeout(80)
                    loc = pg.locator('a[href$="%s.dc.html"]' % alvo).first
                    if loc.count() == 0:
                        r["status"] = "falhou"; r["motivos"].append("sem link para %s (%s)" % (prox, alvo)); continue
                    box = loc.bounding_box()
                    if not box or box["width"] < 24 or box["height"] < 24:
                        r["status"] = "falhou"; r["motivos"].append("alvo para %s invisível ou menor que 24 px" % prox); continue
                    try:
                        loc.click(timeout=3000); pg.wait_for_load_state("load", timeout=3000)
                    except Exception as ex:
                        r["status"] = "falhou"; r["motivos"].append("toque em %s não funcionou: %s" % (prox, str(ex)[:80])); continue
                    if not pg.url.endswith(alvo + ".dc.html"):
                        r["status"] = "falhou"; r["motivos"].append("toque para %s levou a %s" % (prox, os.path.basename(pg.url)))
                ctx.close()

    provas = {}
    for f in s["features"]:
        chaves = ["%s/%s" % (x, p.get("id")) for x in f.get("flows", []) for fl in s["flows"] if fl.get("id") == x for p in fl.get("passos", [])]
        st = [res[k]["status"] for k in chaves if k in res]
        acs_ok = set()
        for fl in s["flows"]:
            if fl.get("id") in f.get("flows", []):
                for p in fl.get("passos", []):
                    if res.get("%s/%s" % (fl.get("id"), p.get("id")), {}).get("status") == "ok":
                        ac = (p.get("ficha") or {}).get("aceite")
                        acs_ok |= set(ac if isinstance(ac, list) else [])
        acs = {x.get("id") for x in f.get("aceite", [])}
        if st and all(x == "ok" for x in st) and acs <= acs_ok:
            status = "provada"
        elif any(x == "ok" for x in st):
            status = "parcial"
        else:
            status = "nao-verificada"
        falta = sorted(acs - acs_ok)
        provas[f.get("id")] = {"status": status, "passos": len(st), "ok": st.count("ok"), "falhou": st.count("falhou"),
                               "nao_verificado": st.count("nao-verificado"), "criterios_sem_prova": falta}
    os.makedirs(os.path.dirname(provas_f) or ".", exist_ok=True)
    json.dump(provas, open(provas_f, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    json.dump(res, open(os.path.join(out, "replay.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    shutil.rmtree(palco, ignore_errors=True)

    cont = {"ok": 0, "falhou": 0, "nao-verificado": 0}
    for k, r in res.items():
        cont[r["status"]] += 1
        if r["status"] != "ok":
            print("%s %s: %s" % ("FALHA" if r["status"] == "falhou" else "NÃO VERIFICADO", k, "; ".join(r["motivos"])))
    for fid, p in provas.items():
        print("feature %s: %s (%d de %d passos ok)" % (fid, p["status"], p["ok"], p["passos"]))
    print("passos: %d ok · %d falharam · %d não verificados · prints em %s" % (cont["ok"], cont["falhou"], cont["nao-verificado"], out))
    sys.exit(1 if cont["falhou"] else 0)


if __name__ == "__main__":
    main()
