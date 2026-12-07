# -*- coding: utf-8 -*-
# Forja · checks links, the language switcher, <html lang> and language leftovers in a project/ with several languages.
# usage: python3 check_links.py <project folder> [--langs en,pt,de] [--screen-base en] [--doc-base pt]
#                                               [--doc-pages build/doc_pages.json] [--strict 1]
# --langs       the languages of the package, in the order of the switcher (default en,pt,de). Any set: pt,en,es · en,fr …
# --screen-base language of the screens without a suffix (default: the first of --langs)
# --doc-base    language of the doc and the pitch without a suffix (default: pt if it is in --langs, otherwise the first)
# Naming convention:
#   screens: <Base>.dc.html in the base language of the screens; <Base>-EN/-PT/-ES….dc.html in the others
#   pitch:   Pitch-NN.dc.html (base) · Pitch-EN-NN · Pitch-ES-NN
#   doc:     Doc-NN.dc.html (base) · Doc-EN-NN · Doc-ES-NN
# doc_pages.json = {"start": {"pt": {"s01": 3, ...}, "en": {...}}}: start of each section per language. It is required when
# the doc has a different page count per language (the switcher leads to the start of the same section, not to the same page).
# Reserved prefixes: Main, M- and D- (mobile and desktop sample screens) exist in ALL the languages of the package and carry
# the switcher. A single-language artboard does not use these prefixes (dark theme: E-Dark-…, not D-…); if it must, it
# carries data-single-language on the root and only its links are checked.
# Artboards outside the convention (full app, flows, states) have their links checked; one that carries the language
# switcher has the switcher checked too (one current, and each language leading to <name>-<LANG>.dc.html), since v2.17.
# Those that exist in a single language are counted apart; with --strict 1 they become a failure.
# The summary separates: "in the convention" (reserved name), "outside the convention with a switcher" and "single language".
# Before v2.16 the languages were fixed as EN · PT · DE and every package with another set needed a local copy.
import os, re, sys, json

args = sys.argv[1:]
proj = args[0] if args and not args[0].startswith("--") else "."
opt = dict(zip(args[1::2], args[2::2])) if len(args) > 1 else {}
LANGS = [x.strip().lower() for x in opt.get("--langs", "en,pt,de").split(",") if x.strip()]
SB = opt.get("--screen-base", LANGS[0]).lower()
DB = opt.get("--doc-base", "pt" if "pt" in LANGS else LANGS[0]).lower()
STRICT = opt.get("--strict", "0") == "1"
docp = json.load(open(opt["--doc-pages"])) if "--doc-pages" in opt else None
for b, name in ((SB, "--screen-base"), (DB, "--doc-base")):
    if b not in LANGS:
        sys.exit(f"{name} {b} is not in --langs {','.join(LANGS)}")
HLMAP = {"pt": "pt-BR", "en": "en", "de": "de", "es": "es", "fr": "fr", "it": "it", "nl": "nl"}
HL = {l: HLMAP.get(l, l) for l in LANGS}
WORDS_ALL = {  # frequent words that give away text in the wrong language (adjust for the product)
    "pt": [r"\bvocê\b", r"\bnão\b", r"\bPágina\b", r"\bpara\b", r"\buma\b", r"\bestá\b", r"ções\b"],
    "de": [r"\bund\b", r"\bnicht\b", r"\bSeite\b", r"\bfür\b", r"\bwerden\b", r"\bdeine?\b"],
    "en": [r"\bthe\b", r"\byour\b", r"\bwith\b", r"\bPage\b", r"\bwhich\b"],
    "es": [r"\bestá\b", r"\bpara el\b", r"\bPágina\b", r"\btambién\b", r"\bustedes\b", r"ción\b"],
    "fr": [r"\bvous\b", r"\bavec\b", r"\bn'est\b", r"\bpour\b", r"\bune\b"],
    "it": [r"\bnon\b", r"\bper\b", r"\bPagina\b", r"\bche\b", r"\bdella\b"],
}
WORDS = {l: WORDS_ALL[l] for l in LANGS if l in WORDS_ALL}
SUF = "|".join(l.upper() for l in LANGS)
files = sorted(f for f in os.listdir(proj) if f.endswith(".dc.html"))
FS = set(files)


def classify(f):
    m = re.fullmatch(rf"(Pitch|Doc)-(?:({SUF})-)?(\d\d)\.dc\.html", f)
    if m:
        return m.group(1).lower(), (m.group(2) or DB.upper()).lower(), int(m.group(3))
    m = re.fullmatch(rf"(Main|[MD]-[A-Za-z0-9]+?)(?:-({SUF}))?\.dc\.html", f)
    if m:
        return "screen", (m.group(2) or SB.upper()).lower(), m.group(1)
    return None, None, None


