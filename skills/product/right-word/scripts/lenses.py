"""Automatic lenses: reads the text of a feature and returns the decisions it asks for.

It detects the traits (payment, offline, list, destructive action…) and applies the lenses
of each one with the default decision and the Verify. It does not ask: what is irreversible and
has two reasonable options comes out under "Open", already with the default chosen.

  python3 scripts/lenses.py "checkout with pix and refund"           # plan in markdown
  python3 scripts/lenses.py -a PRD.md --format adr --title "Payments"
  python3 scripts/lenses.py -a flow.md --format note                 # lines for the dev note of the flow
  python3 scripts/lenses.py -a feature.md --format criteria          # acceptance criteria
  python3 scripts/lenses.py -a new.md --before old.md                # the decision changed: what comes in and what goes out
  python3 scripts/lenses.py "..." --traits offline --without copy --format json

Formats: plan (default), note, adr, criteria, json.
The feature can be written in English, Portuguese or German; the output is in English.
"""
import argparse, json, os, re, sys, unicodedata

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terms import TERMS, TRIGGERS, ALWAYS_FEATURE  # noqa: E402

BY_NAME = {t["term"]: t for t in TERMS}
# the key is a word or a stem; it accepts only the common inflections (en and pt), not any continuation
SUFFIX = (r"(?:s|es|a|o|as|os|e|ar|er|ir|ado|ada|ados|adas|ando|endo|ao|oes|acao|acoes|cao|coes|"
          r"ia|ias|ing|ed|ion|ions|ive|ation|ations|or|ores)?")


def norm(s):
    s = unicodedata.normalize("NFKD", s.lower())
    return " " + "".join(c for c in s if not unicodedata.combining(c)) + " "


def detect(text, force=(), drop=()):
    t = norm(text)
    found = []
    for g in TRIGGERS:
        if g["id"] in drop:
            continue
        hits = sorted({k for k in g["keys"]
                       if re.search(r"(?<![a-z0-9])" + re.escape(norm(k).strip()) + SUFFIX + r"(?![a-z0-9])", t)})
        if hits or g["id"] in force:
            found.append((g, hits or ["(forced)"]))
    return found


def lenses_of(found):
    """Ordered list with no repetition: (term, decision, [traits])."""
    seen, out = {}, []
    for g, _ in found:
        for term, dec in g["lenses"]:
            if term in seen:
                seen[term][2].append(g["name"])
                continue
            item = [term, dec, [g["name"]]]
            seen[term] = item
            out.append(item)
    return out


def fmt_plan(title, found, lenses):
    L = [f"# Lenses: {title}", ""]
    if not found:
        L += ["No trait detected. Describe the feature by what it does (pays, lists, deletes, syncs…) "
              "or force it with `--traits`. Traits: " + ", ".join(g["id"] for g in TRIGGERS) + ".", ""]
        return "\n".join(L)
    L += ["**Traits:** " + "; ".join(f"{g['name']} ({', '.join(h)})" for g, h in found), ""]
    L += ["## Always", ""]
    for term, dec in ALWAYS_FEATURE:
        L.append(f"- **{term}**: {dec}")
    L.append("")
    for g, _ in found:
        L += [f"## {g['name']}", ""]
        for term, dec in g["lenses"]:
            t = BY_NAME[term]
            L.append(f"- **{term}**: {dec}")
            L.append(f"  - Verify: {t['verify']}")
        L.append("")
    open_items = [g for g, _ in found if g.get("open")]
    if open_items:
        L += ["## Open (default already chosen)", ""] + [f"- {g['open']}" for g in open_items] + [""]
    L += ["## When changing this feature", "",
          "- Run it again with `--before <previous version>` and apply the lenses that come in; review the ones that go out.",
          "- Do invariants and laws still hold? Run the property tests and the golden tests.",
          "- Changed a decision? Update the ADR (decision, reason, date) and the flow note.", ""]
    return "\n".join(L)


def fmt_note(lenses):
    out = []
    for term, dec, _ in lenses:
        out.append(f"{term}: {dec} Verify: {BY_NAME[term]['verify']}")
    return "\n".join(out)


