# -*- coding: utf-8 -*-
"""Forja · options_template.py: MOLDE das 5 opções de design mostradas em peças reais (SKILL.md 4.2, references/option-pieces.md).

Uma opção de design não se escolhe por uma paleta nem por uma tela só. Escolhe-se vendo as peças do produto naquele
estilo: a tela-chave, a paleta com a fatia de cada cor, as fontes e a escala de tipo, os botões e campos com os estados
lado a lado, a lista, o cartão do número-herói, a navegação, a sheet, o feedback e o momento assinatura.

Como usar num produto: copie este arquivo para build/options/pieces.py e troque
  - PRODUTO e o conteúdo das peças pelos dados da verdade única (build/scenarios.py): pessoas, valores e os rótulos
    das ações do produto. Cada rótulo de ação é o mesmo em toda peça;
  - OPCOES pelas 5 da tabela (build/options.py): tokens por papel, par de fontes, forma, superfície, densidade, motion,
    e o CSS de estrutura de cada uma. Opção que só troca a cor é a mesma opção (taste_check.py: opcoes-iguais).
O conjunto, a ordem e os dados das peças são os mesmos nas 5: é o que torna a comparação justa.

Rodado direto, gera as 5 opções de um produto FICTÍCIO (Vaso, rega de plantas em casa), usado nos testes e como régua
de acabamento:
  python3 scripts/options_template.py <pasta de saída>          # grava 1-….html a 5-….html
  python3 scripts/picker.py out/options.html <pasta>/1-*.html:"…" … --recommended 3
  python3 scripts/pieces_check.py <pasta>/*.html

Cada peça é um <section data-piece="<id>" data-piece-name="Tipo · o que mostra">; os estados levam data-state.
"""
import html, os, sys

PRODUTO = dict(nome="Vaso", linha="rega de plantas em casa", lang="pt-BR")

