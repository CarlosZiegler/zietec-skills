# -*- coding: utf-8 -*-
"""Forja · picker.py: joins N variants (the 5 design options or the 3 directions) in a single HTML, with two views.

- Board (v3.1): all the variants side by side on a board with zoom and pan, each with its name on top. It is for
  comparing and for mixing ("the palette of 2 with the font of 4"): clicking the name copies the name; a double click or
  Enter on a variant opens it by itself.
- By piece (v3.2): when the variants mark their pieces with data-piece (references/option-pieces.md), the board gets a
  second pill, at the top, with "All" and one button per piece (Key screen, Buttons, Fields…). Choosing a piece crops
  each variant to that piece and puts the N side by side: you compare the same component across the 5 options, which is
  how one chooses.
- Single: one variant at a time, at full size and with its motion, as before.

A dark glass pill at the bottom switches between the views and between the variants. Keys: B (or M) board, 1–9 opens the
variant, R replays the entrance, Esc goes back to the board; on the board, 0 fits everything, + and − zoom, the arrows
move, [ and ] switch pieces.
Zoom with ⌘/Ctrl + scroll or pinch; plain scroll or drag move the board.

Each variant is a complete, self-contained HTML (the key screen at full size, with motion). The switch is instant, with
no animation, and the picker does not carry the product's tokens (SKILL.md 4.2 and 4.5). The interaction of the board
follows the conventions of `create-canvas` (ibelick/skills, MIT): name above the frame, click copies, 0 fits, the
position comes from the file. No code from there was copied.

Usage: python3 scripts/picker.py out/options.html options/1-vivid.html:"Vivid · coral and ink" options/2-editorial.html:"Editorial" …
       [--title "Product · 5 design options"] [--recommended 2]
       [--open board|single]   initial view (default: board with 2 or more variants)
       [--width 1280] [--height 860]   size of each variant on the board; width and height grow to the content
       [--columns N]           columns of the board (default: up to 3 in a row; 4 as 2×2; 5 or more in 3 columns)
"""
import argparse, html, json, os

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>__T__</title>
<style>
html,body{margin:0;height:100%;background:#fff;overflow:hidden}
#f{border:0;width:100%;height:100%;display:block}
#board{position:fixed;inset:0;background:#efefec;overflow:hidden;touch-action:none;cursor:grab;font:13px/1.2 ui-sans-serif,system-ui,-apple-system,sans-serif;color:#1c1c1a}
#board.pan{cursor:grabbing}
#stage{position:absolute;left:0;top:0;transform-origin:0 0;will-change:transform}
.frame{position:absolute}
.frame .name{position:absolute;left:0;bottom:100%;margin-bottom:10px;display:flex;gap:8px;align-items:center;white-space:nowrap;
  font:inherit;font-size:var(--label,13px);color:#55554f;background:transparent;border:0;padding:4px 6px;margin-left:-6px;border-radius:6px;cursor:copy}
.frame .name:hover{color:#1c1c1a;background:rgba(0,0,0,.06)}
.frame .name:focus-visible,.frame .open:focus-visible{outline:2px solid #1c1c1a;outline-offset:2px}
.frame .name .rec{opacity:.7}
.frame .name .ok{color:#0a6b3d}
.frame .window{position:absolute;inset:0;overflow:hidden;border-radius:4px;box-shadow:0 0 0 1px rgba(0,0,0,.08);background:#fff}
.frame iframe{border:0;display:block;position:absolute;background:#fff}
.frame .open{position:absolute;inset:0;background:transparent;border:0;padding:0;border-radius:4px;cursor:inherit}
.frame .missing{position:absolute;inset:0;display:grid;place-items:center;text-align:center;padding:12px;color:#77776f;background:#e6e6e2;font-size:var(--label,13px)}
#pieces{position:fixed;left:50%;top:16px;transform:translateX(-50%);display:flex;gap:2px;align-items:center;padding:5px;border-radius:999px;
  background:rgba(255,255,255,.86);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);box-shadow:0 0 0 1px rgba(0,0,0,.08),0 6px 20px rgba(0,0,0,.08);
  font:13px/1 ui-sans-serif,system-ui,-apple-system,sans-serif;color:#1c1c1a;z-index:9;max-width:calc(100vw - 24px);overflow-x:auto}
#pieces button{font:inherit;color:#55554f;background:transparent;border:0;border-radius:999px;padding:7px 11px;cursor:pointer;white-space:nowrap;min-height:30px}
#pieces button[aria-pressed="true"]{background:#1c1c1a;color:#fff}
#pieces button:focus-visible{outline:2px solid #1c1c1a;outline-offset:1px}
#pill{position:fixed;left:50%;bottom:16px;transform:translateX(-50%);display:flex;gap:4px;align-items:center;padding:6px;border-radius:999px;
  background:rgba(10,10,10,.82);backdrop-filter:blur(12px);-webkit-backdrop-filter:blur(12px);font:13px/1 ui-sans-serif,system-ui,-apple-system,sans-serif;color:#fff;z-index:9;max-width:calc(100vw - 24px);overflow-x:auto}
#pill button{font:inherit;color:inherit;background:transparent;border:0;border-radius:999px;padding:8px 12px;cursor:pointer;white-space:nowrap;min-height:34px}
#pill button[aria-pressed="true"]{background:rgba(255,255,255,.12)}
#pill button:focus-visible{outline:2px solid #fff;outline-offset:1px}
#pill .rec{opacity:.7;margin-left:4px}
#pill .sep{width:1px;height:18px;background:rgba(255,255,255,.2);margin:0 4px;flex:none}
[hidden]{display:none!important}
</style></head><body>
<iframe id="f" title="Variant"></iframe>
<main id="board" aria-label="Board: all the variants side by side" hidden><div id="stage"></div></main>
<nav id="pieces" aria-label="Pieces" hidden></nav>
<nav id="pill" aria-label="Variants"></nav>
<script>
var V = __V__, REC = __R__, CFG = __C__, cur = 0, view = '';
var pill = document.getElementById('pill'), f = document.getElementById('f');
var board = document.getElementById('board'), stage = document.getElementById('stage');
var esc = function (s) { return s.replace(/[&<>]/g, function (c) { return {'&':'&amp;','<':'&lt;','>':'&gt;'}[c]; }); };
var cam = {x: 0, y: 0, z: 1}, frames = [], built = false;
var navPieces = document.getElementById('pieces'), LIST = [], currentPiece = null, target = null;
var ZMIN = 0.05, ZMAX = 3, GAP = 96, LABEL = 44;

// ---------- pill
var bBoard = document.createElement('button'); bBoard.type = 'button'; bBoard.textContent = 'Board'; bBoard.title = 'All side by side (M)';
bBoard.onclick = function () { openBoard(); }; pill.appendChild(bBoard);
var sep = document.createElement('span'); sep.className = 'sep'; sep.setAttribute('aria-hidden', 'true'); pill.appendChild(sep);
var buttons = V.map(function (v, i) {
  var b = document.createElement('button'); b.type = 'button';
  b.innerHTML = (i + 1) + ' · ' + esc(v.n) + (REC === i + 1 ? '<span class="rec">(recommended)</span>' : '');
  b.onclick = function () { show(i); }; pill.appendChild(b); return b;
});
if (V.length < 2) { bBoard.hidden = true; sep.hidden = true; }
function mark() {
  bBoard.setAttribute('aria-pressed', view === 'board');
  buttons.forEach(function (b, k) { b.setAttribute('aria-pressed', view === 'single' && k === cur); });
}

// ---------- single
function show(i, piece) { cur = i; view = 'single'; target = piece || null; board.hidden = true; navPieces.hidden = true; f.hidden = false; f.srcdoc = V[i].h; mark(); }

// ---------- board
function apply() { stage.style.transform = 'translate(' + cam.x + 'px,' + cam.y + 'px) scale(' + cam.z + ')'; stage.style.setProperty('--label', Math.min(40, Math.max(13, 13 / cam.z)) + 'px'); }
function columns() { var n = V.length; return CFG.columns || (n <= 3 ? n : n === 4 ? 2 : 3); }
function measure(p) {
  // what of this variant shows: everything, or only the chosen piece (a crop, without touching its layout)
  p.missing = false;
  if (!currentPiece) { p.vw = p.w; p.vh = p.h; p.ox = 0; p.oy = 0; return; }
  var el = null;
  try { el = p.fr.contentDocument.querySelector('[data-piece="' + currentPiece + '"]'); } catch (err) {}
  if (!el) { p.missing = true; p.vw = 320; p.vh = 120; p.ox = 0; p.oy = 0; return; }
  var r = el.getBoundingClientRect(), w = p.fr.contentWindow, m = 6;
  p.ox = Math.max(0, r.left + w.scrollX - m); p.oy = Math.max(0, r.top + w.scrollY - m);
  p.vw = Math.ceil(r.width + 2 * m); p.vh = Math.ceil(r.height + 2 * m);
}
function layout() {
  frames.forEach(measure);
  var widest = Math.max.apply(null, frames.map(function (p) { return p.vw; }));
  var c = currentPiece && widest <= 760 ? frames.length : columns(), y = LABEL, i = 0;
  while (i < frames.length) {
    var row = frames.slice(i, i + c), tall = 0, x = 0;
    row.forEach(function (p) { p.x = x; p.y = y; x += (currentPiece ? p.vw : widest) + GAP; tall = Math.max(tall, p.vh); });
    y += tall + GAP + LABEL; i += c;
  }
  frames.forEach(function (p) {
    p.el.style.left = p.x + 'px'; p.el.style.top = p.y + 'px'; p.el.style.width = p.vw + 'px'; p.el.style.height = p.vh + 'px';
    p.fr.style.width = p.w + 'px'; p.fr.style.height = p.h + 'px'; p.fr.style.left = -p.ox + 'px'; p.fr.style.top = -p.oy + 'px';
    p.notice.hidden = !p.missing; p.fr.style.visibility = p.missing ? 'hidden' : '';
  });
}
function bounds() {
  var w = 0, h = 0;
  frames.forEach(function (p) { w = Math.max(w, p.x + p.vw); h = Math.max(h, p.y + p.vh); });
  return {w: w, h: h};
}
function labelOf(d) { var n = d.name || d.id; return n.split(' · ')[0]; }
function listPieces() {
  // union of the pieces of the variants, in the order in which they first appear
  var seen = {}, found = [];
  frames.forEach(function (p) {
    try { Array.prototype.forEach.call(p.fr.contentDocument.querySelectorAll('[data-piece]'), function (e) {
      var id = e.getAttribute('data-piece'); if (!seen[id]) { seen[id] = 1; found.push({id: id, name: e.getAttribute('data-piece-name') || ''}); }
    }); } catch (err) {}
  });
  LIST = found; navPieces.innerHTML = '';
  if (!LIST.length) { navPieces.hidden = true; return; }
  var bt = function (txt, id, title) {
    var b = document.createElement('button'); b.type = 'button'; b.textContent = txt; if (title) b.title = title;
    b.setAttribute('aria-pressed', currentPiece === id); b.onclick = function () { choose(id); }; navPieces.appendChild(b);
  };
  bt('All', null, 'The whole option');
  LIST.forEach(function (d) { bt(labelOf(d), d.id, d.name); });
  navPieces.hidden = view !== 'board';
}
function choose(id) {
  currentPiece = id; moved = false; layout(); fit();
  Array.prototype.forEach.call(navPieces.children, function (b, k) { b.setAttribute('aria-pressed', k === 0 ? id === null : LIST[k - 1].id === id); });
}
function neighbor(d) {
  if (!LIST.length) return;
  var ids = [null].concat(LIST.map(function (x) { return x.id; })), k = ids.indexOf(currentPiece);
  choose(ids[(k + d + ids.length) % ids.length]);
}
function fit() {
  var b = bounds(), mw = board.clientWidth, mh = board.clientHeight - 72, m = 40;
  if (!b.w || !mw) return;
  cam.z = Math.max(ZMIN, Math.min(1, (mw - 2 * m) / b.w, (mh - 2 * m) / b.h));
  cam.x = (mw - b.w * cam.z) / 2; cam.y = Math.max(m, (mh - b.h * cam.z) / 2); apply();
}
function zoomAt(px, py, factor) {
  var z = Math.max(ZMIN, Math.min(ZMAX, cam.z * factor)), k = z / cam.z;
  cam.x = px - (px - cam.x) * k; cam.y = py - (py - cam.y) * k; cam.z = z; apply();
}
function build() {
  built = true;
  V.forEach(function (v, i) {
    var el = document.createElement('section'); el.className = 'frame'; el.setAttribute('aria-label', (i + 1) + ' · ' + v.n);
    var name = document.createElement('button'); name.type = 'button'; name.className = 'name'; name.title = 'Copy the name';
    var label = (i + 1) + ' · ' + esc(v.n) + (REC === i + 1 ? ' <span class="rec">(recommended)</span>' : '');
    name.innerHTML = label;
    name.onclick = function (e) {
      e.stopPropagation();
      var done = function () { name.innerHTML = label + ' <span class="ok">copied</span>'; setTimeout(function () { name.innerHTML = label; }, 1200); };
      try { navigator.clipboard.writeText((i + 1) + ' · ' + v.n).then(done, function () {}); } catch (err) {}
    };
    var win = document.createElement('div'); win.className = 'window';
    var fr = document.createElement('iframe'); fr.title = v.n; fr.setAttribute('tabindex', '-1');
    var open = document.createElement('button'); open.type = 'button'; open.className = 'open';
    open.setAttribute('aria-label', 'Open ' + (i + 1) + ' · ' + v.n + ' by itself');
    open.onkeydown = function (e) { if (e.key === 'Enter') { e.preventDefault(); show(i, currentPiece); } };
    var notice = document.createElement('div'); notice.className = 'missing'; notice.textContent = 'This option does not have this piece'; notice.hidden = true;
    var p = {el: el, fr: fr, notice: notice, x: 0, y: 0, w: CFG.width, h: CFG.height, vw: CFG.width, vh: CFG.height, ox: 0, oy: 0};
    fr.style.width = p.w + 'px'; fr.style.height = p.h + 'px';
    fr.addEventListener('load', function () {
      try {
        var d = fr.contentDocument, h = Math.max(d.documentElement.scrollHeight, d.body ? d.body.scrollHeight : 0);
        var w = Math.max(d.documentElement.scrollWidth, d.body ? d.body.scrollWidth : 0);
        p.h = Math.max(CFG.height, Math.min(6000, h)); p.w = Math.max(CFG.width, Math.min(2400, w));
        fr.style.height = p.h + 'px'; fr.style.width = p.w + 'px';
        listPieces(); layout(); if (!moved) fit();
      } catch (err) {}
    });
    win.appendChild(fr); win.appendChild(notice); win.appendChild(open);
    el.appendChild(name); el.appendChild(win); stage.appendChild(el); frames.push(p);
    fr.srcdoc = v.h;
  });
  layout();
}
var moved = false;
function openBoard() {
  if (V.length < 2) return show(0);
  view = 'board'; f.hidden = true; f.srcdoc = ''; board.hidden = false; navPieces.hidden = !LIST.length;
  if (!built) build();
  if (!moved) fit();
  mark();
}

// ---------- board gestures: scroll moves, ⌘/Ctrl + scroll and pinch zoom, drag moves
board.addEventListener('wheel', function (e) {
  e.preventDefault(); moved = true;
  if (e.ctrlKey || e.metaKey) zoomAt(e.clientX, e.clientY, Math.exp(-Math.max(-50, Math.min(50, e.deltaY)) * 0.01));  // one wheel step ≈ 1.6×
  else { cam.x -= e.deltaX; cam.y -= e.deltaY; apply(); }
}, {passive: false});
var fingers = {}, pinch = 0;
function nFingers() { return Object.keys(fingers).length; }
board.addEventListener('pointerdown', function (e) {
  if (e.target.closest && e.target.closest('.name')) return;
  fingers[e.pointerId] = {x: e.clientX, y: e.clientY}; pinch = 0;
  try { board.setPointerCapture(e.pointerId); } catch (err) {}
  board.classList.add('pan');
});
board.addEventListener('pointermove', function (e) {
  var d = fingers[e.pointerId]; if (!d) return;
  var ids = Object.keys(fingers);
  if (ids.length === 1) {
    var dx = e.clientX - d.x, dy = e.clientY - d.y;
    if (Math.abs(dx) + Math.abs(dy) > 0) { cam.x += dx; cam.y += dy; moved = true; apply(); }
  }
  d.x = e.clientX; d.y = e.clientY;
  if (ids.length === 2) {
    var a = fingers[ids[0]], b = fingers[ids[1]], dist = Math.hypot(a.x - b.x, a.y - b.y);
    if (pinch) { moved = true; zoomAt((a.x + b.x) / 2, (a.y + b.y) / 2, dist / pinch); }
    pinch = dist;
  }
});
board.addEventListener('dblclick', function (e) {
  // with pointer capture the double click lands on the board, not on the frame's button: find the frame by position
  var sx = (e.clientX - cam.x) / cam.z, sy = (e.clientY - cam.y) / cam.z;
  for (var i = 0; i < frames.length; i++) { var p = frames[i]; if (sx >= p.x && sx <= p.x + p.vw && sy >= p.y && sy <= p.y + p.vh) return show(i, currentPiece); }
});
function release(e) { delete fingers[e.pointerId]; pinch = 0; if (!nFingers()) board.classList.remove('pan'); }
board.addEventListener('pointerup', release); board.addEventListener('pointercancel', release); board.addEventListener('lostpointercapture', release);
window.addEventListener('blur', function () { fingers = {}; pinch = 0; board.classList.remove('pan'); });
window.addEventListener('resize', function () { if (view === 'board' && !moved) fit(); });

// ---------- keys
function onKey(e) {
  var k = e.key, n = parseInt(k, 10);
  if (e.metaKey || e.ctrlKey || e.altKey) return;
  if (n >= 1 && n <= V.length) return show(n - 1);
  if (k === 'b' || k === 'B' || k === 'm' || k === 'M') return openBoard();
  if (view === 'single') {
    if (k === 'r' || k === 'R') show(cur);
    if (k === 'Escape' && V.length > 1) openBoard();
    return;
  }
  var cx = board.clientWidth / 2, cy = board.clientHeight / 2, step = 80;
  if (k === '0') { moved = false; fit(); }
  else if (k === '+' || k === '=') { moved = true; zoomAt(cx, cy, 1.2); }
  else if (k === '-' || k === '_') { moved = true; zoomAt(cx, cy, 1 / 1.2); }
  else if (k === ']') neighbor(1);
  else if (k === '[') neighbor(-1);
  else if (k === 'ArrowLeft') { moved = true; cam.x += step; apply(); }
  else if (k === 'ArrowRight') { moved = true; cam.x -= step; apply(); }
  else if (k === 'ArrowUp') { moved = true; cam.y += step; apply(); }
  else if (k === 'ArrowDown') { moved = true; cam.y -= step; apply(); }
  else return;
  if (k.indexOf('Arrow') === 0) e.preventDefault();
}
document.addEventListener('keydown', onKey);
f.addEventListener('load', function () {
  try {
    f.contentDocument.addEventListener('keydown', function (e) { onKey(e); });
    if (target) { var e = f.contentDocument.querySelector('[data-piece="' + target + '"]'); if (e) e.scrollIntoView({block: 'center'}); }
  } catch (e) {}
});

window.__picker = {cam: cam, frames: frames, view: function () { return view; }, piece: function () { return currentPiece; }, list: function () { return LIST; }, choose: choose};
if (CFG.open === 'board' && V.length > 1) openBoard(); else show(0);
</script></body></html>"""


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("out")
    ap.add_argument("variants", nargs="+", help="file.html:Descriptive name")
    ap.add_argument("--title", default="Variants")
    ap.add_argument("--recommended", type=int, default=0)
    ap.add_argument("--open", choices=("board", "single"), default="board", help="initial view (default: board with 2 or more variants)")
    ap.add_argument("--width", type=int, default=1280, help="width of each variant on the board, in px")
    ap.add_argument("--height", type=int, default=860, help="minimum height of each variant on the board, in px; grows to the content")
    ap.add_argument("--columns", type=int, default=0, help="columns of the board (default: automatic)")
    a = ap.parse_args()
    vs = []
    for x in a.variants:
        path, _, name = x.partition(":")
        vs.append({"n": name or os.path.splitext(os.path.basename(path))[0], "h": open(path, encoding="utf-8").read()})
    js = lambda o: json.dumps(o, ensure_ascii=False).replace("</", "<\\/")
    cfg = dict(open=a.open, width=max(320, a.width), height=max(320, a.height), columns=max(0, a.columns))
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    # the variants go in last: their HTML may contain any text, including the markers
    page = PAGE.replace("__T__", html.escape(a.title)).replace("__R__", str(a.recommended)).replace("__C__", js(cfg))
    open(a.out, "w", encoding="utf-8").write(page.replace("__V__", js(vs)))
    view = a.open if len(vs) > 1 else "single"
    print("written", a.out, "·", len(vs), "variants", "· opens in:", view)


if __name__ == "__main__":
    main()
