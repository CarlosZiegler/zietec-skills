# -*- coding: utf-8 -*-
"""Forja · produto de teste para os gates. Gera um project/ pequeno com pranchas boas e pranchas com defeitos
plantados, e um build/laws.py com uma lei boa e uma ruim. tests/rodar.sh roda os gates e confere que cada
defeito plantado aparece e que as pranchas boas passam.

Uso: python3 tests/fixture.py <pasta>   (cria <pasta>/project e <pasta>/build)
"""
import json, os, sys

KIT = """body{margin:0;font-family:Inter,system-ui,sans-serif;color:#15171b}
h1,h2{text-wrap:balance}
:focus-visible{outline:2px solid #0b6e4f;outline-offset:2px}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:44px;padding:0 18px;border:0;border-radius:12px;background:#15171b;color:#fff;font:600 16px Inter,system-ui;cursor:pointer;transition:transform 160ms cubic-bezier(.23,1,.32,1)}
.btn:active{transform:scale(.97)}
.tn{font-variant-numeric:tabular-nums}
.lnk{color:#0b6e4f}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation-duration:.01ms!important;transition-duration:.01ms!important}}"""


def board(title, body, logic, w=390, h=844, lang="pt-BR", extra_css=""):
    props = json.dumps({"$preview": {"width": w, "height": h}})
    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<title>{title}</title>
<script src="./support.js"></script>
</head>
<body>
<x-dc>
<helmet>
<style>
{KIT}
{extra_css}
</style>
</helmet>
<div style="width: {w}px; height: {h}px; box-sizing: border-box; padding: 24px 20px; display: flex; flex-direction: column; gap: 16px; background: #f4f5f7; overflow-y: auto">
{body}
</div>
</x-dc>
<script type="text/x-dc" data-dc-script data-props='{props}'>
{logic}
</script>
</body>
</html>
"""


BOARDS = {
    # boa: toggle com largura estável (o preço tem tabular-nums e largura mínima), link para a lista
    "Main.dc.html": board("Entrada", """<h1 style="margin: 0; font-size: 34px">Pedidos do dia</h1>
<p style="margin: 0; color: #4a505a">Veja o que entra hoje e confirme em um toque.</p>
<div role="group" aria-label="Período" style="display: flex; gap: 8px">
<button class="btn" type="button" aria-pressed="{{ mensal }}" onClick="{{ pickM }}">Mensal</button>
<button class="btn" type="button" aria-pressed="{{ anual }}" onClick="{{ pickA }}">Anual</button>
</div>
<p class="tn" style="margin: 0; font-size: 28px; min-width: 120px">{{ preco }}</p>
<a class="btn" href="M-Lista.dc.html">Ver pedidos</a>""",
        """class Component extends DCLogic {
  renderVals() {
    const a = !!(this.state && this.state.anual);
    return { mensal: !a, anual: a, preco: a ? '€ 290' : '€ 29',
      pickM: () => this.setState({ anual: false }), pickA: () => this.setState({ anual: true }) };
  }
}"""),
    # boa: filtro com sc-for, campo de busca com onInput, item com link e um <dc-import>
    "M-Lista.dc.html": board("Pedidos", """<h1 style="margin: 0; font-size: 28px">Pedidos</h1>
<label for="busca" style="font-size: 14px; color: #4a505a">Buscar</label>
<input id="busca" value="{{ q }}" onInput="{{ setQ }}" style="font-size: 16px; min-height: 44px; border: 1px solid #c9ced6; border-radius: 12px; padding: 0 12px">
<p class="tn" style="margin: 0; color: #4a505a">{{ total }}</p>
<sc-for list="{{ itens }}" as="it" hint-placeholder-count="3">
<a href="M-Detalhe.dc.html" style="display: flex; justify-content: space-between; min-height: 44px; align-items: center; color: inherit; text-decoration: none; border-bottom: 1px solid #e3e6ea">
<span>{{ it.nome }}</span><span class="tn">{{ it.valor }}</span></a>
</sc-for>
<dc-import name="Selo" texto="{{ selo }}" hint-size="120px,32px"></dc-import>
<a class="lnk" href="Main.dc.html">Início</a>""",
        """class Component extends DCLogic {
  renderVals() {
    const q = (this.state && this.state.q) || '';
    const all = [{ nome: 'Ana Souza', valor: '€ 12,00' }, { nome: 'Bartholomäus von Hohenlohe', valor: '€ 1.284,50' }, { nome: 'Jo', valor: '€ 3,10' }];
    const itens = all.filter(i => i.nome.toLowerCase().includes(q.toLowerCase()));
    return { q, itens, total: itens.length === 1 ? '1 pedido' : itens.length + ' pedidos', selo: 'Hoje',
      setQ: (e) => this.setState({ q: e.target.value }) };
  }
}"""),
    "Selo.dc.html": board("Selo", """<span style="display: inline-flex; padding: 4px 10px; border-radius: 999px; background: #e6f2ed; color: #0b4d38">{{ texto }}</span>""",
        """class Component extends DCLogic {
  renderVals() { return { texto: this.props.texto ?? 'Selo' }; }
}""", w=120, h=32),
    # boa: sheet abre por cima (camada), "Salvar" troca o rótulo sem mudar de largura
    "M-Detalhe.dc.html": board("Pedido", """<h1 style="margin: 0; font-size: 28px">Pedido de Ana</h1>