# ---------- as 5 opções: tokens por papel + o que muda na estrutura
OPCOES = [
    dict(id=1, slug="folha-e-tinta", nome="Folha e tinta", familia="vibrante",
         fontes="family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Inter:wght@400;500;600",
         vars={"bg": "#F4F7F2", "surface": "#FFFFFF", "ink": "#0E1512", "ink2": "#4A554F", "ink3": "#66706A", "line": "rgba(14,21,18,.10)",
               "primary": "#157A43", "primary-ink": "#FFFFFF", "primary-press": "#0F5F33", "bloco": "#157A43", "bloco-ink": "#FFFFFF",
               "soft": "#DDF0E3", "danger": "#B3261E", "ok": "#157A43", "focus": "#0E1512",
               "r-ctl": "14px", "r-card": "22px", "r-pill": "999px", "u": "4px",
               "display": "'Bricolage Grotesque', 'Inter', system-ui, sans-serif", "font": "'Inter', system-ui, sans-serif",
               "peso-titulo": "700", "track": "-0.02em", "ease": "cubic-bezier(.2,.8,.2,1)", "dur": "180ms"},
         css=""),
    dict(id=2, slug="tangerina-e-petroleo", nome="Tangerina e petróleo", familia="vibrante",
         fontes="family=Outfit:wght@500;600;700&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600",
         vars={"bg": "#0B3B40", "surface": "#0F4A50", "ink": "#F3F7F4", "ink2": "#C3D6D2", "ink3": "#A3BDB8", "line": "rgba(243,247,244,.14)",
               "primary": "#FF7A2F", "primary-ink": "#1B1206", "primary-press": "#E86414", "bloco": "#FF7A2F", "bloco-ink": "#1B1206",
               "soft": "#165A61", "danger": "#FFB4A8", "ok": "#9FE3B4", "focus": "#FFFFFF",
               "r-ctl": "999px", "r-card": "28px", "r-pill": "999px", "u": "3.5px",
               "display": "'Outfit', 'DM Sans', system-ui, sans-serif", "font": "'DM Sans', system-ui, sans-serif",
               "peso-titulo": "600", "track": "-0.015em", "ease": "cubic-bezier(.3,1.2,.4,1)", "dur": "220ms"},
         css="""
[data-piece] .card:not(.heroi){border:0;background:var(--surface)}
.seg{background:var(--soft)} .seg button[aria-pressed=true]{background:var(--primary);color:var(--primary-ink)}
.tabbar{background:var(--surface);border:0}
"""),
    dict(id=3, slug="editorial-de-estufa", nome="Editorial de estufa", familia="elegante",
         fontes="family=Fraunces:opsz,wght@9..144,400;9..144,500&family=IBM+Plex+Sans:wght@400;500;600",
         vars={"bg": "#F6F1E7", "surface": "#F6F1E7", "ink": "#1D1B16", "ink2": "#5A554A", "ink3": "#6F695C", "line": "rgba(29,27,22,.16)",
               "primary": "#1D1B16", "primary-ink": "#F6F1E7", "primary-press": "#000000", "bloco": "#E9E1D0", "bloco-ink": "#1D1B16",
               "soft": "#ECE5D6", "danger": "#8E2A1F", "ok": "#4F5B23", "focus": "#4F5B23",
               "r-ctl": "4px", "r-card": "0px", "r-pill": "4px", "u": "4.5px",
               "display": "'Fraunces', Georgia, serif", "font": "'IBM Plex Sans', system-ui, sans-serif",
               "peso-titulo": "400", "track": "-0.01em", "ease": "cubic-bezier(.2,.7,.2,1)", "dur": "160ms"},
         css="""
[data-piece] .card{border:0;border-top:1px solid var(--line);border-radius:0;padding-left:0;padding-right:0;background:transparent}
.linha{border-radius:0;background:transparent;border-bottom:1px solid var(--line);padding-left:0;padding-right:0}
.heroi .num{font-weight:400;font-size:84px}
.tabbar{border-radius:0;border:0;border-top:1px solid var(--line);background:var(--bg)}
.acento{color:#4F5B23}
"""),
    dict(id=4, slug="noite-umida", nome="Noite úmida", familia="elegante",
         fontes="family=Newsreader:opsz,wght@6..72,400;6..72,500&family=Geist:wght@400;500;600",
         vars={"bg": "#0D1110", "surface": "#151B19", "ink": "#EDEBE4", "ink2": "#A9ADA6", "ink3": "#8D928B", "line": "rgba(237,235,228,.10)",
               "primary": "#EDEBE4", "primary-ink": "#0D1110", "primary-press": "#CFCDC6", "bloco": "#151B19", "bloco-ink": "#EDEBE4",
               "soft": "#1B2220", "danger": "#F2A093", "ok": "#C98F5A", "focus": "#C98F5A",
               "r-ctl": "10px", "r-card": "10px", "r-pill": "10px", "u": "4px",
               "display": "'Newsreader', Georgia, serif", "font": "'Geist', system-ui, sans-serif",
               "peso-titulo": "400", "track": "-0.01em", "ease": "cubic-bezier(.2,.7,.2,1)", "dur": "120ms"},
         css="""
.heroi .num,.acento{color:#C98F5A}
.heroi .num{font-weight:400}
.anel circle.v{stroke:#C98F5A}
"""),
    dict(id=5, slug="da-casa", nome="Da casa", familia="casa",
         fontes="family=Inter:wght@400;500;600;700",
         vars={"bg": "#F3F5F6", "surface": "#FFFFFF", "ink": "#101418", "ink2": "#4C5560", "ink3": "#66707C", "line": "rgba(16,20,24,.09)",
               "primary": "#0B7A6E", "primary-ink": "#FFFFFF", "primary-press": "#096257", "bloco": "#FFFFFF", "bloco-ink": "#101418",
               "soft": "#E7ECEE", "danger": "#C0392B", "ok": "#0B7A6E", "focus": "#0B7A6E",
               "r-ctl": "12px", "r-card": "16px", "r-pill": "999px", "u": "4px",
               "display": "'Inter', system-ui, sans-serif", "font": "'Inter', system-ui, sans-serif",
               "peso-titulo": "600", "track": "-0.02em", "ease": "cubic-bezier(.2,.8,.2,1)", "dur": "200ms"},
         css="""
.tabbar,.sheet{background:rgba(255,255,255,.72);-webkit-backdrop-filter:blur(20px) saturate(1.4);backdrop-filter:blur(20px) saturate(1.4);border:1px solid rgba(255,255,255,.6);box-shadow:0 10px 30px rgba(16,20,24,.10)}
.heroi .num{color:var(--ink)}
"""),
]

# ---------- ícones: um conjunto só, traço 1.6, 20 px
I = lambda d: f'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
GOTA = I('<path d="M12 3.5c3 3.6 5.5 6.5 5.5 9.7a5.5 5.5 0 0 1-11 0c0-3.2 2.5-6.1 5.5-9.7z"/>')
FOLHA = I('<path d="M5 19c0-8 5-13 14-14 0 9-5 14-13 14z"/><path d="M5 19c3-4 6-7 10-9"/>')
RELOGIO = I('<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>')
AJUSTES = I('<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>')
BUSCA = I('<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4 4"/>')
MAIS = I('<path d="M12 5v14M5 12h14"/>')
SETA = I('<path d="M9 6l6 6-6 6"/>')
CHECK = I('<path d="M5 12.5l4.5 4.5L19 7.5"/>')

