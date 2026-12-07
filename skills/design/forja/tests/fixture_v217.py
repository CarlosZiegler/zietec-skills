# -*- coding: utf-8 -*-
"""Forja · produtos de teste da v2.17, cada um na sua pasta para não mexer nas contagens do fixture.py:

  fontes/        uma prancha que usa uma fonte baixada e quatro pastas de fontes: boa, sem o arquivo, com o arquivo
                 corrompido, e nenhuma (para o gate parar com mensagem em vez de medir com a fonte de reserva)
  extras/        texto só para leitor de tela, <details> fechado, um corte de verdade, uma prancha alta demais
  links/         prefixo reservado, prancha de um idioma declarada, seletor fora da convenção de nomes
  slop/          tabela longa (o gate não pode levar segundos) e classe da tela que repete um nome do kit
  figuras/       inventário de figuras do pacote inteiro com um canvas só passado
  fstate/        guardados × ficou de fora; features de duas superfícies
  entrega/       workspace mínimo para as fases do entrega_check
  coer-ok/       mini-produto coerente (agenda de uma clínica): 2 canvases, 2 fluxos, matriz papel × dado
  coer-ruim/     o mesmo com um erro plantado de cada família
  lote/          um canvas de 6 pranchas para publicar em lotes

Uso: python3 tests/fixture_v217.py <pasta>
"""
import glob, json, os, shutil, sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from fixture import board, KIT   # o mesmo molde de prancha

VAZIA = "class Component extends DCLogic { renderVals() { return {}; } }"


def grava(pasta, nome, src):
    os.makedirs(pasta, exist_ok=True)
    open(os.path.join(pasta, nome), "w", encoding="utf-8").write(src)


def raiz(src, attrs):
    """Põe atributos na raiz da prancha (o <div> logo depois do </helmet>)."""
    return src.replace("</helmet>\n<div ", "</helmet>\n<div " + attrs + " ", 1)


# ---------------------------------------------------------------- fontes
def fontes(out):
    proj = os.path.join(out, "fontes", "project")
    src = board("Fonte", """<h1 style="margin: 0; font-size: 34px; font-family: 'Forja Teste', sans-serif">Pedidos do dia</h1>
<p style="margin: 0; font-family: 'Forja Teste', sans-serif">Texto medido com a fonte do produto.</p>""", VAZIA)
    src = src.replace("<helmet>", '<helmet>\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Forja+Teste&display=block">', 1)
    grava(proj, "F-Fonte.dc.html", src)
    css = "@font-face {\n  font-family: 'Forja Teste';\n  font-style: normal;\n  font-weight: 400;\n  font-display: block;\n  src: url(f0.ttf) format('truetype');\n}\n"
    ttf = sorted(glob.glob("/usr/share/fonts/**/*.ttf", recursive=True) + glob.glob("/Library/Fonts/*.ttf") + glob.glob("/System/Library/Fonts/Supplemental/*.ttf"))
    ok = os.path.join(out, "fontes", "fonts-ok")
    if ttf:   # uma fonte de verdade para o caso bom; sem nenhuma no sistema, o teste do caso bom é pulado
        os.makedirs(ok, exist_ok=True)
        shutil.copy(ttf[0], os.path.join(ok, "f0.ttf")); grava(ok, "local.css", css)
    grava(os.path.join(out, "fontes", "fonts-falta"), "local.css", css)             # declara f0.ttf, que não existe
    ruim = os.path.join(out, "fontes", "fonts-ruim")
    grava(ruim, "local.css", css); open(os.path.join(ruim, "f0.ttf"), "wb").write(b"isto nao e uma fonte" * 40)
    return bool(ttf)


