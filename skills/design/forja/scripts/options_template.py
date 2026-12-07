# -*- coding: utf-8 -*-
"""Forja · options_template.py: TEMPLATE of the 5 design options shown as real pieces (SKILL.md 4.2, references/option-pieces.md).

A design option is not chosen by a palette or by a single screen. It is chosen by seeing the pieces of the product in
that style: the key screen, the palette with the slice of each color, the fonts and the type scale, the buttons and
fields with the states side by side, the list, the hero-number card, the navigation, the sheet, the feedback and the
signature moment.

How to use it in a product: copy this file to build/options/pieces.py and swap
  - PRODUCT and the content of the pieces for the data of the single source of truth (build/scenarios.py): people,
    values and the labels of the product's actions. Each action label is the same in every piece;
  - OPTIONS for the 5 of the table (build/options.py): tokens by role, font pair, shape, surface, density, motion,
    and the structural CSS of each one. An option that only swaps the color is the same option (taste_check.py: same-options).
The set, the order and the data of the pieces are the same in all 5: that is what makes the comparison fair.

Run directly, it generates the 5 options of a FICTIONAL product (Vaso, watering house plants), used in the tests and
as the yardstick for finish:
  python3 scripts/options_template.py <output folder>          # writes 1-….html to 5-….html
  python3 scripts/picker.py out/options.html <folder>/1-*.html:"…" … --recommended 3
  python3 scripts/pieces_check.py <folder>/*.html

Each piece is a <section data-piece="<id>" data-piece-name="Kind · what it shows">; the states carry data-state.
"""
import html, os, sys

PRODUCT = dict(name="Vaso", line="watering house plants", lang="en")