PLANTAS = [("Jiboia", "Sala · a cada 7 dias", "250 ml", "hoje"), ("Manjericão", "Cozinha · todo dia", "120 ml", "hoje"),
           ("Costela-de-adão", "Sala · a cada 10 dias", "400 ml", "hoje"), ("Suculenta", "Varanda · a cada 21 dias", "60 ml", "em 9 dias")]


def linha(nome, meta, ml, quando, extra=""):
    return (f'<div class="linha" {extra}><span class="vaso">{FOLHA}</span><span class="tx"><b>{nome}</b><small>{meta}</small></span>'
            f'<span class="fim"><b class="tn">{ml}</b><small>{quando}</small></span></div>')


def anel(pct, animado=False):
    c = 2 * 3.14159 * 34
    cls = "anel anim" if animado else "anel"
    return (f'<svg class="{cls}" viewBox="0 0 80 80" width="88" height="88" role="img" aria-label="{pct} % da meta de hoje">'
            f'<circle cx="40" cy="40" r="34" fill="none" stroke="var(--line)" stroke-width="6"/>'
            f'<circle class="v" cx="40" cy="40" r="34" fill="none" stroke="var(--primary)" stroke-width="6" stroke-linecap="round" '
            f'stroke-dasharray="{c:.1f}" stroke-dashoffset="{c * (1 - pct / 100):.1f}" style="--c:{c:.1f};--f:{c * (1 - pct / 100):.1f}" transform="rotate(-90 40 40)"/></svg>')


SPARK = ('<svg class="spark" viewBox="0 0 280 64" width="100%" height="64" preserveAspectRatio="none" role="img" aria-label="Umidade do solo nos últimos 7 dias, de 61 % a 42 %">'
         '<path d="M0 14 L46 20 L93 27 L140 30 L186 38 L233 44 L280 50 L280 64 L0 64 Z" fill="var(--soft)"/>'
         '<path d="M0 14 L46 20 L93 27 L140 30 L186 38 L233 44 L280 50" fill="none" stroke="var(--ink)" stroke-width="1.6"/>'
         '<circle cx="280" cy="50" r="3.5" fill="var(--primary)"/></svg>')

TABBAR = (f'<nav class="tabbar" aria-label="Navegação principal"><a aria-current="page" href="#hoje">{GOTA}<span>Hoje</span></a>'
          f'<a href="#plantas">{FOLHA}<span>Plantas</span></a><a href="#historico">{RELOGIO}<span>Histórico</span></a><a href="#ajustes">{AJUSTES}<span>Ajustes</span></a></nav>')


def est(nome, corpo):
    return f'<figure class="est"><figcaption>{nome}</figcaption>{corpo}</figure>'


