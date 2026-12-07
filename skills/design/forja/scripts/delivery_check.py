# -*- coding: utf-8 -*-
"""Forja · entrega_check: o portão do workflow. Os outros gates medem as pranchas; este mede se os passos aconteceram (v2.16).

Nasceu na revisão de um produto real (2026-12-05): todos os gates por prancha davam 0 FAIL e mesmo assim faltavam a
análise visual de concorrentes, a passada de simplificar, o alinhamento fechado, o handoff enviado e metade da landing.
Um passo que só existe no texto da skill é pulado sob pressão; aqui cada passo deixa um arquivo, e a falta do arquivo
é falha.

Uso (a partir da pasta do build, a que tem build/, state/ e project/):
  python3 scripts/delivery_check.py --ws . --phase inicio                     # antes do primeiro canvas de telas (v2.17)
  python3 scripts/delivery_check.py --ws . --project project                 # antes de publicar
  python3 scripts/delivery_check.py --ws . --project project --phase final    # antes da mensagem de entrega
  … --canvas app --project app/project                                      # pacote em vários canvases: um por vez
  … --render                                                                # mede também página de doc quase vazia e slide pela metade
  … --history                                                             # produto com versões anteriores: exige fontes, paridade e features
  … --sections hero,planos,faq                                                # seções exigidas na landing; sem valor = a lista padrão; "" = nenhuma

Fases. `inicio` confere o que pertence à primeira etapa e vale para o produto inteiro: pré-voo, diário, progresso,
referências visuais, brief de design, leis, lentes e a verdade única (build/scenarios.py com pessoas e fluxos). Roda
antes de qualquer canvas de telas: pesquisa deixada para o fim aparece como o mesmo FAIL em toda etapa seguinte, e um
FAIL que se repete deixa de ser lido. `pre` relê esses registros no workspace (nada se repete por canvas) e
acrescenta os do canvas: simplificar, gridlines, anti-slop, coerência e avaliação às cegas. `final` acrescenta a entrega,
uma vez por workspace, mesmo com vários canvases.

O que confere:
  passos       visual_references.py (>= 3 concorrentes de fora), build/taste.md (bloco de gosto das opções, v3.1),
               state/pieces.json (as opções em peças reais, v3.2),
               simplificar (contagens antes e depois), gridlines
               (0 desvios ou cada um com porquê), anti_slop.md, avaliação às cegas, leis aprovadas, lentes,
               scenarios.py, state/coherence.json (saída do coherence_check.py, com 0 FAIL), state/progress.md
  landing      seções marcadas com data-sec: hero, prova, como-funciona, diferencial, planos, faq, cta-final;
               todo item do menu aponta para uma seção que existe
  amostra      as telas-amostra do app (M-*) contam uma história só: data-scenario igual, ou data-scenario-note visível
  rascunho     nenhum marcador de rascunho nem frase de bastidor no texto visível das telas ([A DEFINIR], "preço a
               confirmar", TODO, "valor de exemplo", "a confirmar com")
  altura       nenhuma prancha acima de --max-height (8000 px, o limite do tipo Design): divide-se em duas, não se corta
  idiomas      quantas pranchas existem num idioma só (a entrega precisa dizer)
  doc e pitch  (--render) página de doc com menos de 12 % ocupado; slide com mais de 30 % vazio embaixo
  fase final   state/delivery.json: handoff_enviado, lista_de_produtos, fontes_listadas, pergunta_prototipo, guardado_em
Sai com código 1 se houver FAIL.
"""
import argparse, glob, json, os, re, sys

