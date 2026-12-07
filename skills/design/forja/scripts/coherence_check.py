# -*- coding: utf-8 -*-
"""Forja · coerencia_check: o que os gates por prancha não veem (v2.17). Contrato em references/coherence.md.

Cada prancha pode estar certa e o produto se desmentir de uma tela para a outra: o fluxo segue uma pessoa e o print
final é de outra, o total não é a soma das partes, o papel que não vê um dado aparece com ele na tela. Este gate lê o
texto que a pessoa vê em cada prancha (estado inicial, holes preenchidos) e confere contra a verdade única do projeto:

  build/scenarios.py   PESSOAS (quem aparece e os fatos de cada uma), FATOS (o que vale em qualquer tela: catálogo,
                      taxas, hoje), FLUXOS (pessoa, papel, pranchas na ordem, estado esperado em cada passo) e,
                      opcionais, MATRIZ (papel × dado) e SENSIVEIS (como cada dado sensível aparece no texto).
  cada prancha        data-scenario="<id da pessoa>", data-viewer-role="<papel de quem olha>", data-kind="notificacao|
                      bloqueio|widget" quando for o caso; data-coherence="livre" tira a prancha da conferência de fatos
                      (pior caso), data-coherence="fora" num elemento tira o trecho (calendário, gráfico).

Regras (FAIL, a não ser onde está escrito WARN):
  fluxo-sem-prancha · fluxo-pessoa · fluxo-papel · fluxo-estado (tem / nao) · fluxo-clique (vem) · fluxo-aparelho ·
  fluxo-sem-depois (o último passo diz o que se vê depois da última ação) · fluxo-sem-clique (WARN)
  valor-fora-dos-fatos · data-outside-facts      todo valor em dinheiro e toda data de uma prancha com data-scenario
  parcela-x-total · percentual-x-base · dia-da-semana
  contadores (data-count, data-item) · soma (data-sum, data-installment) · contadores-texto (WARN)
  aviso-indiscreto     notificação, tela de bloqueio ou widget com nome de pessoa junto de dado sensível
  papel-x-dado         nome + dado sensível numa tela de papel que a MATRIZ não autoriza (ou só com condição)
  cenario-desconhecido · sem-pessoas · sem-fluxos
Regras do produto: build/gates/coherence_rules.py, se existir, com `def regras(pranchas, cenarios, F, W)`.

Uso: python3 scripts/coherence_check.py --ws . --project app/project [plataforma/project …] [--json state/coherence.json]
     (num pacote em vários canvases, passe todas as pastas: a pessoa e os fatos são os mesmos em todos)
Sai com código 1 se houver FAIL. Imprime quantas pranchas, fluxos, passos e fatos mediu: 0 FAIL sem medir não vale.
"""
import argparse, datetime, glob, html, importlib.util, json, os, re, sys
from html.parser import HTMLParser

_S = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- verdade única


def carrega(path, nome):
    """Importa um módulo do projeto pelo caminho (a pasta dele entra no caminho de importação: cenarios pode importar irmãos)."""
    d = os.path.dirname(os.path.abspath(path))
    if d not in sys.path:
        sys.path.insert(0, d)
    spec = importlib.util.spec_from_file_location(nome, path)
    m = importlib.util.module_from_spec(spec); sys.modules[nome] = m; spec.loader.exec_module(m)
    return m


def como_data(v):
    """(dia, mês, ano) de uma tupla, de uma data ou de um texto AAAA-MM-DD; senão None."""
    if isinstance(v, (datetime.date, datetime.datetime)):
        return (v.day, v.month, v.year)
    if isinstance(v, (tuple, list)) and len(v) == 3 and all(isinstance(x, int) and not isinstance(x, bool) for x in v) \
            and 1 <= v[0] <= 31 and 1 <= v[1] <= 12 and v[2] >= 1900:
        return tuple(v)
    if isinstance(v, str):
        m = re.fullmatch(r"(\d{4})-(\d{2})-(\d{2})", v.strip())
        if m:
            return (int(m.group(3)), int(m.group(2)), int(m.group(1)))
    return None