def pecas(op):
    """[(id, nome, html)], na ordem do conjunto padrão de um app mobile."""
    v = op["vars"]
    cores = [("bg", "fundo", 46), ("ink", "texto", 22), ("surface", "superfície", 14), ("primary", "ação primária", 10), ("soft", "apoio", 5), ("danger", "erro", 3)]
    paleta = ('<div class="faixa">' + "".join(f'<i style="flex:{p};background:{v[k]}"></i>' for k, _, p in cores) + '</div><dl class="cores">' +
              "".join(f'<div><dt><i style="background:{v[k]}"></i><span class="tn">{v[k]}</span></dt><dd>{papel} · ≈ {p} % da tela-chave</dd></div>' for k, papel, p in cores) + "</dl>")
    fam_d, fam_t = v["display"].split(",")[0].strip("'"), v["font"].split(",")[0].strip("'")
    tipo = (f'<div class="especime"><b class="aa d">Aa</b><div><b>{fam_d}</b><small>display · títulos e o número-herói</small></div></div>'
            + (f'<div class="especime"><b class="aa">Aa</b><div><b>{fam_t}</b><small>interface · texto, rótulos e números</small></div></div>' if fam_t != fam_d else "")
            + '<ol class="escala">'
            f'<li><span class="t-num d">3 regas</span><small>número-herói · {v["peso-titulo"]} · 72/72 · {v["track"]}</small></li>'
            f'<li><span class="t-h1 d">Hoje, 6 de dezembro</span><small>título · {v["peso-titulo"]} · 28/32 · {v["track"]}</small></li>'
            '<li><span class="t-h2">Costela-de-adão</span><small>nome da linha · 600 · 17/22</small></li>'
            '<li><span class="t-body">Regue devagar até a água sair pelo fundo do vaso.</span><small>corpo · 400 · 16/24</small></li>'
            '<li><span class="t-meta">Sala · a cada 10 dias</span><small>apoio · 400 · 13/18</small></li></ol>')
    botoes = "".join(est(n, c) for n, c in [
        ("repouso", '<button class="bt pri" data-state="repouso">Regar agora</button><button class="bt sec" data-state="repouso">Adiar para amanhã</button>'),
        ("pressionado", '<button class="bt pri press" data-state="pressionado">Regar agora</button><button class="bt sec press" data-state="pressionado">Adiar para amanhã</button>'),
        ("foco", '<button class="bt pri foco" data-state="foco">Regar agora</button><button class="bt sec foco" data-state="foco">Adiar para amanhã</button>'),
        ("carregando", '<button class="bt pri carrega" data-state="carregando" aria-busy="true"><i class="giro"></i><span>Regar agora</span></button><button class="bt sec" data-state="desabilitado" disabled>Adiar para amanhã</button>'),
    ]) + f'<div class="outras"><button class="bt quieto">{MAIS}Adicionar planta</button><button class="bt perigo">Remover planta</button></div>'
    campos = (est("vazio", '<label class="campo" data-state="vazio"><span>Nome da planta</span><input type="text" placeholder="Como você chama ela?"></label>')
              + est("foco", '<label class="campo foco" data-state="foco"><span>Nome da planta</span><input type="text" value="Jiboia da sala"></label>')
              + est("erro", '<label class="campo erro" data-state="erro"><span>Água por rega</span><input type="text" inputmode="numeric" value="0 ml" aria-invalid="true"><small>Informe ao menos 20 ml.</small></label>')
              + est("busca e seletor", f'<label class="campo busca" data-state="preenchido"><span class="so-leitor">Buscar planta</span>{BUSCA}<input type="search" value="costela"></label>'
                                       f'<label class="campo" data-state="preenchido"><span>Rega a cada</span><select><option>10 dias</option><option>7 dias</option></select></label>'))
    selecao = ('<div class="seg" role="group" aria-label="Período"><button aria-pressed="true" data-state="selecionado">Hoje</button><button aria-pressed="false" data-state="repouso">Semana</button><button aria-pressed="false">Mês</button></div>'
               '<div class="chips"><button class="chip" aria-pressed="true" data-state="selecionado">Sala</button><button class="chip" aria-pressed="false" data-state="repouso">Cozinha</button><button class="chip" aria-pressed="false">Varanda</button></div>'
               '<label class="troca"><span><b>Lembrete às 8:00</b><small>Um aviso por dia, só se houver rega.</small></span><input type="checkbox" role="switch" checked data-state="ligado"><i></i></label>'
               '<label class="troca"><span><b>Avisar quem mora comigo</b><small>Ana recebe o mesmo aviso.</small></span><input type="checkbox" role="switch" data-state="desligado"><i></i></label>')
    lista = (linha(*PLANTAS[0], extra='data-state="repouso"') + linha(*PLANTAS[1], extra='data-state="selecionado" aria-selected="true"')
             + f'<div class="linha feita" data-state="concluido"><span class="vaso ok">{CHECK}</span><span class="tx"><b>Costela-de-adão</b><small>Regada às 7:42 · 400 ml</small></span><button class="bt quieto mini">Desfazer</button></div>'
             + f'<div class="vazio" data-state="vazio"><b>Nada para regar amanhã</b><small>A próxima rega é a da Suculenta, em 9 dias.</small></div>')
    cartao = (f'<div class="card heroi"><small>Regas de hoje</small><div class="hx"><b class="num d tn">3</b>{anel(33)}</div><p>1 de 3 feita · <span class="acento">770 ml</span> no total</p></div>'
              f'<div class="card"><div class="cab"><b>Umidade do solo · Jiboia</b><span class="tn">42 %</span></div>{SPARK}<small>Caiu de 61 % para 42 % em 7 dias. Abaixo de 40 % é hora de regar.</small></div>')
    nav = (f'<header class="topo"><div><small>Sábado</small><b class="d">Hoje, 6 de dezembro</b></div><button class="bt quieto icone" aria-label="Adicionar planta">{MAIS}</button></header>' + TABBAR)
    sheet = (f'<div class="sheet" role="dialog" aria-label="Regar a Jiboia"><i class="alca"></i><b class="d">Regar a Jiboia?</b><p>250 ml, devagar. A última rega foi há 7 dias.</p>'
             f'<button class="bt pri largo">Regar agora</button><button class="bt sec largo">Adiar para amanhã</button></div>')
    feedback = (f'<div class="toast" role="status"><span class="vaso ok">{CHECK}</span><span>Rega registrada · 250 ml</span><button class="bt quieto mini">Desfazer</button></div>'
                '<div class="aviso"><b>Sem conexão</b><small>As regas de hoje ficam salvas aqui e sobem quando a rede voltar.</small></div>'
                '<div class="linha esq" aria-hidden="true"><span class="vaso sk"></span><span class="tx"><i class="sk" style="width:46%"></i><i class="sk" style="width:68%"></i></span><span class="fim"><i class="sk" style="width:48px"></i></span></div>'
                '<div class="prog" role="progressbar" aria-valuenow="1" aria-valuemin="0" aria-valuemax="3" aria-label="1 de 3 regas feitas"><i style="width:33%"></i></div>')
    assinatura = (f'<div class="ass"><div class="hx">{anel(100, animado=True)}<div><b class="num d tn conta" aria-label="3 de 3 regas">3</b><small>de 3 regas feitas</small></div></div>'
                  f'<p>O anel fecha em {v["dur"]} × 6 quando a última rega do dia é marcada. Nada mais na tela se move.</p>'
                  '<button class="bt quieto mini pausa" type="button" aria-pressed="false">Pausar</button></div>')
    tela = (f'<div class="fone"><header class="topo"><div><small>Sábado</small><b class="d">Hoje, 6 de dezembro</b></div><button class="bt quieto icone" aria-label="Adicionar planta">{MAIS}</button></header>'
            f'<div class="card heroi"><small>Regas de hoje</small><div class="hx"><b class="num d tn">3</b>{anel(33)}</div><p>1 de 3 feita · <span class="acento">770 ml</span> no total</p></div>'
            '<div class="seg" role="group" aria-label="Período"><button aria-pressed="true">Hoje</button><button aria-pressed="false">Semana</button><button aria-pressed="false">Mês</button></div>'
            + linha(*PLANTAS[0]) + linha(*PLANTAS[1])
            + f'<div class="linha feita"><span class="vaso ok">{CHECK}</span><span class="tx"><b>Costela-de-adão</b><small>Regada às 7:42 · 400 ml</small></span><span class="fim">{SETA}</span></div>'
            + '<button class="bt pri largo">Regar agora</button>' + TABBAR + "</div>")
    aplicacao = (f'<div class="notif"><span class="vaso">{GOTA}</span><div><b>Vaso</b><p>A Jiboia e o Manjericão pedem água hoje. 370 ml no total.</p></div><small>8:00</small></div>'
                 f'<div class="widget"><small>Hoje</small><b class="num d tn">3</b><span>regas · 770 ml</span></div>')
    return [
        ("tela", "Tela-chave · Hoje, com as regas do dia", tela),
        ("paleta", "Paleta · cada cor com a fatia que ocupa na tela-chave", paleta),
        ("tipo", "Fontes e escala · do número-herói ao texto de apoio", tipo),
        ("acoes", "Botões · regar, adiar, adicionar e remover, estado por estado", botoes),
        ("campos", "Campos · nome, quantidade com erro, busca e seletor", campos),
        ("selecao", "Seleção · período, cômodo e lembretes", selecao),
        ("lista", "Lista · planta a regar, selecionada, regada e dia vazio", lista),
        ("cartao", "Cartão de dado · regas de hoje e umidade do solo", cartao),
        ("navegacao", "Navegação · topo e barra de abas", nav),
        ("sheet", "Sheet · confirmar a rega", sheet),
        ("feedback", "Feedback · rega registrada, sem conexão, carregando e progresso", feedback),
        ("assinatura", "Momento assinatura · o anel fecha na última rega", assinatura),
        ("aplicacao", "Aplicação · notificação e widget, fora da tela-chave", aplicacao),
    ]