<p class="tn" style="margin: 0">€ 12,00 · 2 itens</p>
<button class="btn" type="button" onClick="{{ abrir }}">Confirmar</button>
<button class="btn" type="button" style="width: 160px" onClick="{{ salvar }}">{{ rotulo }}</button>
<sc-if value="{{ aberto }}" hint-placeholder-val="{{ false }}">
<div class="sheet" role="dialog" aria-label="Confirmar pedido" style="position: absolute; left: 0; right: 0; bottom: 0; padding: 24px; background: #fff; border-radius: 28px 28px 0 0">
<p style="margin: 0 0 12px">Confirmar o pedido de Ana?</p>
<button class="btn" type="button" onClick="{{ fechar }}">Fechar</button>
</div>
</sc-if>
<a class="lnk" href="M-Lista.dc.html">Voltar</a>""",
        """class Component extends DCLogic {
  renderVals() {
    const s = this.state || {};
    return { aberto: !!s.aberto, rotulo: s.salvando ? 'Salvando…' : 'Salvar',
      abrir: () => this.setState({ aberto: true }), fechar: () => this.setState({ aberto: false }),
      salvar: () => this.setState({ salvando: true }) };
  }
}""", extra_css=".sheet{box-shadow:0 -8px 30px rgba(0,0,0,.12)}"),
    # ruim: tudo o que os gates novos precisam pegar
    "M-Ruim.dc.html": board("Ruim", """<span style="font-size: 11px; text-transform: uppercase; letter-spacing: .08em; color: #6b7280">Novidade</span>
<h1 style="margin: 0; font-size: 28px">Seu <em>novo</em> painel</h1>
<sc-if value="{{ carregando }}" hint-placeholder-val="{{ true }}"><div style="height: 40px; background: #e5e7eb; border-radius: 12px"></div></sc-if>
<sc-if value="{{ pronto }}" hint-placeholder-val="{{ false }}"><div style="height: 160px; background: #fff; border-radius: 20px; padding: 16px">Resumo do dia</div></sc-if>
<p style="margin: 0">Texto de apoio que fica acima do formulário.</p>
<sc-if value="{{ erro }}" hint-placeholder-val="{{ false }}"><p role="alert" style="margin: 0; color: #b3261e">Preencha o e-mail.</p></sc-if>
<button class="btn" type="button" onClick="{{ enviar }}">Enviar</button>
<button class="btn" type="button" style="align-self: flex-start" onClick="{{ copiar }}">{{ copiado }}</button>
<button class="btn" type="button" onClick="{{ quebra }}">Quebrar</button>
<a class="lnk" href="M-Detalhe.dc.html">Ver mais →</a>
<a class="lnk" href="M-Inexistente.dc.html">Ajuda</a>""",
        """class Component extends DCLogic {
  componentDidMount() { setTimeout(() => this.setState({ pronto: true }), 400); }
  renderVals() {
    const s = this.state || {};
    return { carregando: !s.pronto, pronto: !!s.pronto, erro: !!s.erro, copiado: s.cop ? 'Copiado para a área de transferência' : 'Copiar',
      enviar: () => this.setState({ erro: true }), copiar: () => this.setState({ cop: true }),
      quebra: () => { throw new Error('falha de propósito'); } };
  }
}""", extra_css=".hero-title{hyphens:auto}"),
    # órfã: nenhuma tela leva até ela
    "M-Orfa.dc.html": board("Órfã", """<h1 style="margin: 0; font-size: 28px">Configurações antigas</h1><a class="lnk" href="Main.dc.html">Início</a>""",
        """class Component extends DCLogic { renderVals() { return {}; } }"""),
    # pitch com seções numeradas (slop de landing e pitch)
    "Pitch-01.dc.html": board("Pitch 1", """<h2 style="margin: 0">01 · Problema</h2><p style="margin: 0">Hoje o pedido chega por três canais.</p>
<h2 style="margin: 0">02 · Solução</h2><p style="margin: 0">Uma fila só.</p>
<h2 style="margin: 0">03 · Mercado</h2><p style="margin: 0">[A DEFINIR]</p>""",
        """class Component extends DCLogic { renderVals() { return {}; } }""", w=1920, h=1080),
}

def doc(lang, rows, title):
    trs = "".join(f"<tr><td>{a}</td><td>{b}</td></tr>" for a, b in rows)
    return board(title, f"""<h2 style="margin: 0">{title}</h2>
