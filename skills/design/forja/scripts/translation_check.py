# -*- coding: utf-8 -*-
"""Forja · traducao_check: texto que ficou sem traduzir nas versões EN · PT · DE.

Nasceu no Empore: os nomes dos itens de paridade (vindos de dados em alemão) saíram em alemão no doc em inglês e em
português, e nenhum gate viu, porque o check_links procura palavras comuns ("und", "the") e nome de módulo é
substantivo ("Kasualienverwaltung"). Este gate compara os textos das três versões de cada conjunto (telas, pitch, doc):

  FAIL idioma-errado     trecho igual em 2+ idiomas que tem marca de OUTRO idioma e nenhuma do idioma do arquivo
                         (ä ö ü ß e sufixos -ung/-heit/-keit/-schaft no alemão; ã õ ç e -ção/-mento/-dade no português;
                         palavras e sufixos comuns no inglês)
  WARN igual-nos-idiomas trecho de 3+ palavras idêntico nos três idiomas, sem marca (pode ser nome próprio ou dado
                         do mundo do produto, que não se traduz: liste em --keep)

O que não se traduz (nome do produto, de concorrente, termo legal como DSGVO, persona, conteúdo do mundo do produto)
vai em --keep (um termo por linha); trecho feito só desses termos, de números, datas, moeda, ids e URLs fica de fora.

Uso: python3 scripts/translation_check.py project [--screen-base de] [--doc-base pt] [--keep state/do_not_translate.txt]
     [--json saida.json]      sai com código 1 se houver FAIL.
Convenção de nomes: a mesma do check_links.py (telas com sufixo -EN/-PT/-DE fora do idioma-base; Pitch-EN-NN,
Doc-DE-NN; Pitch-NN e Doc-NN no idioma-base do doc).
"""
import argparse, html, json, os, re, sys
from collections import defaultdict

MARK = {
    "de": [r"[äöüß]", r"\w{3,}(ung|ungen|heit|keit|schaft|lich|isch|plan|liste|verwaltung)\b",
           r"\b(und|nicht|für|mit|der|die|das|den|dem|ein|eine|ist|sind|werden|auch|oder)\b"],
    "pt": [r"[ãõçáéíóúâêô]", r"\w{2,}(ção|ções|mento|mentos|dade|dades|agem)\b",
           r"\b(não|você|para|uma|um|com|dos|das|pelo|pela|está|são|também|ou)\b"],
    "en": [r"\w{3,}(tion|tions|ing|ment|ments|ness)\b",
           r"\b(the|and|with|your|for|of|is|are|this|that|from|you)\b"],
}
SKIP = re.compile(r"^[\d\s.,:;€$%+\-–—/()×x·#@|]*$|^[A-Z]{1,5}-\d+|https?://|\S+@\S+")


def lang_of(f, sb, db):
    m = re.fullmatch(r"(Pitch|Doc)-(?:(EN|DE|PT)-)?\d\d\.dc\.html", f)
    if m:
        return m.group(1).lower(), (m.group(2) or db).lower()
    m = re.search(r"-(EN|PT|DE)\.dc\.html$", f)
    return "telas", (m.group(1).lower() if m else sb)


def segments(src):
    s = re.sub(r"<(script|style|svg)\b.*?</\1>", " ", src, flags=re.S | re.I)
    s = re.sub(r"<helmet>.*?</helmet>", " ", s, flags=re.S)
    s = re.sub(r'<nav[^>]*aria-label="Language[^"]*"[^>]*>.*?</nav>', " ", s, flags=re.S)
    s = re.sub(r"\{\{[^}]*\}\}", " ", s)
    out = []
    for part in re.split(r"<[^>]+>", s):
        t = re.sub(r"\s+", " ", html.unescape(part)).strip()
        if len(re.sub(r"[^A-Za-zÀ-ÿ]", "", t)) >= 6:
            out.append(t)
    return out


def score(t, l):
    return sum(len(re.findall(p, t, flags=re.I if p.startswith(r"\b") else 0)) for p in MARK[l])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("project")
    ap.add_argument("--screen-base", default="en")
    ap.add_argument("--doc-base", default="pt")
    ap.add_argument("--keep", default="")
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    keep = []
    if a.keep and os.path.exists(a.keep):
        keep = [x.strip() for x in open(a.keep, encoding="utf-8") if x.strip() and not x.startswith("#")]
    kre = re.compile("|".join(re.escape(k) for k in sorted(keep, key=len, reverse=True)), re.I) if keep else None

    seg = defaultdict(lambda: defaultdict(set))   # conjunto → texto → {(idioma, arquivo)}
    langs = defaultdict(set)
    for f in sorted(os.listdir(a.project)):
        if not f.endswith(".dc.html"):
            continue
        kind, l = lang_of(f, a.screen_base, a.doc_base)
        langs[kind].add(l)
        for t in segments(open(os.path.join(a.project, f), encoding="utf-8").read()):
            seg[kind][t].add((l, f))
    finds = []
    for kind, texts in seg.items():
        if len(langs[kind]) < 2:
            continue
        for t, where in texts.items():
            ls = {l for l, _ in where}
            if len(ls) < 2:
                continue
            rest = kre.sub(" ", t) if kre else t
            if SKIP.match(rest.strip()) or len(re.sub(r"[^A-Za-zÀ-ÿ]", "", rest)) < 6:
                continue
            sc = {l: score(rest, l) for l in MARK}
            for l in sorted(ls):
                others = [o for o in MARK if o != l and sc[o] > 0]
                if others and sc[l] == 0 and l != max(sc, key=sc.get):
                    files = sorted(fn for ll, fn in where if ll == l)
                    finds.append(("FAIL", "idioma-errado", kind, l, t, files, max(others, key=lambda o: sc[o])))
            if ls >= {"en", "pt", "de"} and len(rest.split()) >= 3 and not any(f[4] == t for f in finds):
                finds.append(("WARN", "igual-nos-idiomas", kind, "*", t, sorted(fn for _, fn in where)[:3], ""))
    print(f"traducao_check · " + ", ".join(f"{k}: {'/'.join(sorted(v))}" for k, v in langs.items()))
    for lvl, fid, kind, l, t, files, other in sorted(finds, key=lambda x: (x[0] != "FAIL", x[2], x[3])):
        extra = f" (parece {other.upper()}, no arquivo {l.upper()})" if other else ""
        print(f"{lvl:4} {fid:18} {kind}: “{t[:70]}”{extra} · {', '.join(files[:3])}{' …' if len(files) > 3 else ''}")
    nf = sum(1 for x in finds if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in finds if x[0] == 'WARN')} WARN · o que não se traduz vai em --keep")
    if a.json:
        json.dump([dict(nivel=x[0], id=x[1], conjunto=x[2], idioma=x[3], texto=x[4], arquivos=x[5]) for x in finds],
                  open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