BASE = r"""
*,*::before,*::after{box-sizing:border-box}
html{background:#efefec}
body{margin:0;padding:40px 40px 96px;font:16px/1.5 var(--font);color:var(--ink);-webkit-font-smoothing:antialiased}
.tn{font-variant-numeric:tabular-nums}
.d{font-family:var(--display);letter-spacing:var(--track);font-weight:var(--title-weight)}
.so-leitor{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.cab-op{font:13px/1.3 ui-sans-serif,system-ui,sans-serif;color:#55554f;margin:0 0 28px}
.cab-op b{color:#1c1c1a;font-weight:600}
.mesa{columns:3 380px;column-gap:40px;max-width:1300px}
.p{break-inside:avoid;margin:0 0 44px;display:inline-block;width:100%}
.p>h2{font:12px/1.3 ui-sans-serif,system-ui,sans-serif;font-weight:400;color:#55554f;margin:0 0 10px}
[data-piece]{background:var(--bg);color:var(--ink);padding:calc(var(--u)*6);display:grid;gap:calc(var(--u)*4);border-radius:6px}
[data-piece="tela"]{padding:0;background:transparent;width:390px;max-width:100%}
small{font-size:13px;line-height:18px;color:var(--ink2);display:block}
p{margin:0;color:var(--ink2)}
/* botões */
.bt{font:600 16px/1 var(--font);min-height:48px;padding:0 calc(var(--u)*5);border-radius:var(--r-ctl);border:1px solid transparent;display:inline-flex;gap:8px;align-items:center;justify-content:center;cursor:pointer;
  transition:transform var(--dur) var(--ease),background-color var(--dur) var(--ease),border-color var(--dur) var(--ease);white-space:nowrap}
.bt.pri{background:var(--primary);color:var(--primary-ink)}
.bt.pri:hover{background:var(--primary-press)} .bt.pri:active,.bt.pri.press{background:var(--primary-press);transform:scale(.97)}
.bt.sec{background:transparent;color:var(--ink);border-color:var(--line)}
.bt.sec:hover{border-color:var(--ink3)} .bt.sec:active,.bt.sec.press{transform:scale(.97);border-color:var(--ink)}
.bt.quieto{background:transparent;color:var(--ink);padding:0 calc(var(--u)*3)} .bt.quieto:hover{background:var(--soft)}
.bt.perigo{background:transparent;color:var(--danger);padding:0 calc(var(--u)*3)}
.bt.mini{min-height:36px;font-size:14px} .bt.largo{width:100%} .bt.icone{width:44px;min-height:44px;padding:0}
.bt:focus-visible,.bt.foco{outline:2px solid var(--focus);outline-offset:3px}
.bt[disabled]{opacity:.45;cursor:default}
.bt.carrega span{opacity:.75}
.giro{width:16px;height:16px;border-radius:50%;border:2px solid currentColor;border-right-color:transparent;animation:giro .8s linear infinite}
@keyframes giro{to{transform:rotate(360deg)}}
.est{margin:0;display:grid;gap:8px} .est figcaption{font:11px/1 ui-sans-serif,system-ui,sans-serif;color:var(--ink3)}
[data-piece="acoes"] .est{grid-template-columns:1fr 1fr;align-items:center} [data-piece="acoes"] .est figcaption{grid-column:1/-1}
.outras{display:flex;gap:8px;flex-wrap:wrap;border-top:1px solid var(--line);padding-top:calc(var(--u)*4)}
/* campos */
.campo{display:grid;gap:6px;position:relative}
.campo>span{font-size:13px;line-height:18px;color:var(--ink2)}
.campo input,.campo select{font:16px/1.2 var(--font);color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:var(--r-ctl);min-height:48px;padding:0 calc(var(--u)*4);width:100%;appearance:none}
.campo input::placeholder{color:var(--ink3)}
.campo.foco input,.campo input:focus-visible,.campo select:focus-visible{outline:2px solid var(--focus);outline-offset:1px;border-color:transparent}
.campo.erro input{border-color:var(--danger)} .campo.erro small{color:var(--danger)}
.campo.busca{color:var(--ink3)} .campo.busca svg{position:absolute;left:14px;top:14px} .campo.busca input{padding-left:44px}
/* seleção */
.seg{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;background:var(--soft);padding:3px;border-radius:var(--r-ctl);gap:2px}
.seg button{font:500 15px/1 var(--font);min-height:38px;border:0;background:transparent;color:var(--ink2);border-radius:calc(var(--r-ctl) - 3px);cursor:pointer}
.seg button[aria-pressed=true]{background:var(--surface);color:var(--ink);font-weight:600}
.chips{display:flex;gap:8px;flex-wrap:wrap}
.chip{font:500 14px/1 var(--font);min-height:36px;padding:0 14px;border-radius:var(--r-pill);border:1px solid var(--line);background:transparent;color:var(--ink);cursor:pointer}
.chip[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.troca{display:flex;gap:16px;align-items:center;justify-content:space-between;position:relative}
.troca b{display:block;font-weight:600;font-size:16px;line-height:22px}
.troca input{position:absolute;opacity:0;right:0;width:52px;height:32px;margin:0;cursor:pointer}
.troca i{flex:none;width:52px;height:32px;border-radius:999px;background:var(--line);position:relative;transition:background-color var(--dur) var(--ease)}
.troca i::after{content:"";position:absolute;left:3px;top:3px;width:26px;height:26px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.25);transition:transform var(--dur) var(--ease)}
.troca input:checked+i{background:var(--ok)} .troca input:checked+i::after{transform:translateX(20px)}
.troca input:focus-visible+i{outline:2px solid var(--focus);outline-offset:3px}
/* lista */
.linha{display:flex;gap:12px;align-items:center;padding:calc(var(--u)*3) calc(var(--u)*4);background:var(--surface);border-radius:var(--r-card);min-height:64px}
.linha[aria-selected=true]{box-shadow:inset 0 0 0 2px var(--primary)}
.linha .tx{flex:1;min-width:0} .linha b{display:block;font-weight:600;font-size:17px;line-height:22px}
.linha .fim{text-align:right;color:var(--ink2)} .linha .fim b{font-size:15px;color:var(--ink)}
.linha.feita .tx b{color:var(--ink2);text-decoration:line-through;text-decoration-thickness:1px}
.vaso{flex:none;width:40px;height:40px;border-radius:calc(var(--r-ctl) - 2px);background:var(--soft);color:var(--ink);display:grid;place-items:center}
.vaso.ok{background:var(--ok);color:var(--bg)}
.vazio{border:1px dashed var(--line);border-radius:var(--r-card);padding:calc(var(--u)*5);text-align:center} .vazio b{font-weight:600}
/* cartão */
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-card);padding:calc(var(--u)*5);display:grid;gap:10px}
.card.heroi{background:var(--block);color:var(--block-ink);border-color:transparent}
.card.heroi small,.card.heroi p{color:inherit;opacity:.82}
.hx{display:flex;align-items:center;justify-content:space-between;gap:16px}
.num{font-size:72px;line-height:72px;display:block}
.card.heroi .anel circle:first-child{stroke:currentColor;opacity:.22} .card.heroi .anel circle.v{stroke:currentColor}
.cab{display:flex;justify-content:space-between;gap:12px;align-items:baseline} .cab b{font-weight:600} .cab span{font-size:22px;font-weight:600}
/* navegação */
.topo{display:flex;justify-content:space-between;align-items:center;gap:12px} .topo b{display:block;font-size:28px;line-height:32px}
.tabbar{display:grid;grid-template-columns:repeat(4,1fr);background:var(--surface);border:1px solid var(--line);border-radius:var(--r-card);padding:6px}
.tabbar a{display:grid;justify-items:center;gap:4px;padding:8px 0;font:500 11px/1 var(--font);color:var(--ink3);text-decoration:none;border-radius:calc(var(--r-card) - 6px)}
.tabbar a[aria-current]{color:var(--ink);font-weight:600} .tabbar a:focus-visible{outline:2px solid var(--focus)}
/* sheet */
.sheet{background:var(--surface);border:1px solid var(--line);border-radius:calc(var(--r-card) + 6px) calc(var(--r-card) + 6px) var(--r-card) var(--r-card);padding:12px calc(var(--u)*5) calc(var(--u)*5);display:grid;gap:10px}
.sheet .alca{width:36px;height:4px;border-radius:2px;background:var(--line);justify-self:center;margin-bottom:6px} .sheet b{font-size:22px;line-height:28px}
/* feedback */
.toast{display:flex;gap:10px;align-items:center;background:var(--ink);color:var(--bg);border-radius:var(--r-card);padding:8px 8px 8px 12px;font-size:15px}
.toast .vaso{width:28px;height:28px;border-radius:50%} .toast span:nth-child(2){flex:1} .toast .bt{color:var(--bg)}
.aviso{border-left:0;background:var(--soft);border-radius:var(--r-ctl);padding:12px 16px} .aviso b{font-weight:600}
.sk{display:block;height:12px;border-radius:6px;background:var(--line);margin:5px 0} .vaso.sk{height:40px;margin:0}
.prog{height:6px;border-radius:3px;background:var(--line);overflow:hidden} .prog i{display:block;height:100%;background:var(--primary);border-radius:3px}
/* assinatura */
.ass{display:grid;gap:12px;justify-items:start} .ass .hx{justify-content:flex-start;gap:20px}
.anel.anim circle.v{animation:fecha calc(var(--dur)*6) var(--ease) 1s infinite alternate both}
@keyframes fecha{from{stroke-dashoffset:var(--c)}60%,to{stroke-dashoffset:0}}
.pausado .anel.anim circle.v{animation-play-state:paused}
/* tela e aplicação */
.fone{background:var(--bg);border-radius:44px;padding:28px 20px 20px;display:grid;gap:14px;box-shadow:0 0 0 1px var(--line),0 30px 60px -30px rgba(0,0,0,.35);min-height:780px;align-content:start}
.fone .tabbar{margin-top:6px}
.notif{display:flex;gap:12px;align-items:flex-start;background:var(--surface);border:1px solid var(--line);border-radius:var(--r-card);padding:14px} .notif b{font-weight:600} .notif p{font-size:15px;line-height:20px;color:var(--ink)} .notif>div{flex:1}
.widget{width:156px;height:156px;border-radius:calc(var(--r-card) + 8px);background:var(--block);color:var(--block-ink);padding:16px;display:grid;align-content:space-between} .widget small,.widget span{color:inherit;opacity:.82;font-size:13px} .widget .num{font-size:56px;line-height:56px}
/* paleta e tipo: os únicos lugares com valor em legenda */
.faixa{display:flex;height:64px;border-radius:var(--r-ctl);overflow:hidden;box-shadow:0 0 0 1px var(--line)}
.cores{margin:0;display:grid;grid-template-columns:1fr 1fr;gap:10px 16px} .cores dt{display:flex;gap:8px;align-items:center;font-weight:600;font-size:14px} .cores dt i{width:14px;height:14px;border-radius:4px;box-shadow:0 0 0 1px var(--line)} .cores dd{margin:2px 0 0;font-size:12px;line-height:16px;color:var(--ink2)}
.especime{display:flex;gap:16px;align-items:center} .aa{font:500 56px/1 var(--font)} .aa.d{font-family:var(--display);font-weight:var(--title-weight)} .especime b{font-weight:600}
.escala{list-style:none;margin:0;padding:0;display:grid;gap:12px} .escala li{display:grid;gap:2px;border-top:1px solid var(--line);padding-top:10px} .escala small{font-size:11px;line-height:14px;color:var(--ink3)}
.t-num{font-size:72px;line-height:72px}.t-h1{font-size:28px;line-height:32px}.t-h2{font-size:17px;line-height:22px;font-weight:600}.t-body{font-size:16px;line-height:24px}.t-meta{font-size:13px;line-height:18px;color:var(--ink2)}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}.anel.anim circle.v{stroke-dashoffset:0}}
"""


