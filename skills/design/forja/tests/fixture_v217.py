# -*- coding: utf-8 -*-
"""Forja · test products of v2.17, each in its own folder so the counts of fixture.py are left alone:

  fonts/         one artboard that uses a downloaded font and four font folders: good, without the file, with the file
                 corrupted, and none (so the gate stops with a message instead of measuring with the fallback font)
  extras/        screen-reader-only text, a closed <details>, a real clip, an artboard that is too tall
  shift/         a layout shift on load, declared and undeclared
  links/         reserved prefix, a declared single-language artboard, a switcher outside the naming convention
  slop/          a long table (the gate must not take seconds) and a screen class that repeats a kit name
  figures/       figure inventory of the whole package with only one canvas passed
  fstate/        keepers × left out; features of two surfaces
  delivery/      minimal workspace for the phases of delivery_check
  coh-ok/        coherent mini-product (a clinic's schedule): 2 canvases, 2 flows, role × data matrix
  coh-bad/       the same with one planted error of each family
  batch/         a canvas of 6 artboards to publish in batches

The clinic mini-product (coh-ok, coh-bad) is written in Brazilian Portuguese on purpose: it exercises the locale parsing
of coherence_check.py ("R$ 1.200", "seg, 15 mar", "6x de R$ 200,00", "10% de").

Usage: python3 tests/fixture_v217.py <folder>
"""
import glob, json, os, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixture import board, KIT   # the same artboard template

EMPTY = "class Component extends DCLogic { renderVals() { return {}; } }"


def write(folder, name, src):
    os.makedirs(folder, exist_ok=True)
    open(os.path.join(folder, name), "w", encoding="utf-8").write(src)


def root(src, attrs):
    """Puts attributes on the root of the artboard (the <div> right after </helmet>)."""
    return src.replace("</helmet>\n<div ", "</helmet>\n<div " + attrs + " ", 1)


# ---------------------------------------------------------------- fonts
def fonts(out):
    proj = os.path.join(out, "fonts", "project")
    src = board("Font", """<h1 style="margin: 0; font-size: 34px; font-family: 'Forja Test', sans-serif">Orders of the day</h1>
<p style="margin: 0; font-family: 'Forja Test', sans-serif">Text measured with the product font.</p>""", EMPTY)
    src = src.replace("<helmet>", '<helmet>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Forja+Test&display=block">', 1)
    write(proj, "F-Font.dc.html", src)
    css = "@font-face {\n  font-family: 'Forja Test';\n  font-style: normal;\n  font-weight: 400;\n  font-display: block;\n  src: url(f0.ttf) format('truetype');\n}\n"
    ttf = sorted(glob.glob("/usr/share/fonts/**/*.ttf", recursive=True) + glob.glob("/Library/Fonts/*.ttf") + glob.glob("/System/Library/Fonts/Supplemental/*.ttf"))
    ok = os.path.join(out, "fonts", "fonts-ok")
    if ttf:   # a real font for the good case; with none on the system, the good-case test is skipped
        os.makedirs(ok, exist_ok=True)
        shutil.copy(ttf[0], os.path.join(ok, "f0.ttf")); write(ok, "local.css", css)
    write(os.path.join(out, "fonts", "fonts-missing"), "local.css", css)             # declares f0.ttf, which does not exist
    bad = os.path.join(out, "fonts", "fonts-bad")
    write(bad, "local.css", css); open(os.path.join(bad, "f0.ttf"), "wb").write(b"this is not a font" * 40)
    return bool(ttf)