# ---------------------------------------------------------------- extras
def extras(out):
    proj = os.path.join(out, "extras", "project")
    css = ".sr{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}.cartao{overflow:hidden;border-radius:20px;background:#fff;padding:16px}.pil{display:inline-block;max-width:120px;overflow:hidden;white-space:nowrap;border-radius:999px;background:#e6f2ed;padding:4px 10px}"
    grava(proj, "X-Oculto.dc.html", board("Oculto", """<div class="cartao"><h1 style="margin: 0; font-size: 28px">Código Pix</h1>
<p class="sr" role="status">O código foi copiado para a área de transferência e vale por trinta minutos a partir de agora</p>
<p style="margin: 0">Copie e pague no app do banco.</p></div>
<details><summary style="min-height: 44px">Taxa de entrega</summary><p style="margin: 0; position: absolute; left: 20px; top: 24px; width: 350px">Conteúdo fechado que, medido, cairia em cima do título e passaria da dobra numa prancha curta.</p></details>""",
        VAZIA, extra_css=css))
    grava(proj, "X-Corte.dc.html", board("Corte", """<h1 style="margin: 0; font-size: 28px">Semana</h1>
<span class="pil">Semana 2 de 4 do plano de estudos de alemão</span>""", VAZIA, extra_css=css))
    salto = lambda marca: board("Salto", f"""<h1 style="margin: 0; font-size: 28px">Paridade</h1>
<div{marca}><sc-if value="{{{{ carregando }}}}" hint-placeholder-val="{{{{ true }}}}"><div style="height: 40px; background: #e5e7eb; border-radius: 12px"></div></sc-if>
<sc-if value="{{{{ pronto }}}}" hint-placeholder-val="{{{{ false }}}}"><div style="height: 420px; background: #fff; border-radius: 20px; padding: 16px">Tabela que troca de quebra</div></sc-if>
<p style="margin: 0; font-size: 22px">Texto que desce quando a tabela cresce, com linhas bastantes para o salto contar como um salto de verdade na medida do navegador.</p></div>""",
        """class Component extends DCLogic {
  componentDidMount() { setTimeout(() => this.setState({ pronto: true }), 400); }
  renderVals() { const s = this.state || {}; return { carregando: !s.pronto, pronto: !!s.pronto }; }
}""")
    grava(os.path.join(out, "salto", "project"), "X-Salto-declarado.dc.html", salto(' data-shift="intentional"'))
    grava(os.path.join(out, "salto", "project"), "X-Salto.dc.html", salto(""))
    grava(proj, "X-Alta.dc.html", board("Alta", """<h1 style="margin: 0; font-size: 28px">Landing comprida</h1>""", VAZIA, w=390, h=9000))
    grava(proj, "X-Bastidor.dc.html", board("Bastidor", """<h1 style="margin: 0; font-size: 28px">Planos</h1>
<p style="margin: 0">O frete é grátis acima de R$ 200 (valor de exemplo, a confirmar com o financeiro).</p>""", VAZIA))


# ---------------------------------------------------------------- links
def links(out):
    proj = os.path.join(out, "links", "project")
    nav = lambda atual, pt, en: ('<nav aria-label="Language · Idioma">'
                                 + (f'<span aria-current="true">PT</span><a href="{en}" hreflang="en" lang="en">EN</a>' if atual == "pt"
                                    else f'<a href="{pt}" hreflang="pt-BR" lang="pt">PT</a><span aria-current="true">EN</span>') + "</nav>")
    tela = lambda titulo, corpo, lang="pt-BR": board(titulo, f'<h1 style="margin: 0">{titulo}</h1>{corpo}', VAZIA, lang=lang)
    grava(proj, "Main.dc.html", tela("Entrada", nav("pt", "Main.dc.html", "Main-EN.dc.html")))
    grava(proj, "Main-EN.dc.html", tela("Start", nav("en", "Main.dc.html", "Main-EN.dc.html"), "en"))
    grava(proj, "D-Escuro.dc.html", tela("Painel escuro", "<p>Tema escuro, um idioma só, com o prefixo reservado.</p>"))
    grava(proj, "D-Tema.dc.html", raiz(tela("Painel no tema do plano", "<p>Um idioma só, declarado.</p>"), "data-single-language"))
    grava(proj, "EB-001.dc.html", tela("Código", nav("pt", "EB-001.dc.html", "EB-001-EN.dc.html")))
    grava(proj, "EB-001-EN.dc.html", tela("Code", nav("en", "EB-002.dc.html", "EB-001-EN.dc.html"), "en"))   # PT leva à tela errada
    grava(proj, "EB-002.dc.html", tela("Ganhos", "<p>Um idioma só.</p>"))


# ---------------------------------------------------------------- slop
def slop(out):
    proj = os.path.join(out, "slop", "project")
    linhas = "".join(f"<tr><td>PL-{i}</td><td>Prancha antiga número {i} com um texto de destino razoável</td><td>equivalente</td></tr>" for i in range(4000))
    grava(proj, "PAR-Longa.dc.html", board("Paridade", f'<h2 style="margin: 0">Paridade</h2><table style="font-variant-numeric: tabular-nums"><tbody>{linhas}</tbody></table>',
                                           VAZIA, w=1440, h=7000))
    grava(os.path.join(out, "slop"), "kit_base.css", KIT)
    grava(proj, "S-Colide.dc.html", board("Colide", '<h1 style="margin: 0">Planos</h1><p class="lnk">Linha do plano</p>', VAZIA,
                                          extra_css=".sk-plano .lnk{display:inline-block;padding:4px 10px;border-radius:999px;background:#e6f2ed}"))
    grava(proj, "S-Prefixo.dc.html", board("Prefixo", '<h1 style="margin: 0">Planos</h1><p class="sk-linha">Linha do plano</p>', VAZIA,
                                           extra_css=".sk-linha{color:#4a505a}"))


