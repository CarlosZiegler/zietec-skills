"""Testes da right-word. python3 tests/rodar.py"""
import http.server, json, os, subprocess, sys, threading

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
S = os.path.join(RAIZ, "scripts")
falhas = []


def ok(nome, cond, extra=""):
    print(("ok   " if cond else "FAIL ") + nome + (f"  {extra}" if extra and not cond else ""))
    if not cond:
        falhas.append(nome)


def run(*args):
    r = subprocess.run([sys.executable, *args], capture_output=True, text=True, cwd=RAIZ)
    return r.returncode, r.stdout + r.stderr


# dados
c, o = run(os.path.join(S, "termos.py"))
ok("termos.py valida (69 termos, sem campo vazio)", c == 0 and "69 termos" in o, o)

# lentes: detecção
def tracos(txt):
    c, o = run(os.path.join(S, "lentes.py"), txt, "--formato", "json")
    return [t["id"] for t in json.loads(o)["tracos"]] if c == 0 else o

ok("pagamento detectado", "dinheiro" in tracos("checkout com pix e reembolso"))
ok("checkout não vira toggle", "toggle" not in tracos("checkout com pix"))
ok("campo de formulário não vira offline", "offline" not in tracos("campo de e-mail no cadastro"))
ok("equipe de campo vira offline", "offline" in tracos("equipe de campo registra obras sem internet"))
ok("excluir vira destrutiva", "destrutiva" in tracos("botão para excluir projeto"))
ok("cancelar a assinatura vira destrutiva", "destrutiva" in tracos("o aluno pode cancelar a assinatura pelo app"))
ok("busca vira lista", "lista" in tracos("pesquisar clientes"))
ok("landing feia vira layout", "layout" in tracos("redesign da landing, está feia e apertada"))
ok("tela de pagamento não puxa layout", "layout" not in tracos("tela de pagamento com pix"))
c, o = run(os.path.join(S, "lentes.py"), "receita de bolo de cenoura com cobertura")
ok("sem traço avisa em vez de passar vazio", c == 0 and "Nenhum traço detectado" in o, o)
c, o = run(os.path.join(S, "lentes.py"), "checkout com pix", "--formato", "adr", "--adr", "07")
ok("ADR tem decisão e verificação", "## ADR-07" in o and "Idempotency" in o and "**Verificação.**" in o, o)
c, o = run(os.path.join(S, "lentes.py"), "pagar com pix", "--formato", "plano")
ok("pagamento sem optimistic UI", "Sem optimistic UI em dinheiro" in o and "**Optimistic UI**" not in o, o)
a, b = os.path.join(AQUI, "_a.md"), os.path.join(AQUI, "_b.md")
open(a, "w").write("lista de tarefas com busca"); open(b, "w").write("lista de tarefas com busca e opção de excluir")
c, o = run(os.path.join(S, "lentes.py"), "-a", b, "--antes", a)
ok("mudança mostra lentes que entram", "APLICAR **Undo over confirm**" in o and "Traços novos: destrutiva" in o, o)
os.remove(a); os.remove(b)
c, o = run(os.path.join(S, "lentes.py"), "x", "--tracos", "naoexiste")
ok("traço desconhecido é erro", c != 0)

# instalar no repo (duas vezes: não duplica o bloco)
import tempfile
with tempfile.TemporaryDirectory() as d:
    open(os.path.join(d, "CLAUDE.md"), "w").write("# Projeto\n\nRegra antiga.\n")
    run(os.path.join(S, "instalar.py"), d); run(os.path.join(S, "instalar.py"), d)
    txt = open(os.path.join(d, "CLAUDE.md")).read()
    ok("instalar mantém o CLAUDE.md e não duplica o bloco", txt.count("right-word:start") == 1 and "Regra antiga." in txt, txt)
    sk = os.path.join(d, ".claude", "skills", "right-word")
    ok("instalar copia scripts e referências, sem testes nem deck",
       os.path.exists(os.path.join(sk, "scripts", "lentes.py")) and os.path.exists(os.path.join(sk, "references", "glossario"))
       and not os.path.exists(os.path.join(sk, "tests")) and not os.path.exists(os.path.join(sk, "assets", "deck")))
    ok("instalar cria o LENTES.md", os.path.exists(os.path.join(d, "LENTES.md")))

# buscar
c, o = run(os.path.join(S, "buscar.py"), "não deixa cobrar duas vezes", "-n", "1")
ok("buscar acha idempotency", o.startswith("Idempotency"), o)

# auditar (servidor local para medir pedidos)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=AQUI, **k)
    def log_message(self, *a): pass
    def do_GET(self):
        if self.path.startswith("/api/"):
            self.send_response(200); self.send_header("Content-Type", "application/json"); self.end_headers(); self.wfile.write(b"{}")
        else:
            super().do_GET()
srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
threading.Thread(target=srv.serve_forever, daemon=True).start()
base = f"http://127.0.0.1:{srv.server_address[1]}"
try:
    import playwright  # noqa: F401
    c, o = run(os.path.join(S, "auditar.py"), base + "/ruim.html", "--busca", "#q", "--formato", "json")
    r = json.loads(o)
    termos = {x["termo"] for x in r["achados"]}
    for t in ["Layout shift (CLS)", "Verb-first labels", "Tabular numerals", "Single source of truth", "Debounce vs throttle", "Type scale", "8-point grid"]:
        ok(f"auditoria pega {t} na página ruim", t in termos, str(termos))
    ok("auditoria com FAIL sai com código 1", c == 1)
    c, o = run(os.path.join(S, "auditar.py"), base + "/bom.html", "--busca", "#q", "--formato", "json")
    r = json.loads(o)
    ok("página boa sem achados", c == 0 and not r["achados"], str(r["achados"]))
    ok("página boa mediu algo (não vacuamente)", r["medidas"]["controles"] > 0 and r["medidas"]["numeros"] > 0)
except ImportError:
    print("skip auditar: Playwright não instalado")
finally:
    srv.shutdown()

print("\nTUDO OK" if not falhas else f"\n{len(falhas)} FALHA(S)")
sys.exit(1 if falhas else 0)
