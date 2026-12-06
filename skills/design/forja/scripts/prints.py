# -*- coding: utf-8 -*-
# Forja · prints: fotografa todas as pranchas (2x, sem margem, estado final com movimento reduzido) e mantém
# prints/index.json com ids ESTÁVEIS: quem já estava no índice (mesmo canvas/arquivo) mantém o id, mesmo que a tela mude;
# tela nova ganha id novo pelo título. Deck, doc e landing apontam para o id, nunca para o nome do arquivo.
# Mobile com rolagem ganha também a versão longa em prints/<canvas>/longas/ (campo "longa").
# Entradas: id, uid (canvas/arquivo), arquivo, titulo, superficie, pagina, tamanho, novo, longa.
# Uso: python3 scripts/prints.py <canvas>=<pasta project> [...] [--out prints] [--fonts build/fonts] [--blobs blobmap.json] [--only regex]
#      ex.: prints.py app=app/project painel=painel/project --out prints
#
# --fluxos build/cenarios.py (v2.17): o material da avaliação às cegas. Em vez de todas as pranchas, fotografa os passos
# de cada fluxo de FLUXOS, na ordem, em <out>/<id do fluxo>/01.png … NN.png, com um TAREFA.md por fluxo (quem é e a
# tarefa, sem nome de botão) e um README.md com a tabela. É a MESMA lista que o coerencia_check.py confere: avaliação e
# gate leem a mesma coisa. Todos os passos viram print (não há corte por quantidade). Só as pastas de fluxo são
# refeitas: o AVALIACAO.md de quem avaliou fica onde está. --antes guarda os prints anteriores em <out>/antes/ (para
# o antes e depois da correção); --so <id,id> refaz só alguns fluxos.
#      ex.: prints.py app=app/project --fluxos build/cenarios.py --out out/avaliacao-app --fonts build/fonts
import os, re, sys, json, tempfile, unicodedata
_S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _S)
import _common as C
import overlap_check as O
import preview as P
sys.path.remove(_S); sys.path.append(_S)   # a pasta da skill volta para o fim: um i18n.py do projeto não é sombreado pelo molde daqui

LONG_JS = """() => { const r = document.querySelector('x-dc > div'); const m = r.querySelector('main.scr') || r.querySelector('main');
  if (!m) return 0; const extra = Math.max(0, m.scrollHeight - m.clientHeight); if (!extra) return 0;
  r.style.height = (r.getBoundingClientRect().height + extra) + 'px'; m.style.overflow = 'visible'; m.style.maxHeight = 'none'; m.style.height = m.scrollHeight + 'px';
  return extra; }"""


def slug(t):
    t = unicodedata.normalize("NFKD", t).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]+", "-", t).strip("-")[:40] or "tela"


def fluxos(pairs, opt, out, cen, so, antes):
    """Prints dos fluxos de cenarios.FLUXOS, um por passo, mais TAREFA.md por fluxo e README.md."""
    import shutil
    import coerencia_check as K
    CN = K.carrega(cen, "cenarios")
    pes = getattr(CN, "PESSOAS", {})
    projs = dict(pairs); tmp = os.path.join(tempfile.gettempdir(), "forja_print_%d.html" % os.getpid())
    fams = P.familias_de(opt["fonts"]) if opt["fonts"] else None
    if fams is None:
        P.aviso_sem_fontes()
    vistos, linhas, total = {}, [], 0
    os.makedirs(out, exist_ok=True)
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for k, fx in enumerate(getattr(CN, "FLUXOS", []), 1):
            fid = fx.get("id") or fx.get("pasta") or f"{k:02d}"
            cv = fx.get("canvas") or (pairs[0][0] if len(pairs) == 1 else None)
            if cv not in projs or (so and fid not in so):
                continue
            d = os.path.join(out, fid); os.makedirs(d, exist_ok=True)
            velhos = [f for f in os.listdir(d) if re.fullmatch(r"\d\d\.png|TAREFA\.md", f)]
            if antes and any(f.endswith(".png") for f in velhos):
                os.makedirs(os.path.join(out, "antes", fid), exist_ok=True)
            for f in velhos:   # só o que este script escreve; o relatório de quem avaliou não é tocado
                if antes and f.endswith(".png"):
                    shutil.move(os.path.join(d, f), os.path.join(out, "antes", fid, f))
                else:
                    os.remove(os.path.join(d, f))
            larg, n = set(), 0
            for st in fx.get("passos", []):
                nome = st.get("prancha") or st.get("id"); path = os.path.join(projs[cv], nome + ".dc.html")
                if not os.path.exists(path):
                    print("FALTA", fid, nome, "(o coerencia_check.py acusa como fluxo-sem-prancha)"); continue
                w, h = O.size_of(open(path).read()); larg.add(w); n += 1
                open(tmp, "w").write(C.html_of(path, opt))
                ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, reduced_motion="reduce"); pg = ctx.new_page()
                pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
                if fams is not None:
                    vistos[path] = P.fontes_no_navegador(pg, fams)
                pg.screenshot(path=os.path.join(d, f"{n:02d}.png"), clip={"x": 0, "y": 0, "width": w, "height": h}); ctx.close()
            quem = fx.get("quem") or (pes.get(fx.get("pessoa"), {}).get("nome", "") if isinstance(pes.get(fx.get("pessoa")), dict) else "") or fx.get("papel") or ""
            open(os.path.join(d, "TAREFA.md"), "w", encoding="utf-8").write(
                f"# {quem or fid}\n\n{fx.get('tarefa', '(sem tarefa declarada em cenarios.FLUXOS)')}\n\nPrints: 01.png a {n:02d}.png, na ordem em que as telas aparecem.\n")
            linhas.append(f"| {len(linhas) + 1} | `{fid}/` | {quem} | {fx.get('tarefa', '')} | {' e '.join(str(x) for x in sorted(larg))} | {n} |")
            total += n; print(fid, "·", n, "prints")
        b.close()
    if fams is not None:
        P.relata_fontes(vistos, opt["fonts"])
    open(os.path.join(out, "README.md"), "w", encoding="utf-8").write(
        "# Avaliação às cegas: material\n\nUma pasta por fluxo, com a tarefa (`TAREFA.md`) e os prints na ordem. Os fluxos, os passos e as tarefas saem de "
        "`build/cenarios.py` (FLUXOS): é a mesma lista que o gate de coerência confere. Quem avalia não viu a construção e recebe só estas pastas; "
        "o pedido está em `references/avaliacao-as-cegas.md` da Forja. O relatório dela vai em `AVALIACAO.md`, nesta pasta.\n\n"
        "| # | Pasta | Quem é | Tarefa | Largura | Prints |\n|---|---|---|---|---|---|\n" + "\n".join(linhas) + f"\n\n{len(linhas)} fluxos, {total} prints, estado final de cada tela.\n")
    print("fluxos:", len(linhas), "· prints:", total, "·", out)