# ---------------------------------------------------------------- figuras, fontes_check, entrega_check
def estado(out):
    f = os.path.join(out, "figuras")
    img = '<img src="/_blob/0123456789abcdef0123456789abcdef" alt="Foto" width="300" height="200">'
    for i in range(1, 3):
        grava(os.path.join(f, "painel", "project"), f"PL-{i}.dc.html", board("Painel", img, VAZIA))
    for i in range(1, 9):
        grava(os.path.join(f, "app", "project"), f"AP-{i}.dc.html", board("App", img, VAZIA))
    figs = [dict(id=f"fig-{i}", tipo="pessoa", pranchas=[f"AP-{i}"], olhada="ok: mãos e rosto certos") for i in range(1, 9)]
    figs += [dict(id=f"fig-p{i}", tipo="pessoa", pranchas=[f"PL-{i}"], olhada="ok") for i in range(1, 3)]
    grava(os.path.join(f, "state"), "figures.json", json.dumps({"figuras": figs}, ensure_ascii=False))
    grava(os.path.join(f, "state"), "preflight.json", json.dumps({"agente": {"codex": "ok"}}))

    s = os.path.join(out, "fstate")
    grava(os.path.join(s, "state"), "prova.md", "# Extração\n" + "linha de requisito lida da fonte\n" * 20)
    grava(os.path.join(s, "state"), "sources.json", json.dumps({"fontes": [dict(id="f01", tipo="arquivo", titulo="Briefing", status="lida", prova="state/proof.md", itens=12)]}))
    grava(os.path.join(s, "state"), "features.json", json.dumps({"features": [
        dict(id="F-01", nome="Comprar", superficie="app", origem=["f01"], status="v1", telas=["AP-1"], flows=["01"]),
        dict(id="F-02", nome="Fila da recepção", superficie="painel", origem=["f01"], status="v1", telas=["PL-9"], flows=["02"])]}))
    grava(os.path.join(s, "state"), "keepers.json", json.dumps({"guardados": [
        dict(id="g1", arquivo="AP-1", frase="essa tela ficou ótima"),
        dict(id="g2", arquivo="secao-depoimentos", status="fora", frase="")]}, ensure_ascii=False))
    grava(os.path.join(s, "state"), "left-out.json", json.dumps({"itens": [
        dict(id="x1", o_que="Segundo depoimento da landing no celular", motivo="a prancha passava do limite de altura; fica na página Depoimentos", origem="M-Landing"),
        dict(id="x2", o_que="Lista acima do print")]}, ensure_ascii=False))
    grava(os.path.join(s, "app", "project"), "AP-1.dc.html", board("App", "<h1>Comprar</h1>", VAZIA))

    e = os.path.join(out, "entrega")
    grava(os.path.join(e, "state"), "preflight.json", "{}")
    grava(os.path.join(e, "state"), "forja-log.md", "# Diário\n| 1 | hoje | início | — | — | — | — | — |\n")
    grava(os.path.join(e, "build"), "laws.py", "LEIS = []\n")
    main_ = board("Entrada", "".join(f'<section data-sec="{x}"><h2 style="margin: 0">{x}</h2></section>' for x in ("hero", "prova", "planos")), VAZIA)
    grava(os.path.join(e, "project"), "Main.dc.html", main_)
    shutil.copy(os.path.join(out, "extras", "project", "X-Alta.dc.html"), os.path.join(e, "project", "X-Alta.dc.html"))
    shutil.copy(os.path.join(out, "extras", "project", "X-Bastidor.dc.html"), os.path.join(e, "project", "X-Bastidor.dc.html"))