# ---------------------------------------------------------------- extras
def extras(out):
    proj = os.path.join(out, "extras", "project")
    css = ".sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.card{overflow:hidden;border-radius:20px;background:#fff;padding:16px}.pil{display:inline-block;max-width:120px;overflow:hidden;white-space:nowrap;border-radius:999px;background:#e6f2ed;padding:4px 10px}"
    write(proj, "X-Hidden.dc.html", board("Hidden", """<div class="card"><h1 style="margin: 0; font-size: 28px">Payment code</h1>
<p class="sr" role="status">The code was copied to the clipboard and is valid for thirty minutes from now</p>
<p style="margin: 0">Copy it and pay in your bank app.</p></div>
<details><summary style="min-height: 44px">Delivery fee</summary><p style="margin: 0; position: absolute; left: 20px; top: 24px; width: 350px">Closed content that, if measured, would land on top of the title and pass the fold on a short artboard.</p></details>""",
        EMPTY, extra_css=css))
    write(proj, "X-Clip.dc.html", board("Clip", """<h1 style="margin: 0; font-size: 28px">Week</h1>
<span class="pil">Week 2 of 4 of the German study plan</span>""", EMPTY, extra_css=css))
    shift = lambda mark: board("Shift", f"""<h1 style="margin: 0; font-size: 28px">Parity</h1>
<div{mark}><sc-if value="{{{{ loading }}}}" hint-placeholder-val="{{{{ true }}}}"><div style="height: 40px; background: #e5e7eb; border-radius: 12px"></div></sc-if>
<sc-if value="{{{{ ready }}}}" hint-placeholder-val="{{{{ false }}}}"><div style="height: 420px; background: #fff; border-radius: 20px; padding: 16px">Table that re-wraps</div></sc-if>
<p style="margin: 0; font-size: 22px">Text that moves down when the table grows, with enough lines for the shift to count as a real shift in the browser's measurement.</p></div>""",
        """class Component extends DCLogic {
  componentDidMount() { setTimeout(() => this.setState({ ready: true }), 400); }
  renderVals() { const s = this.state || {}; return { loading: !s.ready, ready: !!s.ready }; }
}""")
    write(os.path.join(out, "shift", "project"), "X-Shift-declared.dc.html", shift(' data-shift="intentional"'))
    write(os.path.join(out, "shift", "project"), "X-Shift.dc.html", shift(""))
    write(proj, "X-Tall.dc.html", board("Tall", """<h1 style="margin: 0; font-size: 28px">Long landing</h1>""", EMPTY, w=390, h=9000))
    write(proj, "X-Backstage.dc.html", board("Backstage", """<h1 style="margin: 0; font-size: 28px">Plans</h1>
<p style="margin: 0">Shipping is free above €200 (sample value, to be confirmed with finance).</p>""", EMPTY))


# ---------------------------------------------------------------- links
def links(out):
    proj = os.path.join(out, "links", "project")
    nav = lambda current, pt, en: ('<nav aria-label="Language · Idioma">'
                                   + (f'<span aria-current="true">PT</span><a href="{en}" hreflang="en" lang="en">EN</a>' if current == "pt"
                                      else f'<a href="{pt}" hreflang="pt-BR" lang="pt">PT</a><span aria-current="true">EN</span>') + "</nav>")
    screen = lambda title, body, lang="pt-BR": board(title, f'<h1 style="margin: 0">{title}</h1>{body}', EMPTY, lang=lang)
    write(proj, "Main.dc.html", screen("Entrada", nav("pt", "Main.dc.html", "Main-EN.dc.html")))
    write(proj, "Main-EN.dc.html", screen("Start", nav("en", "Main.dc.html", "Main-EN.dc.html"), "en"))
    write(proj, "D-Dark.dc.html", screen("Painel escuro", "<p>Tema escuro, um idioma, com o prefixo reservado.</p>"))
    write(proj, "D-Theme.dc.html", root(screen("Painel no tema do plano", "<p>Um idioma, declarado.</p>"), "data-single-language"))
    write(proj, "EB-001.dc.html", screen("Código", nav("pt", "EB-001.dc.html", "EB-001-EN.dc.html")))
    write(proj, "EB-001-EN.dc.html", screen("Code", nav("en", "EB-002.dc.html", "EB-001-EN.dc.html"), "en"))   # PT leads to the wrong screen
    write(proj, "EB-002.dc.html", screen("Ganhos", "<p>Um idioma.</p>"))


# ---------------------------------------------------------------- slop
def slop(out):
    proj = os.path.join(out, "slop", "project")
    rows = "".join(f"<tr><td>PL-{i}</td><td>Old artboard number {i} with a reasonable destination text</td><td>equivalent</td></tr>" for i in range(4000))
    write(proj, "PAR-Long.dc.html", board("Parity", f'<h2 style="margin: 0">Parity</h2><table style="font-variant-numeric: tabular-nums"><tbody>{rows}</tbody></table>',
                                          EMPTY, w=1440, h=7000))
    write(os.path.join(out, "slop"), "kit_base.css", KIT)
    write(proj, "S-Collide.dc.html", board("Collide", '<h1 style="margin: 0">Plans</h1><p class="lnk">Plan line</p>', EMPTY,
                                           extra_css=".sk-plan .lnk{display:inline-block;padding:4px 10px;border-radius:999px;background:#e6f2ed}"))
    write(proj, "S-Prefix.dc.html", board("Prefix", '<h1 style="margin: 0">Plans</h1><p class="sk-line">Plan line</p>', EMPTY,
                                          extra_css=".sk-line{color:#4a505a}"))


