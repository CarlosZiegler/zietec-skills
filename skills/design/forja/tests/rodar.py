# -*- coding: utf-8 -*-
"""Forja · testes dos gates. Gera o produto de teste (tests/fixture.py), roda cada script e confere duas coisas:
cada defeito plantado aparece, e as pranchas boas (Main, M-Lista, M-Detalhe, Selo) não recebem FAIL.
Os testes da v2.17 usam os mini-produtos de tests/fixture_v217.py (fontes, coerência, lotes e os consertos dos gates).
Os da v3.1 usam os de tests/fixture_v31.py (bloco de gosto, mesa do seletor, comparação 1:1, registro de terceiros).

Uso: python3 tests/rodar.py [pasta de trabalho]   (padrão /tmp/forja-testes; sai com código 1 se algum teste falhar)
Rode depois de mexer em qualquer script. Leva ~2 min (o shift_check abre o Chromium para cada controle).
"""
import os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts")
W = sys.argv[1] if len(sys.argv) > 1 else "/tmp/forja-testes"
BOAS = ("Main.dc.html", "M-Lista.dc.html", "M-Detalhe.dc.html", "Selo.dc.html")
ok_all = True
feitos = [0, 0]


def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=W)
    return r.returncode, r.stdout + r.stderr


def teste(nome, cmd, codigo, deve=(), nao_deve=()):
    global ok_all
    rc, out = run(cmd)
    erros = []
    if codigo is not None and rc != codigo:
        erros.append(f"código {rc}, esperado {codigo}")
    for p in deve:
        if not re.search(p, out, re.M):
            erros.append("faltou: " + p)
    for p in nao_deve:
        m = re.search(p, out, re.M)
        if m:
            erros.append("não devia: " + m.group(0)[:100])
    feitos[0] += 1; feitos[1] += bool(erros)
    print(("ok   " if not erros else "FALHA") + " " + nome)
    for e in erros:
        print("      " + e)
    if erros:
        print("      --- saída ---\n" + "\n".join("      " + x for x in out.strip().splitlines()[-15:]))
        ok_all = False


shutil.rmtree(W, ignore_errors=True)
subprocess.run([sys.executable, os.path.join(HERE, "fixture.py"), W], check=True, capture_output=True)
v217 = subprocess.run([sys.executable, os.path.join(HERE, "fixture_v217.py"), W], check=True, capture_output=True, text=True).stdout
TEM_FONTE = "caso bom: sim" in v217
subprocess.run([sys.executable, os.path.join(HERE, "fixture_v31.py"), W], check=True, capture_output=True)
P, B = "project", "build"
boas = "|".join(re.escape(x) for x in BOAS)

teste("preflight", f"python3 {S}/preflight.py --out state/preflight.json --agente mobbin=falta", 0,
      [r"essenciais ok", r"mobbin=falta", r"^(ok|falta)\s+extract_taste_site", r"^(ok|falta)\s+ffmpeg_x264", r"^(ok|aviso)\s+terceiros\s+(\d+ origens vigiadas|não conferido)"], [r"^falta\s+terceiros"])
teste("preflight --sem-terceiros não confere as origens", f"python3 {S}/preflight.py --out state/pf2.json --sem-terceiros", 0, [r"essenciais ok"], [r"terceiros"])
teste("protótipo: link quebrado e erro de runtime", f"python3 {S}/prototipo.py {P} --out out/prototipo.html --title Teste --check --clicks --json state/prototipo.json", 1,
      [r"FAIL link-quebrado\s+M-Ruim\.dc\.html → M-Inexistente\.dc\.html", r"FAIL erro-de-runtime\s+M-Ruim\.dc\.html: .*falha de propósito",
       r"INFO \d+ tela\(s\) que a entrada não alcança: .*M-Orfa", r"^2 FAIL"], [rf"FAIL \S+\s+({boas})"])
teste("protótipo: --lang filtra o idioma", f"python3 {S}/prototipo.py {P} --out out/p-en.html --lang en --only Doc", 0, [r"· 1 telas"])
teste("shift_check: saltos plantados", f"python3 {S}/shift_check.py {P} --wait 1500 --only 'Main|M-'", 1,
      [r"FAIL controle-mudou-de-tamanho\s+M-Ruim\.dc\.html: “Copiar”", r"FAIL controle-pulou\s+M-Ruim\.dc\.html: “Enviar”",
       r"FAIL salto-ao-carregar\s+M-Ruim\.dc\.html: CLS"], [rf"FAIL \S+\s+({boas})"])
