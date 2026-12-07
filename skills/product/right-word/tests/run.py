"""right-word tests. python3 tests/run.py"""
import http.server, json, os, subprocess, sys, threading

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
S = os.path.join(ROOT, "scripts")
failures = []


def ok(name, cond, extra=""):
    print(("ok   " if cond else "FAIL ") + name + (f"  {extra}" if extra and not cond else ""))
    if not cond:
        failures.append(name)


def run(*args):
    r = subprocess.run([sys.executable, *args], capture_output=True, text=True, cwd=ROOT)
    return r.returncode, r.stdout + r.stderr


# data
c, o = run(os.path.join(S, "terms.py"))
ok("terms.py validates (69 terms)", c == 0 and "69 terms" in o, o)

# lenses: detection, with the feature written in English and in Portuguese
def traits(txt):
    c, o = run(os.path.join(S, "lenses.py"), txt, "--format", "json")
    return [t["id"] for t in json.loads(o)["traits"]] if c == 0 else o

ok("payment detected (en)", "money" in traits("checkout with card payment and refund"))
ok("payment detected (pt)", "money" in traits("checkout com pix e reembolso"))
ok("checkout does not become toggle", "toggle" not in traits("checkout com pix"))
ok("a form field does not become offline", "offline" not in traits("campo de e-mail no cadastro"))
ok("a field team becomes offline (pt)", "offline" in traits("equipe de campo registra obras sem internet"))
ok("no internet becomes offline (en)", "offline" in traits("the crew logs the work with no internet"))
ok("delete becomes destructive (en)", "destructive" in traits("button to delete the project"))
ok("delete becomes destructive (pt)", "destructive" in traits("botão para excluir projeto"))
ok("cancel the subscription becomes destructive", "destructive" in traits("the student can cancel the subscription in the app"))
ok("search becomes list", "list" in traits("search customers"))
ok("an ugly landing becomes layout", "layout" in traits("redesign of the landing, it is ugly and cramped"))
ok("a payment screen does not pull layout", "layout" not in traits("tela de pagamento com pix"))
c, o = run(os.path.join(S, "lenses.py"), "carrot cake recipe with frosting")
ok("no trait warns instead of passing empty", c == 0 and "No trait detected" in o, o)
c, o = run(os.path.join(S, "lenses.py"), "checkout with pix", "--format", "adr", "--adr", "07")
ok("the ADR has decision and verification", "## ADR-07" in o and "Idempotency" in o and "**Verification.**" in o, o)
c, o = run(os.path.join(S, "lenses.py"), "pay with pix", "--format", "plan")
ok("payment without optimistic UI", "No optimistic UI on money" in o and "**Optimistic UI**" not in o, o)
a, b = os.path.join(HERE, "_a.md"), os.path.join(HERE, "_b.md")
open(a, "w").write("task list with search"); open(b, "w").write("task list with search and an option to delete")
c, o = run(os.path.join(S, "lenses.py"), "-a", b, "--before", a)
ok("a change shows the lenses that come in", "APPLY **Undo over confirm**" in o and "New traits: destructive" in o, o)
os.remove(a); os.remove(b)
c, o = run(os.path.join(S, "lenses.py"), "x", "--traits", "doesnotexist")
ok("an unknown trait is an error", c != 0)

# install in the repo (twice: it does not duplicate the block)
import tempfile
with tempfile.TemporaryDirectory() as d:
    open(os.path.join(d, "CLAUDE.md"), "w").write("# Project\n\nOld rule.\n")
    run(os.path.join(S, "install.py"), d); run(os.path.join(S, "install.py"), d)
    txt = open(os.path.join(d, "CLAUDE.md")).read()
    ok("install keeps CLAUDE.md and does not duplicate the block", txt.count("right-word:start") == 1 and "Old rule." in txt, txt)
    sk = os.path.join(d, ".claude", "skills", "right-word")
    ok("install copies scripts and references, without tests or deck",
       os.path.exists(os.path.join(sk, "scripts", "lenses.py")) and os.path.exists(os.path.join(sk, "references", "glossary"))
       and not os.path.exists(os.path.join(sk, "tests")) and not os.path.exists(os.path.join(sk, "assets", "deck")))
    ok("install creates LENSES.md", os.path.exists(os.path.join(d, "LENSES.md")))

# search
c, o = run(os.path.join(S, "search.py"), "do not let it charge twice", "-n", "1")
ok("search finds idempotency (en)", o.startswith("Idempotency"), o)
c, o = run(os.path.join(S, "search.py"), "não deixa cobrar duas vezes", "-n", "1")
ok("search finds idempotency (pt)", o.startswith("Idempotency"), o)

# generated files are up to date with terms.py
import filecmp, shutil
snap = tempfile.mkdtemp()
for rel in ("references/lenses.md", "references/sources.md", "assets/terms.json"):
    shutil.copy(os.path.join(ROOT, rel), os.path.join(snap, os.path.basename(rel)))
run(os.path.join(S, "generate.py"))
ok("generated references are up to date", all(filecmp.cmp(os.path.join(ROOT, rel), os.path.join(snap, os.path.basename(rel)), shallow=False)
                                              for rel in ("references/lenses.md", "references/sources.md", "assets/terms.json")))
shutil.rmtree(snap)

# audit (local server to measure requests)
class H(http.server.SimpleHTTPRequestHandler):
    def __init__(self, *a, **k): super().__init__(*a, directory=HERE, **k)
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
    c, o = run(os.path.join(S, "audit.py"), base + "/bad.html", "--search", "#q", "--format", "json")
    r = json.loads(o)
    terms = {x["term"] for x in r["findings"]}
    for t in ["Layout shift (CLS)", "Verb-first labels", "Tabular numerals", "Single source of truth", "Debounce vs throttle", "Type scale", "8-point grid"]:
        ok(f"the audit catches {t} on the bad page", t in terms, str(terms))
    ok("an audit with FAIL exits with code 1", c == 1)
    c, o = run(os.path.join(S, "audit.py"), base + "/good.html", "--search", "#q", "--format", "json")
    r = json.loads(o)
    ok("the good page has no findings", c == 0 and not r["findings"], str(r["findings"]))
    ok("the good page measured something (not vacuously)", r["measures"]["controls"] > 0 and r["measures"]["numbers"] > 0)
except ImportError:
    print("skip audit: Playwright not installed")
finally:
    srv.shutdown()

print("\nALL OK" if not failures else f"\n{len(failures)} FAILURE(S)")
sys.exit(1 if failures else 0)