# ---------------------------------------------------------------- coerência
CENARIOS = '''# -*- coding: utf-8 -*-
"""Verdade única do mini-produto de teste (agenda de uma clínica): quem aparece, os fatos de cada pessoa e os fluxos."""
HOJE = (10, 3, 2027)                       # quarta
TAXA = 25.00
PACOTE = 1200.00
PESSOAS = {
    "ana": dict(nome="Ana Souza", total=PACOTE, periodo=round(PACOTE + 12 * TAXA, 2), indicacao=round(0.10 * PACOTE, 2),
                pago_em=(10, 3, 2027), validade=(10, 3, 2028), consulta=(15, 3, 2027)),
    "bia": dict(nome="Bia Lima", total=780.00, pago_em="2027-03-09"),
    "equipe": dict(nome=""),                # telas do time sem uma pessoa em foco
}
FATOS = dict(catalogo=[PACOTE, 780.00], taxa=TAXA, vendido_hoje=PACOTE + 780.00)
assert FATOS["vendido_hoje"] == sum(p["total"] for p in PESSOAS.values() if "total" in p)   # o agregado sai das partes
MATRIZ = {
    "Recepção": dict(saude=False, pagamentos=True, documentos="só com motivo registrado"),
    "Médica": dict(saude=True, pagamentos=False, documentos=True),
}
SENSIVEIS = dict(saude=[r"diagn[oó]stico", r"\\balergia", r"\\blaudo\\b"], documentos=[r"foto do documento"])
FLUXOS = [
    dict(id="01-comprar", canvas="app", pessoa="ana",
         tarefa="Você quer o pacote de 4 consultas. Compre e diga até quando a primeira consulta acontece.",
         passos=[dict(prancha="A-Planos", pessoa="", tem=["R$ 1.200"]),
                 dict(prancha="A-Pagar", vem="Comprar o pacote", tem=["6x de R$ 200,00"]),
                 dict(prancha="A-Pago", vem="Pagar R$ 1.200", tem=["Pagamento confirmado", "seg, 15 mar"], nao=["Pagar R$"])__EXTRA1__]),
    dict(id="02-recepcao", canvas="painel", pessoa="ana", papel="Recepção",
         tarefa="Uma paciente diz que pagou e não recebeu a confirmação. Confira o que houve e responda para ela.",
         passos=[dict(prancha="P-Fila", pessoa="equipe", tem=["2 na fila"]),
                 dict(prancha="P-Ficha", vem="Ana Souza", tem=["Pago em 10 mar"]),
                 dict(prancha="P-Respondido", vem="Responder", tem=["Resposta enviada"], nao=["Responder"])]),__EXTRA2__
]
'''
REGRAS = '''# -*- coding: utf-8 -*-
"""Regra do produto de teste: a taxa de agendamento aparece sempre com "por mês"."""
import re


def regras(pranchas, cenarios, F, W):
    n = 0
    for nome, b in pranchas.items():
        for m in re.finditer(r"Taxa de agendamento:? R\\$ [\\d.,]+(.{0,12})", b["texto"]):
            n += 1
            if "por mês" not in m.group(1):
                F("taxa-sem-periodo", nome, "a taxa de agendamento aparece sem “por mês”")
    return n
'''