teste("slop_check: regras do benchmark da Contra", f"python3 {S}/slop_check.py {P} --radii 12,20,28,999", 1,
      [r"FAIL eyebrow\s+1\s+M-Ruim", r"FAIL italico-no-titulo\s+1\s+M-Ruim", r"FAIL seta-em-link\s+1\s+M-Ruim", r"WARN secao-numerada\s+1\s+Pitch-01"],
      [rf"FAIL (eyebrow|italico-no-titulo|seta-em-link)\s+\d+\s+({boas})"])
teste("traducao_check: nomes em alemão no doc EN e PT", f"python3 {S}/traducao_check.py {P} --screen-base pt --keep state/nao_traduzir.txt", 1,
      [r"Kasualienverwaltung.*no arquivo EN", r"Dienstplanung für Ehrenamtliche.*no arquivo PT", r"^4 FAIL"],
      [r"ChurchDesk|DSGVO|Albuquerque|Service calendar|Agenda de cultos|Gottesdienstkalender"])
teste("leis_check: exemplo disfarçado e regra sem lei", f"python3 {S}/leis_check.py {B}/leis.py --min 2 --md {B}/handoff/LEIS.md --produto Teste", 1,
      [r"FAIL lei-exemplo\s+L-02", r"FAIL regra-sem-lei\s+RN-02", r"WARN termo-desconhecido\s+L-02: Palavra Inventada", r"gravado"],
      [r"\S+\s+L-01:"])
teste("leis_check: LEIS.md gerado", f"grep -c '^## L-0' {B}/handoff/LEIS.md", 0, [r"^2"])
teste("seletor: 2 variantes", f"python3 {S}/seletor.py out/opcoes.html out/prototipo.html:Um out/p-en.html:Dois --recomendada 1", 0, [r"2 variantes"])
# os gates antigos continuam rodando nas pranchas do teste (não mexemos neles além do slop_check)
teste("imagens_check: landing sem imagem com Codex ok", f"echo '{{\"agente\":{{\"codex\":\"ok\"}}}}' > state/pf_ok.json && python3 {S}/imagens_check.py {P} --preflight state/pf_ok.json", 1,
      [r"FAIL sem-imagem\s+Main\.dc\.html: landing", r"FAIL sem-imagem\s+Pitch-01\.dc\.html"])
teste("imagens_check: sem Codex, com a escolha do usuário, vira aviso", f"echo '{{\"agente\":{{\"codex\":\"pulado\",\"codex_escolha\":\"pular\"}}}}' > state/pf_no.json && python3 {S}/imagens_check.py {P} --preflight state/pf_no.json", 0,
      [r"WARN sem-imagem\s+Main\.dc\.html", r"^0 FAIL"])
teste("slop_check: hífen automático em título", f"python3 {S}/slop_check.py {P} --radii 12,20,28,999", 1, [r"WARN hifen-em-titulo\s+1\s+M-Ruim"])
teste("checklogic.js (evento falso nos handlers)", f"node {S}/checklogic.js {P}", 1, [r"M-Ruim\.dc\.html erro ao rodar handlers: falha de propósito", r"PROBLEMAS 1$"], [rf"({boas}) "])
teste("holes_check (antigo)", f"python3 {S}/holes_check.py {P}/*.dc.html", 0)
teste("overlap_check (antigo)", f"python3 {S}/overlap_check.py {P}/Main.dc.html {P}/M-Lista.dc.html", None, [r"FAIL|fail|ok|OK|0"])

teste("bars_check (antigo)", f"python3 {S}/bars_check.py {P} --only 'Main|M-'", 0, [r"falhas: 0"])
teste("trunc_check (antigo)", f"python3 {S}/trunc_check.py {P} --only 'Main|M-'", 0, [r"com corte: 0"])
teste("i18n_check (antigo)", f"python3 {S}/i18n_check.py {B}/leis.py", 0, [r"fail: 0"])