<table style="font-variant-numeric: tabular-nums; border-collapse: collapse"><tbody>{trs}</tbody></table>
<p style="margin: 0">Maria Fernanda de Albuquerque · ChurchDesk · DSGVO</p>""",
        """class Component extends DCLogic { renderVals() { return {}; } }""", w=794, h=1123, lang=lang)


DOCS = {
    # PT e EN com dois nomes de módulo que ficaram em alemão (o defeito do Empore)
    "Doc-01.dc.html": doc("pt-BR", [("Kasualienverwaltung", "incluso"), ("Agenda de cultos", "incluso"),
                                    ("Dienstplanung für Ehrenamtliche", "incluso")], "Paridade de módulos"),
    "Doc-EN-01.dc.html": doc("en", [("Kasualienverwaltung", "included"), ("Service calendar", "included"),
                                    ("Dienstplanung für Ehrenamtliche", "included")], "Module parity"),
    "Doc-DE-01.dc.html": doc("de", [("Kasualienverwaltung", "inklusive"), ("Gottesdienstkalender", "inklusive"),
                                    ("Dienstplanung für Ehrenamtliche", "inklusive")], "Modulparität"),
}
BOARDS.update(DOCS)

CANVAS = {"v": 3, "title": "Teste Forja", "launch": {"view": "canvas", "page": "mobile"},
          "pages": [{"id": "mobile", "name": "Mobile"}, {"id": "pitch", "name": "Pitch"}, {"id": "doc", "name": "Doc"}],
          "boards": {}, "order": [], "notes": {}, "designSystems": []}

LEIS = '''# -*- coding: utf-8 -*-
REGRAS = ["RN-01", "RN-02", "RN-03"]
SEM_LEI = {"RN-03": "regra de texto jurídico, sem comportamento observável"}
LEIS = [
  dict(id="L-01", nome="Total igual à soma", status="aprovada",
       lei="O total mostrado em Pedidos é sempre a soma dos pedidos confirmados do dia, depois de cada operação confirmada.",
       autoridade=["RN-01", "RF-04"], dominio="qualquer sequência de criar, confirmar, cancelar e desfazer pedidos, inclusive offline",
       observacao="número de Pedidos (tela 3.1) e GET /pedidos/hoje", checkpoint="depois de cada operação confirmada pelo servidor",
       modelo="lista em memória dos pedidos confirmados; total = soma", historias="cancelar depois de desfazer; duas abas confirmando o mesmo pedido",
       quebra="somar pedidos cancelados; contar duas vezes o pedido confirmado em duas abas", prova="oracle",
       termos=["Read-your-writes", "Atomicity"], aberto=[]),
  dict(id="L-02", nome="Exemplo disfarçado", status="proposta",
       lei="Dado um pedido pago, quando toco em Baixar, então o PDF é salvo.",
       autoridade=[], dominio="", observacao="PDF", checkpoint="", modelo="", historias="", quebra="", prova="e2e",
       termos=["Palavra Inventada"], aberto=[]),
]
'''


def main(out):
    proj = os.path.join(out, "project"); os.makedirs(proj, exist_ok=True)
    os.makedirs(os.path.join(out, "build"), exist_ok=True)
    x = {"mobile": 0, "pitch": 0, "doc": 0}
    for name, src in BOARDS.items():
        open(os.path.join(proj, name), "w", encoding="utf-8").write(src)
        pg = "pitch" if name.startswith("Pitch") else ("doc" if name.startswith("Doc") else "mobile")
        w, h = {"pitch": (1920, 1080), "doc": (794, 1123)}.get(pg) or ((120, 32) if name == "Selo.dc.html" else (390, 844))
        CANVAS["boards"][name] = {"x": x[pg], "y": 0, "w": w, "h": h, "page": pg, "is_interactive": True}
        CANVAS["order"].append(name)
        x[pg] += w + 80
    json.dump(CANVAS, open(os.path.join(proj, "canvas.json"), "w"), ensure_ascii=False, indent=1)
    open(os.path.join(out, "build", "laws.py"), "w", encoding="utf-8").write(LEIS)
    os.makedirs(os.path.join(out, "state"), exist_ok=True)
    open(os.path.join(out, "state", "do_not_translate.txt"), "w", encoding="utf-8").write("# não se traduz\nChurchDesk\nDSGVO\nMaria Fernanda de Albuquerque\n")
    print("fixture em", out)


if __name__ == "__main__":
    main(sys.argv[1] if len(sys.argv) > 1 else "/tmp/forja-teste")