# ---------- the 5 options: tokens by role + what changes in the structure
OPTIONS = [
    dict(id=1, slug="leaf-and-ink", name="Leaf and ink", family="vivid",
         fonts="family=Bricolage+Grotesque:opsz,wght@12..96,500;12..96,700&family=Inter:wght@400;500;600",
         vars={"bg": "#F4F7F2", "surface": "#FFFFFF", "ink": "#0E1512", "ink2": "#4A554F", "ink3": "#66706A", "line": "rgba(14,21,18,.10)",
               "primary": "#157A43", "primary-ink": "#FFFFFF", "primary-press": "#0F5F33", "block": "#157A43", "block-ink": "#FFFFFF",
               "soft": "#DDF0E3", "danger": "#B3261E", "ok": "#157A43", "focus": "#0E1512",
               "r-ctl": "14px", "r-card": "22px", "r-pill": "999px", "u": "4px",
               "display": "'Bricolage Grotesque', 'Inter', system-ui, sans-serif", "font": "'Inter', system-ui, sans-serif",
               "title-weight": "700", "track": "-0.02em", "ease": "cubic-bezier(.2,.8,.2,1)", "dur": "180ms"},
         css=""),
    dict(id=2, slug="tangerine-and-petrol", name="Tangerine and petrol", family="vivid",
         fonts="family=Outfit:wght@500;600;700&family=DM+Sans:opsz,wght@9..40,400;9..40,500;9..40,600",
         vars={"bg": "#0B3B40", "surface": "#0F4A50", "ink": "#F3F7F4", "ink2": "#C3D6D2", "ink3": "#A3BDB8", "line": "rgba(243,247,244,.14)",
               "primary": "#FF7A2F", "primary-ink": "#1B1206", "primary-press": "#E86414", "block": "#FF7A2F", "block-ink": "#1B1206",
               "soft": "#165A61", "danger": "#FFB4A8", "ok": "#9FE3B4", "focus": "#FFFFFF",
               "r-ctl": "999px", "r-card": "28px", "r-pill": "999px", "u": "3.5px",
               "display": "'Outfit', 'DM Sans', system-ui, sans-serif", "font": "'DM Sans', system-ui, sans-serif",
               "title-weight": "600", "track": "-0.015em", "ease": "cubic-bezier(.3,1.2,.4,1)", "dur": "220ms"},
         css="""
[data-piece] .card:not(.hero){border:0;background:var(--surface)}
.seg{background:var(--soft)} .seg button[aria-pressed=true]{background:var(--primary);color:var(--primary-ink)}
.tabbar{background:var(--surface);border:0}
"""),
    dict(id=3, slug="greenhouse-editorial", name="Greenhouse editorial", family="elegant",
         fonts="family=Fraunces:opsz,wght@9..144,400;9..144,500&family=IBM+Plex+Sans:wght@400;500;600",
         vars={"bg": "#F6F1E7", "surface": "#F6F1E7", "ink": "#1D1B16", "ink2": "#5A554A", "ink3": "#6F695C", "line": "rgba(29,27,22,.16)",
               "primary": "#1D1B16", "primary-ink": "#F6F1E7", "primary-press": "#000000", "block": "#E9E1D0", "block-ink": "#1D1B16",
               "soft": "#ECE5D6", "danger": "#8E2A1F", "ok": "#4F5B23", "focus": "#4F5B23",
               "r-ctl": "4px", "r-card": "0px", "r-pill": "4px", "u": "4.5px",
               "display": "'Fraunces', Georgia, serif", "font": "'IBM Plex Sans', system-ui, sans-serif",
               "title-weight": "400", "track": "-0.01em", "ease": "cubic-bezier(.2,.7,.2,1)", "dur": "160ms"},
         css="""
[data-piece] .card{border:0;border-top:1px solid var(--line);border-radius:0;padding-left:0;padding-right:0;background:transparent}
.row{border-radius:0;background:transparent;border-bottom:1px solid var(--line);padding-left:0;padding-right:0}
.hero .num{font-weight:400;font-size:84px}
.tabbar{border-radius:0;border:0;border-top:1px solid var(--line);background:var(--bg)}
.accent{color:#4F5B23}
"""),
    dict(id=4, slug="humid-night", name="Humid night", family="elegant",
         fonts="family=Newsreader:opsz,wght@6..72,400;6..72,500&family=Geist:wght@400;500;600",
         vars={"bg": "#0D1110", "surface": "#151B19", "ink": "#EDEBE4", "ink2": "#A9ADA6", "ink3": "#8D928B", "line": "rgba(237,235,228,.10)",
               "primary": "#EDEBE4", "primary-ink": "#0D1110", "primary-press": "#CFCDC6", "block": "#151B19", "block-ink": "#EDEBE4",
               "soft": "#1B2220", "danger": "#F2A093", "ok": "#C98F5A", "focus": "#C98F5A",
               "r-ctl": "10px", "r-card": "10px", "r-pill": "10px", "u": "4px",
               "display": "'Newsreader', Georgia, serif", "font": "'Geist', system-ui, sans-serif",
               "title-weight": "400", "track": "-0.01em", "ease": "cubic-bezier(.2,.7,.2,1)", "dur": "120ms"},
         css="""
.hero .num,.accent{color:#C98F5A}
.hero .num{font-weight:400}
.ring circle.v{stroke:#C98F5A}
"""),
    dict(id=5, slug="house", name="House style", family="house",
         fonts="family=Inter:wght@400;500;600;700",
         vars={"bg": "#F3F5F6", "surface": "#FFFFFF", "ink": "#101418", "ink2": "#4C5560", "ink3": "#66707C", "line": "rgba(16,20,24,.09)",
               "primary": "#0B7A6E", "primary-ink": "#FFFFFF", "primary-press": "#096257", "block": "#FFFFFF", "block-ink": "#101418",
               "soft": "#E7ECEE", "danger": "#C0392B", "ok": "#0B7A6E", "focus": "#0B7A6E",
               "r-ctl": "12px", "r-card": "16px", "r-pill": "999px", "u": "4px",
               "display": "'Inter', system-ui, sans-serif", "font": "'Inter', system-ui, sans-serif",
               "title-weight": "600", "track": "-0.02em", "ease": "cubic-bezier(.2,.8,.2,1)", "dur": "200ms"},
         css="""
.tabbar,.sheet{background:rgba(255,255,255,.72);-webkit-backdrop-filter:blur(20px) saturate(1.4);backdrop-filter:blur(20px) saturate(1.4);border:1px solid rgba(255,255,255,.6);box-shadow:0 10px 30px rgba(16,20,24,.10)}
.hero .num{color:var(--ink)}
"""),
]