# ---------------------------------------------------------------- v2.17
FP = "fontes/project"
# fontes: caminho relativo e absoluto dão o mesmo resultado; pasta que não existe, arquivo que falta e arquivo
# corrompido param o gate com mensagem (código 2) em vez de medir com a fonte de reserva
if TEM_FONTE:
    for g, fim in (("bars", r"falhas: 0"), ("trunc", r"com corte: 0")):
        teste(f"fontes: {g}_check com caminho relativo", f"python3 {S}/{g}_check.py {FP} --fonts fontes/fonts-ok", 0, [r"^fontes  .*fonts-ok: carregadas nas 1 pranchas que as usam", fim])
        teste(f"fontes: {g}_check com caminho absoluto", f"python3 {S}/{g}_check.py {FP} --fonts {W}/fontes/fonts-ok", 0, [r"^fontes  .*fonts-ok: carregadas nas 1 pranchas que as usam", fim])
    teste("fontes: overlap_check com FORJA_FONTS relativo", f"FORJA_FONTS=fontes/fonts-ok python3 {S}/overlap_check.py {FP}/F-Fonte.dc.html", 0, [r"carregadas nas 1 pranchas", r"fail: 0"])
    teste("fontes: shift_check com caminho relativo", f"python3 {S}/shift_check.py {FP} --fonts fontes/fonts-ok --wait 800", 0, [r"carregadas nas 1 pranchas", r"^0 FAIL"])
    teste("fontes: prints com caminho relativo", f"python3 {S}/prints.py f={FP} --out out/prints-fontes --fonts fontes/fonts-ok", 0, [r"carregadas nas 1 pranchas", r"prints: 1"])
else:
    print("pulado fontes: caso bom (nenhuma fonte .ttf no sistema para copiar)")
for g in ("bars", "trunc"):
    teste(f"fontes: {g}_check com pasta que não existe", f"python3 {S}/{g}_check.py {FP} --fonts fontes/nao-existe", 2, [r"FONTES  a pasta de fontes não existe: .*/fontes/nao-existe", r"gate interrompido"], [r"pranchas: \d"])
teste("fontes: overlap_check com pasta que não existe", f"FORJA_FONTS=fontes/nao-existe python3 {S}/overlap_check.py {FP}/F-Fonte.dc.html", 2, [r"FONTES  a pasta de fontes não existe"])
teste("fontes: shift_check com pasta que não existe", f"python3 {S}/shift_check.py {FP} --fonts fontes/nao-existe", 2, [r"FONTES  a pasta de fontes não existe"])
teste("fontes: arquivo declarado no local.css não existe", f"python3 {S}/bars_check.py {FP} --fonts fontes/fonts-falta", 2, [r"FONTES  1 arquivo\(s\) de fonte declarados .* não existem: f0\.ttf"])
teste("fontes: arquivo corrompido não carrega (document.fonts)", f"python3 {S}/trunc_check.py {FP} --fonts fontes/fonts-ruim", 2,
      [r"FONTES  F-Fonte\.dc\.html: .*(não carregou: forja teste|nenhuma face dela carregou)", r"1 de 1 pranchas renderizaram sem uma fonte declarada"])
teste("fontes: sem --fonts o gate avisa e mede", f"python3 {S}/bars_check.py {FP}", 0, [r"AVISO   sem --fonts", r"falhas: 0"])
# consertos dos gates
XP = "extras/project"
teste("trunc_check: texto só para leitor de tela e <details> fechado não são corte", f"python3 {S}/trunc_check.py {XP} --only X-Oculto", 0, [r"pranchas: 1 com corte: 0"])
teste("trunc_check: o corte de verdade continua pego", f"python3 {S}/trunc_check.py {XP} --only X-Corte", 1, [r"CORTE X-Corte\.dc\.html \| .*Semana 2 de 4"])
teste("bars_check e overlap_check: <details> fechado não conta", f"python3 {S}/bars_check.py {XP} --only X-Oculto && python3 {S}/overlap_check.py {XP}/X-Oculto.dc.html", 0, [r"falhas: 0", r"fail: 0"])
teste("shift_check: data-shift=\"intencional\" vale também ao carregar", f"python3 {S}/shift_check.py salto/project --wait 1500", 1,
      [r"FAIL salto-ao-carregar\s+X-Salto\.dc\.html: CLS", r"INFO salto-declarado\s+X-Salto-declarado\.dc\.html", r"^1 FAIL"], [r"FAIL salto-ao-carregar\s+X-Salto-declarado"])