def fatos_de(obj, valores=None, datas=None):
    """Junta todo número e toda data que existe dentro de uma estrutura (dict, lista, tupla), em qualquer nível."""
    valores = set() if valores is None else valores
    datas = set() if datas is None else datas
    d = como_data(obj)
    if d:
        datas.add(d)
    elif isinstance(obj, bool) or obj is None:
        pass
    elif isinstance(obj, (int, float)):
        valores.add(round(float(obj), 2))
    elif isinstance(obj, dict):
        for v in obj.values():
            fatos_de(v, valores, datas)
    elif isinstance(obj, (list, tuple, set)):
        for v in obj:
            fatos_de(v, valores, datas)
    return valores, datas


# ---------------------------------------------------------------- texto visível

BLOCO = {"p", "div", "li", "tr", "h1", "h2", "h3", "h4", "h5", "h6", "section", "article", "header", "footer", "nav", "main", "button",
         "label", "summary", "details", "dt", "dd", "figcaption", "table", "ul", "ol", "br", "blockquote", "form", "aside", "caption"}
MUDO = {"style", "script", "svg", "template", "helmet", "title"}
VAZIO = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}


class Texto(HTMLParser):
    """Blocos de texto visível, na ordem; pula estilo, script, svg, o que tem `hidden` e o que leva data-coherence="fora"."""

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.blocos, self.atual, self.pilha, self.attrs_txt, self.links, self.link = [], [], [], [], [], None
        self.marcas = []   # (atributo, chave, texto) de data-count, data-item, data-sum, data-installment
        self.marca = []

    def _fecha(self):
        t = re.sub(r"\s+", " ", "".join(self.atual)).strip()
        if t:
            self.blocos.append(t)
        self.atual = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        mudo = tag in MUDO or "hidden" in a or a.get("data-coherence") == "fora" or re.search(r"display\s*:\s*none", a.get("style") or "")
        if tag in BLOCO:
            self._fecha()
        for k in ("value", "alt", "aria-label", "placeholder"):
            if a.get(k) and not (tag == "input" and a.get("type") == "hidden"):
                self.attrs_txt.append(a[k])
        if tag == "input" and a.get("value") and a.get("type") not in ("hidden", "checkbox", "radio") and not self._mudo():
            self.atual.append(" " + a["value"] + " ")
        if tag == "td" or tag == "th":
            self.atual.append(" · ")
        self.atual.append(" ")   # fronteira de elemento separa: "<b>R$ 91,70</b><span>10% de…</span>" são dois textos, não "91,7010%"
        if self.link:
            self.link[1].append(" ")
        for m in self.marca:
            m[2].append(" ")
        if tag in VAZIO:
            self.marcas += [(k, a[k], a.get("alt") or "") for k in ("data-count", "data-item", "data-sum", "data-installment") if k in a]
            return
        self.pilha.append((tag, bool(mudo)))
        if tag == "a" and a.get("href"):
            self.link = [re.sub(r"[#?].*$", "", a["href"]), []]
        for k in ("data-count", "data-item", "data-sum", "data-installment"):
            if k in a:
                self.marca.append([k, a[k], [], len(self.pilha)])

    def handle_endtag(self, tag):
        for i in range(len(self.pilha) - 1, -1, -1):
            if self.pilha[i][0] == tag:
                del self.pilha[i:]
                break
        for m in [m for m in self.marca if m[3] > len(self.pilha)]:
            self.marcas.append((m[0], m[1], re.sub(r"\s+", " ", "".join(m[2])).strip())); self.marca.remove(m)
        self.atual.append(" ")
        if self.link:
            self.link[1].append(" ")
        for m in self.marca:
            m[2].append(" ")
        if tag == "a" and self.link:
            self.links.append((self.link[0], re.sub(r"\s+", " ", "".join(self.link[1])).strip())); self.link = None
        if tag in BLOCO:
            self._fecha()

    def _mudo(self):
        return any(m for _, m in self.pilha)

    def handle_data(self, data):
        if self._mudo():
            return
        self.atual.append(data)
        if self.link:
            self.link[1].append(data)
        for m in self.marca:
            m[2].append(data)


