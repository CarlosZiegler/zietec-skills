# -*- coding: utf-8 -*-
"""Forja · testes dos gates. Gera o produto de teste (tests/fixture.py), roda cada script e confere duas coisas:
cada defeito plantado aparece, e as pranchas boas (Main, M-Lista, M-Detalhe, Selo) não recebem FAIL.

Uso: python3 tests/rodar.py [pasta de trabalho]   (padrão /tmp/forja-testes; sai com código 1 se algum teste falhar)
Rode depois de mexer em qualquer script. Leva ~1 min (o shift_check abre o Chromium para cada controle).
"""
import os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts")
W = sys.argv[1] if len(sys.argv) > 1 else "/tmp/forja-testes"
BOAS = ("Main.dc.html", "M-Lista.dc.html", "M-Detalhe.dc.html", "Selo.dc.html")
ok_all = True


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
    print(("ok   " if not erros else "FALHA") + " " + nome)
    for e in erros:
        print("      " + e)
    if erros:
        print("      --- saída ---\n" + "\n".join("      " + x for x in out.strip().splitlines()[-15:]))
        ok_all = False


shutil.rmtree(W, ignore_errors=True)
subprocess.run([sys.executable, os.path.join(HERE, "fixture.py"), W], check=True, capture_output=True)
P, B = "project", "build"
boas = "|".join(re.escape(x) for x in BOAS)

teste("preflight", f"python3 {S}/preflight.py --out state/preflight.json --agente mobbin=falta", 0, [r"essenciais ok", r"mobbin=falta"])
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
teste("imagens_check: sem Codex vira aviso", f"echo '{{\"agente\":{{\"codex\":\"pulado\"}}}}' > state/pf_no.json && python3 {S}/imagens_check.py {P} --preflight state/pf_no.json", 0,
      [r"WARN sem-imagem\s+Main\.dc\.html", r"^0 FAIL"])
teste("slop_check: hífen automático em título", f"python3 {S}/slop_check.py {P} --radii 12,20,28,999", 1, [r"WARN hifen-em-titulo\s+1\s+M-Ruim"])
teste("checklogic.js (evento falso nos handlers)", f"node {S}/checklogic.js {P}", 1, [r"M-Ruim\.dc\.html erro ao rodar handlers: falha de propósito", r"PROBLEMAS 1$"], [rf"({boas}) "])
teste("holes_check (antigo)", f"python3 {S}/holes_check.py {P}/*.dc.html", 0)
teste("overlap_check (antigo)", f"python3 {S}/overlap_check.py {P}/Main.dc.html {P}/M-Lista.dc.html", None, [r"FAIL|fail|ok|OK|0"])

teste("bars_check (antigo)", f"python3 {S}/bars_check.py {P} --only 'Main|M-'", 0, [r"falhas: 0"])
teste("trunc_check (antigo)", f"python3 {S}/trunc_check.py {P} --only 'Main|M-'", 0, [r"com corte: 0"])
teste("i18n_check (antigo)", f"python3 {S}/i18n_check.py {B}/leis.py", 0, [r"fail: 0"])

print("\nTUDO OK" if ok_all else "\nHÁ TESTES FALHANDO")
sys.exit(0 if ok_all else 1)
