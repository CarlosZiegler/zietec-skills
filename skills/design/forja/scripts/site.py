# -*- coding: utf-8 -*-
"""Forja · site.py: o pacote como site estático, para rodar a Forja fora do Claude (references/outside-claude.md).

No Claude, o pacote é publicado no canvas do Claude Design. Em outro agente (Codex, Antigravity com o Gemini, Gemini
CLI, opencode…) não existe canvas: as mesmas pranchas saem numa pasta HTML que abre em qualquer navegador e sobe em
qualquer hospedagem estática.

O que monta, em <out>/ (padrão: site/):
  index.html           o índice do pacote: um cartão por canvas, as opções de design, o handoff e o guia
  <canvas>.html        um visualizador por canvas, feito pelo prototype.py: todas as pranchas, com a lógica de cada uma,
                       a lateral por página, busca, voltar e avançar (telas, estados, flows, documento e pitch)
  options.html          a mesa das 5 opções (cópia de out/options.html, se existir)
  handoff/             DESIGN.md, PRD.md, LAWS.md, LENSES.md, CLAUDE.md e AGENTS.md (cópias de build/handoff/)
  guide.html            o guia da skill
e grava state/site.json com o que foi gerado, para o portão de entrega e para a retomada.

Uso: python3 scripts/site.py --ws . --title "Produto"                      # acha project/ e */project/ sozinho
     python3 scripts/site.py --ws . --canvas app=app/project painel=painel/project --title "Produto"
     [--out site] [--fonts build/fonts] [--blobs build/blob_files.json] [--lang de] [--check]

--check repassa ao prototype.py a checagem de navegação de cada canvas (link quebrado e erro de runtime falham).
Imagens: fora do Claude não há upload de asset. Use /_blob/<md5 do arquivo> nas pranchas e o mesmo id em
build/blob_files.json ({"<md5>": "caminho/local.webp"}): os gates e este script leem dali.
"""
import argparse, datetime, glob, html, json, os, shutil, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
e = html.escape

INDEX = """<!doctype html>
<html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__T__</title>
<style>
:root{--bg:#f3f4f1;--ink:#151b19;--soft:#5a6660;--line:rgba(21,27,25,.14);--panel:#fff;color-scheme:light}
@media (prefers-color-scheme:dark){:root{--bg:#121615;--ink:#eceeea;--soft:#97a39d;--line:rgba(236,238,234,.14);--panel:#1a201e;color-scheme:dark}}
*{box-sizing:border-box} body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.55 ui-sans-serif,system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:980px;margin:0 auto;padding:56px 24px 96px;display:grid;gap:40px}
h1{font-size:2.2rem;line-height:1.1;margin:0;letter-spacing:-.02em} h2{font-size:.78rem;letter-spacing:.08em;text-transform:uppercase;color:var(--soft);font-weight:600;margin:0 0 12px}
p{margin:0;color:var(--soft);max-width:68ch} a{color:inherit}
.grade{display:grid;grid-template-columns:repeat(auto-fill,minmax(260px,1fr));gap:12px}
.cartao{display:grid;gap:4px;padding:18px;border:1px solid var(--line);border-radius:10px;background:var(--panel);text-decoration:none}
.cartao:hover{border-color:var(--ink)} .cartao:focus-visible{outline:2px solid var(--ink);outline-offset:2px}
.cartao b{font-size:1.05rem} .cartao span{color:var(--soft);font-size:.9rem}
ul{margin:0;padding:0;list-style:none;display:grid;gap:0} li{padding:10px 0;border-top:1px solid var(--line)} li a{font-weight:600}
.nota{font-size:.88rem}
</style></head><body><main>
<header style="display:grid;gap:10px"><h1>__T__</h1><p>__SUB__</p></header>
__BLOCOS__
<p class="nota">Gerado em __DATA__ pela Forja v__V__, fora do Claude Design: é um site estático. As pranchas rodam com a lógica delas, mas aqui não há comentário nem edição no canvas; ajuste se pede ao agente, que regenera a pasta.</p>
</main></body></html>"""


def versao():
    import re
    m = re.search(r"\*\*Versão ([\d.]+)\*\*", open(os.path.join(AQUI, "..", "SKILL.md"), encoding="utf-8").read())
    return m.group(1) if m else "?"


