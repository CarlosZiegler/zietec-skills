# -*- coding: utf-8 -*-
"""Forja · translation_check: text left untranslated in the EN · PT · DE versions.

Born in a real product: the names of the parity items (coming from data in German) came out in German in the English and
Portuguese doc, and no gate saw it, because check_links looks for common words ("und", "the") and a module name is a
noun ("Kasualienverwaltung"). This gate compares the texts of the three versions of each set (screens, pitch, doc):

  FAIL wrong-language          a segment equal in 2+ languages that has a mark of ANOTHER language and none of the file's
                               language (ä ö ü ß and the suffixes -ung/-heit/-keit/-schaft in German; ã õ ç and
                               -ção/-mento/-dade in Portuguese; common words and suffixes in English)
  WARN same-across-languages   a segment of 3+ words identical in the three languages, with no mark (it may be a proper
                               name or data of the product's world, which is not translated: list it in --keep)

What is not translated (the product name, a competitor's, a legal term such as DSGVO, a persona, content of the product's
world) goes in --keep (one term per line); a segment made only of those terms, numbers, dates, currency, ids and URLs is
left out.

Usage: python3 scripts/translation_check.py project [--screen-base de] [--doc-base pt] [--keep state/do_not_translate.txt]
       [--json out.json]      exits with code 1 if there is a FAIL.
Naming convention: the same as check_links.py (screens with the suffix -EN/-PT/-DE outside the base language; Pitch-EN-NN,
Doc-DE-NN; Pitch-NN and Doc-NN in the base language of the doc).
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
    return "screens", (m.group(1).lower() if m else sb)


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

    seg = defaultdict(lambda: defaultdict(set))   # set → text → {(language, file)}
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
                    finds.append(("FAIL", "wrong-language", kind, l, t, files, max(others, key=lambda o: sc[o])))
            if ls >= {"en", "pt", "de"} and len(rest.split()) >= 3 and not any(f[4] == t for f in finds):
                finds.append(("WARN", "same-across-languages", kind, "*", t, sorted(fn for _, fn in where)[:3], ""))
    print(f"translation_check · " + ", ".join(f"{k}: {'/'.join(sorted(v))}" for k, v in langs.items()))
    for lvl, fid, kind, l, t, files, other in sorted(finds, key=lambda x: (x[0] != "FAIL", x[2], x[3])):
        extra = f" (looks {other.upper()}, in the {l.upper()} file)" if other else ""
        print(f"{lvl:4} {fid:22} {kind}: “{t[:70]}”{extra} · {', '.join(files[:3])}{' …' if len(files) > 3 else ''}")
    nf = sum(1 for x in finds if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in finds if x[0] == 'WARN')} WARN · what is not translated goes in --keep")
    if a.json:
        json.dump([dict(level=x[0], id=x[1], set=x[2], language=x[3], text=x[4], files=x[5]) for x in finds],
                  open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
