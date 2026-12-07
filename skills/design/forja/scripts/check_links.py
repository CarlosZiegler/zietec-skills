# -*- coding: utf-8 -*-
# Forja · checa links, seletor de idioma, <html lang> e sobras de idioma num project/ com vários idiomas.
# uso: python3 check_links.py <pasta project> [--langs en,pt,de] [--screen-base en] [--doc-base pt]
#                                             [--doc-pages build/doc_pages.json] [--strict 1]
# --langs       os idiomas do pacote, na ordem do seletor (padrão en,pt,de). Qualquer conjunto: pt,en,es · en,fr …
# --screen-base idioma das telas sem sufixo (padrão: o primeiro de --langs)
# --doc-base    idioma do doc e do pitch sem sufixo (padrão: pt se estiver em --langs, senão o primeiro)
# Convenção de nomes:
#   telas:  <Base>.dc.html no idioma-base das telas; <Base>-EN/-PT/-ES….dc.html nos outros
#   pitch:  Pitch-NN.dc.html (base) · Pitch-EN-NN · Pitch-ES-NN
#   doc:    Doc-NN.dc.html (base) · Doc-EN-NN · Doc-ES-NN
# doc_pages.json = {"start": {"pt": {"s01": 3, ...}, "en": {...}}}: início de cada seção por idioma. É obrigatório quando o
# doc tem contagem de páginas diferente por idioma (o seletor leva ao início da mesma seção, não à mesma página).
# Prefixos reservados: Main, M- e D- (telas-amostra mobile e desktop) existem em TODOS os idiomas do pacote e levam o
# seletor. Uma prancha de um idioma só não usa esses prefixos (tema escuro: E-Escuro-…, não D-…); se precisar usar,
# leva data-single-language na raiz e fica só com os links conferidos.
# Pranchas fora da convenção (app completo, flows, estados) têm os links conferidos; a que traz o seletor de idioma
# tem o seletor conferido também (um atual, e cada idioma levando a <nome>-<IDIOMA>.dc.html), desde a v2.17. As que
# existem num idioma só são contadas à parte; com --strict 1 viram falha.
# O resumo separa: "na convenção" (nome reservado), "fora da convenção com seletor" e "um idioma só".
# Antes da v2.16 os idiomas eram fixos em EN · PT · DE e todo pacote com outro conjunto precisava de uma cópia local.
import os, re, sys, json

args = sys.argv[1:]
proj = args[0] if args and not args[0].startswith("--") else "."
opt = dict(zip(args[1::2], args[2::2])) if len(args) > 1 else {}
LANGS = [x.strip().lower() for x in opt.get("--langs", "en,pt,de").split(",") if x.strip()]
SB = opt.get("--screen-base", LANGS[0]).lower()
DB = opt.get("--doc-base", "pt" if "pt" in LANGS else LANGS[0]).lower()
ESTRITO = opt.get("--strict", "0") == "1"
docp = json.load(open(opt["--doc-pages"])) if "--doc-pages" in opt else None
for b, nome in ((SB, "--screen-base"), (DB, "--doc-base")):
    if b not in LANGS:
        sys.exit(f"{nome} {b} não está em --langs {','.join(LANGS)}")
HLMAP = {"pt": "pt-BR", "en": "en", "de": "de", "es": "es", "fr": "fr", "it": "it", "nl": "nl"}
HL = {l: HLMAP.get(l, l) for l in LANGS}
WORDS_ALL = {  # palavras frequentes que denunciam texto no idioma errado (ajuste para o produto)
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
conv = fora_com_seletor = 0
NAV = re.compile(r'<nav[^>]*aria-label="Language · Idioma[^"]*"[^>]*>(.*?)</nav>', re.S)
# doc com contagem diferente por idioma e sem mapa de seções: uma falha clara em vez de dezenas de falsos problemas
ndoc = {l: 0 for l in LANGS}
for f in files:
    k, l, _ = classify(f)
    if k == "doc":
        ndoc[l] += 1
doc_sem_mapa = not docp and len({n for n in ndoc.values() if n}) > 1
if doc_sem_mapa:
    problems.append(("Doc-*", "contagem de páginas diferente por idioma (" + ", ".join(f"{l} {n}" for l, n in ndoc.items())
                     + "): passe --doc-pages com o início de cada seção"))

for f in files:
    s = open(os.path.join(proj, f), encoding="utf-8").read()
    kind, l, key = classify(f)
    for h in set(re.findall(r'href="([^"#?]+\.dc\.html)', s)):
        if h not in FS:
            problems.append((f, "link quebrado → " + h))
    nav = NAV.search(s)
    if kind == "screen" and not nav and "data-single-language" in s:
        kind = None   # prancha de um idioma só com nome reservado, declarada
    if not kind and nav and len(LANGS) > 1:
        # fora da convenção de nomes, mas com seletor: vale a mesma regra de nome (<base>[-IDIOMA].dc.html)
        m = re.fullmatch(rf"(.+?)(?:-({SUF}))?\.dc\.html", f)
        kind, l, key = "screen", (m.group(2) or SB.upper()).lower(), m.group(1)
        fora_com_seletor += 1
    elif kind:
        conv += 1
    if not kind:
        nonconv.append(f)
        if ESTRITO:
            problems.append((f, "nome fora da convenção"))
        continue
    m = re.search(r'<html[^>]*\blang="([^"]+)"', s)
    if m and m.group(1) != HL[l]:
        problems.append((f, f"<html lang> = {m.group(1)}, esperado {HL[l]}"))
    if not nav:
        if len(LANGS) > 1:   # pacote de um idioma só não tem seletor
            problems.append((f, "sem seletor " + " · ".join(x.upper() for x in LANGS)
                             + " (Main, M- e D- são nomes reservados para telas que existem em todos os idiomas: "
                               "prancha de um idioma só usa outro prefixo ou leva data-single-language na raiz)"))
    else:
        if nav.group(1).count('aria-current="true"') != 1:
            problems.append((f, "seletor sem exatamente 1 aria-current"))
        if not (kind == "doc" and doc_sem_mapa):
            exp = expected(kind, l, key)
            for x in LANGS:
                if x != l and f'href="{exp[x]}"' not in nav.group(1):
                    problems.append((f, f"seletor {x.upper()} deveria levar a {exp[x]}"))
    if "{{" in re.sub(r"<x-dc>.*?</x-dc>", "", s, flags=re.S):
        problems.append((f, "'{{' fora do template"))
    txt = visible_text(s)
    for other, pats in WORDS.items():
        if other == l:
            continue
        hits = sum(len(re.findall(p, txt)) for p in pats)
        if hits >= 3:
            leftovers.append((f, other, hits))

print("arquivos", len(files), "· idiomas", " · ".join(x.upper() for x in LANGS), "· na convenção de nomes (Main, M-, D-, Pitch-, Doc-)", conv,
      "· fora da convenção com seletor", fora_com_seletor, "· um idioma só (só links)", len(nonconv),
      "· problemas", len(problems), "· possíveis sobras de idioma", len(leftovers))
if nonconv and len(nonconv) > (len(files) - len(nonconv)):
    print(f"  ! {len(nonconv)} de {len(files)} pranchas existem num idioma só: diga isso na entrega (o pacote não está inteiro em {len(LANGS)} idiomas)")
for f, p in problems[:200]:
    print("  ✗", f, p)
for f, o, n in leftovers[:60]:
    print("  ?", f, f"{n} palavras {o.upper()} (revise: pode ser nome próprio ou termo legal)")
sys.exit(1 if problems else 0)
