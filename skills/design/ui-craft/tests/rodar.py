"""Testes da ui-craft. python3 tests/rodar.py"""
import json, os, subprocess, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
S = os.path.join(RAIZ, "scripts")
falhas = []


def ok(nome, cond, extra=""):
    print(("ok   " if cond else "FAIL ") + nome + (f"  {extra[:300]}" if extra and not cond else ""))
    if not cond:
        falhas.append(nome)


def run(*args):
    r = subprocess.run([sys.executable, *args], capture_output=True, text=True, cwd=RAIZ)
    return r.returncode, r.stdout, r.stderr


# tokens: contraste passa em marcas variadas, nos dois temas
for cor in ["#2563eb", "#e11d48", "#0f766e", "#7c3aed", "#f59e0b", "#111827", "#84cc16", "#06b6d4", "#ec4899", "#ffffff"]:
    c, o, e = run(os.path.join(S, "tokens.py"), "--marca", cor, "--formato", "json")
    ok(f"tokens {cor}: todos os pares de contraste passam", c == 0, e)
c, o, e = run(os.path.join(S, "tokens.py"), "--marca", "#2563eb", "--formato", "json")
t = json.loads(o)
ok("11 tons por escala e 6 escalas", all(len(v) == 11 for v in t["cor"].values()) and len(t["cor"]) == 6)
ok("cinzas tingidos (não cinza puro)", len({t["cor"]["cinza"]["500"][1:3], t["cor"]["cinza"]["500"][3:5], t["cor"]["cinza"]["500"][5:7]}) > 1)
c, o, e = run(os.path.join(S, "tokens.py"), "--marca", "#2563eb")
ok("CSS com sombra válida (rgb com espaços e barra)", "/ 0.06)" in o and not __import__("re").search(r"rgb\(\d+,\d+,\d+ /", o), o[:200])
c, o, e = run(os.path.join(S, "tokens.py"), "--marca", "#0f766e", "--formato", "designmd", "--nome", "Teste")
try:
    import yaml
    fm = yaml.safe_load(o.split("---")[1])
    ok("DESIGN.md: front matter com colors, typography, rounded, spacing, components",
       all(k in fm for k in ["colors", "typography", "rounded", "spacing", "components"]))
except ImportError:
    ok("DESIGN.md: front matter presente", o.startswith("---") and "colors:" in o)
ok("DESIGN.md: seções na ordem do formato",
   [l for l in o.splitlines() if l.startswith("## ")] == ["## Overview", "## Colors", "## Typography", "## Layout", "## Elevation & Depth", "## Shapes", "## Components", "## Do's and Don'ts"])
c, o, e = run(os.path.join(S, "tokens.py"), "--marca", "azul")
ok("cor inválida é erro", c != 0)

# catálogo
for dom, q in [("paleta", "fintech banco"), ("fonte", "editorial elegante"), ("ux", "formulário erro"), ("produto", "clínica agendamento"), ("grafico", "série temporal")]:
    c, o, e = run(os.path.join(S, "buscar.py"), dom, q, "--json")
    ok(f"buscar {dom} “{q}” acha algo", c == 0 and len(json.loads(o)) > 0, e)
ok("licença MIT junto do catálogo", os.path.exists(os.path.join(RAIZ, "references", "dados", "LICENSE")))
ok("licença MIT junto do guia web", os.path.exists(os.path.join(RAIZ, "references", "guia-web", "LICENSE")))

# exemplos: um par por regra
import re, shutil
if shutil.which("node"):
    r = __import__("subprocess").run(["node", "-e", "const {BANCO}=require('./assets/exemplos/banco.js');console.log(JSON.stringify(BANCO.map(b=>[b.id,!!b.a,!!b.d,!!b.mud])))"], capture_output=True, text=True, cwd=RAIZ)
    pares = json.loads(r.stdout)
    ids_regras = re.findall(r"^\*\*([A-J]\d+) · ", open(os.path.join(RAIZ, "references", "regras.md")).read(), re.M)
    ok("um antes e depois para cada regra", sorted(p[0] for p in pares) == sorted(ids_regras) and all(all(p[1:]) for p in pares),
       str(set(ids_regras) ^ {p[0] for p in pares}))

# auditoria
try:
    import playwright  # noqa: F401
    c, o, e = run(os.path.join(S, "auditar.py"), os.path.join(AQUI, "feia.html"), "--mobile", "--formato", "json")
    r = json.loads(o)
    regras = {a["regra"] for a in r["achados"]}
    for rg in ["E6", "B4", "D1", "D3", "D4", "D8", "C2", "A4", "G1", "I1", "H5", "H4", "I3", "I2"]:
        ok(f"auditoria pega {rg} na página feia", rg in regras, str(sorted(regras)))
    ok("página feia sai com 1", c == 1)
    for extra in ([], ["--mobile"], ["--tema", "dark"]):
        c, o, e = run(os.path.join(S, "auditar.py"), os.path.join(AQUI, "boa.html"), *extra, "--formato", "json")
        r = json.loads(o)
        ok(f"página boa limpa {' '.join(extra) or 'desktop'}", c == 0 and not r["achados"], str(r["achados"])[:300])
        ok(f"página boa mediu algo {' '.join(extra) or 'desktop'}", r["medidas"]["textos"] > 5)
    vazio = os.path.join(AQUI, "_vazio.html")
    open(vazio, "w").write("<!DOCTYPE html><html><body></body></html>")
    c, o, e = run(os.path.join(S, "auditar.py"), vazio, "--formato", "json")
    os.remove(vazio)
    ok("página vazia falha (não passa vazia)", c == 1)
except ImportError:
    print("skip auditoria: Playwright não instalado")

print("\nTUDO OK" if not falhas else f"\n{len(falhas)} FALHA(S)")
sys.exit(1 if falhas else 0)