# ---------------------------------------------------------------- figures, sources_check, delivery_check
def state(out):
    f = os.path.join(out, "figures")
    img = '<img src="/_blob/0123456789abcdef0123456789abcdef" alt="Photo" width="300" height="200">'
    for i in range(1, 3):
        write(os.path.join(f, "panel", "project"), f"PL-{i}.dc.html", board("Panel", img, EMPTY))
    for i in range(1, 9):
        write(os.path.join(f, "app", "project"), f"AP-{i}.dc.html", board("App", img, EMPTY))
    figs = [dict(id=f"fig-{i}", kind="person", artboards=[f"AP-{i}"], reviewed="ok: hands and face are right") for i in range(1, 9)]
    figs += [dict(id=f"fig-p{i}", kind="person", artboards=[f"PL-{i}"], reviewed="ok") for i in range(1, 3)]
    write(os.path.join(f, "state"), "figures.json", json.dumps({"figures": figs}, ensure_ascii=False))
    write(os.path.join(f, "state"), "preflight.json", json.dumps({"agent": {"codex": "ok"}}))

    s = os.path.join(out, "fstate")
    write(os.path.join(s, "state"), "proof.md", "# Extraction\n" + "requirement line read from the source\n" * 20)
    write(os.path.join(s, "state"), "sources.json", json.dumps({"sources": [dict(id="f01", kind="file", title="Briefing", status="read", proof="state/proof.md", items=12)]}))
    write(os.path.join(s, "state"), "features.json", json.dumps({"features": [
        dict(id="F-01", name="Buy", surface="app", source=["f01"], status="v1", screens=["AP-1"], flows=["01"]),
        dict(id="F-02", name="Front-desk queue", surface="panel", source=["f01"], status="v1", screens=["PL-9"], flows=["02"])]}))
    write(os.path.join(s, "state"), "keepers.json", json.dumps({"keepers": [
        dict(id="g1", file="AP-1", quote="this screen turned out great"),
        dict(id="g2", file="testimonials-section", status="out", quote="")]}, ensure_ascii=False))
    write(os.path.join(s, "state"), "left-out.json", json.dumps({"items": [
        dict(id="x1", what="Second testimonial of the landing on the phone", reason="the artboard passed the height limit; it lives on the Testimonials page", source="M-Landing"),
        dict(id="x2", what="List above the screenshot")]}, ensure_ascii=False))
    write(os.path.join(s, "app", "project"), "AP-1.dc.html", board("App", "<h1>Buy</h1>", EMPTY))

    e = os.path.join(out, "delivery")
    write(os.path.join(e, "state"), "preflight.json", "{}")
    write(os.path.join(e, "state"), "forja-log.md", "# Log\n| 1 | today | start | — | — | — | — | — |\n")
    write(os.path.join(e, "build"), "laws.py", "LAWS = []\n")
    main_ = board("Home", "".join(f'<section data-sec="{x}"><h2 style="margin: 0">{x}</h2></section>' for x in ("hero", "proof", "plans")), EMPTY)
    write(os.path.join(e, "project"), "Main.dc.html", main_)
    shutil.copy(os.path.join(out, "extras", "project", "X-Tall.dc.html"), os.path.join(e, "project", "X-Tall.dc.html"))
    shutil.copy(os.path.join(out, "extras", "project", "X-Backstage.dc.html"), os.path.join(e, "project", "X-Backstage.dc.html"))