teste("check_links: prefixo reservado, um idioma declarado e seletor fora da convenção", f"python3 {S}/check_links.py links/project --langs pt,en --screen-base pt", 1,
      [r"na convenção de nomes \(Main, M-, D-, Pitch-, Doc-\) 3 · fora da convenção com seletor 2 · um idioma só \(só links\) 2 · problemas 2",
       r"✗ D-Escuro\.dc\.html sem seletor PT · EN \(Main, M- e D- são nomes reservados", r"✗ EB-001-EN\.dc\.html seletor PT deveria levar a EB-001\.dc\.html"],
      [r"✗ D-Tema", r"✗ Main", r"✗ EB-002"])
teste("slop_check: tabela de 4.000 linhas em menos de 10 s", f"timeout 10 python3 {S}/slop_check.py slop/project --only PAR-", 0, [r"slop_check · 1 artboards"])
teste("slop_check --base-css: classe da tela que repete um nome do kit", f"python3 {S}/slop_check.py slop/project --only S- --base-css slop/kit_base.css", 0,
      [r"WARN classe-colide-com-o-kit\s+1\s+S-Colide\.dc\.html: \.lnk"], [r"classe-colide-com-o-kit.*S-Prefixo"])
teste("imagens_check: inventário do pacote com um canvas só vira um achado", f"python3 {S}/imagens_check.py figuras/painel/project --preflight figuras/state/preflight.json --figuras figuras/state/figuras.json", 1,
      [r"FAIL figura-de-outro-canvas .*8 de 10 pranchas do inventário não estão nas pastas passadas", r"^1 FAIL"], [r"figura-sem-prancha"])
teste("imagens_check: com as pastas de todos os canvases passa", f"python3 {S}/imagens_check.py figuras/painel/project figuras/app/project --preflight figuras/state/preflight.json --figuras figuras/state/figuras.json", 0, [r"^0 FAIL"])
teste("fontes_check: guardado com dois sentidos e ficou-de-fora sem motivo", f"python3 {S}/fontes_check.py --state fstate/state --project fstate/app/project", 1,
      [r"FAIL guardado-com-dois-sentidos\s+g2", r"FAIL fora-sem-motivo\s+x2", r"FAIL feature-sem-tela\s+F-02", r"ficou de fora: 2"], [r"fora-sem-motivo\s+x1", r"guardado-sumiu\s+g1"])
teste("fontes_check --superficie: a feature de outra superfície fica pendente", f"python3 {S}/fontes_check.py --state fstate/state --project fstate/app/project --superficie app", 1,
      [r"pendentes fora de app: 0 pranchas antigas e 1 features"], [r"feature-sem-tela"])
E = f"python3 {S}/entrega_check.py --ws entrega --project entrega/project"
teste("entrega_check --fase inicio: o que pertence à primeira etapa", f"python3 {S}/entrega_check.py --ws entrega --fase inicio", 1,
      [r"fase inicio", r"FAIL passo-sem-registro\s+referencias-visuais", r"FAIL passo-sem-registro\s+gosto: falta build/gosto\.md", r"FAIL passo-sem-registro\s+verdade-unica", r"FAIL passo-sem-registro\s+progresso"],
      [r"simplificar", r"gridlines", r"sem-avaliacao", r"passo-sem-registro\s+(preflight|diario|leis):"])
teste("entrega_check --secoes sem valor usa a lista padrão", f"{E} --secoes", 1, [r"FAIL landing-incompleta\s+Main\.dc\.html: sem a seção como-funciona, diferencial, faq, cta-final"], [r"expected one argument"])
teste("entrega_check --secoes com lista e vazio", f"{E} --secoes hero,planos; {E} --secoes ''", 1, [r"itens medidos"], [r"landing-incompleta"])
teste("entrega_check: prancha acima do limite, frase de bastidor e passo da primeira etapa", f"{E}", 1,
      [r"FAIL prancha-alta-demais\s+X-Alta\.dc\.html: 9000 px \(limite 8000\): divida em duas", r"FAIL rascunho-na-tela\s+X-Bastidor\.dc\.html: frase de bastidor",
       r"referencias-visuais: .* pertence à primeira etapa", r"FAIL passo-sem-registro\s+coerencia: falta state/coerencia\.json"])
# coerência entre telas
CK = f"python3 {S}/coerencia_check.py"
teste("coerencia_check: mini-produto coerente passa e mede", f"{CK} --ws coer-ok --json coer-ok/state/coerencia.json && grep -c '\"fail\": 0' coer-ok/state/coerencia.json", 0,
      [r"coerencia_check · 7 pranchas em 2 pasta\(s\) · 3 pessoas · 2 fluxos \(6 passos\) · \d{2,} fatos medidos", r"^0 FAIL, 0 WARN", r"regras do produto"], [r"^(FAIL|WARN) "])