def le_pranchas(pastas):
    """{(canvas, nome): prancha}. O estado inicial vem do renderVals() da lógica (node), como nos gates de layout."""
    sys.path.insert(0, _S)
    import preview as P, overlap_check as O
    sys.path.remove(_S); sys.path.append(_S)
    import tempfile
    js = os.path.join(tempfile.gettempdir(), "forja_coer_ctx_%d.js" % os.getpid()); open(js, "w").write(O.CTX_JS)
    out = {}
    for p in pastas:
        ap = os.path.abspath(p)
        canvas = os.path.basename(os.path.dirname(ap)) if os.path.basename(ap) == "project" else os.path.basename(ap)
        for f in sorted(glob.glob(os.path.join(p, "*.dc.html"))):
            src = open(f, encoding="utf-8").read(); nome = os.path.basename(f)[:-8]
            m = re.search(r"<x-dc>(.*)</x-dc>", src, re.S)
            corpo = m.group(1) if m else src
            if "{{" in corpo or "<sc-" in corpo:
                try:
                    corpo = P.fill(corpo, O.ctx_of(f, js))
                except Exception:
                    corpo = re.sub(r"\{\{[^}]*\}\}", " ", corpo)
            tx = Texto(); tx.feed(corpo); tx.close(); tx._fecha()
            g = lambda rx: (re.search(rx, src) or [None, ""])[1]
            w = re.search(r'"\$preview": ?\{"width": ?(\d+)', src)
            out[(canvas, nome)] = dict(nome=nome, canvas=canvas, arquivo=f, src=src, blocos=tx.blocos, texto=" ".join(tx.blocos),
                                       tudo=" ".join(tx.blocos + tx.attrs_txt), links=tx.links, marcas=tx.marcas,
                                       cenario=g(r'data-scenario="([^"]*)"'), papel=g(r'data-viewer-role="([^"]*)"'), tipo=g(r'data-kind="([^"]*)"'),
                                       condicao=g(r'data-condition="([^"]*)"'), livre='data-coherence="livre"' in src,
                                       titulo=g(r"<title>([^<]*)</title>"), largura=int(w.group(1)) if w else 0,
                                       lang=(g(r'<html[^>]*\blang="([a-zA-Z]{2})') or "pt").lower())
    try:
        os.remove(js)
    except OSError:
        pass
    return out


# ---------------------------------------------------------------- dinheiro e datas no texto

MOEDA = r"(?:R\$|US\$|A\$|C\$|€|£|\$|CHF)"
NUM = r"\d{1,3}(?:[.,\u00a0\u202f]\d{3})+(?:[.,]\d{1,2})?|\d+(?:[.,]\d{1,2})?"
RX_DIN = re.compile(rf"(?:{MOEDA})\s?({NUM})|({NUM})\s?(?:€|EUR\b|CHF\b)")
MESES = {
    "pt": "janeiro fevereiro março abril maio junho julho agosto setembro outubro novembro dezembro|jan fev mar abr mai jun jul ago set out nov dez",
    "en": "january february march april may june july august september october november december|jan feb mar apr may jun jul aug sep oct nov dec",
    "es": "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre|ene feb mar abr may jun jul ago sep oct nov dic",
    "de": "januar februar märz april mai juni juli august september oktober november dezember|jan feb mär apr mai jun jul aug sep okt nov dez",
}
SEMANA = {   # segunda = 0; abreviação ou nome inteiro, nunca um prefixo solto ("terminar" não é terça)
    "pt": ["seg(?:unda)?(?:-feira)?", "ter(?:[çc]a)?(?:-feira)?", "qua(?:rta)?(?:-feira)?", "qui(?:nta)?(?:-feira)?", "sex(?:ta)?(?:-feira)?", "s[áa]b(?:ado)?", "dom(?:ingo)?"],
    "en": ["mon(?:day)?", "tue(?:s|sday)?", "wed(?:nesday)?", "thu(?:r|rs|rsday)?", "fri(?:day)?", "sat(?:urday)?", "sun(?:day)?"],
    "es": ["lun(?:es)?", "mar(?:tes)?", "mi[ée](?:rcoles)?", "jue(?:ves)?", "vie(?:rnes)?", "s[áa]b(?:ado)?", "dom(?:ingo)?"],
    "de": ["mo(?:ntag)?", "di(?:enstag)?", "mi(?:ttwoch)?", "do(?:nnerstag)?", "fr(?:eitag)?", "sa(?:mstag)?", "so(?:nntag)?"],
}


def numero(t, lang):
    t = re.sub(r"[\u00a0\u202f\s]", "", t)
    dec, mil = (".", ",") if lang == "en" else (",", ".")
    if dec not in t and mil in t and len(t.rsplit(mil, 1)[1]) != 3:   # "34.90" num texto em português: é decimal
        dec, mil = mil, dec
    return round(float(t.replace(mil, "").replace(dec, ".")), 2)


