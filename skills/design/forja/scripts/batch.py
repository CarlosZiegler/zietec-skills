# -*- coding: utf-8 -*-
"""Forja · batch: publishing in small batches, with a record of what is live (v2.17). Details in references/resuming-and-publishing.md.

Why it exists: a session drops in the middle of a build. What saves the resume is knowing, from the disk, what was already
published and with which version, without listing the canvas again (on a large canvas the list costs tens of KB of
context to swap one file). This script assembles each batch, guarantees that the batch's `canvas.json` only points to an
artboard that is already up or goes up in it, and writes `state/published.json` right after each publish.

  python3 scripts/batch.py <canvas> <batch> [--n 15] [--ids A,B] [--page mobile,doc] [--new-only]
        assembles the batch: the next N new or changed artboards (or those of --ids, or those of the pages in --page),
        plus the other changed files of the canvas (tokens, etc.) and the filtered canvas.json. Writes
        tmp/pub/<canvas>-<batch>/ (canvas.json and files.json) and prints the `files` list for the publishing tool.
        --new-only   build batch: only artboards that are not up yet; the published ones that changed because of the new
                     links wait for a single batch at the end of the stage.
  python3 scripts/batch.py <canvas> <batch> --mark <version> [--reason "…"]
        after the publish came back: records the sha of each file of the batch, the version and the time in
        state/published.json. Run it right away, before assembling the next batch.
  python3 scripts/batch.py <canvas> --verify [--copy <previous project folder>]
        compares the disk with what was published: changed, new, removed. With --copy, it also compares with the copy
        from before the fix (the same answer as a diff -rq). Exits with code 1 if the disk differs from what was published.
  python3 scripts/batch.py --status
        one line per canvas: version live, artboards published, when, and what is left to upload.

Where the canvas lives: <ws>/<canvas>/project; in a single-canvas workspace, <ws>/project (use --project for another place).
Fixing one artboard on a published canvas: rebuild only it, `--verify --copy` to see that only it changed,
`<batch> --ids <artboard>` (canvas.json only enters the batch if it changed) and publish as a patch with the path the batch prints.
"""
import argparse, datetime, filecmp, hashlib, json, os, sys


def sha(path):
    return hashlib.sha1(open(path, "rb").read()).hexdigest()