RUINS = [r"fluxo-sem-prancha\s+A-Recibo", r"fluxo-pessoa\s+A-Pago: 01-comprar, passo 3: o fluxo segue “ana” e a prancha é de “bia”", r"fluxo-papel\s+P-Respondido",
         r"fluxo-estado\s+P-Respondido: .*“Responder” não podia estar aqui", r"fluxo-estado\s+P-Ficha: .*falta “Pago em 10 mar”", r"fluxo-clique\s+A-Pago: .*não há “Pagar R\$ 1\.200”",
         r"fluxo-aparelho\s+02-recepcao: o fluxo mistura larguras \[390, 1440\]", r"fluxo-sem-depois\s+03-sem-depois",
         r"valor-fora-dos-fatos\s+A-Pagar: R\$ 1\.300", r"data-fora-dos-fatos\s+P-Ficha: 11 mar", r"parcela-x-total\s+A-Planos: 6x de 215\.00 = 1290\.00",
         r"percentual-x-base\s+A-Pagar: 10% de 1200\.00 = 120\.00", r"dia-da-semana\s+A-Pago: “ter, 15 mar”", r"contadores\s+P-Fila: “fila” aparece com números diferentes",
         r"contadores\s+P-Fila: .*a tela lista 2 item", r"soma\s+P-Fila: “dia”: as 2 partes somam 1980\.00 e o total da tela é 2080\.00",
         r"aviso-indiscreto\s+N-Aviso: aviso com o nome “Ana Souza” junto de dado sensível \(saude", r"papel-x-dado\s+P-Ficha: o papel “Recepção” não vê “saude”",
         r"papel-x-dado\s+P-Ficha: o papel “Recepção” só vê “documentos” com condição", r"cenario-desconhecido\s+A-Extra", r"taxa-sem-periodo\s+(app/)?A-Planos"]
teste("coerencia_check: um erro plantado de cada família é pego", f"{CK} --ws coer-ruim --json coer-ruim/state/coerencia.json", 1, [r"^FAIL " + x for x in RUINS],
      [r"papel-x-dado\s+P-Fila", r"aviso-indiscreto\s+P-"])
teste("coerencia_check: sem cenarios.py é falha, não 0 FAIL", f"{CK} --ws entrega", 1, [r"FAIL sem-verdade-unica"])
teste("entrega_check lê o state/coerencia.json", f"mkdir -p entrega/state && cp coer-ruim/state/coerencia.json entrega/state/ && {E}", 1, [r"FAIL coerencia-aberta\s+state/coerencia\.json com \d+ FAIL"])
# prints da avaliação saem da mesma lista de fluxos, e o relatório de quem avaliou não é apagado
AV = "coer-ok/out/avaliacao-app"
teste("prints --fluxos: uma pasta por fluxo, todos os passos, TAREFA.md e README.md",
      f"mkdir -p {AV}/01-comprar && echo relatorio > {AV}/AVALIACAO.md && echo velho > {AV}/01-comprar/09.png && python3 {S}/prints.py app=coer-ok/app/project --fluxos coer-ok/build/cenarios.py --out {AV} "
      f"&& ls {AV} {AV}/01-comprar && cat {AV}/AVALIACAO.md {AV}/01-comprar/TAREFA.md && grep -c '01-comprar' {AV}/README.md", 0,
      [r"01-comprar · 3 prints", r"fluxos: 1 · prints: 3", r"^01\.png$", r"^03\.png$", r"^relatorio$", r"Você quer o pacote de 4 consultas", r"^TAREFA\.md$"], [r"^09\.png$", r"02-recepcao"])
teste("prints --fluxos --antes guarda os prints anteriores", f"python3 {S}/prints.py app=coer-ok/app/project --fluxos coer-ok/build/cenarios.py --out {AV} --antes && ls {AV}/antes/01-comprar", 0, [r"^01\.png$", r"^03\.png$"])
# publicação em lotes
L = f"python3 {S}/lote.py --ws lote app"
teste("lote: o canvas.json do lote só aponta para o que sobe nele", f"{L} l1 --n 2 > lote/l1.json && python3 -c \"import json; c=json.load(open('lote/tmp/pub/app-l1/canvas.json')); f=json.load(open('lote/l1.json')); print('boards', sorted(c['boards'])); print('order', c['order']); print('paginas', [p['id'] for p in c['pages']]); print('notas', sorted(c['notes'])); print('files', [x['as'] for x in f])\"", 0,
      [r"boards \['L-1\.dc\.html', 'L-2\.dc\.html'\]", r"paginas \['mobile'\]", r"notas \['n1'\]", r"files \['project/L-1\.dc\.html', 'project/L-2\.dc\.html', 'project/ds/tokens\.json', 'project/canvas\.json'\]"])