def main():
    a = sys.argv[1:]
    out = "prints"
    if "--out" in a:
        i = a.index("--out"); out = a[i + 1]; del a[i:i + 2]
    cen = so = None
    if "--fluxos" in a:
        i = a.index("--fluxos"); cen = a[i + 1]; del a[i:i + 2]
    if "--so" in a:
        i = a.index("--so"); so = set(a[i + 1].split(",")); del a[i:i + 2]
    antes = "--antes" in a
    a = [x for x in a if x != "--antes"]
    pairs = [x.split("=", 1) for x in a if "=" in x and not x.startswith("--")]
    _, opt = C.parse([x for x in a if "=" not in x])
    if cen:
        return fluxos(pairs, opt, out, cen, so, antes)
    idx_path = os.path.join(out, "index.json")
    old = {}
    for e in (json.load(open(idx_path)) if os.path.exists(idx_path) else []):
        u = e.get("uid") or e["arquivo"]
        old[u] = e; old[u[:-4] if u.endswith(".png") else u + ".png"] = e  # aceita uid com e sem .png
    used = {e["id"] for e in old.values()}
    index = list({id(e): e for e in old.values() if e.get("canvas") not in {c for c, _ in pairs}}.values())
    tmp = os.path.join(tempfile.gettempdir(), "forja_print_%d.html" % os.getpid())
    fams = P.familias_de(opt["fonts"]) if opt["fonts"] else None
    vistos = {}
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        for cv, proj in pairs:
            os.makedirs(os.path.join(out, cv, "longas"), exist_ok=True)
            cj = os.path.join(proj, "canvas.json"); c = json.load(open(cj)) if os.path.exists(cj) else {}
            order = c.get("order") or sorted(f for f in os.listdir(proj) if f.endswith(".dc.html"))
            pages = {x["id"]: x["name"] for x in c.get("pages", [])}
            for f in order:
                if not re.search(opt["only"], f):
                    continue
                path = os.path.join(proj, f); bd = c.get("boards", {}).get(f, {})
                w, h = (bd["w"], bd["h"]) if "w" in bd else O.size_of(open(path).read())
                titulo = bd.get("name") or f[:-8]; uid = cv + "/" + f[:-8] + ".png"
                e = old.get(uid) or old.get(cv + "/" + f[:-8])
                if e:
                    pid = e["id"]
                else:
                    pid = slug(titulo); k = 2
                    while pid in used:
                        pid = f"{slug(titulo)}-{k}"; k += 1
                    used.add(pid)
                open(tmp, "w").write(C.html_of(path, opt))
                ctx = b.new_context(viewport={"width": w, "height": h}, device_scale_factor=2, reduced_motion="reduce"); pg = ctx.new_page()
                pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
                if fams is not None:
                    vistos[path] = P.fontes_no_navegador(pg, fams)
                png = os.path.join(out, cv, f[:-8] + ".png")
                pg.screenshot(path=png, clip={"x": 0, "y": 0, "width": w, "height": h})
                longa = None
                if w <= 430:
                    extra = pg.evaluate(LONG_JS)
                    if extra:
                        longa = os.path.join(cv, "longas", f[:-8] + ".png")
                        pg.screenshot(path=os.path.join(out, longa), clip={"x": 0, "y": 0, "width": w, "height": h + extra})
                ctx.close()
                index.append({"id": pid, "uid": uid, "canvas": cv, "arquivo": os.path.join(cv, f[:-8] + ".png"), "titulo": titulo,
                              "superficie": "mobile" if w <= 430 else "tablet" if w < 1100 else "desktop",
                              "pagina": pages.get(bd.get("page"), bd.get("page", "")), "tamanho": [w, h], "novo": not e, "longa": longa})
                print(pid, "←", f)
        b.close()
    if fams is not None:
        P.relata_fontes(vistos, opt["fonts"])
    json.dump(index, open(idx_path, "w"), ensure_ascii=False, indent=1)
    print("prints:", len(index), "· novos:", sum(1 for e in index if e.get("novo")))


if __name__ == "__main__":
    main()