# ---------- icons: a single set, stroke 1.6, 20 px
I = lambda d: f'<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">{d}</svg>'
DROP = I('<path d="M12 3.5c3 3.6 5.5 6.5 5.5 9.7a5.5 5.5 0 0 1-11 0c0-3.2 2.5-6.1 5.5-9.7z"/>')
LEAF = I('<path d="M5 19c0-8 5-13 14-14 0 9-5 14-13 14z"/><path d="M5 19c3-4 6-7 10-9"/>')
CLOCK = I('<circle cx="12" cy="12" r="8.5"/><path d="M12 7.5V12l3 2"/>')
SETTINGS = I('<path d="M4 7h10M18 7h2M4 17h2M10 17h10"/><circle cx="16" cy="7" r="2"/><circle cx="8" cy="17" r="2"/>')
SEARCH = I('<circle cx="11" cy="11" r="6.5"/><path d="M16 16l4 4"/>')
PLUS = I('<path d="M12 5v14M5 12h14"/>')
CHEVRON = I('<path d="M9 6l6 6-6 6"/>')
CHECK = I('<path d="M5 12.5l4.5 4.5L19 7.5"/>')

PLANTS = [("Pothos", "Living room · every 7 days", "250 ml", "today"), ("Basil", "Kitchen · every day", "120 ml", "today"),
          ("Monstera", "Living room · every 10 days", "400 ml", "today"), ("Succulent", "Balcony · every 21 days", "60 ml", "in 9 days")]


def row(name, meta, ml, when, extra=""):
    return (f'<div class="row" {extra}><span class="pot">{LEAF}</span><span class="tx"><b>{name}</b><small>{meta}</small></span>'
            f'<span class="end"><b class="tn">{ml}</b><small>{when}</small></span></div>')


def ring(pct, animated=False):
    c = 2 * 3.14159 * 34
    cls = "ring anim" if animated else "ring"
    return (f'<svg class="{cls}" viewBox="0 0 80 80" width="88" height="88" role="img" aria-label="{pct} % of today\'s goal">'
            f'<circle cx="40" cy="40" r="34" fill="none" stroke="var(--line)" stroke-width="6"/>'
            f'<circle class="v" cx="40" cy="40" r="34" fill="none" stroke="var(--primary)" stroke-width="6" stroke-linecap="round" '
            f'stroke-dasharray="{c:.1f}" stroke-dashoffset="{c * (1 - pct / 100):.1f}" style="--c:{c:.1f};--f:{c * (1 - pct / 100):.1f}" transform="rotate(-90 40 40)"/></svg>')


SPARK = ('<svg class="spark" viewBox="0 0 280 64" width="100%" height="64" preserveAspectRatio="none" role="img" aria-label="Soil moisture over the last 7 days, from 61 % to 42 %">'
         '<path d="M0 14 L46 20 L93 27 L140 30 L186 38 L233 44 L280 50 L280 64 L0 64 Z" fill="var(--soft)"/>'
         '<path d="M0 14 L46 20 L93 27 L140 30 L186 38 L233 44 L280 50" fill="none" stroke="var(--ink)" stroke-width="1.6"/>'
         '<circle cx="280" cy="50" r="3.5" fill="var(--primary)"/></svg>')

TABBAR = (f'<nav class="tabbar" aria-label="Main navigation"><a aria-current="page" href="#today">{DROP}<span>Today</span></a>'
          f'<a href="#plants">{LEAF}<span>Plants</span></a><a href="#history">{CLOCK}<span>History</span></a><a href="#settings">{SETTINGS}<span>Settings</span></a></nav>')


def state(name, body):
    return f'<figure class="state"><figcaption>{name}</figcaption>{body}</figure>'


