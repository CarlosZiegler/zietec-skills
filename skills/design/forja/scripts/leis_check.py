# -*- coding: utf-8 -*-
"""Forja · leis_check: valida as leis do produto (build/leis.py) e gera o LEIS.md do handoff.

Uma lei é uma frase sobre TODO o domínio ("o total é sempre a soma…", "uma pessoa nunca fica em dois cultos no mesmo
horário"), com a autoridade que a decide (RN/RF/US do PRD) e o que se observa para julgá-la. É a entrada que o
@tanstack/oracles pede ("start from approved potential laws"); critério de aceite em Dado/Quando/Então é exemplo, não lei.
Detalhes em references/leis-do-produto.md.

build/leis.py define:
  LEIS = [dict(id="L-01", nome, status="proposta"|"aprovada", lei, autoridade=[ids], dominio, observacao, checkpoint,
               modelo, historias, quebra, prova="oracle"|"e2e"|"so-app-real"|"manual", termos=[…], aberto=[…]), …]
  REGRAS = ["RN-01", …]            # as regras de negócio do PRD (cobertura)
  SEM_LEI = {"RN-07": "porquê"}    # regra que não vira lei, com o motivo

Achados:
  FAIL campo-vazio        campo obrigatório vazio (autoridade, dominio, observacao, checkpoint, modelo, quebra)
  FAIL lei-exemplo        a lei é um exemplo (Dado/Quando/Então, Given/When/Then, Gegeben/Wenn/Dann)
  FAIL mais-de-uma-frase  a lei tem mais de uma frase: uma lei, uma promessa
  FAIL autoridade         id fora do padrão RN-/RF-/RNF-/US-/ADR- (ou ausente da lista --ids)
  FAIL regra-sem-lei      regra de negócio sem lei e sem motivo em SEM_LEI
  FAIL id-repetido / status / prova inválidos
  WARN sem-quantificador  a frase não diz sobre o quê vale (todo, nunca, sempre, qualquer, cada, nenhum…)
  WARN termo-desconhecido termo que não está no glossário (references/glossario)
  WARN poucas-leis        menos de --min leis (padrão 6)

Uso: python3 scripts/leis_check.py build/leis.py [--ids state/ids.json] [--min 6]
                                    [--md build/handoff/LEIS.md --lang pt|en|de --produto "Nome"]
--ids: JSON com a lista de ids do PRD (RF, RN, US…), para conferir que a autoridade existe.
Sai com código 1 se houver FAIL. Com --md, gera o LEIS.md mesmo com WARN.
"""
import argparse, glob, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
OBRIG = ("lei", "autoridade", "dominio", "observacao", "checkpoint", "modelo", "quebra")
PROVA = ("oracle", "e2e", "so-app-real", "manual")
EXEMPLO = re.compile(r"^\s*(dado|given|gegeben)\b|\b(quando|when|wenn)\b.*\b(então|then|dann)\b", re.I)
QUANT = re.compile(r"\b(tod[oa]s?|nunca|sempre|qualquer|cada|nenhum[a]?|jamais|só|somente|every|never|always|any|each|"
                   r"no one|nothing|only|jede[rsmn]?|nie|niemals|immer|kein[e]?|nur|alle)\b", re.I)
AUT = re.compile(r"^(RN|RF|RNF|US|ADR|BR|FR|NFR)-\d+[a-z]?$")

