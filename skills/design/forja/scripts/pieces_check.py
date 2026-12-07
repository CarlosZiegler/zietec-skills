# -*- coding: utf-8 -*-
"""Forja · pieces_check: the 5 design options are shown as real pieces, the same ones in all 5 (references/option-pieces.md).

An option is chosen by seeing the product's components in that style, not a palette. This gate reads the HTML of each
option (without a browser) and checks:
  missing-piece              a required piece is missing (screen, palette, type, actions, fields, selection, list, card,
                             navigation, signature; with --web, also web)
  different-set              the options do not have the same pieces in the same order (the comparison by piece stops being fair)
  piece-without-name         data-piece-name absent or outside the format "Kind · what it shows"
  empty-piece                piece with fewer than 3 elements or fewer than 12 characters of text
  missing-states             actions with fewer than 4 distinct states (data-state), fields with fewer than 3, selection and list with fewer than 2
  no-real-control            actions without <button>, fields without <input>/<select>/<textarea>, selection without a control, navigation without <a> or <button>
  generic-text               sample label in place of the product's text ("Button", "Label", "Lorem ipsum", "Title"…)
  placeholder-image          <img> without src or with the src of a placeholder image service
  motion-without-reduction   the option animates and does not handle prefers-reduced-motion
  different-data    (WARN)   the same piece has different texts between options: the comparison asks for the same data
  extra-piece       (INFO)   piece outside the default set (fine, if it is in all 5)

Usage: python3 scripts/pieces_check.py build/options/*.html [--web] [--min 5] [--json state/pieces.json]
Exits with code 1 if there is a FAIL or if no option was read.
"""
import argparse, json, os, re, sys
from html.parser import HTMLParser

REQUIRED = ["screen", "palette", "type", "actions", "fields", "selection", "list", "card", "navigation", "signature"]
OPTIONAL = ["sheet", "feedback", "application", "web", "chart", "empty"]
MIN_STATES = {"actions": 4, "fields": 3, "selection": 2, "list": 2}
CONTROL = {"actions": {"button"}, "fields": {"input", "select", "textarea"}, "selection": {"button", "input", "select"}, "navigation": {"a", "button"}}
VOID = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source", "track", "wbr"}
GENERIC = re.compile(r"^(button|bot[aã]o|label|r[oó]tulo|t[ií]tulo|title|texto|text|placeholder|lorem ipsum.*|click here|clique aqui|item \d+|card title|heading|subtitle|subt[ií]tulo|primary|secondary|primário|secundário)$", re.I)
PLACEHOLDER = re.compile(r"placehold|placekitten|picsum|dummyimage|via\.placeholder|unsplash\.it", re.I)


