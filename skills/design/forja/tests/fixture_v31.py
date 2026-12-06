# -*- coding: utf-8 -*-
"""Forja · produtos de teste da v3.1, cada um na sua pasta:

  gosto/         build/gosto.md com 5 blocos bons; um com um defeito de cada tipo; um opcoes.py com o bloco numa string
  mesa/          5 opções de design em HTML, uma delas mais alta, para o seletor com mesa
  par31/         duas versões de um canvas e o mapa de paridade, para a comparação 1:1
  terceiros/     uma origem git local com um commit fora e outro dentro do caminho vigiado, e o registro

Uso: python3 tests/fixture_v31.py <pasta>
"""
import json, os, subprocess, sys

W = sys.argv[1]
w = lambda p, t: (os.makedirs(os.path.dirname(os.path.join(W, p)) or ".", exist_ok=True), open(os.path.join(W, p), "w", encoding="utf-8").write(t))

BLOCO = """## {n} · {nome}
Feels:  {feels}
Rules:  - {r1}
        - {r2}
        - {r3}
Swaps:  {swaps}
Avoid:  {avoid}
"""
BONS = [
    ("Coral e tinta", "quente e direto; coral em blocos, tinta quase preta", "Primária #FF5A3C só em blocos e no número-herói; texto em #101418",
     "Títulos 700 em 34/38, tracking -0.02em; corpo 16/24 em 400", "Raio 12 em controles, 20 em cartões; contorno 1px a 8%", "nenhuma", "gradiente de lavagem, coral em texto"),
    ("Dois tons", "elétrico e limpo; azul e lima em duotom", "Azul #2B59FF em superfícies inteiras; lima #C6F432 em 1 destaque por tela",
     "Títulos 600 em 32/36; números em 56/56 a 700", "Cartões sem borda, raio 16; seções a 3× o espaço interno", "Söhne → Inter", "lima em texto, sombra colorida"),
    ("Editorial claro", "calmo, de revista; papel quente e serifa no display", "Fundo #F7F3EC, tinta #1C1A17 e #6B655C; vinho #7A2E2E em 1 elemento",
     "Display em serifa 500 a 40/44; interface em grotesca 15/22", "Fios de 1px a 12% no lugar de cartões; coluna ≈ 60% da largura", "Tiempos → Source Serif 4", "cartão com sombra, caixa alta"),
    ("Noturno", "premium e quieto; escuro de verdade, ouro discreto", "Fundo #0E0F12, painéis #16181D; texto #F3EFE6 / #A6A29A",
     "Ouro #C9A35A só no número-herói e no foco; 0 gradientes", "Raio 10; fios brancos a 8%; hover só de cor em 120ms", "nenhuma", "sombra em fundo escuro"),
    ("Da casa", "nativo e arejado; vidro nas barras, cinza frio", "Primária #0A7D5A; cinzas frios de #F6F7F8 a #111; 1 acento por tela",
     "Inter 600 em 28/32 nos títulos; corpo 17/24 no mobile", "Vidro só em barra e sheet: blur 20, saturate 1.4, aro 1px a 10%", "nenhuma", "vidro em conteúdo, emoji"),
]
w("gosto/bom.md", "# Opções\n\n" + "\n".join(BLOCO.format(n=i + 1, nome=b[0], feels=b[1], r1=b[2], r2=b[3], r3=b[4], swaps=b[5], avoid=b[6]) for i, b in enumerate(BONS)))
w("gosto/ruim.md", """## 1 · Vaga
Feels:  moderna
Rules:  - Títulos pesados e bastante respiro
        - Botão em x = 752 com raio 12
Swaps:  nenhuma

## 2 · Cópia
Feels:  outra
Rules:  - Primária #FF5A3C só em blocos; texto em #101418
        - Títulos 700 em 34/38
        - Raio 12 em controles
Avoid:  nada demais

## 3 · Cópia de novo
Feels:  mais uma
Rules:  - Primária #FF5A3C só em blocos; texto em #101418
        - Títulos 700 em 34/38
        - Raio 12 em controles
Swaps:  nenhuma
Avoid:  tudo
""")
w("gosto/opcoes.py", '''OPCOES = [
    dict(nome="Coral e tinta", familia="vibrante", gosto="""
        Feels:  quente e direto; coral em blocos
        Rules:  - Primária #FF5A3C só em blocos; texto em #101418
                - Títulos 700 em 34/38, tracking -0.02em
                - Raio 12 em controles, 20 em cartões
        Swaps:  nenhuma
        Avoid:  gradiente de lavagem
    """),
]
''')
w("gosto/sem-bloco.md", "# DESIGN.md\n\n## Marca\nsem o bloco de gosto\n")

for i, (nome, cor, tinta, fundo) in enumerate([("Coral", "#ff5a3c", "#101418", "#fff8f4"), ("Dois tons", "#2b59ff", "#0b1020", "#f2f5ff"),
                                               ("Editorial", "#7a2e2e", "#1c1a17", "#f7f3ec"), ("Noturno", "#c9a35a", "#f3efe6", "#0e0f12"), ("Da casa", "#0a7d5a", "#111", "#f6f7f8")], 1):
    alt = 1700 if i == 3 else 820
    w(f"mesa/{i}.html", f"<!doctype html><html><head><meta charset=utf-8><style>body{{margin:0;background:{fundo};color:{tinta};font:16px/1.4 system-ui;"
                        f"min-height:{alt}px;padding:48px;box-sizing:border-box}}b{{color:{cor};font-size:72px}}</style></head><body><h1>{nome}</h1><b>1.248</b>"
                        "<p>marcadores dentro da variante não podem quebrar o seletor: __R__ __C__ __V__ </script></p></body></html>")

