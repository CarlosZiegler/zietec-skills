# -*- coding: utf-8 -*-
"""Forja · preflight: o que esta máquina tem para rodar a Forja, antes de começar (SKILL.md §0.0).

Checa o que dá para checar por script, na máquina onde o build roda: Python e Playwright, um Chromium que abre,
Node, git, Pillow, a rede para Google Fonts e GitHub, o Codex CLI local, o que a `extract-taste` e o filme do
produto precisam (Node 18+ com Chromium; ffmpeg com libx264) e, como aviso, se as origens de terceiros andaram
desde a última conferência (`third_party_check.py`; --no-third-party pula). Grava state/preflight.json com o
resultado, o que cada falta afeta e a alternativa. O que só o agente vê (ferramenta de artifacts e seus tipos,
Chrome do usuário com o Mobbin logado, MCP do Appllama, computador ligado com o Codex, subagentes) ele acrescenta
no mesmo arquivo com --agent (ver SKILL.md §0.0).

Uso: python3 scripts/preflight.py [--out state/preflight.json]
     python3 scripts/preflight.py --out state/preflight.json --agent mobbin=ok appllama=falta codex_remoto=ok …
Sai com código 1 se faltar algo ESSENCIAL (sem isso o pacote não sai); o resto vira pergunta ou alternativa.
"""
import argparse, importlib.util, json, os, shutil, subprocess, sys, urllib.request

ESSENCIAL, OPCIONAL, AVISO = "essencial", "opcional", "aviso"   # aviso: informa quem mantém a skill; nunca vira pergunta ao usuário


def sh(cmd, t=20):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=t)
        return r.returncode == 0, (r.stdout or r.stderr).strip().splitlines()[:1]
    except Exception as e:
        return False, [str(e)]


