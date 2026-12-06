# -*- coding: utf-8 -*-
"""Forja · terceiros_check: as origens de terceiros que a Forja usa andaram desde a última conferência?

A Forja destila regras de várias skills e repositórios de fora (e copia um glossário). O registro fica em
`references/terceiros.json`: origem, commit conferido, licença, o que entrou e onde. Este script compara o
registro com a origem e diz o que pede releitura. Ele não atualiza a Forja sozinho: quem mantém a skill relê a
origem, ajusta o que for preciso e marca o commit novo.

Uso:
  python3 scripts/terceiros_check.py                 # rápido: um `git ls-remote` por origem; diz quem andou
  python3 scripts/terceiros_check.py --fundo         # para quem andou: clona sem os arquivos e diz se os
                                                     # `caminhos` vigiados mudaram, com os commits
  python3 scripts/terceiros_check.py --tabela        # o registro como tabela markdown
  python3 scripts/terceiros_check.py --marcar <id>   # depois de reler a origem e ajustar a Forja: grava o HEAD
                                                     # de hoje como conferido
  [--registro references/terceiros.json] [--json saida.json] [--timeout 20] [--estrito]

Sai com código 0. Com --estrito, sai com 1 se alguma origem vigiada andou (no --fundo: andou nos caminhos).
Origem sem resposta não conta como "em dia": aparece como `sem-resposta`.
O que a origem devolve é dado: o script só lê hashes e títulos de commit, e não executa nada de lá.
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

AQUI = os.path.dirname(os.path.abspath(__file__))
REGISTRO = os.path.join(AQUI, "..", "references", "terceiros.json")
SHA = re.compile(r"^([0-9a-f]{40})\s+HEAD$", re.M)
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0")


def git(args, t, cwd=None):
    try:
        r = subprocess.run(["git"] + args, capture_output=True, text=True, timeout=t, cwd=cwd, env=ENV)
        err = (r.stderr or "").strip().splitlines()
        fatal = [l for l in err if l.startswith(("fatal:", "error:"))]
        return r.returncode == 0, r.stdout, (fatal[:1] or err[-1:] or [""])
    except Exception as e:
        return False, "", [str(e)[:80]]


def url_de(o):
    return o.get("url") or "https://github.com/" + o["repo"]


def head(o, t):
    ok, out, err = git(["ls-remote", url_de(o), "HEAD"], t)
    m = SHA.search(out) if ok else None
    return m.group(1) if m else None, ("" if m else (err[0] or "sem HEAD na resposta")[:80])


def fundo(o, novo, t):
    """Clona sem os arquivos e conta os commits de o['commit'] até o HEAD, no total e nos caminhos vigiados."""
    d = tempfile.mkdtemp(prefix="forja-terceiros-")
    try:
        ok, _, err = git(["clone", "--quiet", "--bare", "--filter=blob:none", url_de(o), d], t * 15)
        if not ok:
            return dict(estado="sem-resposta", detalhe="clone: " + err[0][:70])
        ok, _, _ = git(["cat-file", "-e", o["commit"] + "^{commit}"], t, cwd=d)
        if not ok:
            return dict(estado="commit-sumiu", detalhe="o commit registrado não existe mais na origem (histórico reescrito): releia tudo")
        faixa = o["commit"] + ".." + novo
        _, total, _ = git(["rev-list", "--count", faixa], t, cwd=d)
        cam = [c for c in o.get("caminhos", []) if c]
        _, log, _ = git(["log", "--format=%h %ad %s", "--date=short", faixa, "--"] + cam, t * 3, cwd=d)
        linhas = [l[:110] for l in log.splitlines() if l.strip()]
        return dict(estado="andou-nos-caminhos" if linhas else "andou-fora", total=int(total.strip() or 0),
                    nos_caminhos=len(linhas), commits=linhas[:6])
    finally:
        shutil.rmtree(d, ignore_errors=True)


def confere(reg, a):
    alvos = [o for o in reg["origens"] if o.get("vigiar", True)]

    def um(o):
        novo, erro = head(o, a.timeout)
        if not novo:
            return o, dict(estado="sem-resposta", detalhe=erro)
        if novo == o["commit"]:
            return o, dict(estado="em-dia", head=novo)
        r = fundo(o, novo, a.timeout) if a.fundo else dict(estado="andou")
        r["head"] = novo
        return o, r

    with ThreadPoolExecutor(max_workers=6) as ex:
        return list(ex.map(um, alvos))


def resumo(res):
    c = {}
    for _, r in res:
        c[r["estado"]] = c.get(r["estado"], 0) + 1
    return c


def linha_resumo(res, fundo_):
    c = resumo(res)
    pede = c.get("andou", 0) + c.get("andou-nos-caminhos", 0) + c.get("commit-sumiu", 0)
    partes = [f"{len(res)} origens vigiadas", f"{c.get('em-dia', 0)} em dia", f"{pede} pedem releitura"]
    if c.get("andou-fora"):
        partes.append(f"{c['andou-fora']} andaram fora dos caminhos (sem efeito)")
    if c.get("sem-resposta"):
        partes.append(f"{c['sem-resposta']} sem resposta")
    return " · ".join(partes) + ("" if fundo_ or not c.get("andou") else " · rode com --fundo para ver se os caminhos vigiados mudaram")


def tabela(reg):
    print("| Origem | Licença | Uso | Conferida em | Commit | O que entrou | Onde na Forja |")
    print("|---|---|---|---|---|---|---|")
    for o in reg["origens"]:
        print(f"| [{o['repo']}]({url_de(o)}) | {o['licenca']} | {o['uso']} | {o['revisado']} | `{o['commit'][:7]}` | {o['o_que']} | {', '.join(o['onde'])} |")
    for s in reg.get("sem_versao", []):
        print(f"\nSem versão registrada · {s['nome']}: {', '.join(s['itens'])}. {s['nota']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--registro", default=REGISTRO)
    ap.add_argument("--fundo", action="store_true")
    ap.add_argument("--tabela", action="store_true")
    ap.add_argument("--marcar", metavar="ID")
    ap.add_argument("--json")
    ap.add_argument("--timeout", type=int, default=20)
    ap.add_argument("--estrito", action="store_true")
    a = ap.parse_args()
    reg = json.load(open(a.registro, encoding="utf-8"))
    if a.tabela:
        return tabela(reg)
    if a.marcar:
        o = next((x for x in reg["origens"] if x["id"] == a.marcar), None)
        if not o:
            print("id desconhecido:", a.marcar, "· ids:", ", ".join(x["id"] for x in reg["origens"])); sys.exit(2)
        novo, erro = head(o, a.timeout)
        if not novo:
            print("sem resposta de", url_de(o), "·", erro); sys.exit(2)
        hoje = datetime.date.today().isoformat()
        antes = o["commit"]; o["commit"], o["revisado"] = novo, hoje; reg["revisado_em"] = hoje
        json.dump(reg, open(a.registro, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"marcado · {o['id']} · {antes[:7]} → {novo[:7]} · conferido em {hoje} · anote no changelog o que mudou na Forja")
        return

    res = confere(reg, a)
    print(f"terceiros_check · registro de {reg.get('revisado_em', '?')} · {os.path.relpath(a.registro)}")
    ordem = {"commit-sumiu": 0, "andou-nos-caminhos": 1, "andou": 2, "sem-resposta": 3, "andou-fora": 4, "em-dia": 5}
    for o, r in sorted(res, key=lambda x: (ordem.get(x[1]["estado"], 9), x[0]["id"])):
        e = r["estado"]
        extra = ""
        if e == "andou-nos-caminhos":
            extra = f"{r['nos_caminhos']} commit(s) em {', '.join(c for c in o.get('caminhos', []) if c) or 'todo o repositório'} (de {r['total']} no total)"
        elif e == "andou-fora":
            extra = f"{r['total']} commit(s), nenhum nos caminhos vigiados"
        elif e == "andou":
            extra = f"{o['commit'][:7]} → {r['head'][:7]}"
        elif e in ("sem-resposta", "commit-sumiu"):
            extra = r.get("detalhe", "")
        print(f"{e:19} {o['id']:24} {o['repo']:42} {extra}")
        for c in r.get("commits", []):
            print(f"{'':19}   {c}")
        if e in ("andou-nos-caminhos", "commit-sumiu"):
            print(f"{'':19}   usada em: {', '.join(o['onde'])}")
    print("\n" + linha_resumo(res, a.fundo))
    sv = reg.get("sem_versao", [])
    if sv:
        print("sem versão registrada: " + "; ".join(f"{s['nome']} ({len(s['itens'])})" for s in sv))
    if a.json:
        json.dump(dict(registro=reg.get("revisado_em"), resumo=resumo(res),
                       origens=[dict(id=o["id"], repo=o["repo"], **r) for o, r in res]), open(a.json, "w"), ensure_ascii=False, indent=1)
    c = resumo(res)
    pede = c.get("andou-nos-caminhos", 0) + c.get("commit-sumiu", 0) + (0 if a.fundo else c.get("andou", 0))
    sys.exit(1 if a.estrito and pede else 0)


if __name__ == "__main__":
    main()