def pieces(op):
    """[(id, name, html)], in the order of the default set of a mobile app."""
    v = op["vars"]
    colors = [("bg", "background", 46), ("ink", "text", 22), ("surface", "surface", 14), ("primary", "primary action", 10), ("soft", "support", 5), ("danger", "error", 3)]
    palette = ('<div class="strip">' + "".join(f'<i style="flex:{p};background:{v[k]}"></i>' for k, _, p in colors) + '</div><dl class="colors">' +
               "".join(f'<div><dt><i style="background:{v[k]}"></i><span class="tn">{v[k]}</span></dt><dd>{role} · ≈ {p} % of the key screen</dd></div>' for k, role, p in colors) + "</dl>")
    fam_d, fam_t = v["display"].split(",")[0].strip("'"), v["font"].split(",")[0].strip("'")
    type_ = (f'<div class="specimen"><b class="aa d">Aa</b><div><b>{fam_d}</b><small>display · titles and the hero number</small></div></div>'
             + (f'<div class="specimen"><b class="aa">Aa</b><div><b>{fam_t}</b><small>interface · text, labels and numbers</small></div></div>' if fam_t != fam_d else "")
             + '<ol class="scale">'
             f'<li><span class="t-num d">3 waterings</span><small>hero number · {v["title-weight"]} · 72/72 · {v["track"]}</small></li>'
             f'<li><span class="t-h1 d">Today, December 6</span><small>title · {v["title-weight"]} · 28/32 · {v["track"]}</small></li>'
             '<li><span class="t-h2">Monstera</span><small>row name · 600 · 17/22</small></li>'
             '<li><span class="t-body">Water slowly until the water comes out at the bottom of the pot.</span><small>body · 400 · 16/24</small></li>'
             '<li><span class="t-meta">Living room · every 10 days</span><small>support · 400 · 13/18</small></li></ol>')
    buttons = "".join(state(n, c) for n, c in [
        ("rest", '<button class="bt pri" data-state="rest">Water now</button><button class="bt sec" data-state="rest">Postpone to tomorrow</button>'),
        ("pressed", '<button class="bt pri press" data-state="pressed">Water now</button><button class="bt sec press" data-state="pressed">Postpone to tomorrow</button>'),
        ("focus", '<button class="bt pri focus" data-state="focus">Water now</button><button class="bt sec focus" data-state="focus">Postpone to tomorrow</button>'),
        ("loading", '<button class="bt pri loading" data-state="loading" aria-busy="true"><i class="spin"></i><span>Water now</span></button><button class="bt sec" data-state="disabled" disabled>Postpone to tomorrow</button>'),
    ]) + f'<div class="others"><button class="bt quiet">{PLUS}Add plant</button><button class="bt danger">Remove plant</button></div>'
    fields = (state("empty", '<label class="field" data-state="empty"><span>Plant name</span><input type="text" placeholder="What do you call it?"></label>')
              + state("focus", '<label class="field focus" data-state="focus"><span>Plant name</span><input type="text" value="Living room pothos"></label>')
              + state("error", '<label class="field error" data-state="error"><span>Water per watering</span><input type="text" inputmode="numeric" value="0 ml" aria-invalid="true"><small>Enter at least 20 ml.</small></label>')
              + state("search and select", f'<label class="field search" data-state="filled"><span class="sr-only">Search plant</span>{SEARCH}<input type="search" value="monstera"></label>'
                                           f'<label class="field" data-state="filled"><span>Water every</span><select><option>10 days</option><option>7 days</option></select></label>'))
    selection = ('<div class="seg" role="group" aria-label="Period"><button aria-pressed="true" data-state="selected">Today</button><button aria-pressed="false" data-state="rest">Week</button><button aria-pressed="false">Month</button></div>'
                 '<div class="chips"><button class="chip" aria-pressed="true" data-state="selected">Living room</button><button class="chip" aria-pressed="false" data-state="rest">Kitchen</button><button class="chip" aria-pressed="false">Balcony</button></div>'
                 '<label class="toggle"><span><b>Reminder at 8:00</b><small>One notice a day, only if there is watering to do.</small></span><input type="checkbox" role="switch" checked data-state="on"><i></i></label>'
                 '<label class="toggle"><span><b>Notify who lives with me</b><small>Ana gets the same notice.</small></span><input type="checkbox" role="switch" data-state="off"><i></i></label>')
    list_ = (row(*PLANTS[0], extra='data-state="rest"') + row(*PLANTS[1], extra='data-state="selected" aria-selected="true"')
             + f'<div class="row done" data-state="done"><span class="pot ok">{CHECK}</span><span class="tx"><b>Monstera</b><small>Watered at 7:42 · 400 ml</small></span><button class="bt quiet mini">Undo</button></div>'
             + '<div class="empty" data-state="empty"><b>Nothing to water tomorrow</b><small>The next watering is the Succulent, in 9 days.</small></div>')
    card = (f'<div class="card hero"><small>Today\'s waterings</small><div class="hx"><b class="num d tn">3</b>{ring(33)}</div><p>1 of 3 done · <span class="accent">770 ml</span> in total</p></div>'
            f'<div class="card"><div class="head"><b>Soil moisture · Pothos</b><span class="tn">42 %</span></div>{SPARK}<small>It fell from 61 % to 42 % in 7 days. Below 40 % it is time to water.</small></div>')
    nav = (f'<header class="top"><div><small>Saturday</small><b class="d">Today, December 6</b></div><button class="bt quiet icon" aria-label="Add plant">{PLUS}</button></header>' + TABBAR)
    sheet = (f'<div class="sheet" role="dialog" aria-label="Water the Pothos"><i class="handle"></i><b class="d">Water the Pothos?</b><p>250 ml, slowly. The last watering was 7 days ago.</p>'
             f'<button class="bt pri wide">Water now</button><button class="bt sec wide">Postpone to tomorrow</button></div>')
    feedback = (f'<div class="toast" role="status"><span class="pot ok">{CHECK}</span><span>Watering recorded · 250 ml</span><button class="bt quiet mini">Undo</button></div>'
                '<div class="notice"><b>No connection</b><small>Today\'s waterings are saved here and go up when the network is back.</small></div>'
                '<div class="row skeleton" aria-hidden="true"><span class="pot sk"></span><span class="tx"><i class="sk" style="width:46%"></i><i class="sk" style="width:68%"></i></span><span class="end"><i class="sk" style="width:48px"></i></span></div>'
                '<div class="prog" role="progressbar" aria-valuenow="1" aria-valuemin="0" aria-valuemax="3" aria-label="1 of 3 waterings done"><i style="width:33%"></i></div>')
    signature = (f'<div class="sig"><div class="hx">{ring(100, animated=True)}<div><b class="num d tn count" aria-label="3 of 3 waterings">3</b><small>of 3 waterings done</small></div></div>'
                 f'<p>The ring closes in {v["dur"]} × 6 when the last watering of the day is marked. Nothing else on the screen moves.</p>'
                 '<button class="bt quiet mini pause" type="button" aria-pressed="false">Pause</button></div>')
    screen = (f'<div class="phone"><header class="top"><div><small>Saturday</small><b class="d">Today, December 6</b></div><button class="bt quiet icon" aria-label="Add plant">{PLUS}</button></header>'
              f'<div class="card hero"><small>Today\'s waterings</small><div class="hx"><b class="num d tn">3</b>{ring(33)}</div><p>1 of 3 done · <span class="accent">770 ml</span> in total</p></div>'
              '<div class="seg" role="group" aria-label="Period"><button aria-pressed="true">Today</button><button aria-pressed="false">Week</button><button aria-pressed="false">Month</button></div>'
              + row(*PLANTS[0]) + row(*PLANTS[1])
              + f'<div class="row done"><span class="pot ok">{CHECK}</span><span class="tx"><b>Monstera</b><small>Watered at 7:42 · 400 ml</small></span><span class="end">{CHEVRON}</span></div>'
              + '<button class="bt pri wide">Water now</button>' + TABBAR + "</div>")
    application = (f'<div class="notif"><span class="pot">{DROP}</span><div><b>Vaso</b><p>The Pothos and the Basil need water today. 370 ml in total.</p></div><small>8:00</small></div>'
                   '<div class="widget"><small>Today</small><b class="num d tn">3</b><span>waterings · 770 ml</span></div>')
    return [
        ("screen", "Key screen · Today, with the day's waterings", screen),
        ("palette", "Palette · each color with the slice it takes on the key screen", palette),
        ("type", "Fonts and scale · from the hero number to the supporting text", type_),
        ("actions", "Buttons · water, postpone, add and remove, state by state", buttons),
        ("fields", "Fields · name, amount with an error, search and select", fields),
        ("selection", "Selection · period, room and reminders", selection),
        ("list", "List · plant to water, selected, watered and an empty day", list_),
        ("card", "Data card · today's waterings and soil moisture", card),
        ("navigation", "Navigation · top bar and tab bar", nav),
        ("sheet", "Sheet · confirm the watering", sheet),
        ("feedback", "Feedback · watering recorded, no connection, loading and progress", feedback),
        ("signature", "Signature moment · the ring closes on the last watering", signature),
        ("application", "Application · notification and widget, off the key screen", application),
    ]


