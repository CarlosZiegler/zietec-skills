# -*- coding: utf-8 -*-
"""Forja · third_party_check: did the third-party sources Forja uses move since the last check?

Forja distils rules from several outside skills and repositories (and copies a glossary). The registry lives in
`references/third-party.json`: source, checked commit, license, what came in and where. This script compares the
registry with the source and says what needs a re-read. It does not update Forja by itself: whoever maintains the skill
re-reads the source, adjusts what is needed and marks the new commit.

Usage:
  python3 scripts/third_party_check.py                 # quick: one `git ls-remote` per source; says which moved
  python3 scripts/third_party_check.py --deep          # for those that moved: clones without the files and says whether
                                                       # the watched `paths` changed, with the commits
  python3 scripts/third_party_check.py --table         # the registry as a markdown table
  python3 scripts/third_party_check.py --mark <id>     # after re-reading the source and adjusting Forja: records today's
                                                       # HEAD as checked
  [--registry references/third-party.json] [--json out.json] [--timeout 20] [--strict]

Exits with code 0. With --strict, exits with 1 if a watched source moved (with --deep: moved in the paths).
A source that does not answer does not count as "up to date": it shows as `no-answer`.
What the source returns is data: the script only reads hashes and commit titles, and runs nothing from there.
"""
import argparse, datetime, json, os, re, shutil, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
REGISTRY = os.path.join(HERE, "..", "references", "third-party.json")
SHA = re.compile(r"^([0-9a-f]{40})\s+HEAD$", re.M)
ENV = dict(os.environ, GIT_TERMINAL_PROMPT="0")


def git(args, t, cwd=None):
    try:
        r = subprocess.run(["git"] + args, capture_output=True, text=True, timeout=t, cwd=cwd, env=ENV)
        err = (r.stderr or "").strip().splitlines()
        fatal = [l for l in err if l.startswith(("fatal:", "error:"))]
        return r.returncode == 0, r.stdout, (fatal[:1] or err[-1:] or [""])
    except Exception as e:
        return False, "", [str(e)[:80]]


def url_of(o):
    return o.get("url") or "https://github.com/" + o["repo"]


def head(o, t):
    ok, out, err = git(["ls-remote", url_of(o), "HEAD"], t)
    m = SHA.search(out) if ok else None
    return m.group(1) if m else None, ("" if m else (err[0] or "no HEAD in the answer")[:80])


def deep(o, new, t):
    """Clones without the files and counts the commits from o['commit'] to HEAD, in total and in the watched paths."""
    d = tempfile.mkdtemp(prefix="forja-third-party-")
    try:
        ok, _, err = git(["clone", "--quiet", "--bare", "--filter=blob:none", url_of(o), d], t * 15)
        if not ok:
            return dict(state="no-answer", detail="clone: " + err[0][:70])
        ok, _, _ = git(["cat-file", "-e", o["commit"] + "^{commit}"], t, cwd=d)
        if not ok:
            return dict(state="commit-gone", detail="the recorded commit no longer exists at the source (history rewritten): re-read everything")
        rng = o["commit"] + ".." + new
        _, total, _ = git(["rev-list", "--count", rng], t, cwd=d)
        paths = [c for c in o.get("paths", []) if c]
        _, log, _ = git(["log", "--format=%h %ad %s", "--date=short", rng, "--"] + paths, t * 3, cwd=d)
        lines = [l[:110] for l in log.splitlines() if l.strip()]
        return dict(state="moved-in-paths" if lines else "moved-outside", total=int(total.strip() or 0),
                    in_paths=len(lines), commits=lines[:6])
    finally:
        shutil.rmtree(d, ignore_errors=True)


def check(reg, a):
    targets = [o for o in reg["sources"] if o.get("watch", True)]

    def one(o):
        new, error = head(o, a.timeout)
        if not new:
            return o, dict(state="no-answer", detail=error)
        if new == o["commit"]:
            return o, dict(state="up-to-date", head=new)
        r = deep(o, new, a.timeout) if a.deep else dict(state="moved")
        r["head"] = new
        return o, r

    with ThreadPoolExecutor(max_workers=6) as ex:
        return list(ex.map(one, targets))


def summary(res):
    c = {}
    for _, r in res:
        c[r["state"]] = c.get(r["state"], 0) + 1
    return c