for v in ("v1", "v2"):
    for n in ("A", "B", "C", "D"):
        w(f"par31/{v}/project/{n}.dc.html", f"<title>{n}</title>")
linhas = [dict(origem="v1", arquivo=n, titulo=n, chave="v1/" + n, nova=n, status="mantida", motivo="") for n in ("A", "B", "C", "D")]
w("par31/state/sem.json", json.dumps(linhas, ensure_ascii=False, indent=1))
for l, c in zip(linhas, ("igual", "melhoria: título de 28 para 34 para caber o nome longo em DE", "perda", "fora da amostra")):
    l["comparada"] = c
w("par31/state/ruim.json", json.dumps(linhas, ensure_ascii=False, indent=1))
linhas[2]["comparada"] = "perda corrigida: a foto do hero voltou"
w("par31/state/bom.json", json.dumps(linhas, ensure_ascii=False, indent=1))

# opções em peças: duas opções com um defeito de cada tipo (v3.2)
S = lambda pid, nome, corpo: f'<section data-peca="{pid}" data-peca-nome="{nome}">{corpo}</section>'
OKP = lambda pid, nome: S(pid, nome, "<div><b>Jiboia</b><small>Sala, a cada 7 dias</small><span>250 ml</span></div>")
RUIM = "".join([
    OKP("tela", "Tela-chave · Hoje, com as regas do dia"),
    S("paleta", "paleta", "<div><i></i><i></i><span>#157A43 ação primária</span></div>"),
    S("tipo", "Fontes e escala · do número ao apoio", "<b>Aa</b>"),
    S("acoes", "Botões · regar e adiar", '<div><button data-estado="repouso">Button</button><button>Regar agora</button><span>Adiar para amanhã</span></div>'),
    S("campos", "Campos · nome e quantidade", '<div data-estado="vazio"><span>Nome da planta</span></div><div data-estado="foco"><span>Jiboia da sala</span></div><div data-estado="erro"><span>Informe ao menos 20 ml</span></div>'),
    S("selecao", "Seleção · período e cômodo", '<div><button data-estado="selecionado">Hoje</button><button data-estado="repouso">Semana</button><span>Mês</span></div>'),
    S("lista", "Lista · planta a regar e regada", '<div data-estado="repouso"><b>Jiboia</b><small>Sala</small></div><div data-estado="concluido"><b>Costela-de-adão</b><small>Regada</small></div>'),
    S("cartao", "Cartão de dado · regas de hoje", '<div><b>3</b><small>regas de hoje</small><img src="https://placehold.co/80x80"></div>'),
    S("navegacao", "Navegação · topo e barra de abas", '<nav><a href="#hoje">Hoje</a><a href="#plantas">Plantas</a><a href="#ajustes">Ajustes</a></nav>'),
])
w("pecas/ruim/1-a.html", "<!doctype html><html><head><style>.x{animation:gira 1s infinite}@keyframes gira{to{opacity:1}}</style></head><body>" + RUIM + "</body></html>")
w("pecas/ruim/2-b.html", "<!doctype html><html><head><style>.x{color:red}</style></head><body>" + RUIM.replace(S("navegacao", "Navegação · topo e barra de abas", '<nav><a href="#hoje">Hoje</a><a href="#plantas">Plantas</a><a href="#ajustes">Ajustes</a></nav>'), "")
  .replace("<b>Costela-de-adão</b><small>Regada</small>", "<b>Samambaia</b><small>Regada ontem</small>") + S("assinatura", "Momento assinatura · o anel fecha", "<div><b>3</b><small>de 3 regas</small><span>feitas</span></div>") + "</body></html>")

T = os.path.join(W, "terceiros"); O = os.path.join(T, "orig")
os.makedirs(O, exist_ok=True)
g = lambda *a: subprocess.run(["git", "-c", "user.email=t@t", "-c", "user.name=t", "-c", "commit.gpgsign=false"] + list(a), cwd=O, check=True, capture_output=True, text=True).stdout.strip()
g("init", "-q", ".")
w("terceiros/orig/skills/x/SKILL.md", "a\n"); w("terceiros/orig/docs/a.md", "d\n")
g("add", "-A"); g("commit", "-qm", "inicio"); c0 = g("rev-parse", "HEAD")
w("terceiros/orig/docs/a.md", "d\nb\n"); g("commit", "-qam", "docs: fora dos caminhos"); c1 = g("rev-parse", "HEAD")
o = lambda i, commit, cam, **k: dict(dict(id=i, repo="local/" + i, url=O, commit=commit, revisado="2026-12-01", licenca="MIT", uso="destilada", caminhos=cam, o_que="x", onde=["a.md"]), **k)
reg = dict(revisado_em="2026-12-01", origens=[o("fora", c0, ["skills/x"]), o("emdia", c1, []), o("some", c0, [], url=os.path.join(T, "nao-existe")),
                                              o("mudo", c0, [], url=os.path.join(T, "nao-existe"), vigiar=False)])
w("terceiros/reg.json", json.dumps(reg, ensure_ascii=False, indent=1))
w("terceiros/dentro.sh", f"cd {O} && echo c >> skills/x/SKILL.md && git -c user.email=t@t -c user.name=t -c commit.gpgsign=false commit -qam 'x: regra nova'\n")
print("fixture v3.1 em", W)
