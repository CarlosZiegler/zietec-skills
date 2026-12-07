# -*- coding: utf-8 -*-
"""Forja · images_check: the surfaces that call for an image have a generated image (references/figures-and-images.md §4).

Born in a real product (v2.15.2): 0 images in the package, large figures drawn in CSS that looked like clipart.

For each required surface, it looks for an <img> with src "/_blob/<id>" (published asset) in the file:
  landing     Main.dc.html, D-Landing*.dc.html   (the base language is enough; the others use the same images)
  welcome     M-Welcome*, M-Onboard*, D-Onboard*
  empty       E-*empty*
  pitch       Pitch-01.dc.html (cover)
  launch      L-01 … L-06
Findings:
  FAIL no-image              surface without an image when Codex was ok (state/preflight.json: codex or codex_local ok)
  WARN no-image              the same when Codex was missing or skipped (the delivery lists what is left to generate)
  FAIL codex-without-choice  Codex was missing and the preflight does not have the user's choice (v2.16)
  FAIL drawn-figure          body or person drawn in SVG on any artboard (WARN without Codex)
  FAIL anatomy-*             anatomical figure without the highlighted group or without measured points (--figures)
  FAIL local-image           <img src> with a local path (./img, build/, file:) that does not show on the canvas
  WARN image-without-alt     <img> without alt (slop_check reports it too)
A surface that does not exist in the package (e.g. a web-only scope without M-Welcome) is ignored; the summary says how
many it measured.

Usage: python3 scripts/images_check.py project [another folder …] [--preflight state/preflight.json] [--json out.json]
Package split over several canvases: the figure inventory (--figures) is of the whole package, so pass the project
folders of ALL the canvases together (app/project platform/project …). With one folder only, the figures of the other
canvases come out as a single finding, figure-from-another-canvas, that says so (v2.17; before it was one FAIL per artboard).
"""
import argparse, glob, json, os, re, sys

SURFACES = {
    "landing": [r"^Main\.dc\.html$", r"^D-Landing\.dc\.html$"],
    "welcome": [r"^M-Welcome\.dc\.html$", r"^M-Onboard\.dc\.html$", r"^D-Onboard\.dc\.html$"],
    "empty": [r"^E-.*empty.*\.dc\.html$"],
    "pitch": [r"^Pitch-01\.dc\.html$"],
    "launch": [r"^L-0[1-6]\.dc\.html$"],
}


def codex_ok(path):
    if not path or not os.path.exists(path):
        return None
    d = json.load(open(path))
    ag = d.get("agent", {})
    if any(str(ag.get(k, "")).startswith("ok") for k in ("codex", "codex_remote")):
        return True
    if any(i.get("key") == "codex_local" and i.get("ok") for i in d.get("local", [])):
        return True
    return False


def user_choice(path):
    """Without Codex, the preflight records what the user chose (`--agent codex_choice=chatgpt-chrome|skip|other:<which>`)."""
    if not path or not os.path.exists(path):
        return ""
    return str(json.load(open(path)).get("agent", {}).get("codex_choice", ""))