def dinheiro(t, lang):
    """[(valor, início, fim, texto)] de cada valor em dinheiro."""
    return [(numero(m.group(1) or m.group(2), lang), m.start(), m.end(), m.group(0)) for m in RX_DIN.finditer(t)]


def datas(t, lang):
    """[((dia, mês, ano ou None), início, fim, texto)] de cada data com dia e mês."""
    nomes = {}
    for grupo in MESES.get(lang, MESES["pt"]).split("|"):
        for i, n in enumerate(grupo.split()):
            nomes[n] = i + 1
    alt = "|".join(sorted(nomes, key=len, reverse=True))
    out = []
    for m in re.finditer(rf"\b(\d{{1,2}})(?:º|°|\.)?\s+(?:de\s+)?({alt})\b\.?(?:,?\s+(?:de\s+)?((?:19|20)\d{{2}})\b)?", t, re.I):
        out.append(((int(m.group(1)), nomes[m.group(2).lower()], int(m.group(3)) if m.group(3) else None), m.start(), m.end(), m.group(0)))
    if lang == "en":
        for m in re.finditer(rf"\b({alt})\b\.?\s+(\d{{1,2}})(?:st|nd|rd|th)?\b(?:,?\s+((?:19|20)\d{{2}})\b)?", t, re.I):
            out.append(((int(m.group(2)), nomes[m.group(1).lower()], int(m.group(3)) if m.group(3) else None), m.start(), m.end(), m.group(0)))
    for m in re.finditer(r"\b(\d{1,2})[/.](\d{1,2})[/.](\d{4})\b", t):
        a, b = int(m.group(1)), int(m.group(2))
        d, mes = (b, a) if lang == "en" and "/" in m.group(0) else (a, b)
        if 1 <= d <= 31 and 1 <= mes <= 12:
            out.append(((d, mes, int(m.group(3))), m.start(), m.end(), m.group(0)))
    return [(x[0], x[1], x[2], x[3].rstrip(".,")) for x in out if 1 <= x[0][0] <= 31]


def perto(v, conjunto, tol=0.006):
    return any(abs(v - f) <= tol for f in conjunto)