SECOES = ["hero", "prova", "como-funciona", "diferencial", "planos", "faq", "cta-final"]
FINAL = {
    "handoff_enviado": "os arquivos de handoff chegaram ao usuário (enviados, ou copiados para a pasta dele com a cópia confirmada), não só gerados",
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
    ap.add_argument("--phase", choices=["inicio", "pre", "final"], default="pre")
    ap.add_argument("--canvas", default="", help="pacote em vários canvases: o nome deste (app, plataforma…); os registros por canvas são procurados com o sufixo -<canvas> antes do nome comum")
    ap.add_argument("--history", action="store_true")
    ap.add_argument("--render", action="store_true")
    ap.add_argument("--sections", nargs="?", const=",".join(SECOES), default=",".join(SECOES),
                    help="seções exigidas na landing, separadas por vírgula; sem valor = a lista padrão (%(const)s); \"\" = nenhuma")
    ap.add_argument("--max-height", type=int, default=8000, help="altura máxima de uma prancha em px (o tipo Design aceita até 8000)")
    ap.add_argument("--fonts", default=os.environ.get("FORJA_FONTS", ""), help="pasta com local.css (padrão: <ws>/build/fonts)")
    a = ap.parse_args()
    ws = a.ws
    fails, warns, medidos = [], [], 0
    F = lambda i, m: fails.append((i, m))
    W = lambda i, m: warns.append((i, m))
    cv = a.canvas
    do_canvas = lambda *nomes: tuple(x for n in nomes for x in ((re.sub(r"(\.\w+)$", rf"-{cv}\1", n), n) if cv else (n,)))

    # ---------- passos do workflow
    # (id, candidatos, o que é, pertence à primeira etapa?)
    passos = [
        ("preflight", ("state/preflight.json",), "pré-voo gravado", True),
        ("diario", ("state/forja-log.md", "FORJA-LOG.md"), "diário do processo: desvios, custo, causa e correção", True),
        ("progresso", ("state/progress.md",), "o que está feito e o que falta, por etapa: é por onde a retomada começa", True),
        ("referencias-visuais", ("build/visual_references.py",), "análise visual dos concorrentes (design-options.md §1)", True),
        ("design-brief", ("build/design_brief.py",), "brief de design com as decisões", True),
        ("pecas", ("state/pieces.json",), "as 5 opções em peças reais, conferidas com o pieces_check.py --json (references/option-pieces.md); produto começado antes da v3.2: dispense com state/pieces.json {\"dispensado\": \"motivo\"}", True),
        ("gosto", ("build/taste.md",), "bloco de gosto (Feels / Rules / Swaps / Avoid) das opções de design, conferido com o taste_check.py; produto começado antes da v3.1: o bloco da opção escolhida", True),
        ("leis", ("build/laws.py",), "leis do produto", True),
        ("lentes", ("build/lenses.md",), "lentes das features (right-word)", True),
        ("verdade-unica", ("build/scenarios.py",), "pessoas, fatos e fluxos de exemplo num arquivo só (references/coherence.md)", True),
        ("simplificar", do_canvas("state/simplify.md", "build/simplify.md"), "passada de simplificar com as contagens antes e depois", False),
        ("gridlines", do_canvas("state/gridlines.json"), "alinhamento medido (desvios por tela)", False),
        ("anti-slop", do_canvas("build/anti_slop.md"), "as 6 respostas do portão anti-slop", False),
        ("coerencia", ("state/coherence.json",), "saída do coherence_check.py --json (fluxos, fatos por pessoa, contas, papel × dado)", False),
    ]
    for pid, cands, oque, primeira in passos:
        if a.phase == "inicio" and not primeira:
            continue
        medidos += 1
        if not first(ws, *cands):
            depois = " · pertence à primeira etapa: rode --phase inicio antes do primeiro canvas de telas" if primeira and a.phase != "inicio" else ""
            F("passo-sem-registro", f"{pid}: falta {' ou '.join(cands)} ({oque}){depois}")
    rv = rd(os.path.join(ws, "build/visual_references.py")) or ""
    if rv and len(re.findall(r"https?://", rv)) < 3:
        F("referencias-rasas", "visual_references.py com menos de 3 concorrentes com URL: a análise é de produtos de fora, não das ferramentas internas do cliente")
    cn = rd(os.path.join(ws, "build/scenarios.py")) or ""
    if cn and not (re.search(r"^PESSOAS\s*=", cn, re.M) and re.search(r"^FLUXOS\s*(=|\+=)", cn, re.M)):
        F("verdade-unica-sem-contrato", "build/scenarios.py sem PESSOAS ou sem FLUXOS: o gate de coerência e os prints da avaliação leem dali (references/coherence.md)")
    lz = rd(os.path.join(ws, "build/laws.py")) or ""
    if lz and re.search(r'status\s*=\s*"proposta"', lz):
        W("leis-propostas", f"{len(re.findall(r'status\s*=\s*\"proposta\"', lz))} leis ainda como proposta: liste na entrega")
    pj = first(ws, "state/pieces.json")
    if pj:
        c = json.load(open(pj, encoding="utf-8"))
        if c.get("dispensado"):
            W("pecas-dispensadas", f"state/pieces.json dispensa as peças das opções: {str(c['dispensado'])[:80]}")
        elif c.get("fail", 1) > 0:
            F("pecas-abertas", f"state/pieces.json com {c.get('fail', '?')} FAIL: corrija as opções e rode o pieces_check.py --json de novo")
        elif not c.get("medidos"):
            F("pecas-vazias", "state/pieces.json não mediu nada (0 FAIL sem medir não vale)")
    if a.history:
        for n, oque in (("state/sources.json", "inventário de fontes"), ("state/parity.json", "destino de cada prancha antiga"),
                        ("state/features.json", "mapa de features")):
            medidos += 1
            if not first(ws, n):
                F("historico-sem-registro", f"{n}: {oque} (rode sources_check.py)")
    if a.phase == "inicio":
        print(f"entrega_check · fase inicio · {medidos} itens medidos (o que vale para o produto inteiro, antes das telas)")
        for i, m in fails:
            print(f"FAIL {i:26} {m}")
        for i, m in warns:
            print(f"WARN {i:26} {m}")
        print(f"\n{len(fails)} FAIL, {len(warns)} WARN")
        sys.exit(1 if fails else 0)
    sp = rd(first(ws, *do_canvas("state/simplify.md", "build/simplify.md")) or "") or ""
    if sp and not (re.search(r"antes", sp, re.I) and re.search(r"depois", sp, re.I) and re.search(r"\d", sp)):
        F("simplificar-sem-contagem", "simplificar: faltam as contagens antes e depois (elementos, ações primárias, cores, tamanhos)")
    gl = first(ws, *do_canvas("state/gridlines.json"))
    if gl:
        g = json.load(open(gl))
        dv = g.get("desvios", None)
        if dv is None:
            F("gridlines-sem-total", "gridlines.json sem `desvios`")
        elif dv > 0 and len(g.get("justificados", [])) < dv:
            F("gridlines-aberto", f"{dv} desvios acima de 1 px e {len(g.get('justificados', []))} justificados: corrija no padding do contêiner")
    cj = first(ws, "state/coherence.json")
    if cj:
        c = json.load(open(cj, encoding="utf-8"))
        if c.get("fail", 1) > 0:
            F("coerencia-aberta", f"state/coherence.json com {c.get('fail', '?')} FAIL: corrija na verdade única e rode o coherence_check.py de novo")
        elif not c.get("medidos"):
            F("coerencia-vazia", "state/coherence.json não mediu nada (0 FAIL sem medir não vale)")
    # avaliação às cegas: material (README), relatório de quem avaliou (EVALUATION.md) e registro achado por achado
    pasta = [f"out/evaluation-{cv}"] if cv else sorted({os.path.relpath(os.path.dirname(x), ws) for x in glob.glob(os.path.join(ws, "out/evaluation*/README.md"))}) or ["out/evaluation"]
    mat = [d for d in pasta if first(ws, d + "/README.md")]
    rel = [d for d in pasta if first(ws, d + "/EVALUATION.md")]
    reg = first(ws, "state/evaluation.md")
    medidos += 1
    if not mat and not reg:
        F("sem-avaliacao", f"avaliador às cegas: falta {pasta[0]}/README.md (prints.py --flows gera o material; molde em references/blind-evaluation.md) ou state/evaluation.md dizendo quem avaliou")
    elif mat and not rel and not reg:
        W("avaliacao-nao-feita", f"{', '.join(mat)}: material pronto e nenhum relatório (EVALUATION.md): a avaliação ainda não aconteceu; diga na entrega")
    elif rel and not reg:
        (F if a.phase == "final" else W)("avaliacao-sem-registro", f"{', '.join(rel)}/EVALUATION.md existe e state/evaluation.md não: registre achado por achado (corrigido, em parte, em aberto com o motivo)")

    # ---------- pranchas
    files = {}
    for p in a.project:
        for f in glob.glob(os.path.join(ws, p, "*.dc.html")) + glob.glob(os.path.join(p, "*.dc.html")):
            files[os.path.basename(f)] = f
    secoes = [x.strip() for x in a.sections.split(",") if x.strip()]
    # altura: o tipo Design aceita prancha de até 8000 px; acima disso ela não publica, e cortar conteúdo para caber é perda
    for n in sorted(files):
        m = re.search(r'"\$preview": ?\{"width": ?(\d+), ?"height": ?(\d+)\}', open(files[n], encoding="utf-8").read())
        if m:
            medidos += 1
            if int(m.group(2)) > a.max_height:
                F("prancha-alta-demais", f"{n}: {m.group(2)} px (limite {a.max_height}): divida em duas pranchas com a costura dita na nota (“continua em …”); não corte conteúdo para caber")
    for n in sorted(files):
        if not re.fullmatch(r"(Main|D-Landing|S-Landing)(-[A-Z]{2})?\.dc\.html", n):
            continue
        src = open(files[n], encoding="utf-8").read()
        if "data-index-page" in src:   # o Main de um canvas sem landing é um índice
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
    # frase de bastidor: o que quem construiu diria a quem aprova, escrito na tela de quem usa (v2.17)
    BAST = re.compile(r"\b(valor|valores|regra|regras|preço|preços) de exemplo\b|\ba (confirmar|definir|validar) com\b|\bainda não (definid|decidid)[oa]s?\b|\bpergunta para (o|a) (cliente|time|jurídico)\b|\bexample (value|price)s?\b|\bto be confirmed\b", re.I)
    nr = 0
    for n in sorted(files):
        if re.match(r"(Doc|Pitch|L-|Dir-|DS-|MAPA|PAR-)", n):
            continue
        src = open(files[n], encoding="utf-8").read()
        if "data-index-page" in src or "data-internal" in src:
            continue
        vis = re.sub(r"<(script|style)[^>]*>.*?</\1>", " ", src, flags=re.S)
        vis = re.sub(r"<[^>]+>", " ", vis)
        m = RASC.search(vis) or TODO.search(vis)
        nr += 1
        if m:
            F("rascunho-na-tela", f"{n}: “{m.group(0)[:50]}” aparece para a pessoa; use um valor de exemplo e diga isso na nota da prancha")
        elif BAST.search(vis):
            F("rascunho-na-tela", f"{n}: frase de bastidor na tela (“{BAST.search(vis).group(0)[:50]}”): quem usa o produto não lê recado de quem construiu; o aviso vai na nota da prancha, fora da tela (página interna do pacote, como decisões ou flow com notas, leva data-internal na raiz)")
    medidos += nr
    # amostra do app: uma história só
    por_idioma = {}
    for n in sorted(files):
        m = re.fullmatch(r"M-[A-Za-z0-9]+?(-[A-Z]{2})?\.dc\.html", n)
        if not m:
            continue
        src = open(files[n], encoding="utf-8").read()
        c = re.search(r'data-scenario="([^"]+)"', src)
        por_idioma.setdefault(m.group(1) or "", []).append((n, c.group(1) if c else None, "data-scenario-note" in src))
    for lang, lst in por_idioma.items():
        medidos += len(lst)
        sem = [n for n, c, _ in lst if c is None]
        if sem:
            F("amostra-sem-cenario", f"{len(sem)} telas-amostra sem data-scenario (ex.: {sem[0]}): cada tela diz de quem são os dados")
            continue
        base = lst[0][1]
        fora = [n for n, c, nota in lst if c != base and not nota]
        if fora:
            F("amostra-mistura-cenarios", f"{', '.join(fora[:4])}: outra pessoa que não {base}, sem data-scenario-note visível na tela")
    # idiomas
    uni = [n for n in files if not re.fullmatch(r"(Main|[MD]-[A-Za-z0-9]+?|Pitch|Doc)(-[A-Z]{2})?(-\d\d)?\.dc\.html", n)]
    if files and len(uni) > len(files) / 2:
        W("um-idioma-so", f"{len(uni)} de {len(files)} pranchas existem num idioma só: diga na entrega")

    # ---------- ocupação de doc e pitch
    if a.render:
        _S = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, _S)
        from preview import localize, aviso_sem_fontes
        sys.path.remove(_S); sys.path.append(_S)
        from playwright.sync_api import sync_playwright
        fd = a.fonts or os.path.join(ws, "build", "fonts")
        com_fontes = bool(a.fonts) or os.path.exists(os.path.join(fd, "local.css"))   # --fonts dado e quebrado: o localize para com a mensagem
        if not com_fontes:
            aviso_sem_fontes()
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
                tmp = f"/tmp/forja_entrega_{os.getpid()}.html"
                if com_fontes:
                    html = localize(raw, fd)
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
                    if (!el || el.closest('header,footer,[data-footer],[data-skip]')) continue;
                    const rg = document.createRange(); rg.selectNodeContents(t);
                    for (const q of rg.getClientRects()) { if (q.height < 2 || q.top > ar.top + 0.9 * ar.height) continue;   // rodapé do slide não conta
                      top = Math.min(top, q.top); bot = Math.max(bot, q.bottom); n++; } }
                  area.querySelectorAll('img,svg,table,figure,.phbox,.phwrap,[data-mock]').forEach(e => { const q = e.getBoundingClientRect();
                    if (q.height > 24 && !e.closest('header,footer')) { top = Math.min(top, q.top); bot = Math.max(bot, q.bottom); } });
                  return {h: ar.height, usado: n ? Math.max(0, bot - Math.max(top, ar.top)) : 0, baixo: n ? Math.max(0, ar.bottom - bot) : ar.height, capa: !!root.querySelector('[data-cover]') || root.querySelectorAll('h1').length > 0 && n < 14};
                }""")
                pg.close()
                medidos += 1
                capa = ("data-cover" in raw or n.endswith("-01.dc.html")) if n.startswith("Pitch") else r["capa"]
                if capa or n in ult.values():
                    continue
                if n.startswith("Doc") and r["usado"] < 0.12 * r["h"]:
                    F("pagina-quase-vazia", f"{n}: {round(100 * r['usado'] / r['h'])} % da página usado: junte com a anterior")
                elif n.startswith("Pitch") and r["baixo"] > 0.30 * r["h"]:
                    W("slide-pela-metade", f"{n}: {round(100 * r['baixo'] / r['h'])} % do slide vazio embaixo: componha o slide inteiro")
            b.close()

    # ---------- fase final
    if a.phase == "final":
        ej = {}
        ep = os.path.join(ws, "state/delivery.json")
        if os.path.exists(ep):
            ej = json.load(open(ep))
        for k, oque in FINAL.items():
            medidos += 1
            if not ej.get(k):
                F("entrega-incompleta", f"{k}: {oque}")
        for hf in ("DESIGN.md", "PRD.md", "CLAUDE.md"):
            if not first(ws, f"build/handoff/{hf}"):
                F("handoff-faltando", f"build/handoff/{hf}")
        if not first(ws, "state/published.json"):
            W("sem-publicado", "state/published.json não existe: batch.py --mark grava canvas, lote, versão e sha de cada arquivo (é o que diz o que está no ar sem listar o canvas)")

    print(f"entrega_check · fase {a.phase} · {medidos} itens medidos · {len(files)} pranchas")
    for i, m in fails:
        print(f"FAIL {i:26} {m}")
    for i, m in warns:
        print(f"WARN {i:26} {m}")
    print(f"\n{len(fails)} FAIL, {len(warns)} WARN")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
