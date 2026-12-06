# -*- coding: utf-8 -*-
"""Forja · fontes_check: nada entra no build sem ter sido lido, e nada do que já existia some (v2.16).

Nasceu no Salles Platform (2026-12-05). O produto tinha 40 artifacts, 2 conversas, 6 PDFs, 10 áudios e um site, e o
build partiu de um resumo: 5 áudios e 4 PDFs não foram lidos, o site não foi revisitado, e features que tinham canvas
inteiro (loja, embaixadora, cursos, app do dono) viraram uma prancha ou sumiram. O dono disse: "sempre que cria uma
nova versão algo se perde, uma tela boa, uma foto legal, um flow".

Confere quatro arquivos de `state/` (formato em references/fontes-e-legado.md):

  fontes.json     toda fonte do produto: arquivo enviado, conversa, artifact, site, memória. Cada uma `lida` (com a
                  prova: o arquivo de extração e quantos itens saíram dela), `duplicata` (de qual) ou `fora` (decisão
                  do usuário, com a frase dele). `nao_lida` é falha. Com histórico, o usuário confirma a lista antes
                  do build (`confirmado_pelo_usuario`).
  legado/*.json   as pranchas de cada artifact anterior (saída do list_files), uma por artifact do tipo Design.
  paridade.json   o destino de cada prancha antiga (mesmos status do parity_check.py).
  features.json   toda feature pedida ou já desenhada: origem (id da fonte), superfície, telas, flows e status.
                  Feature do v1 sem tela ou sem flow é falha. Feature que encolheu sem motivo é aviso.
  guardados.json  o que o usuário elogiou ou aprovou (tela, imagem, flow): continua existindo, igual ou trocado com ok.
  ficou-de-fora.json  (v2.17) o que saiu do pacote de propósito: seção cortada, tela adiada, conteúdo que não coube.
                  Cada item diz `o_que`, `motivo` e `origem` (de onde saiu); `para_onde` se foi para outro lugar.
                  São dois arquivos porque são dois sentidos: o guardado tem de continuar no pacote; o que ficou de
                  fora tem de continuar registrado. Misturar os dois dava `guardado-sumiu` em tudo o que foi cortado.

Uso:
  python3 scripts/fontes_check.py --state state --project app/project plataforma/project [--uploads /mnt/user-data/uploads]
  python3 scripts/fontes_check.py --state state --so-fontes        # antes do build: só a lista e a confirmação
  python3 scripts/fontes_check.py --state state --project app/project --superficie app   # etapa de um canvas (v2.17)
--superficie: num pacote em vários canvases, a etapa de um canvas só responde pelas features dessa superfície; as das
outras e as pranchas antigas ainda sem destino saem resumidas numa linha (pendentes), sem contar como FAIL. O gate do
pacote é a rodada final, sem a opção e com as pastas de todos os canvases.
Sai com código 1 se houver FAIL. Imprime quantas fontes, pranchas antigas, features e guardados mediu.
"""
import argparse, hashlib, json, os, re, sys

STATUS_FONTE = ("lida", "duplicata", "fora", "nao_lida")
TIPOS = ("arquivo", "conversa", "artifact", "site", "memoria", "repositorio")
PARIDADE_OK = ("mantida", "trazida de volta", "equivalente", "incorporada na doc", "mudou de canvas", "descontinuada",
               "fora do canvas", "em aberto")
PRECISA_DESTINO = ("mantida", "trazida de volta", "equivalente", "mudou de canvas")
STATUS_FEATURE = ("v1", "fase 2", "descontinuada", "em aberto")
IGNORA_UPLOAD = re.compile(r"\.(png|jpe?g|webp|gif|heic)$", re.I)   # prints entram como fonte só se o agente listar