def coer(out, ruim):
    ws = os.path.join(out, "coer-ruim" if ruim else "coer-ok")
    app, painel = os.path.join(ws, "app", "project"), os.path.join(ws, "painel", "project")
    R = lambda bom, mau: mau if ruim else bom
    cen = CENARIOS.replace("__EXTRA1__", R("", ',\n                 dict(prancha="A-Recibo", vem="Ver o recibo", tem=["Recibo"])'))
    cen = cen.replace("__EXTRA2__", R("", '\n    dict(id="03-sem-depois", canvas="app", pessoa="ana", tarefa="Pague o pacote.",\n         passos=[dict(prancha="A-Pagar"), dict(prancha="A-Pago", vem="Pagar")]),'))
    grava(os.path.join(ws, "build"), "scenarios.py", cen)
    grava(os.path.join(ws, "build", "gates"), "coherence_rules.py", REGRAS)
    T = lambda titulo, corpo, **k: board(titulo, corpo, VAZIA, **k)
    grava(app, "A-Planos.dc.html", T("Planos", f"""<h1 style="margin: 0; font-size: 28px">Pacote de 4 consultas</h1>
<p class="tn" style="margin: 0">R$ 1.200 · ou 6x de R$ {R('200,00', '215,00')}</p>
<p style="margin: 0">Taxa de agendamento: R$ 25,00 {R('por mês', 'à parte')}. Total em 12 meses: R$ 1.500,00.</p>
<a class="btn" href="A-Pagar.dc.html">Comprar o pacote</a>"""))
    grava(app, "A-Pagar.dc.html", raiz(T("Seu pedido", f"""<h1 style="margin: 0; font-size: 28px">Seu pedido, Ana Souza</h1>
<p class="tn" style="margin: 0">Pacote de 4 consultas: R$ {R('1.200', '1.300')} · 6x de R$ 200,00</p>
<p style="margin: 0">Taxa de agendamento: R$ 25,00 por mês. Total do período: R$ 1.500,00.</p>
<p style="margin: 0">Indicação: 10% de R$ 1.200 = R$ {R('120,00', '130,00')}</p>
<a class="btn" href="A-Pago.dc.html">{R('Pagar R$ 1.200', 'Continuar')}</a>"""), 'data-scenario="ana"'))
    grava(app, "A-Pago.dc.html", raiz(T("Pago", f"""<h1 style="margin: 0; font-size: 28px">Pagamento confirmado</h1>
<p class="tn" style="margin: 0">{R('Ana Souza', 'Bia Lima')} · pago em qua, 10 mar 2027 · R$ 1.200</p>
<p style="margin: 0">Primeira consulta até {R('seg', 'ter')}, 15 mar. Válido até 10 mar 2028.</p>"""), f'data-scenario="{R("ana", "bia")}"'))
    grava(app, "N-Aviso.dc.html", raiz(T("Notificação", f"""<p style="margin: 0">{R('Você tem 1 mensagem da clínica.', 'Ana Souza: o laudo do seu diagnóstico chegou.')}</p>"""),
                                       'data-kind="notificacao"'))
    if ruim:
        grava(app, "A-Extra.dc.html", raiz(T("Extra", "<p>Carla Dias</p>"), 'data-scenario="carla"'))
    P = lambda titulo, corpo, cen_, papel="Recepção", w=1440: raiz(T(titulo, corpo, w=w, h=900), f'data-scenario="{cen_}" data-viewer-role="{papel}"')
    grava(painel, "P-Fila.dc.html", P("Fila", f"""<h1 style="margin: 0; font-size: 28px" data-count="fila">{R('2', '3')} na fila</h1>
{R('', '<p style="margin: 0" data-count="fila">Hoje: 4 na fila</p>')}
<a data-item="fila" href="P-Ficha.dc.html" style="min-height: 44px">Ana Souza · pagamento</a>
<div data-item="fila">Bia Lima · acesso</div>
<p class="tn" style="margin: 0">Vendido hoje: <b data-sum="dia">R$ {R('1.980', '2.080')}</b> (<span data-installment="dia">R$ 1.200</span> + <span data-installment="dia">R$ 780</span>)</p>
<p style="margin: 0">A Recepção não vê laudo nem diagnóstico.</p>""", "equipe"))
    grava(painel, "P-Ficha.dc.html", P("Ficha", f"""<h1 style="margin: 0; font-size: 28px">Ana Souza</h1>
<p class="tn" style="margin: 0">Pago em {R('10', '11')} mar · R$ 1.200 · Pacote de 4</p>
{R('', '<p style="margin: 0">Diagnóstico da última consulta: alergia a poeira.</p><p style="margin: 0">Foto do documento: 2 novas.</p>')}
<a class="btn" href="P-Respondido.dc.html">Responder</a>""", "ana", w=R(1440, 390)))
    grava(painel, "P-Respondido.dc.html", P("Respondido", f"""<h1 style="margin: 0; font-size: 28px">Ana Souza</h1>
<p style="margin: 0">{R('Resposta enviada às 10:58.', 'Escreva a resposta.')}</p>
{R('', '<button class="btn" type="button">Responder</button>')}""", "ana", papel=R("Recepção", "Médica")))


# ---------------------------------------------------------------- lote
def lote(out):
    ws = os.path.join(out, "lote"); proj = os.path.join(ws, "app", "project")
    cv = {"v": 3, "title": "Lote", "pages": [{"id": "mobile", "name": "Mobile"}, {"id": "estados", "name": "Estados"}], "boards": {}, "order": [],
          "notes": {"n1": {"page": "mobile", "text": "Play"}, "n2": {"page": "estados", "text": "Estados"}}}
    for i in range(1, 7):
        nome = f"L-{i}.dc.html"
        alvo = f"L-{i + 1}.dc.html" if i < 6 else "L-1.dc.html"
        grava(proj, nome, board(f"Tela {i}", f'<h1 style="margin: 0">Tela {i}</h1><a class="lnk" href="{alvo}">Seguinte</a>', VAZIA))
        cv["boards"][nome] = {"x": i * 470, "y": 0, "w": 390, "h": 844, "page": "mobile" if i <= 4 else "estados"}
        cv["order"].append(nome)
    grava(proj, "canvas.json", json.dumps(cv, ensure_ascii=False, indent=1))
    grava(os.path.join(proj, "ds"), "tokens.json", '{"cor": "#15171b"}')


def main(out):
    tem_fonte = fontes(out)
    extras(out); links(out); slop(out); estado(out); coer(out, False); coer(out, True); lote(out)
    print("fixture v2.17 em", out, "· fonte de sistema para o caso bom:", "sim" if tem_fonte else "não (teste pulado)")


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/forja-teste")
