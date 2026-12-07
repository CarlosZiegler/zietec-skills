# -*- coding: utf-8 -*-
# Forja · i18n_check: finds T(...) evaluated at module load (a top-level constant such as REG = [(..., T(...))]).
# T() reads the current language when it runs; at module top level it runs only once, in the language of the import,
# and the other language versions come out with the base-language text. Put those lists inside a function
# (def reg(): return [...]).
# Usage: python3 scripts/i18n_check.py build/*.py   (exits with code 1 if it finds any)
import ast, sys


def frozen(path):
    tree = ast.parse(open(path, encoding="utf-8").read())
    out = []
    for n in tree.body:
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            if isinstance(n.value, ast.Lambda):   # lambda: [...] only runs when called: fine
                continue
            calls = [c for c in ast.walk(n) if isinstance(c, ast.Call) and getattr(c.func, "id", "") == "T"]
            if calls:
                tgt = n.targets[0] if isinstance(n, ast.Assign) else n.target
                out.append((n.lineno, ast.unparse(tgt), len(calls)))
    return out


if __name__ == "__main__":
    bad = 0
    for f in sys.argv[1:]:
        for ln, name, k in frozen(f):
            bad += 1
            print(f"FAIL {f}:{ln} {name} has {k} T() call(s) at module top level")
    print("fail:", bad)
    sys.exit(1 if bad else 0)