def load(path, default=None):
    if not os.path.exists(path):
        return default
    try:
        return json.load(open(path, encoding="utf-8"))
    except ValueError as e:
        sys.exit(f"{path}: JSON inválido ({e})")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="state")
    ap.add_argument("--project", nargs="*", default=[])
    ap.add_argument("--uploads", default="")
    ap.add_argument("--so-fontes", action="store_true")
    ap.add_argument("--superficie", default="", help="etapa de um canvas: só as features desta superfície contam como FAIL; o resto sai resumido como pendente")
    a = ap.parse_args()
    sup = [x.strip().lower() for x in a.superficie.split(",") if x.strip()]
    pend = {"pranchas": 0, "features": 0}
    S = a.state
    fails, warns = [], []
    F = lambda fid, msg: fails.append((fid, msg))
    W = lambda fid, msg: warns.append((fid, msg))

    # ---------- 1. fontes
    fj = load(os.path.join(S, "fontes.json"))
    if fj is None:
        print("FAIL sem-inventario  state/fontes.json não existe: liste as fontes antes de pesquisar ou construir")
        sys.exit(1)
    fontes = fj.get("fontes", [])
    ids = set()
    for f in fontes:
        i = f.get("id", "?")
        if i in ids:
            F("fonte-repetida", i)
        ids.add(i)
        if f.get("tipo") not in TIPOS:
            F("fonte-tipo", f"{i}: tipo {f.get('tipo')!r} (use {', '.join(TIPOS)})")
        st = f.get("status")
        if st not in STATUS_FONTE:
            F("fonte-status", f"{i}: status {st!r}")
        elif st == "nao_lida":
            F("fonte-nao-lida", f"{i} · {f.get('titulo', '')[:60]}: leia, ou marque `fora` com a decisão do usuário")
        elif st == "lida":
            pr = f.get("prova", "")
            if pr and not os.path.isabs(pr) and not os.path.exists(pr):   # caminho relativo à pasta do build (a que contém state/)
                pr = os.path.join(os.path.dirname(os.path.abspath(S)), pr)
            if not pr or not os.path.exists(pr) or os.path.getsize(pr) < 200:
                F("fonte-sem-prova", f"{i}: `prova` aponta para o arquivo de extração (transcrição, notas, inventário); {pr or 'vazio'}")
            if not f.get("itens"):
                W("fonte-sem-itens", f"{i}: diga quantos itens saíram dela (features, regras, telas, preços)")
        elif st == "duplicata" and f.get("de") not in {x.get("id") for x in fontes}:
            F("fonte-duplicata", f"{i}: `de` não aponta para outra fonte")
        elif st == "fora" and not f.get("decisao"):
            F("fonte-fora-sem-decisao", f"{i}: `fora` precisa da frase do usuário em `decisao`")
        if f.get("tipo") == "site" and st == "lida" and not f.get("buscado_em"):
            W("site-sem-data", f"{i}: grave `buscado_em`; preço e prazo mudam, busque de novo a cada rodada")
    resumos = [f for f in fontes if f.get("resumo_de")]
    for f in resumos:
        falt = [x for x in f["resumo_de"] if x not in ids]
        if falt:
            F("resumo-sem-original", f"{f.get('id')}: resume fontes fora do inventário ({', '.join(falt[:4])}); resumo não substitui a fonte")
    tem_historico = any(f.get("tipo") in ("artifact", "conversa") for f in fontes)
    if tem_historico and not fj.get("confirmado_pelo_usuario"):
        F("lista-sem-confirmacao", "produto com histórico: mostre a lista ao usuário e grave `confirmado_pelo_usuario` com a data antes de construir")
    if a.uploads and os.path.isdir(a.uploads):
        conhecidos = {os.path.basename(f.get("caminho", "")) for f in fontes if f.get("tipo") == "arquivo"}
        hashes = {f.get("sha") for f in fontes if f.get("sha")}
        for n in sorted(os.listdir(a.uploads)):
            p = os.path.join(a.uploads, n)
            if not os.path.isfile(p) or IGNORA_UPLOAD.search(n):
                continue
            if n not in conhecidos and sha(p) not in hashes:
                F("upload-fora-do-inventario", f"{n}: arquivo enviado que não está em fontes.json")
    nl = sum(1 for f in fontes if f.get("status") == "lida")
    print(f"fontes_check · {len(fontes)} fontes ({nl} lidas, {sum(1 for f in fontes if f.get('status') == 'duplicata')} duplicatas, "
          f"{sum(1 for f in fontes if f.get('status') == 'fora')} fora) · histórico: {'sim' if tem_historico else 'não'}")

    if not a.so_fontes:
        files = {}
        for p in a.project:
            if os.path.isdir(p):
                for n in os.listdir(p):
                    if n.endswith(".dc.html"):
                        files[n[:-8]] = os.path.join(p, n)

        # ---------- 2. legado e paridade
        antigas = {}
        ld = os.path.join(S, "legado")
        arts = [f for f in fontes if f.get("tipo") == "artifact" and f.get("pranchas") is not False and f.get("status") != "fora"]
        for f in arts:
            lp = os.path.join(ld, f"{f.get('slug') or f.get('id')}.json")
            d = load(lp)
            if d is None:
                if f.get("tipo_artifact", "Design") == "Design":
                    F("legado-sem-inventario", f"{f.get('id')} · {f.get('titulo', '')[:50]}: falta {lp} (as pranchas do list_files)")
                continue
            for b in d.get("pranchas", []):
                antigas[f"{f.get('id')}/{b.get('arquivo')}"] = b
        if arts:
            mapa = load(os.path.join(S, "paridade.json"), {})
            mapa = mapa.get("mapa", mapa)
            cont = {}
            for k in antigas:
                e = mapa.get(k)
                if not e:
                    if sup:   # etapa de um canvas: o destino das outras fecha nos próximos
                        pend["pranchas"] += 1
                    else:
                        F("prancha-sem-destino", k)
                    continue
                st = e.get("status")
                cont[st] = cont.get(st, 0) + 1
                if st == "faltando" or st not in PARIDADE_OK:
                    F("prancha-faltando", f"{k}: {st}")
                elif st in PRECISA_DESTINO and e.get("destino", "").split("/")[-1] not in files:
                    if sup and "/" in e.get("destino", "") and not any(q in c or c in q for c in e.get("destino", "").lower().split("/")[:-1] for q in sup):
                        pend["pranchas"] += 1   # destino num canvas que não é o desta etapa
                    else:
                        F("destino-inexistente", f"{k} → {e.get('destino')}")
                elif st == "descontinuada" and not e.get("motivo"):
                    F("descontinuada-sem-motivo", k)
            print(f"  legado: {len(arts)} artifacts, {len(antigas)} pranchas antigas · " + ", ".join(f"{n} {s}" for s, n in sorted(cont.items(), key=lambda x: -x[1])))

        # ---------- 3. features
        ft = load(os.path.join(S, "features.json"))
        if ft is None:
            F("sem-mapa-de-features", "state/features.json não existe")
        else:
            feats = ft.get("features", [])
            for x in feats:
                i = x.get("id", "?")
                xs = x.get("superficie", "")
                xs = [str(v).lower() for v in (xs if isinstance(xs, list) else [xs]) if v]
                if sup and xs and not any(q in v or v in q for v in xs for q in sup):
                    pend["features"] += 1
                    continue
                if not x.get("origem") or any(o.split("#")[0] not in ids for o in x.get("origem", [])):
                    F("feature-sem-origem", f"{i}: `origem` lista ids de fontes.json (de onde o pedido veio)")
                st = x.get("status")
                if st not in STATUS_FEATURE:
                    F("feature-status", f"{i}: {st!r}")
                elif st == "v1":
                    tel = [t for t in x.get("telas", []) if t in files]
                    if not tel:
                        F("feature-sem-tela", f"{i} · {x.get('nome', '')[:50]}: nenhuma tela existente em project/")
                    if not x.get("flows") and not x.get("sem_flow"):
                        F("feature-sem-flow", f"{i} · {x.get('nome', '')[:50]}: sem flow (ou `sem_flow` com o porquê)")
                    antes = x.get("pranchas_antes", 0)
                    if antes >= 6 and len(tel) * 3 < antes and not x.get("motivo_reducao"):
                        W("feature-encolheu", f"{i} · {x.get('nome', '')[:40]}: {antes} pranchas antes, {len(tel)} agora, sem `motivo_reducao`")
                elif st in ("descontinuada", "fase 2") and not x.get("motivo"):
                    F("feature-sem-motivo", f"{i}: {st} precisa de `motivo` (decisão do usuário ou do cliente, com a fonte)")
            c = {}
            for x in feats:
                c[x.get("status")] = c.get(x.get("status"), 0) + 1
            print(f"  features: {len(feats)} · " + ", ".join(f"{n} {s}" for s, n in c.items()))
            if len(feats) == 0:
                F("mapa-vazio", "features.json sem nenhuma feature")

        # ---------- 4. guardados
        gd = load(os.path.join(S, "guardados.json"), {"guardados": []}).get("guardados", [])
        for g in gd:
            alvo = g.get("arquivo", "")
            existe = alvo in files or os.path.exists(alvo)
            if not existe and not (g.get("substituido_por") and g.get("ok_do_usuario")):
                F("guardado-sumiu", f"{g.get('id', alvo)}: o usuário aprovou ({g.get('frase', '')[:50]}) e não está mais no pacote")
            elif existe and g.get("sha") and os.path.exists(alvo) and sha(alvo) != g["sha"] and not g.get("ok_do_usuario"):
                W("guardado-mudou", f"{g.get('id', alvo)}: mudou desde que foi aprovado")
        for g in gd:
            if g.get("status") in ("fora", "cortado", "adiado") or g.get("ficou_de_fora"):
                F("guardado-com-dois-sentidos", f"{g.get('id', '?')}: guardados.json é só do que o usuário aprovou; o que saiu de propósito vai em state/ficou-de-fora.json, com `motivo` e `origem`")
        print(f"  guardados: {len(gd)}")
        # ---------- 5. ficou de fora: o que saiu de propósito continua registrado
        ff = load(os.path.join(S, "ficou-de-fora.json"), {"itens": []}).get("itens", [])
        for g in ff:
            if not g.get("o_que") or not g.get("motivo") or not g.get("origem"):
                F("fora-sem-motivo", f"{g.get('id', g.get('o_que', '?'))}: cada item de ficou-de-fora.json diz `o_que`, `motivo` e `origem` (de onde saiu)")
        if ff:
            print(f"  ficou de fora: {len(ff)} (liste na entrega)")
        if sup and (pend["pranchas"] or pend["features"]):
            print(f"  pendentes fora de {', '.join(sup)}: {pend['pranchas']} pranchas antigas e {pend['features']} features de outras superfícies "
                  "(não contam nesta etapa; o gate do pacote roda sem --superficie, com todas as pastas)")

    for fid, msg in fails:
        print(f"FAIL {fid:26} {msg}")
    for fid, msg in warns:
        print(f"WARN {fid:26} {msg}")
    print(f"\n{len(fails)} FAIL, {len(warns)} WARN")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