# ---------------------------------------------------------------- coherence
SCENARIOS = '''# -*- coding: utf-8 -*-
"""Single source of truth of the test mini-product (a clinic's schedule): who appears, the facts of each person and the flows."""
TODAY = (10, 3, 2027)                      # a Wednesday
RATE = 25.00
PACKAGE = 1200.00
PEOPLE = {
    "ana": dict(name="Ana Souza", total=PACKAGE, period=round(PACKAGE + 12 * RATE, 2), referral=round(0.10 * PACKAGE, 2),
                paid_on=(10, 3, 2027), valid_until=(10, 3, 2028), appointment=(15, 3, 2027)),
    "bia": dict(name="Bia Lima", total=780.00, paid_on="2027-03-09"),
    "team": dict(name=""),                  # team screens with no person in focus
}
FACTS = dict(catalog=[PACKAGE, 780.00], rate=RATE, sold_today=PACKAGE + 780.00)
assert FACTS["sold_today"] == sum(p["total"] for p in PEOPLE.values() if "total" in p)   # the aggregate comes from the parts
MATRIX = {
    "Recepção": dict(health=False, payments=True, documents="only with a recorded reason"),
    "Médica": dict(health=True, payments=False, documents=True),
}
SENSITIVE = dict(health=[r"diagn[oó]stico", r"\\balergia", r"\\blaudo\\b"], documents=[r"foto do documento"])
FLOWS = [
    dict(id="01-buy", canvas="app", person="ana",
         task="Você quer o pacote de 4 consultas. Compre e diga até quando a primeira consulta acontece.",
         steps=[dict(artboard="A-Plans", person="", has=["R$ 1.200"]),
                dict(artboard="A-Pay", via="Comprar o pacote", has=["6x de R$ 200,00"]),
                dict(artboard="A-Paid", via="Pagar R$ 1.200", has=["Pagamento confirmado", "seg, 15 mar"], lacks=["Pagar R$"])__EXTRA1__]),
    dict(id="02-front-desk", canvas="panel", person="ana", role="Recepção",
         task="Uma paciente diz que pagou e não recebeu a confirmação. Confira o que houve e responda para ela.",
         steps=[dict(artboard="P-Queue", person="team", has=["2 na fila"]),
                dict(artboard="P-Record", via="Ana Souza", has=["Pago em 10 mar"]),
                dict(artboard="P-Replied", via="Responder", has=["Resposta enviada"], lacks=["Responder"])]),__EXTRA2__
]
'''
RULES = '''# -*- coding: utf-8 -*-
"""Rule of the test product: the booking fee always shows with "por mês" (per month)."""
import re


def rules(artboards, scenarios, F, W):
    n = 0
    for name, b in artboards.items():
        for m in re.finditer(r"Taxa de agendamento:? R\\$ [\\d.,]+(.{0,12})", b["text"]):
            n += 1
            if "por mês" not in m.group(1):
                F("rate-without-period", name, "the booking fee shows without “por mês”")
    return n
'''


