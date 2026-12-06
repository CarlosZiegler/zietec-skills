# -*- coding: utf-8 -*-
"""Forja · lote: publicação em lotes pequenos, com registro do que está no ar (v2.17). Detalhe em references/retomada-e-publicacao.md.

Por que existe: uma sessão cai no meio de um build. O que salva a retomada é saber, pelo disco, o que já foi publicado
e com qual versão, sem listar o canvas de novo (num canvas grande a lista custa dezenas de KB de contexto para trocar
um arquivo). Este script monta cada lote, garante que o `canvas.json` do lote só aponta para prancha que já subiu
ou que sobe nele, e grava `state/publicado.json` logo depois de cada publicação.

  python3 scripts/lote.py <canvas> <lote> [--n 15] [--ids A,B] [--pag mobile,doc] [--so-novos]
        monta o lote: as próximas N pranchas novas ou mudadas (ou as de --ids, ou as das páginas de --pag), mais os
        outros arquivos mudados do canvas (tokens, etc.) e o canvas.json filtrado. Grava tmp/pub/<canvas>-<lote>/
        (canvas.json e files.json) e imprime a lista `files` para a ferramenta de publicação.
        --so-novos   lote de construção: só pranchas que ainda não subiram; as já publicadas que mudaram por causa dos
                     links novos ficam para um lote único no fim da etapa.
  python3 scripts/lote.py <canvas> <lote> --marcar <versão> [--motivo "…"]
        depois que a publicação voltou: grava o sha de cada arquivo do lote, a versão e a hora em state/publicado.json.
        Rode na mesma hora, antes de montar o próximo lote.
  python3 scripts/lote.py <canvas> --conferir [--copia <pasta project anterior>]
        compara o disco com o que foi publicado: mudados, novos, removidos. Com --copia, compara também com a cópia de
        antes da correção (a mesma resposta de um diff -rq). Sai com código 1 se houver diferença com o publicado.
  python3 scripts/lote.py --estado
        uma linha por canvas: versão no ar, pranchas publicadas, quando, e o que falta subir.

Onde o canvas mora: <ws>/<canvas>/project; num workspace de um canvas só, <ws>/project (use --project para outro lugar).
Correção de uma prancha num canvas já publicado: reconstrua só ela, `--conferir --copia` para ver que só ela mudou,
`<lote> --ids <prancha>` (o canvas.json só entra no lote se mudou) e publique em patch com o caminho que o lote imprime.
"""
import argparse, datetime, filecmp, hashlib, json, os, sys


