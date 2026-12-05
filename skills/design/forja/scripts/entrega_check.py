# -*- coding: utf-8 -*-
"""Forja · entrega_check: o portão do workflow. Os outros gates medem as pranchas; este mede se os passos aconteceram (v2.16).

Nasceu na revisão do Salles Platform (2026-12-05): todos os gates por prancha davam 0 FAIL e mesmo assim faltavam a
análise visual de concorrentes, a passada de simplificar, o alinhamento fechado, o handoff enviado e metade da landing.
Um passo que só existe no texto da skill é pulado sob pressão; aqui cada passo deixa um arquivo, e a falta do arquivo
é falha.

Uso (a partir da pasta do build, a que tem build/, state/ e project/):
  python3 scripts/entrega_check.py --ws . --project project                 # antes de publicar
  python3 scripts/entrega_check.py --ws . --project project --fase final    # antes da mensagem de entrega
  … --render                                                                # mede também página de doc quase vazia e slide pela metade
  … --historico                                                             # produto com versões anteriores: exige fontes, paridade e features

O que confere:
  passos       referencias_visuais.py (>= 3 concorrentes de fora), simplificar (contagens antes e depois), gridlines
               (0 desvios ou cada um com porquê), anti_slop.md, avaliação às cegas, leis aprovadas, lentes
  landing      seções marcadas com data-sec: hero, prova, como-funciona, diferencial, planos, faq, cta-final;
               todo item do menu aponta para uma seção que existe
  amostra      as telas-amostra do app (M-*) contam uma história só: data-cenario igual, ou data-cenario-nota visível
  rascunho     nenhum marcador de rascunho no texto visível das telas ([A DEFINIR], "preço a confirmar", TODO)
  idiomas      quantas pranchas existem num idioma só (a entrega precisa dizer)
  doc e pitch  (--render) página de doc com menos de 12 % ocupado; slide com mais de 30 % vazio embaixo
  fase final   state/entrega.json: handoff_enviado, lista_de_produtos, fontes_listadas, pergunta_prototipo, guardado_em
Sai com código 1 se houver FAIL.
"""
import argparse, glob, json, os, re, sys

SECOES = ["hero", "prova", "como-funciona", "diferencial", "planos", "faq", "cta-final"]
FINAL = {
    "handoff_enviado": "os arquivos de handoff foram enviados ao usuário (não só gerados)",
    "lista_de_produtos": "a lista de todos os produtos Forja, com link, está na mensagem",
    "fontes_listadas": "a lista de Fontes com link está na mensagem",
    "pergunta_prototipo": "a pergunta do protótipo navegável foi feita",
    "guardado_em": "o build foi guardado fora da sessão (repositório ou pasta do usuário): diga onde",
}


def rd(p):
    try:
        return open(p, encoding="utf-8").read()
    except OSError:
        return None