def coherence(out, bad):
    ws = os.path.join(out, "coh-bad" if bad else "coh-ok")
    app, panel = os.path.join(ws, "app", "project"), os.path.join(ws, "panel", "project")
    R = lambda good, wrong: wrong if bad else good
    sc = SCENARIOS.replace("__EXTRA1__", R("", ',\n                dict(artboard="A-Receipt", via="Ver o recibo", has=["Recibo"])'))
    sc = sc.replace("__EXTRA2__", R("", '\n    dict(id="03-no-after", canvas="app", person="ana", task="Pague o pacote.",\n         steps=[dict(artboard="A-Pay"), dict(artboard="A-Paid", via="Pagar")]),'))
    write(os.path.join(ws, "build"), "scenarios.py", sc)
    write(os.path.join(ws, "build", "gates"), "coherence_rules.py", RULES)
    T = lambda title, body, **k: board(title, body, EMPTY, lang="pt-BR", **k)
    write(app, "A-Plans.dc.html", T("Planos", f"""<h1 style="margin: 0; font-size: 28px">Pacote de 4 consultas</h1>
<p class="tn" style="margin: 0">R$ 1.200 · ou 6x de R$ {R('200,00', '215,00')}</p>
<p style="margin: 0">Taxa de agendamento: R$ 25,00 {R('por mês', 'à parte')}. Total em 12 meses: R$ 1.500,00.</p>
<a class="btn" href="A-Pay.dc.html">Comprar o pacote</a>"""))
    write(app, "A-Pay.dc.html", root(T("Seu pedido", f"""<h1 style="margin: 0; font-size: 28px">Seu pedido, Ana Souza</h1>
<p class="tn" style="margin: 0">Pacote de 4 consultas: R$ {R('1.200', '1.300')} · 6x de R$ 200,00</p>
<p style="margin: 0">Taxa de agendamento: R$ 25,00 por mês. Total do período: R$ 1.500,00.</p>
<p style="margin: 0">Indicação: 10% de R$ 1.200 = R$ {R('120,00', '130,00')}</p>
<a class="btn" href="A-Paid.dc.html">{R('Pagar R$ 1.200', 'Continuar')}</a>"""), 'data-scenario="ana"'))
    write(app, "A-Paid.dc.html", root(T("Pago", f"""<h1 style="margin: 0; font-size: 28px">Pagamento confirmado</h1>
<p class="tn" style="margin: 0">{R('Ana Souza', 'Bia Lima')} · pago em qua, 10 mar 2027 · R$ 1.200</p>
<p style="margin: 0">Primeira consulta até {R('seg', 'ter')}, 15 mar. Válido até 10 mar 2028.</p>"""), f'data-scenario="{R("ana", "bia")}"'))
    write(app, "N-Notice.dc.html", root(T("Notificação", f"""<p style="margin: 0">{R('Você tem 1 mensagem da clínica.', 'Ana Souza: o laudo do seu diagnóstico chegou.')}</p>"""),
                                        'data-kind="notification"'))
    if bad:
        write(app, "A-Extra.dc.html", root(T("Extra", "<p>Carla Dias</p>"), 'data-scenario="carla"'))
    P = lambda title, body, who, role="Recepção", w=1440: root(T(title, body, w=w, h=900), f'data-scenario="{who}" data-viewer-role="{role}"')
    write(panel, "P-Queue.dc.html", P("Fila", f"""<h1 style="margin: 0; font-size: 28px" data-count="queue">{R('2', '3')} na fila</h1>
{R('', '<p style="margin: 0" data-count="queue">Hoje: 4 na fila</p>')}
<a data-item="queue" href="P-Record.dc.html" style="min-height: 44px">Ana Souza · pagamento</a>
<div data-item="queue">Bia Lima · acesso</div>
<p class="tn" style="margin: 0">Vendido hoje: <b data-sum="day">R$ {R('1.980', '2.080')}</b> (<span data-installment="day">R$ 1.200</span> + <span data-installment="day">R$ 780</span>)</p>
<p style="margin: 0">A Recepção não vê laudo nem diagnóstico.</p>""", "team"))
    write(panel, "P-Record.dc.html", P("Ficha", f"""<h1 style="margin: 0; font-size: 28px">Ana Souza</h1>
<p class="tn" style="margin: 0">Pago em {R('10', '11')} mar · R$ 1.200 · Pacote de 4</p>
{R('', '<p style="margin: 0">Diagnóstico da última consulta: alergia a poeira.</p><p style="margin: 0">Foto do documento: 2 novas.</p>')}
<a class="btn" href="P-Replied.dc.html">Responder</a>""", "ana", w=R(1440, 390)))
    write(panel, "P-Replied.dc.html", P("Respondido", f"""<h1 style="margin: 0; font-size: 28px">Ana Souza</h1>
<p style="margin: 0">{R('Resposta enviada às 10:58.', 'Escreva a resposta.')}</p>
{R('', '<button class="btn" type="button">Responder</button>')}""", "ana", role=R("Recepção", "Médica")))


# ---------------------------------------------------------------- batch
def batch(out):
    ws = os.path.join(out, "batch"); proj = os.path.join(ws, "app", "project")
    cv = {"v": 3, "title": "Batch", "pages": [{"id": "mobile", "name": "Mobile"}, {"id": "states", "name": "States"}], "boards": {}, "order": [],
          "notes": {"n1": {"page": "mobile", "text": "Play"}, "n2": {"page": "states", "text": "States"}}}
    for i in range(1, 7):
        name = f"L-{i}.dc.html"
        target = f"L-{i + 1}.dc.html" if i < 6 else "L-1.dc.html"
        write(proj, name, board(f"Screen {i}", f'<h1 style="margin: 0">Screen {i}</h1><a class="lnk" href="{target}">Next</a>', EMPTY))
        cv["boards"][name] = {"x": i * 470, "y": 0, "w": 390, "h": 844, "page": "mobile" if i <= 4 else "states"}
        cv["order"].append(name)
    write(proj, "canvas.json", json.dumps(cv, ensure_ascii=False, indent=1))
    write(os.path.join(proj, "ds"), "tokens.json", '{"color": "#15171b"}')


def main(out):
    has_font = fonts(out)
    extras(out); links(out); slop(out); state(out); coherence(out, False); coherence(out, True); batch(out)
    print("fixture v2.17 in", out, "· system font for the good case:", "yes" if has_font else "no (test skipped)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/forja-test")