def sha(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def filtra_canvas(cv, no_ar):
    """Cópia do canvas.json só com as pranchas de `no_ar` (e as notas e páginas delas)."""
    c2 = dict(cv); bd = cv.get("boards", {})
    meta = dict(bd) if isinstance(bd, list) else bd
    c2["boards"] = [[b, m] for b, m in bd if b in no_ar] if isinstance(bd, list) else {b: m for b, m in bd.items() if b in no_ar}
    if "order" in cv:
        c2["order"] = [b for b in cv["order"] if b in no_ar]
    pags = {meta[b].get("page") for b in no_ar if b in meta and isinstance(meta[b], dict)} - {None}
    if pags:   # só filtra notas e páginas quando as pranchas dizem a página
        nt = cv.get("notes")
        if isinstance(nt, dict):
            c2["notes"] = {k: v for k, v in nt.items() if not isinstance(v, dict) or v.get("page") in pags or "page" not in v}
        elif isinstance(nt, list):
            c2["notes"] = [x for x in nt if not (isinstance(x, (list, tuple)) and len(x) == 2 and isinstance(x[1], dict) and "page" in x[1] and x[1]["page"] not in pags)]
        if isinstance(cv.get("pages"), list):
            c2["pages"] = [p for p in cv["pages"] if not isinstance(p, dict) or p.get("id") in pags]
    return c2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("canvas", nargs="?", default="")
    ap.add_argument("lote", nargs="?", default="")
    ap.add_argument("--ws", default=".")
    ap.add_argument("--project", default="", help="pasta project do canvas (padrão: <ws>/<canvas>/project ou <ws>/project)")
    ap.add_argument("--n", type=int, default=15, help="pranchas por lote (padrão 15; acima de ~45 a lista de arquivos de uma chamada começa a dar erro)")
    ap.add_argument("--ids", default="")
    ap.add_argument("--pag", default="")
    ap.add_argument("--so-novos", action="store_true")
    ap.add_argument("--marcar", default="", metavar="VERSAO")
    ap.add_argument("--motivo", default="")
    ap.add_argument("--conferir", action="store_true")
    ap.add_argument("--copia", default="")
    ap.add_argument("--estado", action="store_true")
    a = ap.parse_args()
    ws = os.path.abspath(a.ws)
    pj = os.path.join(ws, "state", "publicado.json")
    reg = json.load(open(pj, encoding="utf-8")) if os.path.exists(pj) else {}
    reg.setdefault("canvases", {}); reg.setdefault("lotes", [])

    def grava():
        os.makedirs(os.path.dirname(pj), exist_ok=True)
        json.dump(reg, open(pj + ".tmp", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.replace(pj + ".tmp", pj)   # troca atômica: uma queda no meio não deixa o registro pela metade

    def pasta(canvas):
        if a.project:
            return os.path.abspath(a.project)
        p = os.path.join(ws, canvas, "project")
        return p if os.path.isdir(p) else os.path.join(ws, "project")

    def disco(P):
        cur = {}
        for root, _, fs in os.walk(P):
            for f in fs:
                full = os.path.join(root, f)
                cur["project/" + os.path.relpath(full, P).replace(os.sep, "/")] = sha(full)
        return cur

    if a.estado:
        if not reg["canvases"]:
            print("state/publicado.json vazio: nada foi marcado como publicado")
        for c, e in reg["canvases"].items():
            P = pasta(c); cur = disco(P) if os.path.isdir(P) else {}
            pub = e.get("arquivos", {})
            mud = [r for r in cur if r in pub and pub[r] != cur[r] and not r.endswith("canvas.json")]
            nov = [r for r in cur if r not in pub]
            ult = next((l for l in reversed(reg["lotes"]) if l["canvas"] == c), {})
            print(f"{c}: versão {e.get('versao', '?')} · {sum(1 for r in pub if r.endswith('.dc.html'))} pranchas no ar · último lote {ult.get('lote', '?')} em {ult.get('quando', '?')}"
                  f" · no disco e fora do ar: {len(nov)} novos, {len(mud)} mudados")
        return 0

    if not a.canvas:
        ap.error("diga o canvas (ou use --estado)")
    P = pasta(a.canvas)
    if not os.path.isdir(P):
        sys.exit(f"lote: a pasta do canvas não existe: {P}")
    ent = reg["canvases"].setdefault(a.canvas, {"arquivos": {}})
    pub = ent["arquivos"]
    cur = disco(P)

    if a.conferir:
        mud = sorted(r for r in cur if r in pub and pub[r] != cur[r] and not r.endswith("canvas.json"))
        nov = sorted(r for r in cur if r not in pub and not r.endswith("canvas.json"))
        rem = sorted(r for r in pub if r not in cur)
        print(f"lote · {a.canvas} · versão no registro: {ent.get('versao', 'nenhuma')} · {len(cur)} arquivos no disco, {len(pub)} publicados")
        for nome, lst in (("mudou desde a publicação", mud), ("no disco e ainda não publicado", nov), ("publicado e fora do disco", rem)):
            if lst:
                print(f"  {nome} ({len(lst)}): " + ", ".join(x[len('project/'):] for x in lst[:12]) + (" …" if len(lst) > 12 else ""))
        if a.copia:
            d = filecmp.dircmp(a.copia, P)
            dif = sorted(d.diff_files) + sorted("+" + x for x in d.right_only) + sorted("-" + x for x in d.left_only)
            # filecmp compara por tamanho e data; confirma pelo conteúdo o que parece igual
            iguais = [f for f in d.same_files if sha(os.path.join(a.copia, f)) != sha(os.path.join(P, f))]
            dif = sorted(set(dif) | set(iguais))
            print(f"  contra a cópia {a.copia}: {len(dif)} arquivo(s) diferente(s)" + (": " + ", ".join(dif[:20]) if dif else ""))
        if not (mud or nov or rem):
            print("  o disco é igual ao que foi publicado")
        return 1 if (mud or nov or rem) else 0

    if not a.lote:
        ap.error("diga o nome do lote")
    out = os.path.join(ws, "tmp", "pub", f"{a.canvas}-{a.lote}")
    fj = os.path.join(out, "files.json")

    if a.marcar:
        if not os.path.exists(fj):
            sys.exit(f"lote: {fj} não existe: monte o lote antes de marcar")
        fl = json.load(open(fj, encoding="utf-8"))
        for x in fl:
            pub[x["as"]] = sha(x["path"])
        rj = os.path.join(out, "remover.json")
        rem = json.load(open(rj, encoding="utf-8")) if os.path.exists(rj) else []
        for r in rem:
            pub.pop(r, None)
        ent["versao"] = a.marcar
        lt = {"canvas": a.canvas, "lote": a.lote, "versao": a.marcar, "quando": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
              "arquivos": [x["as"] for x in fl], "sha": {x["as"]: pub[x["as"]] for x in fl}}
        if rem:
            lt["removidos"] = rem
        if a.motivo:
            lt["motivo"] = a.motivo
        reg["lotes"].append(lt); grava()
        falta = [r for r in cur if r.endswith(".dc.html") and (r not in pub or pub[r] != cur[r])]
        print(f"marcado · {a.canvas} · lote {a.lote} · versão {a.marcar} · {len(fl)} arquivos · no ar: {sum(1 for r in pub if r.endswith('.dc.html'))} pranchas · falta subir: {len(falta)}")
        print(f"anote agora no changelog do projeto: {lt['quando'][11:]} Lote {a.lote} · {a.canvas} · v{a.marcar} · {len(fl)} arquivos")
        return 0

    # ---------- monta o lote
    cj = os.path.join(P, "canvas.json")
    cv = json.load(open(cj, encoding="utf-8")) if os.path.exists(cj) else {}
    bd = cv.get("boards", {}); meta = dict(bd) if isinstance(bd, list) else bd
    ordem = [b for b in (cv.get("order") or sorted(meta))] or sorted(f for f in os.listdir(P) if f.endswith(".dc.html"))
    ordem += sorted(f for f in os.listdir(P) if f.endswith(".dc.html") and f not in ordem)   # prancha fora do canvas.json também sobe
    novo = lambda b: "project/" + b not in pub
    mudou = lambda b: not novo(b) and pub["project/" + b] != cur.get("project/" + b)
    if a.ids:
        pick = [i if i.endswith(".dc.html") else i + ".dc.html" for i in a.ids.split(",") if i]
        fora = [b for b in pick if "project/" + b not in cur]
        if fora:
            sys.exit("lote: não existe no disco: " + ", ".join(fora))
    else:
        cand = [b for b in ordem if "project/" + b in cur and (novo(b) or (mudou(b) and not a.so_novos))]
        if a.pag:
            pg = set(a.pag.split(","))
            cand = [b for b in cand if isinstance(meta.get(b), dict) and meta[b].get("page") in pg]
        pick = cand[:a.n]
    no_ar = {b for b in meta if "project/" + b in pub} | set(pick)
    os.makedirs(out, exist_ok=True)
    fl = [{"as": "project/" + b, "path": os.path.join(P, b)} for b in pick]
    if not a.ids:   # o que não é prancha (tokens do design system, etc.) e ainda não subiu ou mudou
        fl += [{"as": r, "path": os.path.join(P, r[len("project/"):])} for r in sorted(cur)
               if not r.endswith(".dc.html") and not r.endswith("canvas.json") and pub.get(r) != cur[r]]
    if cv:
        c2 = filtra_canvas(cv, no_ar)
        cp = os.path.join(out, "canvas.json")
        json.dump(c2, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
        if pub.get("project/canvas.json") != sha(cp):   # numa correção de prancha o canvas.json não muda e fica fora do lote
            fl.append({"as": "project/canvas.json", "path": cp})
    json.dump(fl, open(fj, "w", encoding="utf-8"), ensure_ascii=False)
    rem = sorted(r for r in pub if r not in cur and not r.endswith("canvas.json"))   # publicado e apagado do disco: sai do ar no mesmo lote
    json.dump(rem, open(os.path.join(out, "remover.json"), "w", encoding="utf-8"))
    if rem:
        print("remover (lista `remove` da publicação): " + json.dumps(rem), file=sys.stderr)
    fora_do_ar = [b for b in meta if b not in no_ar]
    pend = [b for b in ordem if b not in pick and "project/" + b in cur and mudou(b)]
    print(json.dumps(fl, ensure_ascii=False))
    print(f"lote {a.canvas}-{a.lote}: {len(fl)} arquivos ({len(pick)} pranchas) · no ar depois: {len(no_ar)} de {len(meta) or len(ordem)} pranchas · ainda fora: {len(fora_do_ar)}"
          f" · já no ar e mudadas que ficam para depois: {len(pend)} · base_version: {ent.get('versao', 'nenhuma (primeira publicação)')}", file=sys.stderr)
    print(f"depois de publicar: python3 {os.path.basename(__file__)} {a.canvas} {a.lote} --marcar <versão devolvida>", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