def first(ws, *cands):
    for c in cands:
        p = os.path.join(ws, c)
        if os.path.exists(p) and os.path.getsize(p) > 0:
            return p
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ws", default=".")
    ap.add_argument("--project", nargs="+", default=["project"])
    ap.add_argument("--fase", choices=["pre", "final"], default="pre")
    ap.add_argument("--historico", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--secoes", default=",".join(SECOES))
    ap.add_argument("--fonts", default=os.environ.get("FORJA_FONTS", ""), help="pasta com local.css (padrão: <ws>/build/fonts)")
    a = ap.parse_args()
    ws = a.ws
    fails, warns, medidos = [], [], 0
    F = lambda i, m: fails.append((i, m))
    W = lambda i, m: warns.append((i, m))

    # ---------- passos do workflow
    passos = [
        ("preflight", ("state/preflight.json",), "pré-voo gravado"),
        ("diario", ("state/forja-log.md", "FORJA-LOG.md"), "diário do processo: desvios, custo, causa e correção"),
        ("referencias-visuais", ("build/referencias_visuais.py",), "análise visual dos concorrentes (opcoes-de-design.md §1)"),
        ("simplificar", ("state/simplificar.md", "build/simplificar.md"), "passada de simplificar com as contagens antes e depois"),
        ("gridlines", ("state/gridlines.json",), "alinhamento medido (desvios por tela)"),
        ("anti-slop", ("build/anti_slop.md",), "as 6 respostas do portão anti-slop"),
        ("leis", ("build/leis.py",), "leis do produto"),
        ("lentes", ("build/lentes.md",), "lentes das features (right-word)"),
        ("design-brief", ("build/design_brief.py",), "brief de design com as decisões"),
    ]
    for pid, cands, oque in passos:
        medidos += 1
        if not first(ws, *cands):
            F("passo-sem-registro", f"{pid}: falta {' ou '.join(cands)} ({oque})")
    rv = rd(os.path.join(ws, "build/referencias_visuais.py")) or ""
    if rv and len(re.findall(r"https?://", rv)) < 3:
        F("referencias-rasas", "referencias_visuais.py com menos de 3 concorrentes com URL: a análise é de produtos de fora, não das ferramentas internas do cliente")
    sp = rd(first(ws, "state/simplificar.md", "build/simplificar.md") or "") or ""
    if sp and not (re.search(r"antes", sp, re.I) and re.search(r"depois", sp, re.I) and re.search(r"\d", sp)):
        F("simplificar-sem-contagem", "simplificar: faltam as contagens antes e depois (elementos, ações primárias, cores, tamanhos)")
    gl = first(ws, "state/gridlines.json")
    if gl:
        g = json.load(open(gl))
        dv = g.get("desvios", None)
        if dv is None:
            F("gridlines-sem-total", "gridlines.json sem `desvios`")
        elif dv > 0 and len(g.get("justificados", [])) < dv:
            F("gridlines-aberto", f"{dv} desvios acima de 1 px e {len(g.get('justificados', []))} justificados: corrija no padding do contêiner")
    if not first(ws, "out/avaliacao/README.md", "state/avaliacao.md"):
        F("sem-avaliacao", "avaliador às cegas: falta out/avaliacao/README.md (ou state/avaliacao.md dizendo quem avaliou)")
    lz = rd(os.path.join(ws, "build/leis.py")) or ""
    if lz and re.search(r'status\s*=\s*"proposta"', lz):
        W("leis-propostas", f"{len(re.findall(r'status\s*=\s*\"proposta\"', lz))} leis ainda como proposta: liste na entrega")
    if a.historico:
        for n, oque in (("state/fontes.json", "inventário de fontes"), ("state/paridade.json", "destino de cada prancha antiga"),
                        ("state/features.json", "mapa de features")):
            medidos += 1
            if not first(ws, n):
                F("historico-sem-registro", f"{n}: {oque} (rode fontes_check.py)")

    # ---------- pranchas
    files = {}
    for p in a.project:
        for f in glob.glob(os.path.join(ws, p, "*.dc.html")) + glob.glob(os.path.join(p, "*.dc.html")):
            files[os.path.basename(f)] = f
    secoes = [x for x in a.secoes.split(",") if x]
    for n in sorted(files):
        if not re.fullmatch(r"(Main|D-Landing|S-Landing)(-[A-Z]{2})?\.dc\.html", n):
            continue
        src = open(files[n], encoding="utf-8").read()
        if "data-indice" in src:   # o Main de um canvas sem landing é um índice
            continue
        medidos += 1
        tem = set(re.findall(r'data-sec="([^"]+)"', src))
        falta = [x for x in secoes if x not in tem]
        if falta:
            F("landing-incompleta", f"{n}: sem a seção {', '.join(falta)} (marque cada seção com data-sec)")
        ids = set(re.findall(r'\bid="([^"]+)"', src)) | tem
        orf = [h for h in set(re.findall(r'<a\b[^>]*href="#([^"]+)"', src)) if h not in ids]
        if orf:
            F("menu-sem-secao", f"{n}: o menu aponta para #{', #'.join(sorted(orf)[:4])}, que não existe na página")
        fotos = re.findall(r'src="(/_blob/[^"]+)"', src)
        rep = sorted({f for f in fotos if fotos.count(f) > 1})
        if rep:
            W("foto-repetida", f"{n}: a mesma imagem aparece {max(fotos.count(f) for f in rep)} vezes na página")
    # marcador de rascunho no texto visível de uma tela (não vale para doc e pitch, onde "[A DEFINIR]" pode ser decisão pendente dita ao leitor)
    RASC = re.compile(r"\[[A-ZÁÉÍÓÚÂÊÔÃÕÇ][A-ZÁÉÍÓÚÂÊÔÃÕÇ ]{3,}\]|\[[^\]<]{0,80}(a confirmar|a definir)[^\]<]{0,20}\]|\b(preço|valor|texto) a (confirmar|definir)\b|lorem ipsum", re.I)
    TODO = re.compile(r"\bTODO\b|\bFIXME\b")   # só em maiúsculas: "todo mês" e "Todo" (ES) são texto normal
    nr = 0
    for n in sorted(files):
        if re.match(r"(Doc|Pitch|L-|Dir-|DS-|MAPA|PAR-)", n):
            continue
        src = open(files[n], encoding="utf-8").read()
        if "data-indice" in src or "data-interno" in src:
            continue
        vis = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", src, flags=re.S)
        vis = re.sub(r"<[^>]+>", " ", vis)
        m = RASC.search(vis) or TODO.search(vis)
        nr += 1
        if m:
            F("rascunho-na-tela", f"{n}: “{m.group(0)[:50]}” aparece para a pessoa; use um valor de exemplo e diga isso na nota da prancha")
    medidos += nr
    # amostra do app: uma história só
    por_idioma = {}
    for n in sorted(files):
        m = re.fullmatch(r"M-[A-Za-z0-9]+?(-[A-Z]{2})?\.dc\.html", n)
        if not m:
            continue
        src = open(files[n], encoding="utf-8").read()
        c = re.search(r'data-cenario="([^"]+)"', src)
        por_idioma.setdefault(m.group(1) or "", []).append((n, c.group(1) if c else None, "data-cenario-nota" in src))
    for lang, lst in por_idioma.items():
        medidos += len(lst)
        sem = [n for n, c, _ in lst if c is None]
        if sem:
            F("amostra-sem-cenario", f"{len(sem)} telas-amostra sem data-cenario (ex.: {sem[0]}): cada tela diz de quem são os dados")
            continue
        base = lst[0][1]
        fora = [n for n, c, nota in lst if c != base and not nota]
        if fora:
            F("amostra-mistura-cenarios", f"{', '.join(fora[:4])}: outra pessoa que não {base}, sem data-cenario-nota visível na tela")
    # idiomas
    uni = [n for n in files if not re.fullmatch(r"(Main|[MD]-[A-Za-z0-9]+?|Pitch|Doc)(-[A-Z]{2})?(-\d\d)?\.dc\.html", n)]
    if files and len(uni) > len(files) / 2:
        W("um-idioma-so", f"{len(uni)} de {len(files)} pranchas existem num idioma só: diga na entrega")

    # ---------- ocupação de doc e pitch
    if a.render:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        from preview import localize
        from playwright.sync_api import sync_playwright
        alvo = sorted(n for n in files if re.fullmatch(r"(Doc|Pitch)(-[A-Z]{2})?-\d\d\.dc\.html", n))
        ult = {}
        for n in alvo:
            ult[re.sub(r"\d\d\.dc\.html$", "", n)] = n
        with sync_playwright() as p:
            exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
            b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()
            for n in alvo:
                raw = open(files[n], encoding="utf-8").read()
                m = re.search(r'"\$preview": ?\{"width": ?(\d+), ?"height": ?(\d+)\}', raw)
                if not m:
                    continue
                w, h = int(m.group(1)), int(m.group(2))
                tmp = "/tmp/forja_entrega.html"
                fd = a.fonts or os.path.join(ws, "build", "fonts")
                if os.path.exists(os.path.join(fd, "local.css")):
                    html = localize(raw, os.path.abspath(fd))
                else:   # sem fontes locais: mede com a fonte do sistema (a ocupação muda pouco)
                    html = re.sub(r'<script type="text/x-dc".*?</script>', "", raw.replace('<script src="./support.js"></script>', ""), flags=re.S)
                open(tmp, "w", encoding="utf-8").write(html)
                pg = b.new_page(viewport={"width": w, "height": h}, reduced_motion="reduce")
                pg.goto("file://" + tmp); pg.evaluate("document.fonts.ready"); pg.wait_for_timeout(250)
                r = pg.evaluate("""() => {
                  const root = document.querySelector('x-dc > div') || document.body;
                  const area = root.querySelector('main') || root.children[1] || root;
                  const ar = area.getBoundingClientRect(); let top = 1e9, bot = -1e9, n = 0;
                  const tw = document.createTreeWalker(area, NodeFilter.SHOW_TEXT); let t;
                  while ((t = tw.nextNode())) { if (!t.textContent.trim()) continue; const el = t.parentElement;
                    if (!el || el.closest('header,footer,[data-rodape],[data-skip]')) continue;
                    const rg = document.createRange(); rg.selectNodeContents(t);
                    for (const q of rg.getClientRects()) { if (q.height < 2 || q.top > ar.top + 0.9 * ar.height) continue;   // rodapé do slide não conta
                      top = Math.min(top, q.top); bot = Math.max(bot, q.bottom); n++; } }
                  area.querySelectorAll('img,svg,table,figure,.phbox,.phwrap,[data-mock]').forEach(e => { const q = e.getBoundingClientRect();
                    if (q.height > 24 && !e.closest('header,footer')) { top = Math.min(top, q.top); bot = Math.max(bot, q.bottom); } });
                  return {h: ar.height, usado: n ? Math.max(0, bot - Math.max(top, ar.top)) : 0, baixo: n ? Math.max(0, ar.bottom - bot) : ar.height, capa: !!root.querySelector('[data-capa]') || root.querySelectorAll('h1').length > 0 && n < 14};
                }""")
                pg.close()
                medidos += 1
                capa = ("data-capa" in raw or n.endswith("-01.dc.html")) if n.startswith("Pitch") else r["capa"]
                if capa or n in ult.values():
                    continue
                if n.startswith("Doc") and r["usado"] < 0.12 * r["h"]:
                    F("pagina-quase-vazia", f"{n}: {round(100 * r['usado'] / r['h'])} % da página usado: junte com a anterior")
                elif n.startswith("Pitch") and r["baixo"] > 0.30 * r["h"]:
                    W("slide-pela-metade", f"{n}: {round(100 * r['baixo'] / r['h'])} % do slide vazio embaixo: componha o slide inteiro")
            b.close()

    # ---------- fase final
    if a.fase == "final":
        ej = {}
        ep = os.path.join(ws, "state/entrega.json")
        if os.path.exists(ep):
            ej = json.load(open(ep))
        for k, oque in FINAL.items():
            medidos += 1
            if not ej.get(k):
                F("entrega-incompleta", f"{k}: {oque}")
        for hf in ("DESIGN.md", "PRD.md", "CLAUDE.md"):
            if not first(ws, f"build/handoff/{hf}"):
                F("handoff-faltando", f"build/handoff/{hf}")

    print(f"entrega_check · fase {a.fase} · {medidos} itens medidos · {len(files)} pranchas")
    for i, m in fails:
        print(f"FAIL {i:26} {m}")
    for i, m in warns:
        print(f"WARN {i:26} {m}")
    print(f"\n{len(fails)} FAIL, {len(warns)} WARN")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