def filter_canvas(cv, live):
    """Copy of canvas.json with only the artboards in `live` (and their notes and pages)."""
    c2 = dict(cv); bd = cv.get("boards", {})
    meta = dict(bd) if isinstance(bd, list) else bd
    c2["boards"] = [[b, m] for b, m in bd if b in live] if isinstance(bd, list) else {b: m for b, m in bd.items() if b in live}
    if "order" in cv:
        c2["order"] = [b for b in cv["order"] if b in live]
    pages = {meta[b].get("page") for b in live if b in meta and isinstance(meta[b], dict)} - {None}
    if pages:   # only filters notes and pages when the artboards say their page
        nt = cv.get("notes")
        if isinstance(nt, dict):
            c2["notes"] = {k: v for k, v in nt.items() if not isinstance(v, dict) or v.get("page") in pages or "page" not in v}
        elif isinstance(nt, list):
            c2["notes"] = [x for x in nt if not (isinstance(x, (list, tuple)) and len(x) == 2 and isinstance(x[1], dict) and "page" in x[1] and x[1]["page"] not in pages)]
        if isinstance(cv.get("pages"), list):
            c2["pages"] = [p for p in cv["pages"] if not isinstance(p, dict) or p.get("id") in pages]
    return c2


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("canvas", nargs="?", default="")
    ap.add_argument("batch", nargs="?", default="")
    ap.add_argument("--ws", default=".")
    ap.add_argument("--project", default="", help="project folder of the canvas (default: <ws>/<canvas>/project or <ws>/project)")
    ap.add_argument("--n", type=int, default=15, help="artboards per batch (default 15; above ~45 the file list of one call starts to fail)")
    ap.add_argument("--ids", default="")
    ap.add_argument("--page", default="")
    ap.add_argument("--new-only", action="store_true")
    ap.add_argument("--mark", default="", metavar="VERSION")
    ap.add_argument("--reason", default="")
    ap.add_argument("--verify", action="store_true")
    ap.add_argument("--copy", default="")
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    ws = os.path.abspath(a.ws)
    pj = os.path.join(ws, "state", "published.json")
    reg = json.load(open(pj, encoding="utf-8")) if os.path.exists(pj) else {}
    reg.setdefault("canvases", {}); reg.setdefault("batches", [])

    def save():
        os.makedirs(os.path.dirname(pj), exist_ok=True)
        json.dump(reg, open(pj + ".tmp", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        os.replace(pj + ".tmp", pj)   # atomic swap: a drop midway does not leave the record half written

    def folder(canvas):
        if a.project:
            return os.path.abspath(a.project)
        p = os.path.join(ws, canvas, "project")
        return p if os.path.isdir(p) else os.path.join(ws, "project")

    def on_disk(P):
        cur = {}
        for root, _, fs in os.walk(P):
            for f in fs:
                full = os.path.join(root, f)
                cur["project/" + os.path.relpath(full, P).replace(os.sep, "/")] = sha(full)
        return cur

    if a.status:
        if not reg["canvases"]:
            print("state/published.json is empty: nothing was marked as published")
        for c, e in reg["canvases"].items():
            P = folder(c); cur = on_disk(P) if os.path.isdir(P) else {}
            pub = e.get("files", {})
            changed = [r for r in cur if r in pub and pub[r] != cur[r] and not r.endswith("canvas.json")]
            new = [r for r in cur if r not in pub]
            last = next((l for l in reversed(reg["batches"]) if l["canvas"] == c), {})
            print(f"{c}: version {e.get('version', '?')} · {sum(1 for r in pub if r.endswith('.dc.html'))} artboards live · last batch {last.get('batch', '?')} at {last.get('when', '?')}"
                  f" · on disk and not live: {len(new)} new, {len(changed)} changed")
        return 0

    if not a.canvas:
        ap.error("name the canvas (or use --status)")
    P = folder(a.canvas)
    if not os.path.isdir(P):
        sys.exit(f"batch: the canvas folder does not exist: {P}")
    ent = reg["canvases"].setdefault(a.canvas, {"files": {}})
    pub = ent["files"]
    cur = on_disk(P)

    if a.verify:
        changed = sorted(r for r in cur if r in pub and pub[r] != cur[r] and not r.endswith("canvas.json"))
        new = sorted(r for r in cur if r not in pub and not r.endswith("canvas.json"))
        removed = sorted(r for r in pub if r not in cur)
        print(f"batch · {a.canvas} · version in the record: {ent.get('version', 'none')} · {len(cur)} files on disk, {len(pub)} published")
        for label, lst in (("changed since publishing", changed), ("on disk and not published yet", new), ("published and not on disk", removed)):
            if lst:
                print(f"  {label} ({len(lst)}): " + ", ".join(x[len('project/'):] for x in lst[:12]) + (" …" if len(lst) > 12 else ""))
        if a.copy:
            d = filecmp.dircmp(a.copy, P)
            diff = sorted(d.diff_files) + sorted("+" + x for x in d.right_only) + sorted("-" + x for x in d.left_only)
            # filecmp compares by size and date; confirm by content what looks equal
            same_looking = [f for f in d.same_files if sha(os.path.join(a.copy, f)) != sha(os.path.join(P, f))]
            diff = sorted(set(diff) | set(same_looking))
            print(f"  against the copy {a.copy}: {len(diff)} file(s) differ" + (": " + ", ".join(diff[:20]) if diff else ""))
        if not (changed or new or removed):
            print("  the disk matches what was published")
        return 1 if (changed or new or removed) else 0

    if not a.batch:
        ap.error("name the batch")
    out = os.path.join(ws, "tmp", "pub", f"{a.canvas}-{a.batch}")
    fj = os.path.join(out, "files.json")

    if a.mark:
        if not os.path.exists(fj):
            sys.exit(f"batch: {fj} does not exist: assemble the batch before marking it")
        fl = json.load(open(fj, encoding="utf-8"))
        for x in fl:
            pub[x["as"]] = sha(x["path"])
        rj = os.path.join(out, "remove.json")
        removed = json.load(open(rj, encoding="utf-8")) if os.path.exists(rj) else []
        for r in removed:
            pub.pop(r, None)
        ent["version"] = a.mark
        rec = {"canvas": a.canvas, "batch": a.batch, "version": a.mark, "when": datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
               "files": [x["as"] for x in fl], "sha": {x["as"]: pub[x["as"]] for x in fl}}
        if removed:
            rec["removed"] = removed
        if a.reason:
            rec["reason"] = a.reason
        reg["batches"].append(rec); save()
        left = [r for r in cur if r.endswith(".dc.html") and (r not in pub or pub[r] != cur[r])]
        print(f"marked · {a.canvas} · batch {a.batch} · version {a.mark} · {len(fl)} files · live: {sum(1 for r in pub if r.endswith('.dc.html'))} artboards · left to upload: {len(left)}")
        print(f"note it now in the project changelog: {rec['when'][11:]} Batch {a.batch} · {a.canvas} · v{a.mark} · {len(fl)} files")
        return 0

    # ---------- assemble the batch
    cj = os.path.join(P, "canvas.json")
    cv = json.load(open(cj, encoding="utf-8")) if os.path.exists(cj) else {}
    bd = cv.get("boards", {}); meta = dict(bd) if isinstance(bd, list) else bd
    order = [b for b in (cv.get("order") or sorted(meta))] or sorted(f for f in os.listdir(P) if f.endswith(".dc.html"))
    order += sorted(f for f in os.listdir(P) if f.endswith(".dc.html") and f not in order)   # an artboard outside canvas.json goes up too
    is_new = lambda b: "project/" + b not in pub
    has_changed = lambda b: not is_new(b) and pub["project/" + b] != cur.get("project/" + b)
    if a.ids:
        pick = [i if i.endswith(".dc.html") else i + ".dc.html" for i in a.ids.split(",") if i]
        absent = [b for b in pick if "project/" + b not in cur]
        if absent:
            sys.exit("batch: not on disk: " + ", ".join(absent))
    else:
        cand = [b for b in order if "project/" + b in cur and (is_new(b) or (has_changed(b) and not a.new_only))]
        if a.page:
            pg = set(a.page.split(","))
            cand = [b for b in cand if isinstance(meta.get(b), dict) and meta[b].get("page") in pg]
        pick = cand[:a.n]
    live = {b for b in meta if "project/" + b in pub} | set(pick)
    os.makedirs(out, exist_ok=True)
    fl = [{"as": "project/" + b, "path": os.path.join(P, b)} for b in pick]
    if not a.ids:   # what is not an artboard (design system tokens, etc.) and is not up yet or changed
        fl += [{"as": r, "path": os.path.join(P, r[len("project/"):])} for r in sorted(cur)
               if not r.endswith(".dc.html") and not r.endswith("canvas.json") and pub.get(r) != cur[r]]
    if cv:
        c2 = filter_canvas(cv, live)
        cp = os.path.join(out, "canvas.json")
        json.dump(c2, open(cp, "w", encoding="utf-8"), ensure_ascii=False)
        if pub.get("project/canvas.json") != sha(cp):   # when fixing one artboard canvas.json does not change and stays out of the batch
            fl.append({"as": "project/canvas.json", "path": cp})
    json.dump(fl, open(fj, "w", encoding="utf-8"), ensure_ascii=False)
    removed = sorted(r for r in pub if r not in cur and not r.endswith("canvas.json"))   # published and deleted from disk: goes offline in the same batch
    json.dump(removed, open(os.path.join(out, "remove.json"), "w", encoding="utf-8"))
    if removed:
        print("remove (the `remove` list of the publish): " + json.dumps(removed), file=sys.stderr)
    not_live = [b for b in meta if b not in live]
    pending = [b for b in order if b not in pick and "project/" + b in cur and has_changed(b)]
    print(json.dumps(fl, ensure_ascii=False))
    print(f"batch {a.canvas}-{a.batch}: {len(fl)} files ({len(pick)} artboards) · live afterward: {len(live)} of {len(meta) or len(order)} artboards · still out: {len(not_live)}"
          f" · already live and changed, left for later: {len(pending)} · base_version: {ent.get('version', 'none (first publish)')}", file=sys.stderr)
    print(f"after publishing: python3 {os.path.basename(__file__)} {a.canvas} {a.batch} --mark <version returned>", file=sys.stderr)
    return 0


if __name__ == "__main__":
    sys.exit(main())