def net(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (forja preflight)"})
        urllib.request.urlopen(req, timeout=8).read(64)
        return True, ""
    except Exception as e:
        return False, str(e)[:80]


def chromium():
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        return False, "playwright não importa: " + str(e)[:60]
    for exe in ("/usr/bin/google-chrome", None):
        if exe and not os.path.exists(exe):
            continue
        try:
            with sync_playwright() as p:
                b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()
                pg = b.new_page(); pg.set_content("<p>ok</p>"); ok = pg.inner_text("p") == "ok"; b.close()
                return ok, exe or "chromium do playwright"
        except Exception as e:
            last = str(e)[:80]
    return False, last


def terceiros():
    """Um `git ls-remote` por origem do references/third-party.json. Devolve (tudo em dia?, resumo de uma linha)."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import third_party_check as T
        reg = json.load(open(T.REGISTRO, encoding="utf-8"))
        res = T.confere(reg, argparse.Namespace(timeout=10, fundo=False))
        c = T.resumo(res)
        quem = ", ".join(o["id"] for o, r in res if r["estado"] == "andou")
        return not c.get("andou"), T.linha_resumo(res, True) + ((": " + quem) if quem else "")
    except Exception as e:
        return True, "não conferido: " + str(e)[:60]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="state/preflight.json")
    ap.add_argument("--no-third-party", action="store_true", help="não confere as origens de terceiros (16 chamadas de rede, alguns segundos)")
    ap.add_argument("--agent", nargs="*", default=[], help="chave=ok|falta|pulado|alternativa:<qual> vindas do agente")
    a = ap.parse_args()
    itens = []

    def add(chave, ok, nivel, afeta, alternativa, detalhe=""):
        itens.append(dict(chave=chave, ok=bool(ok), nivel=nivel, afeta=afeta, alternativa=alternativa, detalhe=detalhe))

    add("python", sys.version_info >= (3, 9), ESSENCIAL, "todo o motor", "instalar Python 3.9+", sys.version.split()[0])
    ok, det = chromium()
    add("chromium", ok, ESSENCIAL, "medição do doc, gates por prancha, prints, protótipo",
        "pip install playwright --break-system-packages && python3 -m playwright install chromium", det)
    ok, det = sh("node --version")
    add("node", ok, ESSENCIAL, "checklogic.js e o contexto dos gates", "instalar Node 18+", det[0] if det else "")
    ok, det = sh("git --version")
    add("git", ok, OPCIONAL, "clonar a skill e guardar o build", "baixar os arquivos à mão", det[0] if det else "")
    add("pillow", importlib.util.find_spec("PIL") is not None, OPCIONAL, "contact sheets e WebP das imagens",
        "pip install pillow --break-system-packages")
    ok, det = net("https://fonts.googleapis.com/css2?family=Inter")
    add("rede_fontes", ok, OPCIONAL, "fontes locais para medir (fetch_fonts.py)", "fontes do sistema na medição; dizer na entrega", det)
    ok, det = sh("git ls-remote https://github.com/CarlosZiegler/zietec-skills HEAD", 25)
    add("rede_github", ok, OPCIONAL, "clonar a skill e skills de referência", "usar a cópia local da skill", (det[0][:12] if ok and det else (det[0] if det else "")))
    # instalado não basta: sem login, as imagens só falham no fim do build (Heimo: código de 15 min pedido no fim)
    if shutil.which("codex"):
        ok, det = sh("codex login status 2>&1", 20)
        logado = ok and det and not any(w in det[0].lower() for w in ("not logged", "no credentials", "unauth", "login required"))
        add("codex_local", logado, OPCIONAL, "imagens geradas (4.6) nesta máquina",
            "instalado mas SEM LOGIN: `codex login --device-auth` agora, no pré-voo, com o link e o código mandados ao usuário junto da pergunta",
            "logado" if logado else ("sem login: " + (det[0] if det else "")))
    else:
        add("codex_local", False, OPCIONAL, "imagens geradas (4.6) nesta máquina",
            "Codex no computador do usuário (device_bash), `npm i -g @openai/codex` + login aqui, ChatGPT no Chrome dele, ou SVG refinado + prompts.json",
            "não instalado")
        # a ponte não alcançar o Mac NÃO é "Codex inacessível": se os hosts da OpenAI respondem daqui, a rota 2
        # (instalar nesta máquina + login por código) funciona e vem ANTES do ChatGPT no Chrome (caso real:
        # a rota foi pulada e 24 imagens saíram à mão pelo Chrome)
        ok_a, _ = net("https://auth.openai.com")
        ok_n, det = sh("npm view @openai/codex version", 25)
        pode = ok_a and ok_n
        add("codex_nuvem", False, OPCIONAL, "imagens geradas (4.6) nesta máquina, com a conta do usuário",
            ("POSSÍVEL AGORA: `npm i -g @openai/codex@latest` e `codex login --device-auth` em segundo plano de verdade "
             "(o processo precisa continuar vivo até o usuário digitar o código); mande o link e o código já") if pode
            else "hosts da OpenAI ou o npm não respondem daqui: ChatGPT no Chrome do usuário, ou prompts.json para ele rodar",
            "rota 2 disponível: instale e faça login no pré-voo" if pode else "rota 2 indisponível")

    # medir concorrentes por URL (extract-taste, modo site): Node 18+ e um Chromium nesta máquina
    okn, det = sh("node -p \"process.versions.node.split('.')[0]\"")
    maior = int(det[0]) if okn and det and det[0].isdigit() else 0
    tem_chrome = next((i["ok"] for i in itens if i["chave"] == "chromium"), False)
    add("extract_taste_site", maior >= 18 and tem_chrome, OPCIONAL, "medir os concorrentes por URL com a extract-taste (4.2), se o usuário aprovar instalar a skill",
        "prints lidos como imagem + CSS público pelo WebFetch, com os valores a olho marcados com ≈; ou rodar no computador do usuário",
        f"node {maior or '?'}, chromium {'ok' if tem_chrome else 'falta'} · na nuvem o shell pode não alcançar os sites")
    # filme do produto (filming-software) e teaser em vídeo: ffmpeg com libx264
    okf, det = sh("ffmpeg -hide_banner -encoders 2>/dev/null | grep -c libx264")
    add("ffmpeg_x264", okf and det and det[0].strip() not in ("", "0"), OPCIONAL, "filme do produto e teaser em vídeo (10), só se o usuário pedir o vídeo",
        "fica o storyboard (L-07) e o teaser.json; o vídeo sai depois, numa máquina com ffmpeg", "libx264 ok" if okf else "ffmpeg sem libx264 ou não instalado")
    if not a.no_third_party:
        okt, det = terceiros()
        add("terceiros", okt, AVISO, "regras destiladas de skills de fora podem estar atrás da origem",
            "siga com o que está na skill; quem mantém a Forja roda `third_party_check.py --deep`, relê e marca", det)

    agente = {}
    for kv in a.agent:
        if "=" in kv:
            k, v = kv.split("=", 1); agente[k.strip()] = v.strip()
    prev = {}
    if os.path.exists(a.out):
        try:
            prev = json.load(open(a.out)).get("agente", {})
        except Exception:
            prev = {}
    prev.update(agente)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(dict(local=itens, agente=prev), open(a.out, "w"), ensure_ascii=False, indent=1)

    print("preflight · máquina do build")
    for i in itens:
        mark = "ok  " if i["ok"] else ("FALTA" if i["nivel"] == ESSENCIAL else "aviso" if i["nivel"] == AVISO else "falta")
        print(f"{mark:5} {i['chave']:18} {i['detalhe'][:70]:70} " + ("" if i["ok"] else f"→ afeta: {i['afeta']}; alternativa: {i['alternativa']}"))
    if prev:
        print("do agente: " + ", ".join(f"{k}={v}" for k, v in prev.items()))
    falta = [i["chave"] for i in itens if not i["ok"] and i["nivel"] == ESSENCIAL]
    print(("\nESSENCIAL faltando: " + ", ".join(falta)) if falta else "\nessenciais ok")
    sys.exit(1 if falta else 0)


if __name__ == "__main__":
    main()
