# -*- coding: utf-8 -*-
# Gabarito · doctor: primeiro comando de todo run. Responde três perguntas antes de qualquer trabalho:
#   1. Qual versão da skill está rodando, e é a mesma da cópia salva na conta?
#   2. O ambiente tem o que os gates precisam (Playwright, Node, os scripts)?
#   3. O build do produto está aqui (spec, state, mudanças abertas), ou a sessão começou sem ele?
# Sem build de um produto que já existe, o run entra em MODO DEGRADADO: só ajuste pontual nos arquivos publicados,
# dito ao usuário na primeira linha. Nunca reconstruir o pacote em silêncio.
#
# Uso: python3 scripts/doctor.py [--produto <pasta do produto>] [--conta <SKILL.md que a sessão carregou>]
import json, os, re, shutil, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.join(os.path.dirname(AQUI), "SKILL.md")
SCRIPTS = ["gab_spec.py", "spec_check.py", "ready_check.py", "budget.py", "hub.py", "hub_check.py", "flow_replay.py",
           "drift_check.py", "fetch_ui_sdk.py", "preview.py", "_common.py", "overlap_check.py", "bars_check.py",
           "trunc_check.py", "slop_check.py", "holes_check.py", "i18n_check.py", "check_links.py", "prints.py",
           "deck_check.py", "contrast.py", "checklogic.js", "check_claims.py"]


def versao(path):
    if not path or not os.path.exists(path):
        return None
    m = re.search(r"Versão\s+(\d+\.\d+(?:\.\d+)?(?:-[\w.]+)?)", open(path, encoding="utf-8").read())
    return m.group(1) if m else None


def main():
    a = sys.argv[1:]
    def take(flag):
        if flag in a:
            i = a.index(flag); v = a[i + 1]; del a[i:i + 2]; return v
        return None
    produto, conta = take("--produto"), take("--conta")
    problemas, avisos = [], []
    v = versao(SKILL)
    print("Gabarito", v or "(versão não encontrada no SKILL.md)")
    if conta:
        vc = versao(conta)
        if vc != v:
            avisos.append("a skill carregada pela sessão é %s e a do repositório é %s: use a do repositório e avise o usuário para atualizar a da conta" % (vc or "sem versão", v))
        else:
            print("skill da conta: mesma versão")
    falta = [s for s in SCRIPTS if not os.path.exists(os.path.join(AQUI, s))]
    if falta:
        problemas.append("scripts ausentes: " + ", ".join(falta))
    try:
        import playwright  # noqa: F401
        print("playwright: ok")
    except Exception:
        problemas.append("playwright ausente (pip install playwright && playwright install chromium): os gates de prancha e o flow_replay não rodam")
    print("node:", shutil.which("node") or "ausente")
    if not shutil.which("node"):
        problemas.append("node ausente: preview com estado e checklogic não rodam")
    try:
        ramo = subprocess.run(["git", "-C", AQUI, "rev-parse", "--abbrev-ref", "HEAD"], capture_output=True, text=True).stdout.strip()
        if ramo:
            print("repositório da skill no ramo:", ramo)
    except Exception:
        pass

    if produto:
        spec, state, mud = (os.path.join(produto, x) for x in ("spec", "state", "mudancas"))
        if not os.path.exists(os.path.join(spec, "produto.json")):
            problemas.append("MODO DEGRADADO: não há spec em %s. Se o produto já foi publicado, recupere o build do repositório dos produtos antes de mudar qualquer coisa; sem ele, só ajuste pontual nos arquivos publicados." % spec)
        else:
            p = json.load(open(os.path.join(spec, "produto.json"), encoding="utf-8"))
            print("produto:", p.get("nome"), "· release", p.get("release", "?"))
            man = os.path.join(state, "manifest.json")
            if os.path.exists(man):
                m = json.load(open(man, encoding="utf-8"))
                print("rodada atual:", m.get("rodada", {}).get("id"), m.get("rodada", {}).get("data"), "· itens no Hub:", len(m.get("itens", [])))
            else:
                avisos.append("sem state/manifest.json: o Hub ainda não foi gerado")
            abertas = []
            if os.path.isdir(mud):
                abertas = [d for d in sorted(os.listdir(mud)) if d != "arquivo" and os.path.isdir(os.path.join(mud, d))]
            print("mudanças abertas:", ", ".join(abertas) or "nenhuma")
            if len(abertas) > 1:
                avisos.append("mais de uma mudança aberta: feche ou junte numa rodada antes de abrir outra")
    for x in avisos:
        print("AVISO", x)
    for x in problemas:
        print("PROBLEMA", x)
    print("pode seguir:", "NÃO" if problemas else "SIM")
    sys.exit(1 if problemas else 0)


if __name__ == "__main__":
    main()
