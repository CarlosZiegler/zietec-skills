# -*- coding: utf-8 -*-
"""Forja · testes dos gates. Gera o produto de teste (tests/fixture.py), roda cada script e confere duas coisas:
cada defeito plantado aparece, e as pranchas boas (Main, M-Lista, M-Detalhe, Selo) não recebem FAIL.
Os testes da v2.17 usam os mini-produtos de tests/fixture_v217.py (fontes, coerência, lotes e os consertos dos gates).
Os da v3.1 usam os de tests/fixture_v31.py (bloco de gosto, mesa do seletor, comparação 1:1, registro de terceiros).

Uso: python3 tests/run.py [pasta de trabalho]   (padrão /tmp/forja-testes; sai com código 1 se algum teste falhar)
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

teste("preflight", f"python3 {S}/preflight.py --out state/preflight.json --agent mobbin=falta", 0,
      [r"essenciais ok", r"mobbin=falta", r"^(ok|falta)\s+extract_taste_site", r"^(ok|falta)\s+ffmpeg_x264", r"^(ok|aviso)\s+terceiros\s+(\d+ origens vigiadas|não conferido)"], [r"^falta\s+terceiros"])
teste("preflight --no-third-party não confere as origens", f"python3 {S}/preflight.py --out state/pf2.json --no-third-party", 0, [r"essenciais ok"], [r"terceiros"])
teste("protótipo: link quebrado e erro de runtime", f"python3 {S}/prototype.py {P} --out out/prototype.html --title Teste --check --clicks --json state/prototype.json", 1,
      [r"FAIL link-quebrado\s+M-Ruim\.dc\.html → M-Inexistente\.dc\.html", r"FAIL erro-de-runtime\s+M-Ruim\.dc\.html: .*falha de propósito",
       r"INFO \d+ tela\(s\) que a entrada não alcança: .*M-Orfa", r"^2 FAIL"], [rf"FAIL \S+\s+({boas})"])
teste("protótipo: --lang filtra o idioma", f"python3 {S}/prototype.py {P} --out out/p-en.html --lang en --only Doc", 0, [r"· 1 telas"])
teste("shift_check: saltos plantados", f"python3 {S}/shift_check.py {P} --wait 1500 --only 'Main|M-'", 1,
      [r"FAIL controle-mudou-de-tamanho\s+M-Ruim\.dc\.html: “Copiar”", r"FAIL controle-pulou\s+M-Ruim\.dc\.html: “Enviar”",
       r"FAIL salto-ao-carregar\s+M-Ruim\.dc\.html: CLS"], [rf"FAIL \S+\s+({boas})"])
teste("slop_check: regras do benchmark da Contra", f"python3 {S}/slop_check.py {P} --radii 12,20,28,999", 1,
      [r"FAIL eyebrow\s+1\s+M-Ruim", r"FAIL italico-no-titulo\s+1\s+M-Ruim", r"FAIL seta-em-link\s+1\s+M-Ruim", r"WARN secao-numerada\s+1\s+Pitch-01"],
      [rf"FAIL (eyebrow|italico-no-titulo|seta-em-link)\s+\d+\s+({boas})"])
teste("traducao_check: nomes em alemão no doc EN e PT", f"python3 {S}/translation_check.py {P} --screen-base pt --keep state/do_not_translate.txt", 1,
      [r"Kasualienverwaltung.*no arquivo EN", r"Dienstplanung für Ehrenamtliche.*no arquivo PT", r"^4 FAIL"],
      [r"ChurchDesk|DSGVO|Albuquerque|Service calendar|Agenda de cultos|Gottesdienstkalender"])
teste("leis_check: exemplo disfarçado e regra sem lei", f"python3 {S}/laws_check.py {B}/laws.py --min 2 --md {B}/handoff/LAWS.md --product Teste", 1,
      [r"FAIL lei-exemplo\s+L-02", r"FAIL regra-sem-lei\s+RN-02", r"WARN termo-desconhecido\s+L-02: Palavra Inventada", r"gravado"],
      [r"\S+\s+L-01:"])
teste("leis_check: LAWS.md gerado", f"grep -c '^## L-0' {B}/handoff/LAWS.md", 0, [r"^2"])
teste("seletor: 2 variantes", f"python3 {S}/picker.py out/options.html out/prototype.html:Um out/p-en.html:Dois --recommended 1", 0, [r"2 variantes"])
# os gates antigos continuam rodando nas pranchas do teste (não mexemos neles além do slop_check)
teste("imagens_check: landing sem imagem com Codex ok", f"echo '{{\"agente\":{{\"codex\":\"ok\"}}}}' > state/pf_ok.json && python3 {S}/images_check.py {P} --preflight state/pf_ok.json", 1,
      [r"FAIL sem-imagem\s+Main\.dc\.html: landing", r"FAIL sem-imagem\s+Pitch-01\.dc\.html"])
teste("imagens_check: sem Codex, com a escolha do usuário, vira aviso", f"echo '{{\"agente\":{{\"codex\":\"pulado\",\"codex_escolha\":\"pular\"}}}}' > state/pf_no.json && python3 {S}/images_check.py {P} --preflight state/pf_no.json", 0,
      [r"WARN sem-imagem\s+Main\.dc\.html", r"^0 FAIL"])
teste("slop_check: hífen automático em título", f"python3 {S}/slop_check.py {P} --radii 12,20,28,999", 1, [r"WARN hifen-em-titulo\s+1\s+M-Ruim"])
teste("checklogic.js (evento falso nos handlers)", f"node {S}/checklogic.js {P}", 1, [r"M-Ruim\.dc\.html error running the handlers: falha de propósito", r"PROBLEMS 1$"], [rf"({boas}) "])
teste("holes_check (antigo)", f"python3 {S}/holes_check.py {P}/*.dc.html", 0)
teste("overlap_check (antigo)", f"python3 {S}/overlap_check.py {P}/Main.dc.html {P}/M-Lista.dc.html", None, [r"FAIL|fail|ok|OK|0"])

teste("bars_check (antigo)", f"python3 {S}/bars_check.py {P} --only 'Main|M-'", 0, [r"failures: 0"])
teste("trunc_check (antigo)", f"python3 {S}/trunc_check.py {P} --only 'Main|M-'", 0, [r"clipped: 0"])
teste("i18n_check (antigo)", f"python3 {S}/i18n_check.py {B}/laws.py", 0, [r"fail: 0"])

# ---------------------------------------------------------------- v2.17
FP = "fontes/project"
# fontes: caminho relativo e absoluto dão o mesmo resultado; pasta que não existe, arquivo que falta e arquivo
# corrompido param o gate com mensagem (código 2) em vez de medir com a fonte de reserva
if TEM_FONTE:
    for g, fim in (("bars", r"failures: 0"), ("trunc", r"clipped: 0")):
        teste(f"fontes: {g}_check com caminho relativo", f"python3 {S}/{g}_check.py {FP} --fonts fontes/fonts-ok", 0, [r"^fonts   .*fonts-ok: loaded on the 1 artboards that use them", fim])
        teste(f"fontes: {g}_check com caminho absoluto", f"python3 {S}/{g}_check.py {FP} --fonts {W}/fontes/fonts-ok", 0, [r"^fonts   .*fonts-ok: loaded on the 1 artboards that use them", fim])
    teste("fontes: overlap_check com FORJA_FONTS relativo", f"FORJA_FONTS=fontes/fonts-ok python3 {S}/overlap_check.py {FP}/F-Fonte.dc.html", 0, [r"loaded on the 1 artboards", r"fail: 0"])
    teste("fontes: shift_check com caminho relativo", f"python3 {S}/shift_check.py {FP} --fonts fontes/fonts-ok --wait 800", 0, [r"loaded on the 1 artboards", r"^0 FAIL"])
    teste("fontes: prints com caminho relativo", f"python3 {S}/prints.py f={FP} --out out/prints-fontes --fonts fontes/fonts-ok", 0, [r"loaded on the 1 artboards", r"prints: 1"])
else:
    print("pulado fontes: caso bom (nenhuma fonte .ttf no sistema para copiar)")
for g in ("bars", "trunc"):
    teste(f"fontes: {g}_check com pasta que não existe", f"python3 {S}/{g}_check.py {FP} --fonts fontes/nao-existe", 2, [r"FONTS   the fonts folder does not exist: .*/fontes/nao-existe", r"gate stopped"], [r"artboards: \d"])
teste("fontes: overlap_check com pasta que não existe", f"FORJA_FONTS=fontes/nao-existe python3 {S}/overlap_check.py {FP}/F-Fonte.dc.html", 2, [r"FONTS   the fonts folder does not exist"])
teste("fontes: shift_check com pasta que não existe", f"python3 {S}/shift_check.py {FP} --fonts fontes/nao-existe", 2, [r"FONTS   the fonts folder does not exist"])
teste("fontes: arquivo declarado no local.css não existe", f"python3 {S}/bars_check.py {FP} --fonts fontes/fonts-falta", 2, [r"FONTS   1 font file\(s\) declared in .* do not exist: f0\.ttf"])
teste("fontes: arquivo corrompido não carrega (document.fonts)", f"python3 {S}/trunc_check.py {FP} --fonts fontes/fonts-ruim", 2,
      [r"FONTS   F-Fonte\.dc\.html: .*(did not load: forja teste|none of its faces loaded)", r"1 of 1 artboards rendered without a font declared"])
teste("fontes: sem --fonts o gate avisa e mede", f"python3 {S}/bars_check.py {FP}", 0, [r"WARNING no --fonts", r"failures: 0"])
# consertos dos gates
XP = "extras/project"
teste("trunc_check: texto só para leitor de tela e <details> fechado não são corte", f"python3 {S}/trunc_check.py {XP} --only X-Oculto", 0, [r"artboards: 1 clipped: 0"])
teste("trunc_check: o corte de verdade continua pego", f"python3 {S}/trunc_check.py {XP} --only X-Corte", 1, [r"CLIPPED X-Corte\.dc\.html \| .*Semana 2 de 4"])
teste("bars_check e overlap_check: <details> fechado não conta", f"python3 {S}/bars_check.py {XP} --only X-Oculto && python3 {S}/overlap_check.py {XP}/X-Oculto.dc.html", 0, [r"failures: 0", r"fail: 0"])
teste("shift_check: data-shift=\"intentional\" vale também ao carregar", f"python3 {S}/shift_check.py salto/project --wait 1500", 1,
      [r"FAIL salto-ao-carregar\s+X-Salto\.dc\.html: CLS", r"INFO salto-declarado\s+X-Salto-declarado\.dc\.html", r"^1 FAIL"], [r"FAIL salto-ao-carregar\s+X-Salto-declarado"])
teste("check_links: prefixo reservado, um idioma declarado e seletor fora da convenção", f"python3 {S}/check_links.py links/project --langs pt,en --screen-base pt", 1,
      [r"na convenção de nomes \(Main, M-, D-, Pitch-, Doc-\) 3 · fora da convenção com seletor 2 · um idioma só \(só links\) 2 · problemas 2",
       r"✗ D-Escuro\.dc\.html sem seletor PT · EN \(Main, M- e D- são nomes reservados", r"✗ EB-001-EN\.dc\.html seletor PT deveria levar a EB-001\.dc\.html"],
      [r"✗ D-Tema", r"✗ Main", r"✗ EB-002"])
teste("slop_check: tabela de 4.000 linhas em menos de 10 s", f"timeout 10 python3 {S}/slop_check.py slop/project --only PAR-", 0, [r"slop_check · 1 artboards"])
teste("slop_check --base-css: classe da tela que repete um nome do kit", f"python3 {S}/slop_check.py slop/project --only S- --base-css slop/kit_base.css", 0,
      [r"WARN classe-colide-com-o-kit\s+1\s+S-Colide\.dc\.html: \.lnk"], [r"classe-colide-com-o-kit.*S-Prefixo"])
teste("imagens_check: inventário do pacote com um canvas só vira um achado", f"python3 {S}/images_check.py figuras/painel/project --preflight figuras/state/preflight.json --figures figuras/state/figures.json", 1,
      [r"FAIL figura-de-outro-canvas .*8 de 10 pranchas do inventário não estão nas pastas passadas", r"^1 FAIL"], [r"figura-sem-prancha"])
teste("imagens_check: com as pastas de todos os canvases passa", f"python3 {S}/images_check.py figuras/painel/project figuras/app/project --preflight figuras/state/preflight.json --figures figuras/state/figures.json", 0, [r"^0 FAIL"])
teste("fontes_check: guardado com dois sentidos e ficou-de-fora sem motivo", f"python3 {S}/sources_check.py --state fstate/state --project fstate/app/project", 1,
      [r"FAIL guardado-com-dois-sentidos\s+g2", r"FAIL fora-sem-motivo\s+x2", r"FAIL feature-sem-tela\s+F-02", r"ficou de fora: 2"], [r"fora-sem-motivo\s+x1", r"guardado-sumiu\s+g1"])
teste("fontes_check --surface: a feature de outra superfície fica pendente", f"python3 {S}/sources_check.py --state fstate/state --project fstate/app/project --surface app", 1,
      [r"pendentes fora de app: 0 pranchas antigas e 1 features"], [r"feature-sem-tela"])
E = f"python3 {S}/delivery_check.py --ws entrega --project entrega/project"
teste("entrega_check --phase inicio: o que pertence à primeira etapa", f"python3 {S}/delivery_check.py --ws entrega --phase inicio", 1,
      [r"fase inicio", r"FAIL passo-sem-registro\s+referencias-visuais", r"FAIL passo-sem-registro\s+gosto: falta build/taste\.md", r"FAIL passo-sem-registro\s+verdade-unica", r"FAIL passo-sem-registro\s+progresso"],
      [r"simplificar", r"gridlines", r"sem-avaliacao", r"passo-sem-registro\s+(preflight|diario|leis):"])
teste("entrega_check --sections sem valor usa a lista padrão", f"{E} --sections", 1, [r"FAIL landing-incompleta\s+Main\.dc\.html: sem a seção como-funciona, diferencial, faq, cta-final"], [r"expected one argument"])
teste("entrega_check --sections com lista e vazio", f"{E} --sections hero,planos; {E} --sections ''", 1, [r"itens medidos"], [r"landing-incompleta"])
teste("entrega_check: prancha acima do limite, frase de bastidor e passo da primeira etapa", f"{E}", 1,
      [r"FAIL prancha-alta-demais\s+X-Alta\.dc\.html: 9000 px \(limite 8000\): divida em duas", r"FAIL rascunho-na-tela\s+X-Bastidor\.dc\.html: frase de bastidor",
       r"referencias-visuais: .* pertence à primeira etapa", r"FAIL passo-sem-registro\s+coerencia: falta state/coherence\.json"])
# coerência entre telas
CK = f"python3 {S}/coherence_check.py"
teste("coerencia_check: mini-produto coerente passa e mede", f"{CK} --ws coer-ok --json coer-ok/state/coherence.json && grep -c '\"fail\": 0' coer-ok/state/coherence.json", 0,
      [r"coerencia_check · 7 pranchas em 2 pasta\(s\) · 3 pessoas · 2 fluxos \(6 passos\) · \d{2,} fatos medidos", r"^0 FAIL, 0 WARN", r"regras do produto"], [r"^(FAIL|WARN) "])
RUINS = [r"fluxo-sem-prancha\s+A-Recibo", r"fluxo-pessoa\s+A-Pago: 01-comprar, passo 3: o fluxo segue “ana” e a prancha é de “bia”", r"fluxo-papel\s+P-Respondido",
         r"fluxo-estado\s+P-Respondido: .*“Responder” não podia estar aqui", r"fluxo-estado\s+P-Ficha: .*falta “Pago em 10 mar”", r"fluxo-clique\s+A-Pago: .*não há “Pagar R\$ 1\.200”",
         r"fluxo-aparelho\s+02-recepcao: o fluxo mistura larguras \[390, 1440\]", r"fluxo-sem-depois\s+03-sem-depois",
         r"valor-fora-dos-fatos\s+A-Pagar: R\$ 1\.300", r"data-outside-facts\s+P-Ficha: 11 mar", r"parcela-x-total\s+A-Planos: 6x de 215\.00 = 1290\.00",
         r"percentual-x-base\s+A-Pagar: 10% de 1200\.00 = 120\.00", r"dia-da-semana\s+A-Pago: “ter, 15 mar”", r"contadores\s+P-Fila: “fila” aparece com números diferentes",
         r"contadores\s+P-Fila: .*a tela lista 2 item", r"soma\s+P-Fila: “dia”: as 2 partes somam 1980\.00 e o total da tela é 2080\.00",
         r"aviso-indiscreto\s+N-Aviso: aviso com o nome “Ana Souza” junto de dado sensível \(saude", r"papel-x-dado\s+P-Ficha: o papel “Recepção” não vê “saude”",
         r"papel-x-dado\s+P-Ficha: o papel “Recepção” só vê “documentos” com condição", r"cenario-desconhecido\s+A-Extra", r"taxa-sem-periodo\s+(app/)?A-Planos"]
teste("coerencia_check: um erro plantado de cada família é pego", f"{CK} --ws coer-ruim --json coer-ruim/state/coherence.json", 1, [r"^FAIL " + x for x in RUINS],
      [r"papel-x-dado\s+P-Fila", r"aviso-indiscreto\s+P-"])
teste("coerencia_check: sem scenarios.py é falha, não 0 FAIL", f"{CK} --ws entrega", 1, [r"FAIL sem-verdade-unica"])
teste("entrega_check lê o state/coherence.json", f"mkdir -p entrega/state && cp coer-ruim/state/coherence.json entrega/state/ && {E}", 1, [r"FAIL coerencia-aberta\s+state/coherence\.json com \d+ FAIL"])
# prints da avaliação saem da mesma lista de fluxos, e o relatório de quem avaliou não é apagado
AV = "coer-ok/out/evaluation-app"
teste("prints --flows: uma pasta por fluxo, todos os passos, TASK.md e README.md",
      f"mkdir -p {AV}/01-comprar && echo relatorio > {AV}/EVALUATION.md && echo velho > {AV}/01-comprar/09.png && python3 {S}/prints.py app=coer-ok/app/project --flows coer-ok/build/scenarios.py --out {AV} "
      f"&& ls {AV} {AV}/01-comprar && cat {AV}/EVALUATION.md {AV}/01-comprar/TASK.md && grep -c '01-comprar' {AV}/README.md", 0,
      [r"01-comprar · 3 prints", r"fluxos: 1 · prints: 3", r"^01\.png$", r"^03\.png$", r"^relatorio$", r"Você quer o pacote de 4 consultas", r"^TASK\.md$"], [r"^09\.png$", r"02-recepcao"])
teste("prints --flows --before guarda os prints anteriores", f"python3 {S}/prints.py app=coer-ok/app/project --flows coer-ok/build/scenarios.py --out {AV} --before && ls {AV}/antes/01-comprar", 0, [r"^01\.png$", r"^03\.png$"])
# publicação em lotes
L = f"python3 {S}/batch.py --ws lote app"
teste("lote: o canvas.json do lote só aponta para o que sobe nele", f"{L} l1 --n 2 > lote/l1.json && python3 -c \"import json; c=json.load(open('lote/tmp/pub/app-l1/canvas.json')); f=json.load(open('lote/l1.json')); print('boards', sorted(c['boards'])); print('order', c['order']); print('paginas', [p['id'] for p in c['pages']]); print('notas', sorted(c['notes'])); print('files', [x['as'] for x in f])\"", 0,
      [r"boards \['L-1\.dc\.html', 'L-2\.dc\.html'\]", r"paginas \['mobile'\]", r"notas \['n1'\]", r"files \['project/L-1\.dc\.html', 'project/L-2\.dc\.html', 'project/ds/tokens\.json', 'project/canvas\.json'\]"])
teste("lote: --mark grava versão, sha e lote em state/published.json", f"{L} l1 --mark 1111-aaaa && python3 -c \"import json; d=json.load(open('lote/state/published.json')); print(d['canvases']['app']['versao'], len(d['canvases']['app']['arquivos']), d['lotes'][0]['lote'], len(d['lotes'][0]['sha']))\"", 0,
      [r"marcado · app · lote l1 · versão 1111-aaaa · 4 arquivos · no ar: 2 pranchas · falta subir: 4", r"^1111-aaaa 4 l1 4$", r"anote agora no changelog"])
teste("lote: o segundo lote leva o resto e o canvas inteiro", f"{L} l2 --n 10 > lote/l2.json && {L} l2 --mark 2222-bbbb && {L} --verify", 0,
      [r"no ar: 6 pranchas · falta subir: 0", r"o disco é igual ao que foi publicado"])
teste("lote: correção de uma prancha sobe só ela, sem o canvas.json", f"cp -r lote/app/project lote/copia && sed -i 's/Tela 3/Tela 3 corrigida/' lote/app/project/L-3.dc.html && {L} --verify --copy lote/copia; {L} fix --ids L-3 && {L} fix --mark 3333-cccc && {L} --verify && python3 {S}/batch.py --ws lote --status", 0,
      [r"mudou desde a publicação \(1\): L-3\.dc\.html", r"contra a cópia lote/copia: 1 arquivo\(s\) diferente\(s\): L-3\.dc\.html", r'^\[\{"as": "project/L-3\.dc\.html", "path": "[^"]+"\}\]$',
       r"marcado · app · lote fix · versão 3333-cccc · 1 arquivos", r"app: versão 3333-cccc · 6 pranchas no ar · último lote fix"])

# ---------- v3.1: bloco de gosto, mesa do seletor, comparação 1:1 e registro de terceiros
G = f"python3 {S}/taste_check.py"
teste("gosto_check: 5 blocos bons passam", f"{G} gosto/bom.md --min 5 --json state/taste.json && python3 -c \"import json; d=json.load(open('state/taste.json')); print('json', d['blocos'], d['fail'])\"", 0,
      [r"5 bloco\(s\): 1 · Coral e tinta", r"^0 FAIL, 0 WARN · itens medidos: 35$", r"^json 5 0$"])
teste("gosto_check: um defeito de cada tipo", f"{G} gosto/ruim.md --min 5", 1,
      [r"FAIL blocos-faltando\s+gosto/ruim\.md: 3 bloco", r"FAIL regras-contagem\s+1 · Vaga: 2 regra", r"FAIL regra-sem-numero\s+1 · Vaga: “Títulos pesados",
       r"FAIL regra-com-coordenada\s+1 · Vaga: “Botão em x = 752", r"FAIL avoid-vazio\s+1 · Vaga", r"FAIL swaps-ausente\s+2 · Cópia:", r"FAIL opcoes-iguais\s+3 · Cópia de novo: mesmas regras de “2 · Cópia”", r"^7 FAIL"],
      [r"FAIL \S+\s+3 · Cópia de novo: (?!mesmas)"])
teste("gosto_check: bloco dentro de uma string do options.py, com o nome do campo", f"{G} gosto/options.py", 0, [r"1 bloco\(s\): Coral e tinta", r"^0 FAIL"])
teste("gosto_check: DESIGN.md sem bloco é falha, não 0 FAIL", f"{G} gosto/sem-bloco.md --min 1", 1, [r"FAIL blocos-faltando", r"itens medidos: 0"])
M = " ".join(f"mesa/{i}.html:Opção-{i}" for i in range(1, 6))
teste("seletor: abre na mesa e os marcadores dentro de uma variante não quebram a página", f"python3 {S}/picker.py out/board.html {M} --recommended 3 && python3 {HERE}/board_proof.py out/board.html", 0,
      [r"5 variantes · abre em: mesa", r"^abre em: mesa · peças: 5$", r"^sobreposições: 0 · tudo na janela: True$", r"^altura cresce até o conteúdo: True$", r"^tecla 2: sozinha · 2 · Opção-2",
       r"^Esc: mesa$", r"^duplo clique na 4: sozinha · 4 · Opção-4", r"^zoom com Ctrl \+ rolagem: True$", r"^arrastar move: 200$", r"^0 enquadra: True$", r"^clique no nome fica na mesa: mesa$", r"^erros de console: 0"])
teste("seletor --open sozinha e variante única", f"python3 {S}/picker.py out/s2.html mesa/1.html:Um mesa/2.html:Dois --open sozinha; python3 {S}/picker.py out/s1.html mesa/1.html:Um", 0,
      [r"2 variantes · abre em: sozinha", r"1 variantes · abre em: sozinha"])
PC = f"python3 {S}/parity_check.py --old par31/v1/project --new par31/v2/project"
teste("parity_check sem --compared continua como era", f"{PC} --map par31/state/sem.json", 0, [r"mantida: 4", r"problemas: 0"], [r"comparadas"])
teste("parity_check --compared: prancha mantida sem comparação", f"{PC} --map par31/state/sem.json --compared", 1, [r"FAIL sem-comparacao: v1/A", r"comparadas 1:1: 0 de 4", r"problemas: 4"])
teste("parity_check --compared: perda sem dono", f"{PC} --map par31/state/ruim.json --compared", 1, [r"FAIL comparacao-sem-dono: v1/C com comparada='perda'", r"comparadas 1:1: 2 de 4 · fora da amostra: 1", r"problemas: 1"])
teste("parity_check --compared: tudo com dono passa", f"{PC} --map par31/state/bom.json --compared", 0, [r"comparadas 1:1: 3 de 4 · fora da amostra: 1", r"problemas: 0"])
TC = f"python3 {S}/third_party_check.py --registry terceiros/reg.json"
teste("terceiros_check: quem andou, quem não responde e quem não é vigiado", f"{TC} --strict", 1,
      [r"^andou\s+fora\s+local/fora\s+[0-9a-f]{7} → [0-9a-f]{7}", r"^sem-resposta\s+some", r"^em-dia\s+emdia", r"3 origens vigiadas · 1 em dia · 1 pedem releitura · 1 sem resposta · rode com --deep"], [r"mudo"])
teste("terceiros_check --deep: commit fora dos caminhos não pede releitura", f"{TC} --deep --strict", 0, [r"^andou-fora\s+fora\s+local/fora\s+1 commit\(s\), nenhum nos caminhos vigiados", r"0 pedem releitura · 1 andaram fora dos caminhos"])
teste("terceiros_check --deep: commit no caminho vigiado pede releitura e diz onde a Forja usa", f"sh terceiros/dentro.sh && {TC} --deep --strict", 1,
      [r"^andou-nos-caminhos\s+fora\s+local/fora\s+1 commit\(s\) em skills/x \(de 2 no total\)", r"x: regra nova", r"usada em: a\.md", r"2 pedem releitura"])
teste("terceiros_check --mark grava o commit conferido", f"{TC} --mark fora && {TC} && {TC} --table", 0,
      [r"^marcado · fora · [0-9a-f]{7} → [0-9a-f]{7} · conferido em \d{4}-\d\d-\d\d", r"^em-dia\s+fora", r"\| \[local/fora\]\(.*\) \| MIT \| destilada \|"])
teste("terceiros_check: o registro da skill é JSON válido, sem id repetido e com commit de 40 dígitos",
      f"python3 -c \"import json,re; d=json.load(open('{S}/../references/third-party.json')); o=d['origens']; ids=[x['id'] for x in o]; print('origens', len(o), 'ids únicos', len(set(ids))==len(ids), 'commits', all(re.fullmatch('[0-9a-f]{{40}}', x['commit']) for x in o), 'campos', all(all(k in x for k in ('repo','licenca','uso','caminhos','o_que','onde','revisado')) for x in o))\"", 0,
      [r"^origens \d+ ids únicos True commits True campos True$"])

# ---------- v3.2: opções em peças reais, comparação por peça, guia e site estático
PK = f"python3 {S}/pieces_check.py"
teste("opcoes_molde gera as 5 opções e o pecas_check passa", f"python3 {S}/options_template.py pecas/ok && {PK} pecas/ok/*.html --json state/pieces.json && python3 -c \"import json; d=json.load(open('state/pieces.json')); print('json', len(d['opcoes']), d['fail'], d['medidos'] > 0)\"", 0,
      [r"gravado pecas/ok/5-da-casa\.html · 13 peças", r"pecas_check · 5 opção\(ões\) · peças por opção: 13, 13, 13, 13, 13", r"^0 FAIL, 0 WARN", r"^json 5 0 True$"])
teste("pecas_check: um defeito de cada tipo", f"{PK} pecas/ruim/*.html", 1,
      [r"FAIL opcoes-faltando\s+-: 2 opção", r"FAIL peca-faltando\s+1-a\.html: sem a peça `assinatura`", r"FAIL conjunto-diferente\s+2-b\.html: só em 1-a\.html: navegacao", r"FAIL peca-sem-nome\s+1-a\.html · paleta",
       r"FAIL peca-vazia\s+1-a\.html · tipo", r"FAIL estados-faltando\s+1-a\.html · acoes: 1 estado", r"FAIL sem-controle-real\s+1-a\.html · campos", r"FAIL texto-generico\s+1-a\.html · acoes: “Button”",
       r"FAIL imagem-de-reserva\s+1-a\.html · cartao", r"FAIL motion-sem-reducao\s+1-a\.html", r"WARN dados-diferentes\s+2-b\.html · lista"])
teste("pecas_check --web cobra a tela em 1440", f"{PK} pecas/ok/*.html --web", 1, [r"FAIL peca-faltando\s+1-folha-e-tinta\.html: sem a peça `web`", r"escopo com web"])
MO = " ".join(f"pecas/ok/{n}:Opção-{n[0]}" for n in ("1-folha-e-tinta.html", "2-tangerina-e-petroleo.html", "3-editorial-de-estufa.html", "4-noite-umida.html", "5-da-casa.html"))
teste("seletor: comparação por peça recorta cada opção na peça escolhida", f"python3 {S}/picker.py out/pieces.html {MO} --width 1380 && python3 {HERE}/board_proof.py out/pieces.html --pieces", 0,
      [r"^peças na pílula: 13 · primeira: Tela-chave$", r"^Botões: 5 recortes, todos menores que a opção inteira: True · nenhuma faltando: True$", r"^\] passa para: campos$",
       r"^duplo clique na 3, numa peça: sozinha, rolada até a peça: True$", r"^Tudo volta à opção inteira: True$", r"^erros de console: 0"])
teste("seletor: opção sem a peça escolhida mostra o aviso", f"python3 {S}/picker.py out/pieces2.html pecas/ok/1-folha-e-tinta.html:Um pecas/ruim/1-a.html:Dois && python3 {HERE}/board_proof.py out/pieces2.html --missing assinatura", 0,
      [r"^sem a peça assinatura: \[False, True\]$"])
teste("entrega_check lê o state/pieces.json", f"mkdir -p entrega/state && echo '{{\"fail\": 2, \"medidos\": 9}}' > entrega/state/pieces.json && python3 {S}/delivery_check.py --ws entrega --phase inicio; "
      f"echo '{{\"dispensado\": \"produto começado na v3.0\"}}' > entrega/state/pieces.json && python3 {S}/delivery_check.py --ws entrega --phase inicio", 1,
      [r"FAIL pecas-abertas\s+state/pieces\.json com 2 FAIL", r"WARN pecas-dispensadas\s+state/pieces\.json dispensa"], [r"passo-sem-registro\s+pecas"])
teste("guia: gera o HTML e o markdown a partir dos dados, e o gravado na skill está em dia", f"python3 {S}/guide.py --out guia --diagrams guia/d && python3 {S}/guide.py --check && grep -o 'data-role=\"rail\"' guia/d/fases.html | wc -l && grep -o 'class=\"spoke\"' guia/d/ciclo.html | wc -l && grep -c '^### 0' guia/GUIDE.md", 0,
      [r"gravado guia/guide\.html e GUIDE\.md · Forja v[\d.]+ · 7 etapas · \d+ origens · \d+ scripts", r"^guia em dia$", r"^7\n6\n7$"])
teste("guia: toda origem do registro aparece com licença e uso, e todo script com a sua frase",
      f"python3 -c \"import json,re; t=json.load(open('{S}/../references/third-party.json')); h=open('guia/guide.html').read(); m=open('guia/GUIDE.md').read(); import os; sc=[f for f in os.listdir('{S}') if f.endswith(('.py','.js')) and not f.startswith('_')]; print('origens', all(o['repo'] in h and o['repo'] in m for o in t['origens']), 'scripts', all('<code>'+f+'</code>' in h for f in sc), 'sem frase vazia', '<td></td>' not in h)\"", 0,
      [r"^origens True scripts True sem frase vazia True$"])
teste("site: o pacote como site estático, com índice, um visualizador por canvas, handoff e guia",
      f"mkdir -p build/handoff out && echo '# DESIGN' > build/handoff/DESIGN.md && echo '# AGENTS' > build/handoff/AGENTS.md && cp out/pieces.html out/options.html && python3 {S}/site.py --ws . --canvas app=project --title Teste --out site && ls site site/handoff && python3 -c \"import json; d=json.load(open('state/site.json')); print('site', d['canvases'][0]['nome'], d['canvases'][0]['pranchas'] > 5, d['extras'], sorted(set(d['handoff']) & set(['AGENTS.md', 'DESIGN.md'])))\" && grep -c 'href=\"app.html\"' site/index.html", 0,
      [r"^app\s+\d+ pranchas · gravado", r"site em site/index\.html · 1 canvas", r"^index\.html$", r"^app\.html$", r"^options\.html$", r"^guide\.html$", r"^AGENTS\.md$",
       r"^site app True \['options\.html', 'guide\.html'\] \['AGENTS\.md', 'DESIGN\.md'\]$", r"^1$"])
teste("site --check repassa a checagem de navegação e falha com link quebrado", f"python3 {S}/site.py --ws . --canvas app=project --title Teste --out site2 --check", 1, [r"FALHOU", r"link-quebrado"])

print(f"\n{feitos[0]} testes, {feitos[1]} falhando")
print("TUDO OK" if ok_all else "HÁ TESTES FALHANDO")
sys.exit(0 if ok_all else 1)