teste("lote: --marcar grava versão, sha e lote em state/publicado.json", f"{L} l1 --marcar 1111-aaaa && python3 -c \"import json; d=json.load(open('lote/state/publicado.json')); print(d['canvases']['app']['versao'], len(d['canvases']['app']['arquivos']), d['lotes'][0]['lote'], len(d['lotes'][0]['sha']))\"", 0,
      [r"marcado · app · lote l1 · versão 1111-aaaa · 4 arquivos · no ar: 2 pranchas · falta subir: 4", r"^1111-aaaa 4 l1 4$", r"anote agora no changelog"])
teste("lote: o segundo lote leva o resto e o canvas inteiro", f"{L} l2 --n 10 > lote/l2.json && {L} l2 --marcar 2222-bbbb && {L} --conferir", 0,
      [r"no ar: 6 pranchas · falta subir: 0", r"o disco é igual ao que foi publicado"])
teste("lote: correção de uma prancha sobe só ela, sem o canvas.json", f"cp -r lote/app/project lote/copia && sed -i 's/Tela 3/Tela 3 corrigida/' lote/app/project/L-3.dc.html && {L} --conferir --copia lote/copia; {L} fix --ids L-3 && {L} fix --marcar 3333-cccc && {L} --conferir && python3 {S}/lote.py --ws lote --estado", 0,
      [r"mudou desde a publicação \(1\): L-3\.dc\.html", r"contra a cópia lote/copia: 1 arquivo\(s\) diferente\(s\): L-3\.dc\.html", r'^\[\{"as": "project/L-3\.dc\.html", "path": "[^"]+"\}\]$',
       r"marcado · app · lote fix · versão 3333-cccc · 1 arquivos", r"app: versão 3333-cccc · 6 pranchas no ar · último lote fix"])

# ---------- v3.1: bloco de gosto, mesa do seletor, comparação 1:1 e registro de terceiros
G = f"python3 {S}/gosto_check.py"
teste("gosto_check: 5 blocos bons passam", f"{G} gosto/bom.md --min 5 --json state/gosto.json && python3 -c \"import json; d=json.load(open('state/gosto.json')); print('json', d['blocos'], d['fail'])\"", 0,
      [r"5 bloco\(s\): 1 · Coral e tinta", r"^0 FAIL, 0 WARN · itens medidos: 35$", r"^json 5 0$"])
teste("gosto_check: um defeito de cada tipo", f"{G} gosto/ruim.md --min 5", 1,
      [r"FAIL blocos-faltando\s+gosto/ruim\.md: 3 bloco", r"FAIL regras-contagem\s+1 · Vaga: 2 regra", r"FAIL regra-sem-numero\s+1 · Vaga: “Títulos pesados",
       r"FAIL regra-com-coordenada\s+1 · Vaga: “Botão em x = 752", r"FAIL avoid-vazio\s+1 · Vaga", r"FAIL swaps-ausente\s+2 · Cópia:", r"FAIL opcoes-iguais\s+3 · Cópia de novo: mesmas regras de “2 · Cópia”", r"^7 FAIL"],
      [r"FAIL \S+\s+3 · Cópia de novo: (?!mesmas)"])
teste("gosto_check: bloco dentro de uma string do opcoes.py, com o nome do campo", f"{G} gosto/opcoes.py", 0, [r"1 bloco\(s\): Coral e tinta", r"^0 FAIL"])
teste("gosto_check: DESIGN.md sem bloco é falha, não 0 FAIL", f"{G} gosto/sem-bloco.md --min 1", 1, [r"FAIL blocos-faltando", r"itens medidos: 0"])
M = " ".join(f"mesa/{i}.html:Opção-{i}" for i in range(1, 6))
teste("seletor: abre na mesa e os marcadores dentro de uma variante não quebram a página", f"python3 {S}/seletor.py out/mesa.html {M} --recomendada 3 && python3 {HERE}/prova_mesa.py out/mesa.html", 0,
      [r"5 variantes · abre em: mesa", r"^abre em: mesa · peças: 5$", r"^sobreposições: 0 · tudo na janela: True$", r"^altura cresce até o conteúdo: True$", r"^tecla 2: sozinha · 2 · Opção-2",
       r"^Esc: mesa$", r"^duplo clique na 4: sozinha · 4 · Opção-4", r"^zoom com Ctrl \+ rolagem: True$", r"^arrastar move: 200$", r"^0 enquadra: True$", r"^clique no nome fica na mesa: mesa$", r"^erros de console: 0"])
