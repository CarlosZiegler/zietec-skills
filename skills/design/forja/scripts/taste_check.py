# -*- coding: utf-8 -*-
"""Forja · taste_check: the taste block (Feels / Rules / Swaps / Avoid) of each design option and of DESIGN.md.

The format is the header of an `extract-taste` canvas (ibelick/skills, MIT), so that what was measured on a competitor,
what describes an option and what goes to the product repository read the same way:

    Feels:  dense and technical; dark background, almost no color; motion you barely notice
    Rules:  - Ink #ededed / #a1a1a1 / #6e6e6e on #0b0b0c; never pure white text
            - Titles 500 at 44/46, tracking -0.025em; body 15/24 at 400
            - One text column ≈ 45% of the width, on the left; sections 3× the inner spacing
    Swaps:  none
    Avoid:  saturated accent outside status, shadow on a dark background, weight above 500

Rule of the format: a rule only goes in if a capable model, told "make it look like this", would get it wrong without
it. That is why each rule has a number, fits on one line and talks about layout in proportions, never in coordinates.

Reads any text file (build/taste.md, build/options.py with the block in a string, build/handoff/DESIGN.md).
The name of each block is the markdown heading or the nearest `name` field above it.

Usage: python3 scripts/taste_check.py build/taste.md --min 5          # before showing the 5 options
       python3 scripts/taste_check.py build/handoff/DESIGN.md --min 1 # at handoff
       [--json state/taste.json]
Exits with code 1 if there is a FAIL or if no block was found (0 FAIL without measuring does not count).
"""
import argparse, json, re, sys

FIELD = re.compile(r"^\s*[\"'#>*\s]*\**(Feels|Rules|Swaps|Avoid)\**\s*:\s*(.*)$", re.I)
HEADING = re.compile(r"^\s*#{1,6}\s+(.+?)\s*$")
NAME = re.compile(r"""["']?name["']?\s*[=:]\s*["']([^"']+)["']""")
COORD = re.compile(r"\b[xy]\s*=\s*-?\d|\b(?:left|top|right|bottom)\s*:\s*-?\d+(?:\.\d+)?\s*px", re.I)
LIMIT = 130
EMPTY = {"", "-", "—", "...", "…", "tbd", "todo", "[tbd]", "to be defined"}


def clean(s):
    return s.strip().strip("\"',").strip()