def fmt_adr(title, found, lenses, num):
    tr = ", ".join(g["name"].lower() for g, _ in found) or "no trait detected"
    L = [f"## ADR-{num}: {title}", "",
         f"**Context.** The feature involves: {tr}.", "",
         "**Decision.**", ""]
    L += [f"- {term}: {dec}" for term, dec, _ in lenses]
    open_items = [g["open"] for g, _ in found if g.get("open")]
    if open_items:
        L += ["", "**Open (default adopted).**", ""] + [f"- {a}" for a in open_items]
    L += ["", "**Consequences.**", "",
          "- (+) " + ", ".join(term for term, _, _ in lenses) + " are guaranteed by test.",
          "- (−) [complete: cost of each decision, e.g. table of idempotency keys, local queue]", "",
          "**Verification.**", ""]
    L += [f"- {term}: {BY_NAME[term]['verify']}" for term, _, _ in lenses]
    return "\n".join(L) + "\n"


def fmt_criteria(lenses):
    return "\n".join(f"- [ ] **{term}**: {BY_NAME[term]['verify']}" for term, _, _ in lenses)


def read(arg_text, path):
    if path:
        return open(path, encoding="utf-8").read()
    return arg_text or ""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("text", nargs="?", help="description of the feature")
    ap.add_argument("-a", "--file", help="read the feature from a file (PRD, flow, ticket)")
    ap.add_argument("--before", help="previous version of the feature, to see what changes")
    ap.add_argument("--format", default="plan", choices=["plan", "note", "adr", "criteria", "json"])
    ap.add_argument("--title", default=None)
    ap.add_argument("--adr", default="XX", help="number of the ADR")
    ap.add_argument("--traits", default="", help="force traits (ids separated by commas)")
    ap.add_argument("--without", default="", help="ignore traits (ids separated by commas)")
    a = ap.parse_args()

    text = read(a.text, a.file)
    if not text.strip() and not a.traits:
        ap.error("pass the text of the feature, -a file or --traits")
    force = [x.strip() for x in a.traits.split(",") if x.strip()]
    drop = [x.strip() for x in a.without.split(",") if x.strip()]
    ids = {g["id"] for g in TRIGGERS}
    for x in force + drop:
        if x not in ids:
            ap.error(f"unknown trait: {x}. Traits: {', '.join(sorted(ids))}")
    if a.title:
        title = a.title
    elif a.file:
        title = os.path.splitext(os.path.basename(a.file))[0]
    else:
        first = re.split(r"(?<=[.;!?])\s", text.strip())[0].rstrip(".;")
        title = first if len(first) <= 70 else first[:70].rsplit(" ", 1)[0] + "…"
    found = detect(text, force, drop)
    lenses = lenses_of(found)

    if a.before:
        before = detect(open(a.before, encoding="utf-8").read(), (), drop)
        ia, ib = {g["id"] for g, _ in before}, {g["id"] for g, _ in found}
        la = {t for t, _, _ in lenses_of(before)}
        lb = {t for t, _, _ in lenses}
        print(f"# Change: {title}\n")
        print("New traits: " + (", ".join(sorted(ib - ia)) or "none"))
        print("Traits that left: " + (", ".join(sorted(ia - ib)) or "none") + "\n")
        for term, dec, tr in lenses:
            if term in lb - la:
                print(f"- APPLY **{term}**: {dec} Verify: {BY_NAME[term]['verify']}")
        for term in sorted(la - lb):
            print(f"- REVIEW **{term}**: the feature no longer asks for this lens; confirm before removing the test or the guarantee.")
        if lb == la:
            print("The lenses do not change. Confirm that the Verify checks still pass.")
        return

    if a.format == "json":
        print(json.dumps({"title": title,
                          "traits": [{"id": g["id"], "name": g["name"], "evidence": h} for g, h in found],
                          "always": [{"term": t, "decision": d} for t, d in ALWAYS_FEATURE],
                          "lenses": [{"term": t, "decision": d, "traits": tr, "verify": BY_NAME[t]["verify"],
                                      "ask": BY_NAME[t]["ask"]} for t, d, tr in lenses],
                          "open": [g["open"] for g, _ in found if g.get("open")]},
                         ensure_ascii=False, indent=1))
    elif a.format == "note":
        print(fmt_note(lenses))
    elif a.format == "adr":
        print(fmt_adr(title, found, lenses, a.adr))
    elif a.format == "criteria":
        print(fmt_criteria(lenses))
    else:
        print(fmt_plan(title, found, lenses))


if __name__ == "__main__":
    main()
