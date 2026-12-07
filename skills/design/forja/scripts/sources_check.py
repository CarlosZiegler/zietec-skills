# -*- coding: utf-8 -*-
"""Forja · sources_check: nothing enters the build without having been read, and nothing that already existed disappears (v2.16).

Born in a real product (2026-12-05) that had 40 artifacts, 2 conversations, 6 PDFs, 10 audio files and a website, and the
build started from a summary: 5 audio files and 4 PDFs were not read, the site was not revisited, and features that had a
whole canvas (shop, ambassador, courses, the owner's app) became one artboard or vanished. The owner said: "every time a
new version is created something gets lost, a good screen, a nice photo, a flow".

Checks the files of `state/` (format in references/sources-and-legacy.md):

  sources.json    every source of the product: uploaded file, conversation, artifact, site, memory. Each one `read` (with
                  the proof: the extraction file and how many items came out of it), `duplicate` (of which) or `out` (the
                  user's decision, with their sentence). `unread` is a failure. With history, the user confirms the list
                  before the build (`confirmed_by_user`).
  legacy/*.json   the artboards of each previous artifact (the output of list_files), one per Design-type artifact.
  parity.json     the destination of each old artboard (the same statuses as parity_check.py).
  features.json   every feature requested or already designed: source (id of the source), surface, screens, flows and
                  status. A v1 feature without a screen or without a flow is a failure. A feature that shrank without a
                  reason is a warning.
  keepers.json    what the user praised or approved (screen, image, flow): it still exists, the same or swapped with their ok.
  left-out.json   (v2.17) what left the package on purpose: a section that was cut, a screen postponed, content that did not
                  fit. Each item says `what`, `reason` and `source` (where it came from); `moved_to` if it went elsewhere.
                  They are two files because they are two meanings: a keeper has to stay in the package; what was left out
                  has to stay on record. Mixing the two gave `keeper-gone` on everything that was cut.

Usage:
  python3 scripts/sources_check.py --state state --project app/project platform/project [--uploads /mnt/user-data/uploads]
  python3 scripts/sources_check.py --state state --sources-only        # before the build: only the list and the confirmation
  python3 scripts/sources_check.py --state state --project app/project --surface app   # the stage of one canvas (v2.17)
--surface: in a package split over several canvases, the stage of one canvas only answers for the features of that
surface; those of the others and the old artboards still without a destination are summarized in one line (pending),
without counting as FAIL. The gate of the package is the final round, without the option and with the folders of all the
canvases.
Exits with code 1 if there is a FAIL. Prints how many sources, old artboards, features and keepers it measured.
"""
import argparse, hashlib, json, os, re, sys

SOURCE_STATUS = ("read", "duplicate", "out", "unread")
KINDS = ("file", "conversation", "artifact", "site", "memory", "repository")
PARITY_OK = ("kept", "brought back", "equivalent", "folded into the doc", "moved canvas", "discontinued",
             "off canvas", "open")
NEEDS_DESTINATION = ("kept", "brought back", "equivalent", "moved canvas")
FEATURE_STATUS = ("v1", "phase 2", "discontinued", "open")
SKIP_UPLOAD = re.compile(r"\.(png|jpe?g|webp|gif|heic)$", re.I)   # screenshots enter as a source only if the agent lists them


def load(path, default=None):
    if not os.path.exists(path):
        return default
    try:
        return json.load(open(path, encoding="utf-8"))
    except ValueError as e:
        sys.exit(f"{path}: invalid JSON ({e})")


