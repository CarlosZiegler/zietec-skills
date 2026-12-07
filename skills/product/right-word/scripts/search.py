"""Finds candidate terms from the words of a vague request.

  python3 scripts/search.py "do not let it charge twice"
  python3 scripts/search.py "the dropdown feels slow" -n 5
  python3 scripts/search.py "não deixa cobrar duas vezes"     # Portuguese works too
"""
import argparse, os, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terms import TERMS  # noqa: E402

# short PT -> EN synonyms for requests written in Portuguese
BRIDGE = {
    "rapido": "fast faster slow snappy sluggish latency", "lento": "slow sluggish latency",
    "duas": "twice double repeat", "cobrar": "charge payment", "pagamento": "payment charge",
    "salvar": "save saving lose work", "perder": "lose", "offline": "offline sync",
    "animacao": "animation motion", "bonito": "polish pop", "consistente": "consistent",
    "erro": "error fail", "excluir": "delete", "apagar": "delete", "confirmar": "confirm",
    "busca": "search", "vazio": "empty no-data", "teclado": "keyboard", "texto": "copy wording",
    "botao": "button", "estoque": "stock", "travado": "stuck freezes", "travar": "freezes stuck", "trava": "freezes stuck", "vezes": "sometimes",
    "teste": "test tests", "testar": "testable test", "migracao": "migration", "lancar": "release",
    "configuracao": "settings misconfiguring", "onboarding": "onboarding new users",
    "cantos": "corners radius", "numero": "number price", "preco": "price", "icone": "icon",
}


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def tokens(s):
    return [w for w in re.findall(r"[a-z0-9]+", norm(s)) if len(w) > 2]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("request")
    ap.add_argument("-n", type=int, default=3)
    a = ap.parse_args()
    q = tokens(a.request)
    q += tokens(" ".join(BRIDGE.get(w, "") for w in q))
    q = set(q)
    res = []
    for t in TERMS:
        weights = [(t["term"], 4), (t["dumb"], 3), (t["gloss"], 2), (t["meaning"], 1), (t["met"], 1), (t["smart"], 1)]
        score = sum(p for field, p in weights for w in set(tokens(field)) if w in q)
        if score:
            res.append((score, t))
    res.sort(key=lambda x: -x[0])
    if not res:
        print("No term. Read references/terms/README.md or describe the behavior without jargon.")
        return
    for score, t in res[: a.n]:
        print(f"{t['term']}  [{t['g']}]  {t['gloss']}")
        print(f"  dumb:  {t['dumb']}")
        print(f"  smart: {t['smart']}")
        print(f"  verify: {t['verify']}\n")


if __name__ == "__main__":
    main()