def blocks(text):
    """Returns [{name, line, feels, rules[], swaps, avoid, has[]}], one per `Feels:` found."""
    lines = text.splitlines()
    out, cur, field, last_name = [], None, None, ""
    for i, raw in enumerate(lines):
        t = HEADING.match(raw)
        if t:
            last_name = t.group(1).strip("# ").strip()
        n = NAME.search(raw)
        if n:
            last_name = n.group(1)
        m = FIELD.match(raw)
        if m:
            k, v = m.group(1).lower(), clean(m.group(2))
            if k == "feels":
                cur = dict(name=last_name or f"block {len(out) + 1}", line=i + 1, feels=v, rules=[], swaps=None, avoid=None, has=["feels"])
                out.append(cur); field = "feels"; continue
            if cur is None:
                continue
            cur["has"].append(k); field = k
            if k == "rules":
                if v.startswith(("-", "•", "*")):
                    cur["rules"].append(clean(v.lstrip("-•* ")))
            elif k == "swaps":
                cur["swaps"] = v
            elif k == "avoid":
                cur["avoid"] = v
            continue
        if cur is None or field is None:
            continue
        s = raw.strip()
        if not s or t:
            if field == "avoid" or t:
                field = None            # the block ended
            continue
        if field == "rules" and s.lstrip("\"'").startswith(("-", "•", "*")):
            cur["rules"].append(clean(clean(s).lstrip("-•* ")))
        elif field == "rules" and cur["rules"]:
            cur["rules"][-1] += " " + clean(s)   # a rule broken over two lines: counts as one (and blows the limit)
        elif field == "avoid" and not FIELD.match(raw):
            field = None
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("file")
    ap.add_argument("--min", type=int, default=1, help="minimum number of blocks (5 for the design options)")
    ap.add_argument("--json")
    a = ap.parse_args()
    try:
        bs = blocks(open(a.file, encoding="utf-8").read())
    except OSError as e:
        print(f"taste_check · {a.file}\nFAIL no-file              {e}"); sys.exit(1)
    finds, measured = [], 0
    F = lambda fid, name, msg: finds.append(("FAIL", fid, name, msg))
    W = lambda fid, name, msg: finds.append(("WARN", fid, name, msg))
    if len(bs) < a.min:
        F("missing-blocks", a.file, f"{len(bs)} taste block(s), expected at least {a.min}: each design option (and DESIGN.md) carries its own Feels / Rules / Swaps / Avoid")
    for b in bs:
        n = b["name"]
        measured += 4 + len(b["rules"])
        if b["feels"].lower() in EMPTY:
            F("empty-feels", n, "Feels has no text: say in one line how the option feels (density, color, motion)")
        elif len(b["feels"]) > LIMIT:
            W("long-feels", n, f"Feels has {len(b['feels'])} characters (limit {LIMIT}): one line")
        if not 3 <= len(b["rules"]) <= 6:
            F("rules-count", n, f"{len(b['rules'])} rule(s): there are 3 to 6, only the ones a capable model would get wrong without them")
        for r in b["rules"]:
            short = r if len(r) <= 70 else r[:67] + "…"
            if not re.search(r"\d", r):
                F("rule-without-number", n, f"“{short}”: a rule without a number does not guide the builder (weight, size, hex, ms, proportion)")
            if len(r) > LIMIT:
                F("long-rule", n, f"“{short}”: {len(r)} characters, limit {LIMIT} (one line per rule)")
            if COORD.search(r):
                F("rule-with-coordinate", n, f"“{short}”: layout is written as proportion and relation (“column ≈ 45% of the width”), never as a coordinate; the rule has to fit a page the reference never had")
        if b["swaps"] is None:
            F("missing-swaps", n, "the Swaps line is missing: name the open font that replaces each paid font, or “none”")
        if b["avoid"] is None or b["avoid"].lower() in EMPTY:
            F("empty-avoid", n, "Avoid is missing: what this option never does (it is what prevents drift during the build)")
    # options that only change their name
    key = lambda b: tuple(sorted(re.sub(r"\s+", " ", r.lower()) for r in b["rules"]))
    seen = {}
    for b in bs:
        k = key(b)
        if b["rules"] and k in seen:
            F("same-options", b["name"], f"same rules as “{seen[k]}”: two options with the same rules are a single option")
        seen.setdefault(k, b["name"])
    if len(bs) >= 3:
        in_all = set.intersection(*[set(re.sub(r"\s+", " ", r.lower()) for r in b["rules"]) for b in bs]) if all(b["rules"] for b in bs) else set()
        for r in sorted(in_all):
            W("rule-in-all", a.file, f"“{r[:70]}” appears in every block: it is the house floor, not what sets the option apart; take it out")

    print(f"taste_check · {a.file} · {len(bs)} block(s)" + (": " + " | ".join(b["name"][:28] for b in bs) if bs else ""))
    for lvl, fid, name, msg in sorted(finds, key=lambda x: x[0] != "FAIL"):
        print(f"{lvl:4} {fid:22} {name[:32]}: {msg}")
    nf = sum(1 for x in finds if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in finds if x[0] == 'WARN')} WARN · items measured: {measured}")
    if a.json:
        json.dump(dict(file=a.file, blocks=len(bs), measured=measured, fail=nf,
                       findings=[dict(level=x[0], id=x[1], block=x[2], msg=x[3]) for x in finds],
                       names=[b["name"] for b in bs]), open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf or not bs else 0)


if __name__ == "__main__":
    main()