def acha(ws):
    out = []
    if os.path.isdir(os.path.join(ws, "project")):
        out.append(("pacote", "project"))
    for d in sorted(glob.glob(os.path.join(ws, "*", "project"))):
        rel = os.path.relpath(d, ws)
        nome = rel.split(os.sep)[0]
        if nome not in ("build", "out", "state", "site", "tmp", "node_modules") and glob.glob(os.path.join(d, "*.dc.html")):
            out.append((nome, rel))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ws", default=".")
    ap.add_argument("--canvas", nargs="*", default=[], help="nome=pasta/project (padrão: project/ e */project/ do workspace)")
    ap.add_argument("--out", default="site")
    ap.add_argument("--title", default="Pacote Forja")
    ap.add_argument("--fonts", default="")
    ap.add_argument("--blobs", default="")
    ap.add_argument("--lang", default="")
    ap.add_argument("--check", action="store_true")
    a = ap.parse_args()
    ws = os.path.abspath(a.ws); out = os.path.join(ws, a.out)
    canv = [tuple(x.split("=", 1)) for x in a.canvas if "=" in x] or acha(ws)
    if not canv:
        print("site.py: nenhuma pasta project/ com pranchas .dc.html em", ws); sys.exit(1)
    os.makedirs(out, exist_ok=True)
    feitos, falhou = [], False
    for nome, rel in canv:
        proj = os.path.join(ws, rel)
        pranchas = sorted(os.path.basename(p) for p in glob.glob(os.path.join(proj, "*.dc.html")))
        if not pranchas:
            print(f"aviso · {nome}: {rel} sem pranchas, pulado"); continue
        cmd = [sys.executable, os.path.join(AQUI, "prototype.py"), proj, "--out", os.path.join(out, nome + ".html"), "--title", f"{a.title} · {nome}"]
        if "Main.dc.html" not in pranchas:
            cmd += ["--start", pranchas[0]]
        for k in ("fonts", "blobs", "lang"):
            v = getattr(a, k)
            if v:
                cmd += ["--" + k, v if k == "lang" else os.path.join(ws, v)]
        if a.check:
            cmd += ["--check", "--json", os.path.join(ws, "state", f"site_check-{nome}.json")]
        os.makedirs(os.path.join(ws, "state"), exist_ok=True)
        r = subprocess.run(cmd, capture_output=True, text=True, cwd=ws)
        ult = (r.stdout.strip().splitlines() or [""])
        print(f"{nome:14} {len(pranchas):4} pranchas · " + (ult[-1] if r.returncode == 0 else "FALHOU"))
        if r.returncode != 0:
            falhou = True
            print("\n".join("    " + l for l in (r.stdout + r.stderr).strip().splitlines()[-12:]))
        if os.path.exists(os.path.join(out, nome + ".html")):
            feitos.append(dict(nome=nome, arquivo=nome + ".html", pranchas=len(pranchas), origem=rel))
    extras = []
    op = os.path.join(ws, "out", "options.html")
    if os.path.exists(op):
        shutil.copyfile(op, os.path.join(out, "options.html")); extras.append(("options.html", "As 5 opções de design", "a mesa com as opções lado a lado e a comparação por peça"))
    ho = sorted(glob.glob(os.path.join(ws, "build", "handoff", "*.md")))
    if ho:
        os.makedirs(os.path.join(out, "handoff"), exist_ok=True)
        for f in ho:
            shutil.copyfile(f, os.path.join(out, "handoff", os.path.basename(f)))
    guia = os.path.join(AQUI, "..", "guide.html")
    if os.path.exists(guia):
        shutil.copyfile(guia, os.path.join(out, "guide.html")); extras.append(("guide.html", "Guia da Forja", "o que cada etapa fez, pede e prova"))

    blocos = ['<section><h2>O pacote</h2><div class="grade">' + "".join(
        f'<a class="cartao" href="{e(c["arquivo"])}"><b>{e(c["nome"].capitalize())}</b><span>{c["pranchas"]} pranchas · telas, estados, flows, documento e pitch deste canvas</span></a>' for c in feitos) + "</div></section>"]
    if extras:
        blocos.append('<section><h2>Também aqui</h2><div class="grade">' + "".join(f'<a class="cartao" href="{e(f)}"><b>{e(t)}</b><span>{e(d)}</span></a>' for f, t, d in extras) + "</div></section>")
    if ho:
        blocos.append('<section><h2>Handoff para o agente de código</h2><ul>' + "".join(
            f'<li><a href="handoff/{e(os.path.basename(f))}">{e(os.path.basename(f))}</a></li>' for f in ho) + "</ul></section>")
    v = versao(); hoje = datetime.date.today().isoformat()
    sub = f"{sum(c['pranchas'] for c in feitos)} pranchas em {len(feitos)} canvas(es). Abra um canvas para percorrer as telas; a lateral lista as páginas e a busca acha qualquer prancha."
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(
        INDEX.replace("__T__", e(a.title)).replace("__SUB__", e(sub)).replace("__BLOCOS__", "\n".join(blocos)).replace("__DATA__", hoje).replace("__V__", v))
    json.dump(dict(gerado=hoje, forja=v, pasta=os.path.relpath(out, ws), titulo=a.title, canvases=feitos, extras=[x[0] for x in extras],
                   handoff=[os.path.basename(f) for f in ho], checado=bool(a.check), falhou=falhou),
              open(os.path.join(ws, "state", "site.json"), "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print(f"\nsite em {os.path.relpath(out, ws)}/index.html · {len(feitos)} canvas(es) · {sum(c['pranchas'] for c in feitos)} pranchas"
          + (f" · handoff: {len(ho)} arquivos" if ho else "") + " · registro em state/site.json")
    print("abrir: o index.html no navegador. publicar: a pasta inteira, numa hospedagem estática, só com o ok do usuário (references/outside-claude.md §4).")
    sys.exit(1 if falhou or not feitos else 0)


if __name__ == "__main__":
    main()