T = {
    "pt": dict(t="Leis do produto", intro=(
        "Cada lei é uma promessa sobre todo o domínio, decidida pelo dono do produto (a autoridade é o PRD). "
        "Implemente e verifique com o @tanstack/oracles: comece pelo `oracles-design` a partir destas leis. "
        "Leis com status **aprovada** já foram aprovadas: não pergunte de novo. Leis **propostas** precisam do ok do dono antes "
        "de virar oracle. O que a produção faz é evidência, nunca autoridade: se o código e a lei discordarem, vale a lei até "
        "o dono decidir. Leis marcadas \"só no app real\" e \"e2e\" viram teste ponta a ponta, não oracle."),
        cols=["Lei", "Autoridade", "Vale para (domínio)", "Observar", "Quando (checkpoint)", "Modelo independente",
              "Histórias que importam", "Defeito que a lei precisa pegar", "Prova", "Termos", "Em aberto"],
        st={"proposta": "proposta", "aprovada": "aprovada"}, cov="Regras sem lei", res="Resumo"),
    "en": dict(t="Product laws", intro=(
        "Each law is a promise about the whole domain, decided by the product owner (the PRD is the authority). "
        "Implement and verify with @tanstack/oracles: start with `oracles-design` from these laws. "
        "Laws with status **approved** are already approved: do not ask again. **Proposed** laws need the owner's ok before "
        "they become oracles. Production output is evidence, never authority: when code and law disagree, the law holds until "
        "the owner decides. Laws marked \"real app only\" and \"e2e\" become end-to-end tests, not oracles."),
        cols=["Law", "Authority", "Applies to (domain)", "Observe", "When (checkpoint)", "Independent model",
              "Histories that matter", "Defect the law must catch", "Proof", "Terms", "Open"],
        st={"proposta": "proposed", "aprovada": "approved"}, cov="Rules without a law", res="Summary"),
    "de": dict(t="Produktgesetze", intro=(
        "Jedes Gesetz ist ein Versprechen über den ganzen Bereich, entschieden von der Produktverantwortung (Quelle ist das PRD). "
        "Umsetzen und prüfen mit @tanstack/oracles: mit `oracles-design` ab diesen Gesetzen beginnen. "
        "Gesetze mit Status **freigegeben** sind bereits freigegeben: nicht erneut fragen. **Vorgeschlagene** brauchen die "
        "Freigabe, bevor sie zum Oracle werden. Was die Produktion tut, ist Beleg, nie Autorität: Widersprechen sich Code und "
        "Gesetz, gilt das Gesetz, bis entschieden ist. Gesetze \"nur in der echten App\" und \"e2e\" werden End-to-End-Tests."),
        cols=["Gesetz", "Quelle", "Gilt für (Bereich)", "Beobachten", "Wann (Checkpoint)", "Unabhängiges Modell",
              "Wichtige Abläufe", "Fehler, den das Gesetz finden muss", "Nachweis", "Begriffe", "Offen"],
        st={"proposta": "vorgeschlagen", "aprovada": "freigegeben"}, cov="Regeln ohne Gesetz", res="Übersicht"),
}
PROVA_TXT = {"pt": {"oracle": "oracle", "e2e": "e2e", "so-app-real": "só no app real", "manual": "manual"},
             "en": {"oracle": "oracle", "e2e": "e2e", "so-app-real": "real app only", "manual": "manual"},
             "de": {"oracle": "Oracle", "e2e": "E2E", "so-app-real": "nur in der echten App", "manual": "manuell"}}


def termos_glossario():
    out = set()
    for f in glob.glob(os.path.join(HERE, "..", "references", "glossario", "**", "*.md"), recursive=True):
        for m in re.finditer(r"^### (.+)$", open(f, encoding="utf-8").read(), re.M):
            out.add(m.group(1).strip().lower())
    return out


def load(path):
    spec = importlib.util.spec_from_file_location("leis_produto", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "LEIS", []), getattr(mod, "REGRAS", []), getattr(mod, "SEM_LEI", {})