class Reader(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.pieces, self.stack, self.current, self.muted = [], [], None, 0

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if tag in ("script", "style"):
            self.muted += 1
        if self.current is None and "data-piece" in a:
            self.current = dict(id=a["data-piece"], name=a.get("data-piece-name", ""), tags=[], states=set(), texts=[], imgs=[], depth=len(self.stack))
            self.pieces.append(self.current)
        elif self.current is not None:
            self.current["tags"].append(tag)
            if a.get("data-state"):
                self.current["states"].add(a["data-state"])
            if tag == "img":
                self.current["imgs"].append(a.get("src") or "")
            for k in ("placeholder", "value", "aria-label"):
                if a.get(k) and tag in ("input", "textarea", "button"):
                    self.current["texts"].append((tag + "@" + k, a[k].strip()))
        if tag not in VOID:
            self.stack.append(tag)

    def handle_startendtag(self, tag, attrs):
        self.handle_starttag(tag, attrs)
        if tag not in VOID:
            self.handle_endtag(tag)

    def handle_endtag(self, tag):
        if tag in ("script", "style"):
            self.muted = max(0, self.muted - 1)
        if tag in self.stack:
            while self.stack and self.stack.pop() != tag:
                pass
        if self.current is not None and len(self.stack) <= self.current["depth"]:
            self.current = None

    def handle_data(self, data):
        t = data.strip()
        if t and self.current is not None and not self.muted:
            self.current["texts"].append((self.stack[-1] if self.stack else "", t))


def read(path):
    raw = open(path, encoding="utf-8").read()
    R = Reader(); R.feed(raw)
    animates = bool(re.search(r"@keyframes|animation\s*:|transition\s*:", raw))
    return dict(file=os.path.basename(path), pieces=R.pieces, animates=animates, reduces="prefers-reduced-motion" in raw)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="*")
    ap.add_argument("--web", action="store_true", help="the scope has web: the `web` piece (the screen at 1440) is required")
    ap.add_argument("--min", type=int, default=5, help="minimum number of options (default 5)")
    ap.add_argument("--json")
    a = ap.parse_args()
    ops = [read(f) for f in a.files if os.path.isfile(f)]
    finds, measured = [], 0
    F = lambda fid, where, msg: finds.append(("FAIL", fid, where, msg))
    W = lambda fid, where, msg: finds.append(("WARN", fid, where, msg))
    N = lambda fid, where, msg: finds.append(("INFO", fid, where, msg))
    required = REQUIRED + (["web"] if a.web else [])
    if len(ops) < a.min:
        F("missing-options", "-", f"{len(ops)} option(s) read, expected at least {a.min}")
    for o in ops:
        ids = [p["id"] for p in o["pieces"]]
        for need in required:
            measured += 1
            if need not in ids:
                F("missing-piece", o["file"], f"without the piece `{need}` (data-piece=\"{need}\")")
        for p in o["pieces"]:
            where = f"{o['file']} · {p['id']}"
            measured += 4
            if not re.match(r"^\S.{1,40}\s·\s\S.{3,}$", p["name"]):
                F("piece-without-name", where, f"data-piece-name=\"{p['name'][:40]}\": use \"Kind · what it shows\" (e.g. \"Buttons · save, cancel and delete, state by state\")")
            txt = " ".join(t for _, t in p["texts"])
            if len(p["tags"]) < 3 or len(txt) < 12:
                F("empty-piece", where, f"{len(p['tags'])} element(s) and {len(txt)} characters: the piece shows the real component, with the product's content")
            need = MIN_STATES.get(p["id"])
            if need and len(p["states"]) < need:
                F("missing-states", where, f"{len(p['states'])} state(s) ({', '.join(sorted(p['states'])) or 'none'}), minimum {need}: put the states side by side, each with data-state")
            ctl = CONTROL.get(p["id"])
            if ctl and not ctl & set(p["tags"]):
                F("no-real-control", where, f"without <{'>, <'.join(sorted(ctl))}>: the control is real (focus, hover and pressed work), not a painted <div>")
            for tag, t in p["texts"]:
                if GENERIC.match(t):
                    F("generic-text", where, f"“{t}”: use the label the product uses for this action or this field (single source of truth)")
            for src in p["imgs"]:
                if not src or PLACEHOLDER.search(src):
                    F("placeholder-image", where, f"<img src=\"{src[:40]}\">: a generated image, one drawn to the figure standard, or none")
            if p["id"] not in required and p["id"] not in OPTIONAL:
                N("extra-piece", where, "outside the default set: keep it if it is in the other options too")
        measured += 1
        if o["animates"] and not o["reduces"]:
            F("motion-without-reduction", o["file"], "there is an animation or transition and no @media (prefers-reduced-motion): show the final state still")
    if len(ops) > 1:
        ref = ops[0]
        ids0 = [p["id"] for p in ref["pieces"]]
        for o in ops[1:]:
            ids = [p["id"] for p in o["pieces"]]
            measured += 1
            if ids != ids0:
                only0, only1 = [i for i in ids0 if i not in ids], [i for i in ids if i not in ids0]
                det = (f"only in {ref['file']}: {', '.join(only0)}; " if only0 else "") + (f"only in {o['file']}: {', '.join(only1)}; " if only1 else "") or "same pieces, different order"
                F("different-set", o["file"], f"{det.rstrip('; ')}: the 5 options show the same pieces in the same order")
        # same data: the texts of each piece (without the font names and hex values, which belong to the option)
        clean = lambda p: sorted({re.sub(r"\s+", " ", t.lower()) for tag, t in p["texts"] if "@" not in tag and not re.search(r"#[0-9a-f]{3,8}\b|\d+/\d+|≈", t.lower())})
        for p0 in ref["pieces"]:
            if p0["id"] in ("palette", "type", "signature"):
                continue
            for o in ops[1:]:
                p1 = next((p for p in o["pieces"] if p["id"] == p0["id"]), None)
                if p1 and clean(p1) != clean(p0):
                    diff = sorted(set(clean(p1)) ^ set(clean(p0)))
                    W("different-data", f"{o['file']} · {p0['id']}", f"text different from {ref['file']} (“{diff[0][:50]}”…): with different data you compare the content, not the style")

    print(f"pieces_check · {len(ops)} option(s) · pieces per option: " + (", ".join(str(len(o['pieces'])) for o in ops) or "0") + (" · scope with web" if a.web else ""))
    order = {"FAIL": 0, "WARN": 1, "INFO": 2}
    for lvl, fid, where, msg in sorted(finds, key=lambda x: (order[x[0]], x[1], x[2])):
        print(f"{lvl:4} {fid:24} {where}: {msg}")
    nf = sum(1 for x in finds if x[0] == "FAIL")
    print(f"\n{nf} FAIL, {sum(1 for x in finds if x[0] == 'WARN')} WARN · items measured: {measured}")
    if a.json:
        json.dump(dict(options=[dict(file=o["file"], pieces=[p["id"] for p in o["pieces"]]) for o in ops], measured=measured, fail=nf,
                       findings=[dict(level=x[0], id=x[1], where=x[2], msg=x[3]) for x in finds]), open(a.json, "w"), ensure_ascii=False, indent=1)
    sys.exit(1 if nf or not ops else 0)


if __name__ == "__main__":
    main()