BASE = r"""
*,*::before,*::after{box-sizing:border-box}
html{background:#efefec}
body{margin:0;padding:40px 40px 96px;font:16px/1.5 var(--font);color:var(--ink);-webkit-font-smoothing:antialiased}
.tn{font-variant-numeric:tabular-nums}
.d{font-family:var(--display);letter-spacing:var(--track);font-weight:var(--title-weight)}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip-path:inset(50%)}
.op-head{font:13px/1.3 ui-sans-serif,system-ui,sans-serif;color:#55554f;margin:0 0 28px}
.op-head b{color:#1c1c1a;font-weight:600}
.board{columns:3 380px;column-gap:40px;max-width:1300px}
.p{break-inside:avoid;margin:0 0 44px;display:inline-block;width:100%}
.p>h2{font:12px/1.3 ui-sans-serif,system-ui,sans-serif;font-weight:400;color:#55554f;margin:0 0 10px}
[data-piece]{background:var(--bg);color:var(--ink);padding:calc(var(--u)*6);display:grid;gap:calc(var(--u)*4);border-radius:6px}
[data-piece="screen"]{padding:0;background:transparent;width:390px;max-width:100%}
small{font-size:13px;line-height:18px;color:var(--ink2);display:block}
p{margin:0;color:var(--ink2)}
/* buttons */
.bt{font:600 16px/1 var(--font);min-height:48px;padding:0 calc(var(--u)*5);border-radius:var(--r-ctl);border:1px solid transparent;display:inline-flex;gap:8px;align-items:center;justify-content:center;cursor:pointer;
  transition:transform var(--dur) var(--ease),background-color var(--dur) var(--ease),border-color var(--dur) var(--ease);white-space:nowrap}
.bt.pri{background:var(--primary);color:var(--primary-ink)}
.bt.pri:hover{background:var(--primary-press)} .bt.pri:active,.bt.pri.press{background:var(--primary-press);transform:scale(.97)}
.bt.sec{background:transparent;color:var(--ink);border-color:var(--line)}
.bt.sec:hover{border-color:var(--ink3)} .bt.sec:active,.bt.sec.press{transform:scale(.97);border-color:var(--ink)}
.bt.quiet{background:transparent;color:var(--ink);padding:0 calc(var(--u)*3)} .bt.quiet:hover{background:var(--soft)}
.bt.danger{background:transparent;color:var(--danger);padding:0 calc(var(--u)*3)}
.bt.mini{min-height:36px;font-size:14px} .bt.wide{width:100%} .bt.icon{width:44px;min-height:44px;padding:0}
.bt:focus-visible,.bt.focus{outline:2px solid var(--focus);outline-offset:3px}
.bt[disabled]{opacity:.45;cursor:default}
.bt.loading span{opacity:.75}
.spin{width:16px;height:16px;border-radius:50%;border:2px solid currentColor;border-right-color:transparent;animation:spin .8s linear infinite}
@keyframes spin{to{transform:rotate(360deg)}}
.state{margin:0;display:grid;gap:8px} .state figcaption{font:11px/1 ui-sans-serif,system-ui,sans-serif;color:var(--ink3)}
[data-piece="actions"] .state{grid-template-columns:1fr 1fr;align-items:center} [data-piece="actions"] .state figcaption{grid-column:1/-1}
.others{display:flex;gap:8px;flex-wrap:wrap;border-top:1px solid var(--line);padding-top:calc(var(--u)*4)}
/* fields */
.field{display:grid;gap:6px;position:relative}
.field>span{font-size:13px;line-height:18px;color:var(--ink2)}
.field input,.field select{font:16px/1.2 var(--font);color:var(--ink);background:var(--surface);border:1px solid var(--line);border-radius:var(--r-ctl);min-height:48px;padding:0 calc(var(--u)*4);width:100%;appearance:none}
.field input::placeholder{color:var(--ink3)}
.field.focus input,.field input:focus-visible,.field select:focus-visible{outline:2px solid var(--focus);outline-offset:1px;border-color:transparent}
.field.error input{border-color:var(--danger)} .field.error small{color:var(--danger)}
.field.search{color:var(--ink3)} .field.search svg{position:absolute;left:14px;top:14px} .field.search input{padding-left:44px}
/* selection */
.seg{display:grid;grid-auto-flow:column;grid-auto-columns:1fr;background:var(--soft);padding:3px;border-radius:var(--r-ctl);gap:2px}
.seg button{font:500 15px/1 var(--font);min-height:38px;border:0;background:transparent;color:var(--ink2);border-radius:calc(var(--r-ctl) - 3px);cursor:pointer}
.seg button[aria-pressed=true]{background:var(--surface);color:var(--ink);font-weight:600}
.chips{display:flex;gap:8px;flex-wrap:wrap}
.chip{font:500 14px/1 var(--font);min-height:36px;padding:0 14px;border-radius:var(--r-pill);border:1px solid var(--line);background:transparent;color:var(--ink);cursor:pointer}
.chip[aria-pressed=true]{background:var(--ink);color:var(--bg);border-color:var(--ink)}
.toggle{display:flex;gap:16px;align-items:center;justify-content:space-between;position:relative}
.toggle b{display:block;font-weight:600;font-size:16px;line-height:22px}
.toggle input{position:absolute;opacity:0;right:0;width:52px;height:32px;margin:0;cursor:pointer}
.toggle i{flex:none;width:52px;height:32px;border-radius:999px;background:var(--line);position:relative;transition:background-color var(--dur) var(--ease)}
.toggle i::after{content:"";position:absolute;left:3px;top:3px;width:26px;height:26px;border-radius:50%;background:#fff;box-shadow:0 1px 3px rgba(0,0,0,.25);transition:transform var(--dur) var(--ease)}
.toggle input:checked+i{background:var(--ok)} .toggle input:checked+i::after{transform:translateX(20px)}
.toggle input:focus-visible+i{outline:2px solid var(--focus);outline-offset:3px}
/* list */
.row{display:flex;gap:12px;align-items:center;padding:calc(var(--u)*3) calc(var(--u)*4);background:var(--surface);border-radius:var(--r-card);min-height:64px}
.row[aria-selected=true]{box-shadow:inset 0 0 0 2px var(--primary)}
.row .tx{flex:1;min-width:0} .row b{display:block;font-weight:600;font-size:17px;line-height:22px}
.row .end{text-align:right;color:var(--ink2)} .row .end b{font-size:15px;color:var(--ink)}
.row.done .tx b{color:var(--ink2);text-decoration:line-through;text-decoration-thickness:1px}
.pot{flex:none;width:40px;height:40px;border-radius:calc(var(--r-ctl) - 2px);background:var(--soft);color:var(--ink);display:grid;place-items:center}
.pot.ok{background:var(--ok);color:var(--bg)}
.empty{border:1px dashed var(--line);border-radius:var(--r-card);padding:calc(var(--u)*5);text-align:center} .empty b{font-weight:600}
/* card */
.card{background:var(--surface);border:1px solid var(--line);border-radius:var(--r-card);padding:calc(var(--u)*5);display:grid;gap:10px}
.card.hero{background:var(--block);color:var(--block-ink);border-color:transparent}
.card.hero small,.card.hero p{color:inherit;opacity:.82}
.hx{display:flex;align-items:center;justify-content:space-between;gap:16px}
.num{font-size:72px;line-height:72px;display:block}
.card.hero .ring circle:first-child{stroke:currentColor;opacity:.22} .card.hero .ring circle.v{stroke:currentColor}
.head{display:flex;justify-content:space-between;gap:12px;align-items:baseline} .head b{font-weight:600} .head span{font-size:22px;font-weight:600}
/* navigation */
.top{display:flex;justify-content:space-between;align-items:center;gap:12px} .top b{display:block;font-size:28px;line-height:32px}
.tabbar{display:grid;grid-template-columns:repeat(4,1fr);background:var(--surface);border:1px solid var(--line);border-radius:var(--r-card);padding:6px}
.tabbar a{display:grid;justify-items:center;gap:4px;padding:8px 0;font:500 11px/1 var(--font);color:var(--ink3);text-decoration:none;border-radius:calc(var(--r-card) - 6px)}
.tabbar a[aria-current]{color:var(--ink);font-weight:600} .tabbar a:focus-visible{outline:2px solid var(--focus)}
/* sheet */
.sheet{background:var(--surface);border:1px solid var(--line);border-radius:calc(var(--r-card) + 6px) calc(var(--r-card) + 6px) var(--r-card) var(--r-card);padding:12px calc(var(--u)*5) calc(var(--u)*5);display:grid;gap:10px}
.sheet .handle{width:36px;height:4px;border-radius:2px;background:var(--line);justify-self:center;margin-bottom:6px} .sheet b{font-size:22px;line-height:28px}
/* feedback */
.toast{display:flex;gap:10px;align-items:center;background:var(--ink);color:var(--bg);border-radius:var(--r-card);padding:8px 8px 8px 12px;font-size:15px}
.toast .pot{width:28px;height:28px;border-radius:50%} .toast span:nth-child(2){flex:1} .toast .bt{color:var(--bg)}
.notice{border-left:0;background:var(--soft);border-radius:var(--r-ctl);padding:12px 16px} .notice b{font-weight:600}
.sk{display:block;height:12px;border-radius:6px;background:var(--line);margin:5px 0} .pot.sk{height:40px;margin:0}
.prog{height:6px;border-radius:3px;background:var(--line);overflow:hidden} .prog i{display:block;height:100%;background:var(--primary);border-radius:3px}
/* signature */
.sig{display:grid;gap:12px;justify-items:start} .sig .hx{justify-content:flex-start;gap:20px}
.ring.anim circle.v{animation:close-ring calc(var(--dur)*6) var(--ease) 1s infinite alternate both}
@keyframes close-ring{from{stroke-dashoffset:var(--c)}60%,to{stroke-dashoffset:0}}
.paused .ring.anim circle.v{animation-play-state:paused}
/* screen and application */
.phone{background:var(--bg);border-radius:44px;padding:28px 20px 20px;display:grid;gap:14px;box-shadow:0 0 0 1px var(--line),0 30px 60px -30px rgba(0,0,0,.35);min-height:780px;align-content:start}
.phone .tabbar{margin-top:6px}
.notif{display:flex;gap:12px;align-items:flex-start;background:var(--surface);border:1px solid var(--line);border-radius:var(--r-card);padding:14px} .notif b{font-weight:600} .notif p{font-size:15px;line-height:20px;color:var(--ink)} .notif>div{flex:1}
.widget{width:156px;height:156px;border-radius:calc(var(--r-card) + 8px);background:var(--block);color:var(--block-ink);padding:16px;display:grid;align-content:space-between} .widget small,.widget span{color:inherit;opacity:.82;font-size:13px} .widget .num{font-size:56px;line-height:56px}
/* palette and type: the only places with a value in a caption */
.strip{display:flex;height:64px;border-radius:var(--r-ctl);overflow:hidden;box-shadow:0 0 0 1px var(--line)}
.colors{margin:0;display:grid;grid-template-columns:1fr 1fr;gap:10px 16px} .colors dt{display:flex;gap:8px;align-items:center;font-weight:600;font-size:14px} .colors dt i{width:14px;height:14px;border-radius:4px;box-shadow:0 0 0 1px var(--line)} .colors dd{margin:2px 0 0;font-size:12px;line-height:16px;color:var(--ink2)}
.specimen{display:flex;gap:16px;align-items:center} .aa{font:500 56px/1 var(--font)} .aa.d{font-family:var(--display);font-weight:var(--title-weight)} .specimen b{font-weight:600}
.scale{list-style:none;margin:0;padding:0;display:grid;gap:12px} .scale li{display:grid;gap:2px;border-top:1px solid var(--line);padding-top:10px} .scale small{font-size:11px;line-height:14px;color:var(--ink3)}
.t-num{font-size:72px;line-height:72px}.t-h1{font-size:28px;line-height:32px}.t-h2{font-size:17px;line-height:22px;font-weight:600}.t-body{font-size:16px;line-height:24px}.t-meta{font-size:13px;line-height:18px;color:var(--ink2)}
@media (prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}.ring.anim circle.v{stroke-dashoffset:0}}
"""