def check(leis, regras, sem_lei, ids, minimo):
    finds, seen = [], set()
    glos = termos_glossario()
    for L in leis:
        i = L.get("id", "?")
        if i in seen:
            finds.append(("FAIL", "id-repetido", i, i))
        seen.add(i)
        for k in OBRIG:
            v = L.get(k)
            if not v or (isinstance(v, str) and not v.strip()):
                finds.append(("FAIL", "campo-vazio", i, k))
        lei = (L.get("lei") or "").strip()
        if EXEMPLO.search(lei):
            finds.append(("FAIL", "lei-exemplo", i, lei[:90] + " (escreva a promessa sobre todo o domínio)"))
        if len(re.findall(r"[.!?](\s|$)", lei)) > 1:
            finds.append(("FAIL", "mais-de-uma-frase", i, lei[:90]))
        if lei and not QUANT.search(lei):
            finds.append(("WARN", "sem-quantificador", i, lei[:90]))
        for a in L.get("autoridade") or []:
            if not AUT.match(a) or (ids and a not in ids):
                finds.append(("FAIL", "autoridade", i, a))
        if L.get("status") not in ("proposta", "aprovada"):
            finds.append(("FAIL", "status", i, str(L.get("status"))))
        if L.get("prova") not in PROVA:
            finds.append(("FAIL", "prova", i, str(L.get("prova")) + " (use " + ", ".join(PROVA) + ")"))
        for t in L.get("termos") or []:
            if glos and t.strip().lower() not in glos:
                finds.append(("WARN", "termo-desconhecido", i, t))
    cobertas = {a for L in leis for a in (L.get("autoridade") or [])}
    for r in regras:
        if r not in cobertas and not (sem_lei.get(r) or "").strip():
            finds.append(("FAIL", "regra-sem-lei", r, "sem lei e sem motivo em SEM_LEI"))
    if len(leis) < minimo:
        finds.append(("WARN", "poucas-leis", "-", f"{len(leis)} lei(s); o v1 costuma ter {minimo} ou mais"))
    return finds


def cell(v):
    if isinstance(v, (list, tuple)):
        v = ", ".join(v)
    return str(v or "—").replace("|", "\\|").replace("\n", " ")


def md(leis, regras, sem_lei, lang, produto):
    t, pt = T[lang], PROVA_TXT[lang]
    out = [f"# {t['t']} · {produto}", "", t["intro"], "", f"## {t['res']}", "",
           f"| id | {t['cols'][0]} | {t['cols'][8]} | status |", "|---|---|---|---|"]
    for L in leis:
        out.append(f"| {L['id']} | {cell(L.get('nome'))} | {pt.get(L.get('prova'), L.get('prova'))} | {t['st'].get(L.get('status'), L.get('status'))} |")
    for L in leis:
        out += ["", f"## {L['id']} · {L.get('nome', '')}", "", f"> {L.get('lei', '')}", ""]
        keys = ("autoridade", "dominio", "observacao", "checkpoint", "modelo", "historias", "quebra", "prova", "termos", "aberto")
        for k, c in zip(keys, t["cols"][1:]):
            v = L.get(k)
            if k == "prova":
                v = pt.get(v, v)
            out.append(f"- **{c}**: {cell(v)}")
        out.append(f"- **status**: {t['st'].get(L.get('status'), L.get('status'))}")
    falt = [r for r in regras if r in sem_lei]
    if falt:
        out += ["", f"## {t['cov']}", ""] + [f"- {r}: {sem_lei[r]}" for r in falt]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("leis")
    ap.add_argument("--ids", default="")
    ap.add_argument("--min", type=int, default=6)
    ap.add_argument("--md", default="")
    ap.add_argument("--lang", default="pt", choices=["pt", "en", "de"])
    ap.add_argument("--produto", default="Produto")
    a = ap.parse_args()
    leis, regras, sem_lei = load(a.leis)
    ids = set(json.load(open(a.ids))) if a.ids else set()
    finds = check(leis, regras, sem_lei, ids, a.min)
    print(f"leis_check · {len(leis)} leis · {len(regras)} regras ({sum(1 for L in leis if L.get('status') == 'aprovada')} aprovadas)")
    for lvl, fid, i, ex in sorted(finds, key=lambda x: (x[0] != "FAIL", x[1])):
        print(f"{lvl:4} {fid:19} {i}: {ex}")
    nf = sum(1 for x in finds if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in finds if x[0] == 'WARN')} WARN")
    if a.md:
        os.makedirs(os.path.dirname(os.path.abspath(a.md)), exist_ok=True)
        open(a.md, "w", encoding="utf-8").write(md(leis, regras, sem_lei, a.lang, a.produto))
        print("gravado", a.md)
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