# hand-drawn body figure in SVG (the "stick figure"): tall viewBox, large, with strokes. The camera framing guide is
# interface and is left out with data-figure="camera-guide".
def drawn_bodies(src):
    out = []
    for m in re.finditer(r"<svg\b([^>]*)>(.*?)</svg>", src, flags=re.S | re.I):
        at, body = m.group(1), m.group(2)
        if 'data-figure="camera-guide"' in at or "data-figure='camera-guide'" in at:
            continue
        vb = re.search(r'viewBox="\s*[-\d.]+[ ,]+[-\d.]+[ ,]+([\d.]+)[ ,]+([\d.]+)"', at)
        if not vb:
            continue
        w, h = float(vb.group(1)), float(vb.group(2))
        if w >= 60 and h >= 150 and h / w >= 1.8 and len(re.findall(r"<(path|ellipse|circle)\b", body)) >= 2:
            out.append(f"svg {int(w)}×{int(h)}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projects", nargs="+")
    ap.add_argument("--preflight", default="")
    ap.add_argument("--json", default="")
    ap.add_argument("--figures", default="", help="state/figures.json: every surface with a person, a body or a central object and its image")
    a = ap.parse_args()
    ok = codex_ok(a.preflight)
    files = {}
    for p in a.projects:
        for f in glob.glob(os.path.join(p, "*.dc.html")):
            files[os.path.basename(f)] = f
    finds, measured = [], 0
    for surface, pats in SURFACES.items():
        targets = sorted(n for n in files if any(re.search(x, n) for x in pats))
        for n in targets:
            measured += 1
            src = open(files[n], encoding="utf-8").read()
            if "data-index-page" in src:   # index of the canvas: neither a landing nor an image surface
                measured -= 1
                continue
            imgs = re.findall(r"<img\b[^>]*>", src, flags=re.I)
            blobs = [i for i in imgs if re.search(r'src="/_blob/[0-9A-Za-z_-]+"', i)]
            for i in imgs:
                if re.search(r'src="(\./|img/|build/|file:|/home/|/tmp/)', i):
                    finds.append(("FAIL", "local-image", n, i[:90]))
                if "alt=" not in i.lower():
                    finds.append(("WARN", "image-without-alt", n, i[:90]))
            if not blobs:
                lvl = "FAIL" if ok else "WARN"
                why = "Codex was ok in the preflight" if ok else ("Codex was missing or skipped" if ok is False else "no state/preflight.json")
                finds.append((lvl, "no-image", n, f"{surface}: no <img src=\"/_blob/…\"> ({why})"))
    # Codex missing without the user's choice recorded: the cut was the agent's, not theirs
    if ok is False and not user_choice(a.preflight):
        finds.append(("FAIL", "codex-without-choice", "state/preflight.json",
                      "Codex was missing and there is no `codex_choice` from the user: try the cloud route (preflight: codex_cloud) and ask before switching routes"))
    # drawn body in SVG on any artboard
    nb = 0
    for n, path in sorted(files.items()):
        b = drawn_bodies(open(path, encoding="utf-8").read())
        if b:
            nb += 1
            finds.append(("FAIL" if ok else "WARN", "drawn-figure", n,
                          f"{len(b)} body figure(s) in SVG ({b[0]}): use a generated image; a camera framing guide carries data-figure=\"camera-guide\""))
    # figure inventory: each one with an image; anatomy with the group highlighted and the measured points
    nfig = 0
    if a.figures and os.path.exists(a.figures):
        base = os.path.dirname(os.path.dirname(os.path.abspath(a.figures)))
        figs = json.load(open(a.figures, encoding="utf-8")).get("figures", [])
        outside = [(g.get("id", "?"), pr) for g in figs for pr in g.get("artboards", []) if pr + ".dc.html" not in files]
        total = sum(len(g.get("artboards", [])) for g in figs)
        # many artboards of the inventory outside the folders passed = the inventory is of the package and one canvas came
        other_canvas = len(outside) > 5 and len(outside) * 4 > total
        if other_canvas:
            finds.append(("FAIL", "figure-from-another-canvas", a.figures,
                          f"{len(outside)} of {total} artboards of the inventory are not in the folders passed (e.g. {', '.join(p for _, p in outside[:3])}): "
                          "the inventory is of the whole package; pass the project folders of all the canvases together"))
        for g in figs:
            nfig += 1
            gid = g.get("id", "?")
            for pr in g.get("artboards", []):
                src = open(files[pr + ".dc.html"], encoding="utf-8").read() if pr + ".dc.html" in files else None
                if src is None:
                    if not other_canvas:
                        finds.append(("FAIL", "figure-without-artboard", pr, f"{gid}: the artboard does not exist"))
                elif not re.search(r'<img\b[^>]*src="/_blob/', src):
                    finds.append(("FAIL", "figure-without-image", pr, f"{gid} ({g.get('kind')}): no generated image"))
                elif g.get("kind") == "anatomy" and "data-highlight" not in src:
                    finds.append(("FAIL", "anatomy-without-highlight", pr, f"{gid}: the muscle group being worked must show highlighted on the body (data-highlight)"))
            if g.get("kind") == "anatomy" and not os.path.exists(os.path.join(base, g.get("points", "build/images/points.json"))):
                finds.append(("FAIL", "anatomy-without-points", gid, "the file of points measured on the image is missing"))
            if not g.get("reviewed"):
                finds.append(("FAIL", "figure-not-reviewed", gid, "open the image and judge it (anatomy, hands, face, premium-app look) before using it: `reviewed` with the verdict"))
    elif a.figures:
        finds.append(("FAIL", "no-figure-inventory", a.figures, "list the surfaces with a person, a body or a central object"))
    print(f"images_check · {measured} surfaces measured · {len(files)} artboards scanned ({nb} with a figure in SVG) · {nfig} figures in the inventory · Codex: {'ok' if ok else ('missing' if ok is False else 'unknown')}")
    for lvl, fid, n, ex in sorted(finds, key=lambda x: (x[0] != "FAIL", x[1], x[2])):
        print(f"{lvl:4} {fid:20} {n}: {ex}")
    nf = sum(1 for x in finds if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in finds if x[0] == 'WARN')} WARN")
    if measured == 0:
        print("WARNING: no surface measured (vacuously true): check the folders")
    if a.json:
        json.dump([dict(level=l, id=i, file=n, example=e) for l, i, n, e in finds], open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf else 0)


if __name__ == "__main__":
    main()
