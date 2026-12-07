# -*- coding: utf-8 -*-
"""Forja · laws_check: validates the product laws (build/laws.py) and generates the handoff's LAWS.md.

A law is one sentence about the WHOLE domain ("the total is always the sum…", "a person is never in two services at the
same time"), with the authority that decides it (RN/RF/US of the PRD) and what is observed to judge it. It is the input
@tanstack/oracles asks for ("start from approved potential laws"); an acceptance criterion in Given/When/Then is an
example, not a law. Details in references/product-laws.md.

build/laws.py defines:
  LAWS = [dict(id="L-01", name, status="proposed"|"approved", law, authority=[ids], domain, observation, checkpoint,
               model, stories, defect, proof="oracle"|"e2e"|"real-app-only"|"manual", terms=[…], open=[…]), …]
  RULES = ["RN-01", …]             # the business rules of the PRD (coverage)
  NO_LAW = {"RN-07": "why"}        # a rule that does not become a law, with the reason

Findings:
  FAIL empty-field             required field empty (authority, domain, observation, checkpoint, model, defect)
  FAIL law-is-example          the law is an example (Given/When/Then, Dado/Quando/Então, Gegeben/Wenn/Dann)
  FAIL more-than-one-sentence  the law has more than one sentence: one law, one promise
  FAIL authority               id outside the pattern RN-/RF-/RNF-/US-/ADR- (or absent from the --ids list)
  FAIL rule-without-law        business rule with no law and no reason in NO_LAW
  FAIL duplicate-id / invalid status / invalid proof
  WARN no-quantifier           the sentence does not say what it holds for (every, never, always, any, each, no…)
  WARN unknown-term            term that is not in the glossary (references/glossary)
  WARN few-laws                fewer than --min laws (default 6)

Usage: python3 scripts/laws_check.py build/laws.py [--ids state/ids.json] [--min 6]
                                     [--md build/handoff/LAWS.md --lang en|pt|de --product "Name"]
--ids: JSON with the list of ids of the PRD (RF, RN, US…), to check that the authority exists.
Exits with code 1 if there is a FAIL. With --md, generates LAWS.md even with WARN.
"""
import argparse, glob, importlib.util, json, os, re, sys

HERE = os.path.dirname(os.path.abspath(__file__))
REQUIRED = ("law", "authority", "domain", "observation", "checkpoint", "model", "defect")
PROOF = ("oracle", "e2e", "real-app-only", "manual")
EXAMPLE = re.compile(r"^\s*(dado|given|gegeben)\b|\b(quando|when|wenn)\b.*\b(então|then|dann)\b", re.I)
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
        st={"proposed": "proposta", "approved": "aprovada"}, cov="Regras sem lei", res="Resumo"),
    "en": dict(t="Product laws", intro=(
        "Each law is a promise about the whole domain, decided by the product owner (the PRD is the authority). "
        "Implement and verify with @tanstack/oracles: start with `oracles-design` from these laws. "
        "Laws with status **approved** are already approved: do not ask again. **Proposed** laws need the owner's ok before "
        "they become oracles. Production output is evidence, never authority: when code and law disagree, the law holds until "
        "the owner decides. Laws marked \"real app only\" and \"e2e\" become end-to-end tests, not oracles."),
        cols=["Law", "Authority", "Applies to (domain)", "Observe", "When (checkpoint)", "Independent model",
              "Histories that matter", "Defect the law must catch", "Proof", "Terms", "Open"],
        st={"proposed": "proposed", "approved": "approved"}, cov="Rules without a law", res="Summary"),
    "de": dict(t="Produktgesetze", intro=(
        "Jedes Gesetz ist ein Versprechen über den ganzen Bereich, entschieden von der Produktverantwortung (Quelle ist das PRD). "
        "Umsetzen und prüfen mit @tanstack/oracles: mit `oracles-design` ab diesen Gesetzen beginnen. "
        "Gesetze mit Status **freigegeben** sind bereits freigegeben: nicht erneut fragen. **Vorgeschlagene** brauchen die "
        "Freigabe, bevor sie zum Oracle werden. Was die Produktion tut, ist Beleg, nie Autorität: Widersprechen sich Code und "
        "Gesetz, gilt das Gesetz, bis entschieden ist. Gesetze \"nur in der echten App\" und \"e2e\" werden End-to-End-Tests."),
        cols=["Gesetz", "Quelle", "Gilt für (Bereich)", "Beobachten", "Wann (Checkpoint)", "Unabhängiges Model",
              "Wichtige Abläufe", "Fehler, den das Gesetz finden muss", "Nachweis", "Begriffe", "Offen"],
        st={"proposed": "vorgeschlagen", "approved": "freigegeben"}, cov="Regeln ohne Gesetz", res="Übersicht"),
}
PROOF_TXT = {"pt": {"oracle": "oracle", "e2e": "e2e", "real-app-only": "só no app real", "manual": "manual"},
             "en": {"oracle": "oracle", "e2e": "e2e", "real-app-only": "real app only", "manual": "manual"},
             "de": {"oracle": "Oracle", "e2e": "E2E", "real-app-only": "nur in der echten App", "manual": "manuell"}}