def page(op):
    e = html.escape
    root = ":root{" + "".join(f"--{k}:{val};" for k, val in op["vars"].items()) + "}"
    body = "".join(f'<div class="p"><h2>{e(name)}</h2><section data-piece="{pid}" data-piece-name="{e(name)}">{h}</section></div>' for pid, name, h in pieces(op))
    return f"""<!doctype html>
<html lang="{PRODUCT['lang']}" data-op="{op['id']}"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(PRODUCT['name'])} · {e(op['name'])}</title>
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?{op['fonts']}&display=swap" rel="stylesheet">
<style>{root}{BASE}{op['css']}</style></head><body>
<p class="op-head"><b>{e(op['name'])}</b> · {op['family']} · {e(PRODUCT['name'])}, {e(PRODUCT['line'])} (fictional product, sample data)</p>
<main class="board">{body}</main>
<script>document.querySelectorAll('.pause').forEach(function(b){{b.addEventListener('click',function(){{var p=b.closest('.sig').classList.toggle('paused');b.setAttribute('aria-pressed',p);b.textContent=p?'Resume':'Pause';}});}});</script>
</body></html>"""


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else "out/options-template"
    os.makedirs(out, exist_ok=True)
    for op in OPTIONS:
        p = os.path.join(out, f"{op['id']}-{op['slug']}.html")
        open(p, "w", encoding="utf-8").write(page(op))
        print("written", p, "·", len(pieces(op)), "pieces ·", op["name"], "·", op["family"])


if __name__ == "__main__":
    main()