def pagina(op):
    e = html.escape
    root = ":root{" + "".join(f"--{k}:{val};" for k, val in op["vars"].items()) + "}"
    corpo = "".join(f'<div class="p"><h2>{e(nome)}</h2><section data-piece="{pid}" data-piece-name="{e(nome)}">{h}</section></div>' for pid, nome, h in pecas(op))
    return f"""<!doctype html>
<html lang="{PRODUTO['lang']}" data-op="{op['id']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(PRODUTO['nome'])} · {e(op['nome'])}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{op['fontes']}&display=swap" rel="stylesheet">
<style>{root}{BASE}{op['css']}</style></head><body>
<p class="cab-op"><b>{e(op['nome'])}</b> · {op['familia']} · {e(PRODUTO['nome'])}, {e(PRODUTO['linha'])} (produto fictício, dados de exemplo)</p>
<main class="mesa">{corpo}</main>
<script>document.querySelectorAll('.pausa').forEach(function(b){{b.addEventListener('click',function(){{var p=b.closest('.ass').classList.toggle('pausado');b.setAttribute('aria-pressed',p);b.textContent=p?'Continuar':'Pausar';}});}});</script>
</body></html>"""


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "out/options-template"
    os.makedirs(out, exist_ok=True)
    for op in OPCOES:
        p = os.path.join(out, f"{op['id']}-{op['slug']}.html")
        open(p, "w", encoding="utf-8").write(pagina(op))
        print("gravado", p, "·", len(pecas(op)), "peças ·", op["nome"], "·", op["familia"])


if __name__ == "__main__":
    main()