# ---------------------------------------------------------------- o gate

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ws", default=".")
    ap.add_argument("--scenarios", default="", help="padrão: <ws>/build/scenarios.py")
    ap.add_argument("--project", nargs="*", default=[], help="pastas project (todas as do pacote); padrão: <ws>/project ou <ws>/*/project")
    ap.add_argument("--json", default="")
    a = ap.parse_args()
    ws = a.ws
    achados, por_regra, medidos = [], {}, 0

    def F(regra, prancha, msg):
        achados.append(("FAIL", regra, prancha, msg)); por_regra[regra] = por_regra.get(regra, 0) + 1

    def W(regra, prancha, msg):
        achados.append(("WARN", regra, prancha, msg))

    cpath = a.scenarios or os.path.join(ws, "build", "scenarios.py")
    if not os.path.exists(cpath):
        print(f"FAIL sem-verdade-unica  {cpath} não existe: pessoas, fatos e fluxos de exemplo moram num arquivo só (references/coherence.md)")
        sys.exit(1)
    CN = carrega(cpath, "cenarios")
    pv = os.path.join(os.path.dirname(cpath), "privacidade.py")
    PV = carrega(pv, "privacidade") if os.path.exists(pv) else None
    pega = lambda nome, padrao: getattr(CN, nome, getattr(PV, nome, padrao) if PV else padrao)
    PESSOAS, FLUXOS = getattr(CN, "PESSOAS", {}), getattr(CN, "FLUXOS", [])
    MATRIZ, SENS = pega("MATRIZ", {}), pega("SENSIVEIS", {})
    if not PESSOAS:
        F("sem-pessoas", "scenarios.py", "PESSOAS vazio ou ausente: declare quem aparece nas telas e os fatos de cada uma")
    if not FLUXOS:
        F("sem-fluxos", "scenarios.py", "FLUXOS vazio ou ausente: declare cada fluxo (pessoa, papel, pranchas na ordem, estado em cada passo)")
    gv, gd = fatos_de(getattr(CN, "FATOS", {}))
    hoje = como_data(getattr(CN, "HOJE", None))
    if hoje:
        gd.add(hoje)
    ref = datetime.date(hoje[2], hoje[1], hoje[0]) if hoje else datetime.date.today()

    def anos_de(d, mes):
        """Data sem ano na tela: vale o ano que a põe perto do HOJE da história (de ~6 meses antes a ~13 depois)."""
        out = []
        for y in (ref.year - 1, ref.year, ref.year + 1):
            try:
                if -200 <= (datetime.date(y, mes, d) - ref).days <= 400:
                    out.append(y)
            except ValueError:
                pass
        return out or [ref.year]
    fatos = {k: fatos_de(v) for k, v in PESSOAS.items()}
    nomes = sorted({str(v.get("nome", "")).strip() for v in PESSOAS.values() if isinstance(v, dict) and v.get("nome")}, key=len, reverse=True)
    primeiros = sorted({n.split()[0] for n in nomes if len(n.split()[0]) >= 3})
    tem_nome = lambda t: next((n for n in nomes + primeiros if re.search(r"(?<!\w)" + re.escape(n) + r"(?!\w)", t)), None)

    pastas = a.project or ([os.path.join(ws, "project")] if os.path.isdir(os.path.join(ws, "project")) else sorted(glob.glob(os.path.join(ws, "*", "project"))))
    B = le_pranchas(pastas)
    por_nome = {}
    for (cv, n), b in B.items():
        por_nome.setdefault(n, []).append(b)

    def acha(nome, canvas=None):
        c = [b for b in por_nome.get(nome, []) if not canvas or b["canvas"] == canvas]
        return c[0] if c else None

    # ---------- 1. fluxos: a mesma pessoa, o mesmo papel, o mesmo aparelho, e o estado que segue do clique
    npassos = 0
    for fx in FLUXOS:
        fid = fx.get("id") or fx.get("pasta") or "?"
        passos = fx.get("passos", [])
        if not fx.get("tarefa"):
            W("fluxo-sem-tarefa", fid, "sem `tarefa`: é o texto que a avaliação às cegas entrega, escrito como a pessoa falaria")
        ant, larg = None, set()
        for i, st in enumerate(passos):
            npassos += 1; medidos += 1
            n = st.get("prancha") or st.get("id")
            b = acha(n, fx.get("canvas"))
            if not b:
                F("fluxo-sem-prancha", n, f"{fid}, passo {i + 1}: a prancha não existe" + (f" no canvas {fx['canvas']}" if fx.get("canvas") else "")); ant = None
                continue
            larg.add(b["largura"])
            pes = st["pessoa"] if "pessoa" in st else fx.get("pessoa")
            if pes is not None:
                medidos += 1
                ok = {pes} | set(fx.get("pessoas", []))
                if pes == "" and b["cenario"]:
                    pass   # passo declarado sem pessoa (entrada, página pública): a prancha pode ter ou não
                elif pes and not b["cenario"]:
                    F("fluxo-pessoa", n, f"{fid}, passo {i + 1}: a prancha não diz de quem são os dados (falta data-scenario=\"{pes}\")")
                elif pes and b["cenario"] not in ok:
                    F("fluxo-pessoa", n, f"{fid}, passo {i + 1}: o fluxo segue “{pes}” e a prancha é de “{b['cenario']}”")
            pap = st["papel"] if "papel" in st else fx.get("papel")
            if pap is not None and (pap or b["papel"]):
                medidos += 1
                if (b["papel"] or "") != pap:
                    F("fluxo-papel", n, f"{fid}, passo {i + 1}: a prancha é do papel “{b['papel'] or 'nenhum'}”; o passo é de “{pap or 'nenhum (tela de entrada)'}”")
            for t in st.get("tem", []):
                medidos += 1
                if t not in b["tudo"]:
                    F("fluxo-estado", n, f"{fid}, passo {i + 1}: falta “{t}”, que segue do passo anterior")
            for t in st.get("nao", []):
                medidos += 1
                if t in b["tudo"]:
                    F("fluxo-estado", n, f"{fid}, passo {i + 1}: “{t}” não podia estar aqui ainda")
            if i > 0 and ant:
                rot = [lab for href, lab in ant["links"] if os.path.basename(href) == n + ".dc.html"]
                if st.get("vem"):
                    medidos += 1
                    if not any(st["vem"] in r for r in rot):
                        F("fluxo-clique", n, f"{fid}, passo {i + 1}: em {ant['nome']} não há “{st['vem']}” levando a esta tela (links para cá: {[r[:40] for r in rot[:3]] or 'nenhum'})")
                elif not st.get("salto"):
                    W("fluxo-sem-clique", n, f"{fid}, passo {i + 1}: diga a ação que traz a pessoa até aqui (vem=\"rótulo\") ou o motivo do salto (salto=\"…\")")
            ant = b
        medidos += 2
        if len(larg) > 1 and not fx.get("larguras"):
            F("fluxo-aparelho", fid, f"o fluxo mistura larguras {sorted(larg)}: a pessoa usa um aparelho só (ou declare larguras=[…] com o motivo)")
        if passos and not passos[-1].get("tem"):
            F("fluxo-sem-depois", fid, "o último passo não declara `tem`: falta dizer o que a pessoa vê depois da última ação (a tela do depois existe?)")

    # ---------- 2. fatos por pessoa, contas, calendário, contadores
    livres = 0
    for (cv, n), b in sorted(B.items()):
        lang, t = b["lang"], b["texto"]
        din, dts = dinheiro(t, lang), datas(t, lang)
        parcelas = []   # (n, valor, posição)
        for m in re.finditer(r"\b(\d{1,2})\s?x\s+(?:de\s+|of\s+|à\s+|zu\s+je\s+)?", t):   # "6x de R$ …"; "12 × R$ …" é conta, não parcela
            v = next((d for d in din if d[1] == m.end()), None)
            if v:
                parcelas.append((int(m.group(1)), v[0], v[1], m.start()))
        # parcela × n = total da mesma tela
        for np_, v, pos, ini in parcelas:
            if re.search(r"(?i)juros|interest|zinsen|inter[eé]s", t[ini:ini + 90]):
                continue
            outros = [d[0] for d in din if d[1] != pos and d[0] > v + 0.005]
            if not outros:
                continue
            medidos += 1
            if not any(abs(np_ * v - o) <= 0.005 * np_ + 0.006 for o in outros):
                F("parcela-x-total", n, f"{np_}x de {v:.2f} = {np_ * v:.2f}, e nenhum valor da tela é esse total (a tela mostra {sorted(set(outros))[:5]})")
        # percentual × base = valor, no mesmo bloco
        for bl in b["blocos"]:
            dv = dinheiro(bl, lang)
            for m in re.finditer(r"(?<![\d.,])(\d{1,3}(?:[.,]\d+)?)\s?%\s+(?:de|do|da|sobre|of|on|von|auf|del)\s+(?:o\s+|a\s+)?", bl):
                base = next((d for d in dv if d[1] == m.end()), None)
                outros = [d[0] for d in dv if base and d[1] != base[1]]
                if not base or not outros:
                    continue
                medidos += 1
                esp = round(float(m.group(1).replace(",", ".")) / 100 * base[0], 2)
                if not any(abs(o - esp) <= 0.011 or abs(o - (base[0] - esp)) <= 0.011 for o in outros):
                    F("percentual-x-base", n, f"{m.group(1)}% de {base[0]:.2f} = {esp:.2f} (ou {base[0] - esp:.2f} com o desconto); o bloco mostra {outros[:4]}: “{bl[:80]}”")
        # dia da semana × data
        wd = SEMANA.get(lang, SEMANA["pt"])
        for (d, mes, ano), ini, fim, txt in dts:
            antes = t[max(0, ini - 18):ini].lower()
            m = re.search(r"(?<!\w)(" + "|".join(wd) + r")\.?,?\s*(?:dia\s+|den\s+|the\s+)?$", antes)
            if not m:
                continue
            medidos += 1
            dia = next(i for i, w in enumerate(wd) if re.fullmatch(w, m.group(1)))
            ok, cand = False, [ano] if ano else anos_de(d, mes)
            for y in cand:
                try:
                    ok = ok or datetime.date(y, mes, d).weekday() == dia
                except ValueError:
                    pass
            if not ok:
                F("dia-da-semana", n, f"“{m.group(1)}, {txt}” não bate com o calendário de {' nem de '.join(map(str, cand))}" + ("" if hoje or ano else " (declare HOJE em scenarios.py para fixar o ano)"))
        # contadores declarados
        conta, itens, soma, partes = {}, {}, {}, {}
        for attr, k, tx in b["marcas"]:
            if attr == "data-item":
                itens[k] = itens.get(k, 0) + 1
            elif attr == "data-count":
                de = re.search(r"\b(\d+)\s+(?:de|of|von)\s+(\d+)\b", tx)
                num = re.search(r"\d+(?:[.,]\d{3})*", tx)
                zero = re.search(r"(?i)\b(nenhum|nenhuma|zero|none|no|kein\w*|ningún|ninguna)\b", tx)
                v = (int(de.group(2)), int(de.group(1))) if de else ((int(re.sub(r"\D", "", num.group(0))), None) if num else ((0, None) if zero else None))
                if v:
                    conta.setdefault(k, []).append((v, tx))
            else:
                dv = dinheiro(tx, lang); num = re.search(NUM, tx)
                v = dv[0][0] if dv else (numero(num.group(0), lang) if num else None)
                if v is not None:
                    (soma if attr == "data-sum" else partes).setdefault(k, []).append(v)
        for k, vs in conta.items():
            medidos += 1
            if len({v[0][0] for v in vs}) > 1:
                F("contadores", n, f"“{k}” aparece com números diferentes na mesma tela: " + " × ".join(f"“{tx[:30]}”" for _, tx in vs[:4]))
            if k in itens:
                total, mostrando = vs[0][0]
                esperado = mostrando if mostrando is not None else total
                if itens[k] != esperado:
                    F("contadores", n, f"“{vs[0][1][:30]}” e a tela lista {itens[k]} item(ns) de “{k}” (ou diga “mostrando X de N”)")
        for k, tot in soma.items():
            if k in partes:
                medidos += 1
                if abs(sum(partes[k]) - tot[0]) > 0.011:
                    F("soma", n, f"“{k}”: as {len(partes[k])} partes somam {sum(partes[k]):.2f} e o total da tela é {tot[0]:.2f}")
        for m in re.finditer(r"(?i)\b(?:nenhum|nenhuma|0|zero|none|kein\w*)\s+([a-zà-ú]{5,})", t):
            raiz = re.sub(r"(s|es)$", "", m.group(1).lower())
            m2 = re.search(r"(?i)\b([1-9]\d*)\s+" + re.escape(raiz) + r"(?:s|es)?\b", t)
            if m2:
                W("contadores-texto", n, f"“{m.group(0)}” e “{m2.group(0)}” na mesma tela: confira se falam do mesmo conjunto (marque com data-count para o gate medir)")
        # fatos da pessoa
        pes = b["cenario"]
        if b["livre"]:
            livres += 1
        elif pes:
            if pes not in PESSOAS:
                F("cenario-desconhecido", n, f"data-scenario=\"{pes}\" não está em PESSOAS")
            else:
                pvals, pdts = fatos[pes][0] | gv, fatos[pes][1] | gd
                pos_parc = {p[2] for p in parcelas}
                for v, ini, fim, txt in din:
                    medidos += 1
                    if v == 0 or ini in pos_parc or perto(v, pvals):
                        continue
                    if v == int(v) and not re.search(r"[.,]\d{1,2}$", txt) and any(abs(f - v) < 0.5 for f in pvals):
                        continue   # valor mostrado sem centavos
                    F("valor-fora-dos-fatos", n, f"{txt} não está nos fatos de “{pes}” nem em FATOS: o valor sai de scenarios.py, não é digitado na tela")
                for (d, mes, ano), ini, fim, txt in dts:
                    medidos += 1
                    if not any(fd[0] == d and fd[1] == mes and (ano is None or fd[2] == ano) for fd in pdts):
                        F("data-outside-facts", n, f"{txt} não está nos fatos de “{pes}” nem em FATOS (nem é HOJE)")

    # ---------- 3. avisos, tela de bloqueio e widget; papel × dado
    if (MATRIZ or any(b["tipo"] for b in B.values())) and not SENS:
        W("sem-sensiveis", "scenarios.py", "SENSIVEIS ausente: sem ele o gate não mede aviso indiscreto nem papel × dado")
    sens_rx = {k: [re.compile(x, re.I) for x in v] for k, v in SENS.items()}
    NEGA = re.compile(r"(?i)(?<!\w)(não|nao|nunca|nem|ninguém|fechad[oa]s?|not|never|kein\w*|nicht|tampoco|jamás)(?!\w)")
    mz = {str(k).casefold(): v for k, v in MATRIZ.items()}
    for (cv, n), b in sorted(B.items()):
        frases = [f for bl in b["blocos"] for f in re.split(r"(?<=[.!?;])\s+", bl)]
        afirma = [f for f in frases if not NEGA.search(f)]
        marca = lambda dado: next((m.group(0) for f in afirma for rx in sens_rx.get(dado, []) for m in [rx.search(f)] if m), None)
        aviso = b["tipo"] in ("notificacao", "notificação", "bloqueio", "widget", "push") or re.match(r"N-", n) \
            or re.search(r"(?i)notifica|tela de bloqueio|lock ?screen|widget|\bpush\b", b["titulo"])
        if aviso and sens_rx:
            medidos += 1
            quem = tem_nome(b["texto"])
            dado = next((d for d in sens_rx if marca(d)), None)
            if quem and dado:
                F("aviso-indiscreto", n, f"aviso com o nome “{quem}” junto de dado sensível ({dado}: “{marca(dado)[:40]}”): quem está ao lado do aparelho lê; diga só que há algo para ver")
        papel = (b["papel"] or "").casefold()
        if MATRIZ and b["papel"]:
            if papel not in mz:
                W("papel-desconhecido", n, f"data-viewer-role=\"{b['papel']}\" não está na MATRIZ")
                continue
            pessoa = bool(b["cenario"] and str(PESSOAS.get(b["cenario"], {}).get("nome", ""))) or bool(tem_nome(b["texto"]))
            for dado, ve in mz[papel].items():
                if ve is True or dado not in sens_rx:
                    continue
                medidos += 1
                achou = marca(dado)
                if not achou or not pessoa:
                    continue
                if ve is False or ve is None:
                    F("papel-x-dado", n, f"o papel “{b['papel']}” não vê “{dado}” na matriz, e a tela traz “{achou[:40]}” junto de uma pessoa")
                elif dado not in re.split(r"[ ,]+", b["condicao"] or ""):
                    F("papel-x-dado", n, f"o papel “{b['papel']}” só vê “{dado}” com condição ({ve}); a tela traz “{achou[:40]}” sem declarar o caso (data-condition=\"{dado}\" e a condição dita na tela)")

    # ---------- 4. regras do produto
    rp = os.path.join(os.path.dirname(cpath), "gates", "coherence_rules.py")
    proprias = 0
    if os.path.exists(rp):
        try:
            R = carrega(rp, "coerencia_regras")
            antes = len(achados)
            proprias = R.regras({n: b for (cv, n), b in B.items()} if len({cv for cv, _ in B}) == 1 else {f"{cv}/{n}": b for (cv, n), b in B.items()}, CN, F, W) or 0
            medidos += int(proprias) if isinstance(proprias, int) else len(achados) - antes
        except Exception as e:   # regra quebrada não pode virar 0 FAIL
            F("regras-do-projeto", "coherence_rules.py", f"erro ao rodar regras(): {type(e).__name__}: {e}")

    nf = sum(1 for x in achados if x[0] == "FAIL"); nw = len(achados) - nf
    print(f"coerencia_check · {len(B)} pranchas em {len(pastas)} pasta(s) · {len(PESSOAS)} pessoas · {len(FLUXOS)} fluxos ({npassos} passos) · {medidos} fatos medidos"
          + (f" · {livres} pranchas livres (data-coherence)" if livres else "") + (f" · regras do produto: {rp}" if os.path.exists(rp) else ""))
    vistos = {}
    for lvl, regra, pr, msg in sorted(achados, key=lambda x: (x[0] != "FAIL", x[1], x[2])):
        vistos[(lvl, regra)] = vistos.get((lvl, regra), 0) + 1
        if vistos[(lvl, regra)] <= 25:
            print(f"{lvl:4} {regra:22} {pr}: {msg}")
    for (lvl, regra), k in vistos.items():
        if k > 25:
            print(f"{lvl:4} {regra:22} … e mais {k - 25} (lista completa no --json)")
    print(f"\n{nf} FAIL, {nw} WARN")
    if medidos == 0:
        print("AVISO: nada foi medido (0 FAIL sem medir não vale): confira as pastas e o scenarios.py")
    if a.json:
        os.makedirs(os.path.dirname(os.path.abspath(a.json)), exist_ok=True)
        json.dump({"quando": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"), "pranchas": len(B), "pessoas": len(PESSOAS), "fluxos": len(FLUXOS),
                   "passos": npassos, "medidos": medidos, "fail": nf, "warn": nw, "por_regra": por_regra,
                   "achados": [dict(nivel=l, regra=r, prancha=p, msg=m) for l, r, p, m in achados]}, open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
