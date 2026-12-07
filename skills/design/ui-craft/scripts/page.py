#!/usr/bin/env python3
"""ui-craft · page: builds the explainer page of the skill from its own references.

Reads references/rules.md (blocks, the 66 rules, the block K table) and references/symptoms.md,
and fills assets/page/template.html: __DATA__ becomes the JSON below and __BANK__ becomes
assets/examples/bank.js. Copies good.jpg and bad.jpg next to the output.

Data: {rules: [{id, block, name, text, check, auto}], blocks: [[letter, name]],
       symptoms: [[what they say, most common cause, rules in order]], k: [[symptom, rule, fix]]}

Usage: python3 scripts/page.py [output folder]     # default: ./ui-craft-page
"""
import json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def table(md):
    rows = [[c.strip() for c in l.strip().strip("|").split("|")] for l in md.splitlines() if l.startswith("|")]
    return [r for r in rows[2:] if len(r) == 3]


def data():
    md = open(os.path.join(ROOT, "references", "rules.md"), encoding="utf-8").read()
    blocks = re.findall(r"^## ([A-K])\. (.+)$", md, re.M)
    rules = []
    for m in re.finditer(r"^\*\*([A-J]\d+) · (.+?)\.\*\* (.+)\nCheck: (.+)$", md, re.M):
        rid, name, text, check = m.groups()
        auto = re.search(r"\s*\bauto\b(?: \([^)]*\))?\s*$", check)
        rules.append({"id": rid, "block": rid[0], "name": name, "text": text,
                      "check": check[:auto.start()].strip() if auto else check, "auto": bool(auto)})
    k = table(md[md.index("## K."):])
    sym = table(open(os.path.join(ROOT, "references", "symptoms.md"), encoding="utf-8").read())
    return {"rules": rules, "blocks": [list(b) for b in blocks], "symptoms": sym, "k": k}


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "ui-craft-page"
    os.makedirs(out, exist_ok=True)
    d = data()
    if len(d["rules"]) < 60 or not d["symptoms"] or not d["k"]:
        sys.exit(f"page: read {len(d['rules'])} rules, {len(d['symptoms'])} symptoms, {len(d['k'])} rows of block K; check references/")
    page = open(os.path.join(ROOT, "assets", "page", "template.html"), encoding="utf-8").read()
    bank = open(os.path.join(ROOT, "assets", "examples", "bank.js"), encoding="utf-8").read()
    page = page.replace("__BANK__", bank.replace("</script>", "<\\/script>")).replace("__DATA__", json.dumps(d, ensure_ascii=False))
    open(os.path.join(out, "index.html"), "w", encoding="utf-8").write(page)
    for img in ("good.jpg", "bad.jpg"):
        shutil.copy(os.path.join(ROOT, "assets", "page", img), os.path.join(out, img))
    print(f"page: {os.path.join(out, 'index.html')} · {len(d['rules'])} rules ({sum(r['auto'] for r in d['rules'])} measured) · "
          f"{len(d['symptoms'])} symptoms · {len(d['k'])} AI mistakes")


if __name__ == "__main__":
    main()