def sha(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()[:16]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--state", default="state")
    ap.add_argument("--project", nargs="*", default=[])
    ap.add_argument("--uploads", default="")
    ap.add_argument("--sources-only", action="store_true")
    ap.add_argument("--surface", default="", help="the stage of one canvas: only the features of this surface count as FAIL; the rest is summarized as pending")
    a = ap.parse_args()
    surf = [x.strip().lower() for x in a.surface.split(",") if x.strip()]
    pend = {"artboards": 0, "features": 0}
    S = a.state
    fails, warns = [], []
    F = lambda fid, msg: fails.append((fid, msg))
    W = lambda fid, msg: warns.append((fid, msg))

    # ---------- 1. sources
    sj = load(os.path.join(S, "sources.json"))
    if sj is None:
        print("FAIL no-inventory  state/sources.json does not exist: list the sources before researching or building")
        sys.exit(1)
    sources = sj.get("sources", [])
    ids = set()
    for f in sources:
        i = f.get("id", "?")
        if i in ids:
            F("duplicate-source", i)
        ids.add(i)
        if f.get("kind") not in KINDS:
            F("source-kind", f"{i}: kind {f.get('kind')!r} (use {', '.join(KINDS)})")
        st = f.get("status")
        if st not in SOURCE_STATUS:
            F("source-status", f"{i}: status {st!r}")
        elif st == "unread":
            F("source-unread", f"{i} · {f.get('title', '')[:60]}: read it, or mark it `out` with the user's decision")
        elif st == "read":
            pr = f.get("proof", "")
            if pr and not os.path.isabs(pr) and not os.path.exists(pr):   # path relative to the build folder (the one that contains state/)
                pr = os.path.join(os.path.dirname(os.path.abspath(S)), pr)
            if not pr or not os.path.exists(pr) or os.path.getsize(pr) < 200:
                F("source-without-proof", f"{i}: `proof` points to the extraction file (transcript, notes, inventory); {pr or 'empty'}")
            if not f.get("items"):
                W("source-without-items", f"{i}: say how many items came out of it (features, rules, screens, prices)")
        elif st == "duplicate" and f.get("of") not in {x.get("id") for x in sources}:
            F("source-duplicate", f"{i}: `of` does not point to another source")
        elif st == "out" and not f.get("decision"):
            F("source-out-without-decision", f"{i}: `out` needs the user's sentence in `decision`")
        if f.get("kind") == "site" and st == "read" and not f.get("fetched_at"):
            W("site-without-date", f"{i}: record `fetched_at`; prices and deadlines change, fetch again every round")
    summaries = [f for f in sources if f.get("summary_of")]
    for f in summaries:
        missing = [x for x in f["summary_of"] if x not in ids]
        if missing:
            F("summary-without-original", f"{f.get('id')}: summarizes sources outside the inventory ({', '.join(missing[:4])}); a summary does not replace the source")
    has_history = any(f.get("kind") in ("artifact", "conversation") for f in sources)
    if has_history and not sj.get("confirmed_by_user"):
        F("list-not-confirmed", "product with history: show the list to the user and record `confirmed_by_user` with the date before building")
    if a.uploads and os.path.isdir(a.uploads):
        known = {os.path.basename(f.get("path", "")) for f in sources if f.get("kind") == "file"}
        hashes = {f.get("sha") for f in sources if f.get("sha")}
        for n in sorted(os.listdir(a.uploads)):
            p = os.path.join(a.uploads, n)
            if not os.path.isfile(p) or SKIP_UPLOAD.search(n):
                continue
            if n not in known and sha(p) not in hashes:
                F("upload-outside-inventory", f"{n}: uploaded file that is not in sources.json")
    nread = sum(1 for f in sources if f.get("status") == "read")
    print(f"sources_check · {len(sources)} sources ({nread} read, {sum(1 for f in sources if f.get('status') == 'duplicate')} duplicates, "
          f"{sum(1 for f in sources if f.get('status') == 'out')} out) · history: {'yes' if has_history else 'no'}")

    if not a.sources_only:
        files = {}
        for p in a.project:
            if os.path.isdir(p):
                for n in os.listdir(p):
                    if n.endswith(".dc.html"):
                        files[n[:-8]] = os.path.join(p, n)

        # ---------- 2. legacy and parity
        old = {}
        ld = os.path.join(S, "legacy")
        arts = [f for f in sources if f.get("kind") == "artifact" and f.get("artboards") is not False and f.get("status") != "out"]
        for f in arts:
            lp = os.path.join(ld, f"{f.get('slug') or f.get('id')}.json")
            d = load(lp)
            if d is None:
                if f.get("artifact_type", "Design") == "Design":
                    F("legacy-without-inventory", f"{f.get('id')} · {f.get('title', '')[:50]}: {lp} is missing (the artboards from list_files)")
                continue
            for b in d.get("artboards", []):
                old[f"{f.get('id')}/{b.get('file')}"] = b
        if arts:
            pmap = load(os.path.join(S, "parity.json"), {})
            pmap = pmap.get("map", pmap)
            count = {}
            for k in old:
                e = pmap.get(k)
                if not e:
                    if surf:   # the stage of one canvas: the destination of the others closes in the next ones
                        pend["artboards"] += 1
                    else:
                        F("artboard-without-destination", k)
                    continue
                st = e.get("status")
                count[st] = count.get(st, 0) + 1
                if st == "missing" or st not in PARITY_OK:
                    F("artboard-missing", f"{k}: {st}")
                elif st in NEEDS_DESTINATION and e.get("destination", "").split("/")[-1] not in files:
                    if surf and "/" in e.get("destination", "") and not any(q in c or c in q for c in e.get("destination", "").lower().split("/")[:-1] for q in surf):
                        pend["artboards"] += 1   # destination on a canvas that is not this stage's
                    else:
                        F("destination-missing", f"{k} → {e.get('destination')}")
                elif st == "discontinued" and not e.get("reason"):
                    F("discontinued-without-reason", k)
            print(f"  legacy: {len(arts)} artifacts, {len(old)} old artboards · " + ", ".join(f"{n} {s}" for s, n in sorted(count.items(), key=lambda x: -x[1])))

        # ---------- 3. features
        ft = load(os.path.join(S, "features.json"))
        if ft is None:
            F("no-feature-map", "state/features.json does not exist")
        else:
            feats = ft.get("features", [])
            for x in feats:
                i = x.get("id", "?")
                xs = x.get("surface", "")
                xs = [str(v).lower() for v in (xs if isinstance(xs, list) else [xs]) if v]
                if surf and xs and not any(q in v or v in q for v in xs for q in surf):
                    pend["features"] += 1
                    continue
                if not x.get("source") or any(o.split("#")[0] not in ids for o in x.get("source", [])):
                    F("feature-without-source", f"{i}: `source` lists ids of sources.json (where the request came from)")
                st = x.get("status")
                if st not in FEATURE_STATUS:
                    F("feature-status", f"{i}: {st!r}")
                elif st == "v1":
                    scr = [t for t in x.get("screens", []) if t in files]
                    if not scr:
                        F("feature-without-screen", f"{i} · {x.get('name', '')[:50]}: no existing screen in project/")
                    if not x.get("flows") and not x.get("no_flow"):
                        F("feature-without-flow", f"{i} · {x.get('name', '')[:50]}: no flow (or `no_flow` with the reason)")
                    before = x.get("artboards_before", 0)
                    if before >= 6 and len(scr) * 3 < before and not x.get("reduction_reason"):
                        W("feature-shrank", f"{i} · {x.get('name', '')[:40]}: {before} artboards before, {len(scr)} now, without `reduction_reason`")
                elif st in ("discontinued", "phase 2") and not x.get("reason"):
                    F("feature-without-reason", f"{i}: {st} needs a `reason` (a decision of the user or the client, with the source)")
            c = {}
            for x in feats:
                c[x.get("status")] = c.get(x.get("status"), 0) + 1
            print(f"  features: {len(feats)} · " + ", ".join(f"{n} {s}" for s, n in c.items()))
            if len(feats) == 0:
                F("empty-map", "features.json has no feature")

        # ---------- 4. keepers
        keepers = load(os.path.join(S, "keepers.json"), {"keepers": []}).get("keepers", [])
        for g in keepers:
            target = g.get("file", "")
            exists = target in files or os.path.exists(target)
            if not exists and not (g.get("replaced_by") and g.get("user_ok")):
                F("keeper-gone", f"{g.get('id', target)}: the user approved it ({g.get('quote', '')[:50]}) and it is no longer in the package")
            elif exists and g.get("sha") and os.path.exists(target) and sha(target) != g["sha"] and not g.get("user_ok"):
                W("keeper-changed", f"{g.get('id', target)}: changed since it was approved")
        for g in keepers:
            if g.get("status") in ("out", "cut", "postponed") or g.get("left_out"):
                F("keeper-with-two-meanings", f"{g.get('id', '?')}: keepers.json is only for what the user approved; what left on purpose goes in state/left-out.json, with `reason` and `source`")
        print(f"  keepers: {len(keepers)}")
        # ---------- 5. left out: what left on purpose stays on record
        left = load(os.path.join(S, "left-out.json"), {"items": []}).get("items", [])
        for g in left:
            if not g.get("what") or not g.get("reason") or not g.get("source"):
                F("left-out-without-reason", f"{g.get('id', g.get('what', '?'))}: each item of left-out.json says `what`, `reason` and `source` (where it came from)")
        if left:
            print(f"  left out: {len(left)} (list them at delivery)")
        if surf and (pend["artboards"] or pend["features"]):
            print(f"  pending outside {', '.join(surf)}: {pend['artboards']} old artboards and {pend['features']} features of other surfaces "
                  "(they do not count at this stage; the gate of the package runs without --surface, with all the folders)")

    for fid, msg in fails:
        print(f"FAIL {fid:28} {msg}")
    for fid, msg in warns:
        print(f"WARN {fid:28} {msg}")
    print(f"\n{len(fails)} FAIL, {len(warns)} WARN")
    sys.exit(1 if fails else 0)


if __name__ == "__main__":
    main()