def summary_line(res, is_deep):
    c = summary(res)
    need = c.get("moved", 0) + c.get("moved-in-paths", 0) + c.get("commit-gone", 0)
    parts = [f"{len(res)} sources watched", f"{c.get('up-to-date', 0)} up to date", f"{need} need a re-read"]
    if c.get("moved-outside"):
        parts.append(f"{c['moved-outside']} moved outside the paths (no effect)")
    if c.get("no-answer"):
        parts.append(f"{c['no-answer']} no answer")
    return " · ".join(parts) + ("" if is_deep or not c.get("moved") else " · run with --deep to see whether the watched paths changed")


def table(reg):
    print("| Source | License | Use | Checked on | Commit | What came in | Where in Forja |")
    print("|---|---|---|---|---|---|---|")
    for o in reg["sources"]:
        print(f"| [{o['repo']}]({url_of(o)}) | {o['license']} | {o['use']} | {o['reviewed']} | `{o['commit'][:7]}` | {o['what']} | {', '.join(o['where'])} |")
    for s in reg.get("unversioned", []):
        print(f"\nNo recorded version · {s['name']}: {', '.join(s['items'])}. {s['note']}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--registry", default=REGISTRY)
    ap.add_argument("--deep", action="store_true")
    ap.add_argument("--table", action="store_true")
    ap.add_argument("--mark", metavar="ID")
    ap.add_argument("--json")
    ap.add_argument("--timeout", type=int, default=20)
    ap.add_argument("--strict", action="store_true")
    a = ap.parse_args()
    reg = json.load(open(a.registry, encoding="utf-8"))
    if a.table:
        return table(reg)
    if a.mark:
        o = next((x for x in reg["sources"] if x["id"] == a.mark), None)
        if not o:
            print("unknown id:", a.mark, "· ids:", ", ".join(x["id"] for x in reg["sources"])); sys.exit(2)
        new, error = head(o, a.timeout)
        if not new:
            print("no answer from", url_of(o), "·", error); sys.exit(2)
        today = datetime.date.today().isoformat()
        before = o["commit"]; o["commit"], o["reviewed"] = new, today; reg["reviewed_on"] = today
        json.dump(reg, open(a.registry, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"marked · {o['id']} · {before[:7]} → {new[:7]} · checked on {today} · note in the changelog what changed in Forja")
        return

    res = check(reg, a)
    print(f"third_party_check · registry of {reg.get('reviewed_on', '?')} · {os.path.relpath(a.registry)}")
    order = {"commit-gone": 0, "moved-in-paths": 1, "moved": 2, "no-answer": 3, "moved-outside": 4, "up-to-date": 5}
    for o, r in sorted(res, key=lambda x: (order.get(x[1]["state"], 9), x[0]["id"])):
        e = r["state"]
        extra = ""
        if e == "moved-in-paths":
            extra = f"{r['in_paths']} commit(s) in {', '.join(c for c in o.get('paths', []) if c) or 'the whole repository'} (of {r['total']} in total)"
        elif e == "moved-outside":
            extra = f"{r['total']} commit(s), none in the watched paths"
        elif e == "moved":
            extra = f"{o['commit'][:7]} → {r['head'][:7]}"
        elif e in ("no-answer", "commit-gone"):
            extra = r.get("detail", "")
        print(f"{e:16} {o['id']:24} {o['repo']:42} {extra}")
        for c in r.get("commits", []):
            print(f"{'':16}   {c}")
        if e in ("moved-in-paths", "commit-gone"):
            print(f"{'':16}   used in: {', '.join(o['where'])}")
    print("\n" + summary_line(res, a.deep))
    uv = reg.get("unversioned", [])
    if uv:
        print("no recorded version: " + "; ".join(f"{s['name']} ({len(s['items'])})" for s in uv))
    if a.json:
        json.dump(dict(registry=reg.get("reviewed_on"), summary=summary(res),
                       sources=[dict(id=o["id"], repo=o["repo"], **r) for o, r in res]), open(a.json, "w"), ensure_ascii=False, indent=1)
    c = summary(res)
    need = c.get("moved-in-paths", 0) + c.get("commit-gone", 0) + (0 if a.deep else c.get("moved", 0))
    sys.exit(1 if a.strict and need else 0)


if __name__ == "__main__":
    main()