def glossary_terms():
    out = set()
    for f in glob.glob(os.path.join(HERE, "..", "references", "glossary", "**", "*.md"), recursive=True):
        for m in re.finditer(r"^### (.+)$", open(f, encoding="utf-8").read(), re.M):
            out.add(m.group(1).strip().lower())
    return out


def load(path):
    spec = importlib.util.spec_from_file_location("product_laws", path)
    mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
    return getattr(mod, "LAWS", []), getattr(mod, "RULES", []), getattr(mod, "NO_LAW", {})


def check(laws, rules, no_law, ids, minimum):
    finds, seen = [], set()
    glos = glossary_terms()
    for L in laws:
        i = L.get("id", "?")
        if i in seen:
            finds.append(("FAIL", "duplicate-id", i, i))
        seen.add(i)
        for k in REQUIRED:
            v = L.get(k)
            if not v or (isinstance(v, str) and not v.strip()):
                finds.append(("FAIL", "empty-field", i, k))
        law = (L.get("law") or "").strip()
        if EXAMPLE.search(law):
            finds.append(("FAIL", "law-is-example", i, law[:90] + " (write the promise about the whole domain)"))
        if len(re.findall(r"[.!?](\s|$)", law)) > 1:
            finds.append(("FAIL", "more-than-one-sentence", i, law[:90]))
        if law and not QUANT.search(law):
            finds.append(("WARN", "no-quantifier", i, law[:90]))
        for a in L.get("authority") or []:
            if not AUT.match(a) or (ids and a not in ids):
                finds.append(("FAIL", "authority", i, a))
        if L.get("status") not in ("proposed", "approved"):
            finds.append(("FAIL", "status", i, str(L.get("status"))))
        if L.get("proof") not in PROOF:
            finds.append(("FAIL", "proof", i, str(L.get("proof")) + " (use " + ", ".join(PROOF) + ")"))
        for t in L.get("terms") or []:
            if glos and t.strip().lower() not in glos:
                finds.append(("WARN", "unknown-term", i, t))
    covered = {a for L in laws for a in (L.get("authority") or [])}
    for r in rules:
        if r not in covered and not (no_law.get(r) or "").strip():
            finds.append(("FAIL", "rule-without-law", r, "no law and no reason in NO_LAW"))
    if len(laws) < minimum:
        finds.append(("WARN", "few-laws", "-", f"{len(laws)} law(s); a v1 usually has {minimum} or more"))
    return finds


def cell(v):
    if isinstance(v, (list, tuple)):
        v = ", ".join(v)
    return str(v or "—").replace("|", "\\|").replace("\n", " ")


def md(laws, rules, no_law, lang, product):
    t, pt = T[lang], PROOF_TXT[lang]
    out = [f"# {t['t']} · {product}", "", t["intro"], "", f"## {t['res']}", "",
           f"| id | {t['cols'][0]} | {t['cols'][8]} | status |", "|---|---|---|---|"]
    for L in laws:
        out.append(f"| {L['id']} | {cell(L.get('name'))} | {pt.get(L.get('proof'), L.get('proof'))} | {t['st'].get(L.get('status'), L.get('status'))} |")
    for L in laws:
        out += ["", f"## {L['id']} · {L.get('name', '')}", "", f"> {L.get('law', '')}", ""]
        keys = ("authority", "domain", "observation", "checkpoint", "model", "stories", "defect", "proof", "terms", "open")
        for k, c in zip(keys, t["cols"][1:]):
            v = L.get(k)
            if k == "proof":
                v = pt.get(v, v)
            out.append(f"- **{c}**: {cell(v)}")
        out.append(f"- **status**: {t['st'].get(L.get('status'), L.get('status'))}")
    uncovered = [r for r in rules if r in no_law]
    if uncovered:
        out += ["", f"## {t['cov']}", ""] + [f"- {r}: {no_law[r]}" for r in uncovered]
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("laws")
    ap.add_argument("--ids", default="")
    ap.add_argument("--min", type=int, default=6)
    ap.add_argument("--md", default="")
    ap.add_argument("--lang", default="en", choices=["en", "pt", "de"])
    ap.add_argument("--product", default="Product")
    a = ap.parse_args()
    laws, rules, no_law = load(a.laws)
    ids = set(json.load(open(a.ids))) if a.ids else set()
    finds = check(laws, rules, no_law, ids, a.min)
    print(f"laws_check · {len(laws)} laws · {len(rules)} rules ({sum(1 for L in laws if L.get('status') == 'approved')} approved)")
    for lvl, fid, i, ex in sorted(finds, key=lambda x: (x[0] != "FAIL", x[1])):
        print(f"{lvl:4} {fid:23} {i}: {ex}")
    nf = sum(1 for x in finds if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in finds if x[0] == 'WARN')} WARN")
    if a.md:
        os.makedirs(os.path.dirname(os.path.abspath(a.md)), exist_ok=True)
        open(a.md, "w", encoding="utf-8").write(md(laws, rules, no_law, a.lang, a.product))
        print("written", a.md)
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