teste("seletor --abrir sozinha e variante única", f"python3 {S}/seletor.py out/s2.html mesa/1.html:Um mesa/2.html:Dois --abrir sozinha; python3 {S}/seletor.py out/s1.html mesa/1.html:Um", 0,
      [r"2 variantes · abre em: sozinha", r"1 variantes · abre em: sozinha"])
PC = f"python3 {S}/parity_check.py --old par31/v1/project --new par31/v2/project"
teste("parity_check sem --comparadas continua como era", f"{PC} --map par31/state/sem.json", 0, [r"mantida: 4", r"problemas: 0"], [r"comparadas"])
teste("parity_check --comparadas: prancha mantida sem comparação", f"{PC} --map par31/state/sem.json --comparadas", 1, [r"FAIL sem-comparacao: v1/A", r"comparadas 1:1: 0 de 4", r"problemas: 4"])
teste("parity_check --comparadas: perda sem dono", f"{PC} --map par31/state/ruim.json --comparadas", 1, [r"FAIL comparacao-sem-dono: v1/C com comparada='perda'", r"comparadas 1:1: 2 de 4 · fora da amostra: 1", r"problemas: 1"])
teste("parity_check --comparadas: tudo com dono passa", f"{PC} --map par31/state/bom.json --comparadas", 0, [r"comparadas 1:1: 3 de 4 · fora da amostra: 1", r"problemas: 0"])
TC = f"python3 {S}/terceiros_check.py --registro terceiros/reg.json"
teste("terceiros_check: quem andou, quem não responde e quem não é vigiado", f"{TC} --estrito", 1,
      [r"^andou\s+fora\s+local/fora\s+[0-9a-f]{7} → [0-9a-f]{7}", r"^sem-resposta\s+some", r"^em-dia\s+emdia", r"3 origens vigiadas · 1 em dia · 1 pedem releitura · 1 sem resposta · rode com --fundo"], [r"mudo"])
teste("terceiros_check --fundo: commit fora dos caminhos não pede releitura", f"{TC} --fundo --estrito", 0, [r"^andou-fora\s+fora\s+local/fora\s+1 commit\(s\), nenhum nos caminhos vigiados", r"0 pedem releitura · 1 andaram fora dos caminhos"])
teste("terceiros_check --fundo: commit no caminho vigiado pede releitura e diz onde a Forja usa", f"sh terceiros/dentro.sh && {TC} --fundo --estrito", 1,
      [r"^andou-nos-caminhos\s+fora\s+local/fora\s+1 commit\(s\) em skills/x \(de 2 no total\)", r"x: regra nova", r"usada em: a\.md", r"2 pedem releitura"])
teste("terceiros_check --marcar grava o commit conferido", f"{TC} --marcar fora && {TC} && {TC} --tabela", 0,
      [r"^marcado · fora · [0-9a-f]{7} → [0-9a-f]{7} · conferido em \d{4}-\d\d-\d\d", r"^em-dia\s+fora", r"\| \[local/fora\]\(.*\) \| MIT \| destilada \|"])
teste("terceiros_check: o registro da skill é JSON válido, sem id repetido e com commit de 40 dígitos",
      f"python3 -c \"import json,re; d=json.load(open('{S}/../references/terceiros.json')); o=d['origens']; ids=[x['id'] for x in o]; print('origens', len(o), 'ids únicos', len(set(ids))==len(ids), 'commits', all(re.fullmatch('[0-9a-f]{{40}}', x['commit']) for x in o), 'campos', all(all(k in x for k in ('repo','licenca','uso','caminhos','o_que','onde','revisado')) for x in o))\"", 0,
      [r"^origens 17 ids únicos True commits True campos True$"])

print(f"\n{feitos[0]} testes, {feitos[1]} falhando")
print("TUDO OK" if ok_all else "HÁ TESTES FALHANDO")
sys.exit(0 if ok_all else 1)
