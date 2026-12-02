# -*- coding: utf-8 -*-
# Gabarito · hub_check: o manifesto do Hub bate com o que existe? Nenhum link solto, nenhum link morto.
#
# Falha (saída 1) quando:
#   - um artifact do produto existe na conta e não está no manifesto (link espalhado);
#   - um item do manifesto aponta para um artifact que não está na lista da conta (link morto), a não ser com
#     "externo": true (repositório, site publicado, documento fora do claude.ai);
#   - um item não tem assunto, título, url, "oque" (uma linha com pelo menos 12 caracteres) ou estado válido;
#   - dois itens vivos apontam para a mesma url, ou há mais de um Hub.
#
# artifacts.json = a resposta do list_artifacts salva em disco ({"artifacts": [{"title", "url", …}]}), filtrada pelo
# nome do produto (query) e com todas as páginas (next_cursor) juntas.
#
# Uso: python3 scripts/hub_check.py --manifest state/manifest.json --artifacts state/artifacts.json --produto "Salles"
#        [--tambem "Salles Squad"]   (outros nomes que o produto já teve)
import json, re, sys

ESTADOS = ("vivo", "edicao", "arquivo")


def chave(url):
    m = re.search(r"/artifact/(?:[^/]*-)?([A-Za-z0-9]{16,}|[0-9a-f-]{36})/?$", url or "")
    return m.group(1) if m else (url or "").rstrip("/")


def main():
    a = sys.argv[1:]
    def take(flag, many=False):
        vals = []
        while flag in a:
            i = a.index(flag); vals.append(a[i + 1]); del a[i:i + 2]
        return vals if many else (vals[0] if vals else None)
    man_f, art_f, produto = take("--manifest"), take("--artifacts"), take("--produto")
    nomes = [n for n in [produto] + take("--tambem", True) if n]
    if not man_f or not art_f or not produto:
        print("uso: hub_check.py --manifest … --artifacts … --produto \"Nome\" [--tambem \"Nome antigo\"]"); sys.exit(2)
    m = json.load(open(man_f, encoding="utf-8"))
    arts = json.load(open(art_f, encoding="utf-8"))
    arts = arts.get("artifacts", arts) if isinstance(arts, dict) else arts
    erros = []
    da_conta = {chave(x.get("url")): x for x in arts if any(n.lower() in str(x.get("title", "")).lower() for n in nomes)}
    todas = {chave(x.get("url")) for x in arts}
    no_manifesto, vivos_url, hubs = {}, {}, 0
    for i in m.get("itens", []):
        rot = i.get("titulo") or i.get("url") or "?"
        for campo in ("assunto", "titulo", "url"):
            if not str(i.get(campo, "")).strip():
                erros.append("%s: sem %s" % (rot, campo))
        if len(str(i.get("oque", "")).strip()) < 12:
            erros.append("%s: sem \"oque\" (uma linha dizendo o que é)" % rot)
        est = i.get("estado", "vivo")
        if est not in ESTADOS:
            erros.append("%s: estado inválido (%s)" % (rot, est))
        k = chave(i.get("url"))
        no_manifesto[k] = i
        if i.get("tipo") == "hub":
            hubs += 1
        if est == "vivo":
            if k in vivos_url:
                erros.append("%s: mesma url de \"%s\" (dois itens vivos)" % (rot, vivos_url[k]))
            vivos_url[k] = rot
        if not i.get("externo") and k not in todas:
            erros.append("%s: link morto, o artifact não está na conta (%s)" % (rot, i.get("url")))
    for k, x in da_conta.items():
        if k not in no_manifesto:
            erros.append("fora do Hub: \"%s\" (%s)" % (x.get("title"), x.get("url")))
    if hubs > 1:
        erros.append("há %d itens com tipo \"hub\"; o produto tem um Hub só" % hubs)
    for x in erros[:80]:
        print("FALHA", x)
    print("artifacts do produto na conta: %d · itens no manifesto: %d · falhas: %d" % (len(da_conta), len(no_manifesto), len(erros)))
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
