# -*- coding: utf-8 -*-
# Forja · parity_check: no new version loses content of the previous one (a rule born in a real product: "I do not want to
# lose content with every version"). Each artboard of the old versions needs a declared destination in the new one.
#
# 1st round (no --map or a map that does not exist): builds the inventory of the old folders and writes a draft of the map,
#    matching by file name (equal, or equal after swapping the version number: V3 → V4); the rest comes out as "missing".
# Following rounds: validates the map. Fails if an old artboard is not in the map, if the status is not one of the valid
#    ones, if "equivalent"/"brought back"/"kept" points to an artboard that does not exist in the new one, if
#    "discontinued" has no reason, or if there is any "missing".
#
# Valid statuses: kept · brought back · equivalent · folded into the doc · moved canvas · discontinued (reason required,
#   a decision of the user or a recorded one) · off canvas · open (a question for the user) · missing.
# The map becomes the page "Parity <old> → <new>" on the Product canvas (a table with a link to each artboard) and a
# summary in the deck.
#
# --compared (v3.1): an artboard having a destination does not prove it is still good. With this option, every artboard
#    that is "kept", "brought back" or "equivalent" needs the `compared` field in the map, with the result of the 1:1
#    comparison of the old screenshot with the new one (versions-and-parity.md §3): "same", "requested: <which request>",
#    "improvement: <why>" or "loss fixed: <what came back>"; "outside the sample" for those not compared in a large
#    package (the gate counts how many). An empty field, "loss" without "fixed" or a result without a reason is a FAIL.
#
# Usage: python3 scripts/parity_check.py --old <proj_v2> <proj_v3> ... --new <proj_v4> ... --map state/parity.json [--compared]
import os, re, sys, json

OK = ["kept", "brought back", "equivalent", "folded into the doc", "moved canvas", "discontinued",
      "off canvas", "open", "missing"]
NEEDS_DESTINATION = ("kept", "brought back", "equivalent", "moved canvas")
NEEDS_COMPARISON = ("kept", "brought back", "equivalent")
COMPARED = re.compile(r"^(same|outside the sample|(?:requested|improvement|loss fixed)\s*:\s*\S.{4,})$", re.I)


def boards(dirs):
    out = {}
    for d in dirs:
        tag = os.path.basename(os.path.dirname(os.path.abspath(d))) or d
        cj = os.path.join(d, "canvas.json")
        names = {}
        if os.path.exists(cj):
            c = json.load(open(cj))
            for f, b in c.get("boards", {}).items():
                names[f] = b.get("name") or b.get("title") or f
        for f in sorted(os.listdir(d)):
            if f.endswith(".dc.html"):
                raw = open(os.path.join(d, f)).read()
                t = re.search(r"<title>(.*?)</title>", raw)
                out[tag + "/" + f[:-8]] = {"source": tag, "file": f[:-8], "title": names.get(f) or (t.group(1) if t else f[:-8])}
    return out


def norm(n):
    return re.sub(r"(?i)\bv\d+\b|-v\d+-|v\d+", "V#", n)


def status_of(r):
    return (r.get("status") or "").split(" (")[0].strip()


def main():
    a = sys.argv[1:]
    compared = "--compared" in a
    if compared:
        a.remove("--compared")
    def take(flag):
        if flag not in a:
            return []
        i = a.index(flag); j = i + 1
        while j < len(a) and not a[j].startswith("--"):
            j += 1
        v = a[i + 1:j]; del a[i:j]; return v
    old, new, mp = take("--old"), take("--new"), (take("--map") or ["state/parity.json"])[0]
    O, N = boards(old), boards(new)
    nfiles = {v["file"] for v in N.values()}
    nnorm = {norm(v["file"]): v["file"] for v in N.values()}
    if not os.path.exists(mp):
        rows = []
        for k, v in O.items():
            dst = v["file"] if v["file"] in nfiles else nnorm.get(norm(v["file"]), "")
            rows.append(dict(v, key=k, new=dst, status="kept" if dst else "missing", reason=""))
        os.makedirs(os.path.dirname(mp) or ".", exist_ok=True)
        json.dump(rows, open(mp, "w"), ensure_ascii=False, indent=1)
        f = sum(r["status"] == "missing" for r in rows)
        print(f"draft written to {mp}: {len(rows)} old artboards, {f} without a destination. Classify each 'missing' and run again.")
        sys.exit(1)
    rows = json.load(open(mp)); by_key = {r.get("key") or (r.get("source", "") + "/" + r.get("file", r.get("old", ""))): r for r in rows}
    errors, count = [], {}
    for k, v in O.items():
        r = by_key.get(k)
        if not r:
            errors.append(f"no destination: {k} ({v['title']})"); continue
    for r in rows:
        st = status_of(r)
        count[st] = count.get(st, 0) + 1
        name = r.get("key") or r.get("file") or r.get("old")
        if st not in OK:
            errors.append(f"invalid status '{r.get('status')}': {name}")
        if st in NEEDS_DESTINATION and new and r.get("new") not in nfiles:
            errors.append(f"destination does not exist in the new version ({r.get('new')}): {name}")
        if st == "discontinued" and not (r.get("reason") or "(" in (r.get("status") or "")):
            errors.append(f"discontinued without a reason: {name}")
        if st == "missing":
            errors.append(f"missing: {name}")
        if compared and st in NEEDS_COMPARISON:
            c = (r.get("compared") or "").strip()
            if not c:
                errors.append(f"no-comparison: {name} is '{st}' without the `compared` field (old and new screenshot side by side, in the order of §3)")
            elif not COMPARED.match(c):
                errors.append(f"comparison-without-owner: {name} with compared='{c[:40]}': use same, 'requested: …', 'improvement: …', 'loss fixed: …' (with the reason) or 'outside the sample'")
    for s in OK:
        if count.get(s):
            print(f"  {s}: {count[s]}")
    for e in errors[:40]:
        print("FAIL", e)
    if compared:
        vals = [(r.get("compared") or "").strip().lower() for r in rows if status_of(r) in NEEDS_COMPARISON]
        outside = sum(1 for c in vals if c == "outside the sample")
        print(f"compared 1:1: {sum(1 for c in vals if COMPARED.match(c)) - outside} of {len(vals)}" + (f" · outside the sample: {outside}" if outside else ""))
    print("old artboards:", len(O) or len(rows), "· problems:", len(errors))
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