def name_for(kind, l, key):
    if kind == "screen":
        return key + ("" if l == SB else "-" + l.upper()) + ".dc.html"
    pre = "Pitch" if kind == "pitch" else "Doc"
    return f"{pre}-{key:02d}.dc.html" if l == DB else f"{pre}-{l.upper()}-{key:02d}.dc.html"


def expected(kind, l, key):
    if kind == "doc" and docp:
        st = docp["start"][l]
        sec = [k for k, p in sorted(st.items(), key=lambda kv: kv[1]) if p <= key][-1]
        return {x: name_for("doc", x, docp["start"][x][sec]) for x in LANGS}
    return {x: name_for(kind, x, key) for x in LANGS}


def visible_text(s):
    s = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", s, flags=re.S)
    s = re.sub(r"<[^>]+>", " ", s)
    return re.sub(r"\s+", " ", s)


problems, leftovers, nonconv = [], [], []
conv = outside_with_switcher = 0
NAV = re.compile(r'<nav[^>]*aria-label="Language · Idioma[^"]*"[^>]*>(.*?)</nav>', re.S)
# doc with a different count per language and no section map: one clear failure instead of dozens of false problems
ndoc = {l: 0 for l in LANGS}
for f in files:
    k, l, _ = classify(f)
    if k == "doc":
        ndoc[l] += 1
doc_without_map = not docp and len({n for n in ndoc.values() if n}) > 1
if doc_without_map:
    problems.append(("Doc-*", "page count differs by language (" + ", ".join(f"{l} {n}" for l, n in ndoc.items())
                     + "): pass --doc-pages with the start of each section"))

for f in files:
    s = open(os.path.join(proj, f), encoding="utf-8").read()
    kind, l, key = classify(f)
    for h in set(re.findall(r'href="([^"#?]+\.dc\.html)', s)):
        if h not in FS:
            problems.append((f, "broken link → " + h))
    nav = NAV.search(s)
    if kind == "screen" and not nav and "data-single-language" in s:
        kind = None   # single-language artboard with a reserved name, declared
    if not kind and nav and len(LANGS) > 1:
        # outside the naming convention, but with a switcher: the same naming rule applies (<base>[-LANG].dc.html)
        m = re.fullmatch(rf"(.+?)(?:-({SUF}))?\.dc\.html", f)
        kind, l, key = "screen", (m.group(2) or SB.upper()).lower(), m.group(1)
        outside_with_switcher += 1
    elif kind:
        conv += 1
    if not kind:
        nonconv.append(f)
        if STRICT:
            problems.append((f, "name outside the convention"))
        continue
    m = re.search(r'<html[^>]*\blang="([^"]+)"', s)
    if m and m.group(1) != HL[l]:
        problems.append((f, f"<html lang> = {m.group(1)}, expected {HL[l]}"))
    if not nav:
        if len(LANGS) > 1:   # a single-language package has no switcher
            problems.append((f, "no " + " · ".join(x.upper() for x in LANGS)
                             + " switcher (Main, M- and D- are names reserved for screens that exist in every language: "
                               "a single-language artboard uses another prefix or carries data-single-language on the root)"))
    else:
        if nav.group(1).count('aria-current="true"') != 1:
            problems.append((f, "switcher without exactly 1 aria-current"))
        if not (kind == "doc" and doc_without_map):
            exp = expected(kind, l, key)
            for x in LANGS:
                if x != l and f'href="{exp[x]}"' not in nav.group(1):
                    problems.append((f, f"switcher {x.upper()} should lead to {exp[x]}"))
    if "{{" in re.sub(r"<x-dc>.*?</x-dc>", "", s, flags=re.S):
        problems.append((f, "'{{' outside the template"))
    txt = visible_text(s)
    for other, pats in WORDS.items():
        if other == l:
            continue
        hits = sum(len(re.findall(p, txt)) for p in pats)
        if hits >= 3:
            leftovers.append((f, other, hits))

print("files", len(files), "· languages", " · ".join(x.upper() for x in LANGS), "· in the naming convention (Main, M-, D-, Pitch-, Doc-)", conv,
      "· outside the convention with a switcher", outside_with_switcher, "· single language (links only)", len(nonconv),
      "· problems", len(problems), "· possible language leftovers", len(leftovers))
if nonconv and len(nonconv) > (len(files) - len(nonconv)):
    print(f"  ! {len(nonconv)} of {len(files)} artboards exist in a single language: say so at delivery (the package is not complete in {len(LANGS)} languages)")
for f, p in problems[:200]:
    print("  ✗", f, p)
for f, o, n in leftovers[:60]:
    print("  ?", f, f"{n} {o.upper()} words (review: may be a proper name or a legal term)")
sys.exit(1 if problems else 0)
