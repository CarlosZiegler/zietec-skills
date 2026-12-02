# -*- coding: utf-8 -*-
# Gabarito · leitor da spec do produto (a fonte única). Usado por spec_check, ready_check, budget, hub e flow_replay.
#
# Layout de <produto>/spec/:
#   produto.json     {"nome","slug","release","idioma_base","superficies":[{"id","nome","artifact"}],"papeis":[{"id","nome"}]}
#   telas.json       [{"id":"3.1","nome","superficie","arquivo","apoio"?,"estados":{<catálogo>: "vale: …"|"não vale: …"|"aberto: …"}}]
#   features.json    [{"id":"F-01","nome","prioridade":"must|should|could","papel","origem","historias":[…],
#                      "aceite":[{"id":"AC-01","dado","quando","entao"}],"flows":["FL-01"],"telas":["3.1"]}]
#   flows/FL-01.json {"id","nome","papel","gatilho","resultado","inicio":"P1","passos":[{"id","linha","tela","estado",
#                      "titulo","arquivo","proximos":[…],"terminal"?,"sem_link"?,"ficha":{<12 campos>}}]}
#   perguntas.json   [{"id":"Q-01","texto","status":"aberta|resolvida|bloqueio","dono"?,"resposta"?}]
#   padroes/*.md     padrões transversais próprios do produto (opcional; os gerais estão em references/padroes-transversais.md)
import json, os, re

PRIORIDADES = ("must", "should", "could")
LINHAS = ("principal", "ramo", "alternativo")

# Catálogo de estados por tela (craft-states, MIT). Cada chave precisa de "vale: …", "não vale: …" ou "aberto: …".
ESTADOS = {
    "dados": ["vazio-primeira-vez", "vazio-filtro", "um-item", "muitos", "texto-longo", "campos-faltando"],
    "sistema": ["carregando", "atualizando", "nao-carregou", "offline", "falha-parcial", "lento",
                "mudou-enquanto-via", "feito-por-outro", "expirado"],
    "atividade": ["em-andamento", "concluido-desfazer", "pausado-vs-falhou"],
    "pessoas": ["papel-permissao", "primeira-vez-vs-recorrente"],
}
ESTADOS_TODOS = [e for g in ESTADOS.values() for e in g]

# Ficha do desenvolvedor: os 12 campos de cada passo de flow.
FICHA = ["acao", "dados", "estados", "limites", "arquivos", "erros", "concorrencia", "performance",
         "acessibilidade", "evento", "privacidade", "aceite"]

# Padrões transversais gerais (references/padroes-transversais.md). A ficha aponta com {"padrao": "<id>", "difere": "…"}.
PADROES = ["arquivos", "listas-longas", "formularios", "pagamento", "busca", "sessao-e-permissao", "offline-e-sync",
           "notificacoes", "tempo-real", "ia"]

PLACEHOLDER = re.compile(r"\[A DEFINIR\]|\[TBD\]|\[offen\]|\bTODO\b|\?\?\?|\bFIXME\b|lorem ipsum", re.I)


def _load(path, default):
    if not os.path.exists(path):
        return default
    with open(path, encoding="utf-8") as f:
        return json.load(f)


def load(spec_dir):
    """Lê a spec inteira. Devolve um dict com produto, telas, features, flows, perguntas e padroes (ids válidos)."""
    s = {
        "dir": spec_dir,
        "produto": _load(os.path.join(spec_dir, "produto.json"), {}),
        "telas": _load(os.path.join(spec_dir, "telas.json"), []),
        "features": _load(os.path.join(spec_dir, "features.json"), []),
        "perguntas": _load(os.path.join(spec_dir, "perguntas.json"), []),
        "flows": [],
    }
    fd = os.path.join(spec_dir, "flows")
    if os.path.isdir(fd):
        for name in sorted(os.listdir(fd)):
            if name.endswith(".json"):
                s["flows"].append(_load(os.path.join(fd, name), {}))
    proprios = []
    pd = os.path.join(spec_dir, "padroes")
    if os.path.isdir(pd):
        proprios = [n[:-3] for n in sorted(os.listdir(pd)) if n.endswith(".md")]
    s["padroes"] = PADROES + proprios
    return s


def estado_tipo(valor):
    """'vale' | 'nao-vale' | 'aberto' | None, a partir do texto de um estado do catálogo."""
    v = (valor or "").strip().lower()
    if v.startswith("vale"):
        return "vale"
    if v.startswith("não vale") or v.startswith("nao vale"):
        return "nao-vale"
    if v.startswith("aberto"):
        return "aberto"
    return None


def campo_ok(valor, padroes):
    """Um campo da ficha vale se for texto, {"na": motivo} ou {"padrao": id[, "difere": texto]}. Devolve (ok, motivo)."""
    if isinstance(valor, str):
        return (bool(valor.strip()), "em branco")
    if isinstance(valor, list):
        return (len(valor) > 0, "lista vazia")
    if isinstance(valor, dict):
        if "na" in valor:
            return (bool(str(valor["na"]).strip()), "'não se aplica' sem motivo")
        if "padrao" in valor:
            return (valor["padrao"] in padroes, "padrão desconhecido: %s" % valor["padrao"])
        return (False, "use texto, {\"na\": motivo} ou {\"padrao\": id}")
    return (False, "em branco")


def texto(valor):
    """Achata um valor da spec em texto, para procurar marcadores de pendência."""
    if isinstance(valor, str):
        return valor
    if isinstance(valor, dict):
        return " ".join(texto(v) for v in valor.values())
    if isinstance(valor, list):
        return " ".join(texto(v) for v in valor)
    return "" if valor is None else str(valor)


def contagens(s):
    """Números do orçamento de conteúdo e os conjuntos de ids que não podem sumir sem aprovação."""
    ids = set()
    c = {"features": 0, "features_must": 0, "telas": 0, "estados_que_valem": 0, "aceites": 0, "flows": 0,
         "passos": 0, "passos_principal": 0, "passos_ramo": 0, "passos_alternativo": 0}
    for f in s["features"]:
        c["features"] += 1
        c["features_must"] += f.get("prioridade") == "must"
        ids.add("feature:" + str(f.get("id")))
        for a in f.get("aceite", []):
            c["aceites"] += 1
            ids.add("aceite:" + str(a.get("id")))
    for t in s["telas"]:
        c["telas"] += 1
        ids.add("tela:" + str(t.get("id")))
        for k, v in (t.get("estados") or {}).items():
            if estado_tipo(v) == "vale":
                c["estados_que_valem"] += 1
                ids.add("estado:%s/%s" % (t.get("id"), k))
    for fl in s["flows"]:
        c["flows"] += 1
        ids.add("flow:" + str(fl.get("id")))
        for p in fl.get("passos", []):
            c["passos"] += 1
            linha = p.get("linha", "principal")
            if "passos_" + linha in c:
                c["passos_" + linha] += 1
            ids.add("passo:%s/%s" % (fl.get("id"), p.get("id")))
    return c, ids
