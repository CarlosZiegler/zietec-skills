"""Generates the tokens of a product from the brand color: no value invented on the spot.

Output: color scales in OKLCH (50…950) for the brand, grays with the temperature of the brand
and state colors; type scale with line height and tracking per size; spacing scale; radii by
personality; 5 shadows in two layers; light and dark theme. It checks the contrast of the pairs
that matter and fails if any does not pass.

  python3 scripts/tokens.py --brand "#2563eb"                       # CSS (variables) on stdout
  python3 scripts/tokens.py --brand "#e11d48" --personality friendly --format tailwind
  python3 scripts/tokens.py --brand "#0f766e" --format json > tokens.json
  python3 scripts/tokens.py --brand "#7c3aed" --html preview.html  # page with the swatches and the contrast
  python3 scripts/tokens.py --brand "#0f766e" --format designmd --name "Vilonio" > DESIGN.md

Personalities: formal (radius 2/4), neutral (6/8, default), friendly (12/16).
Temperature of the grays: it follows the hue of the brand; --gray-hue forces another (e.g. 60 = warm).
"""
import argparse, json, math, sys

STEPS = [50, 100, 200, 300, 400, 500, 600, 700, 800, 900, 950]
# OKLCH lightness per step: light ends usable as background, 900 as text
LIGHTNESS = [0.975, 0.94, 0.885, 0.81, 0.715, 0.625, 0.545, 0.47, 0.395, 0.33, 0.255]
# chroma factor per step (relative to the chroma of the brand): ends with more relative chroma than the lightness suggests
CHROMA = [0.20, 0.38, 0.62, 0.85, 1.0, 1.0, 0.97, 0.88, 0.76, 0.62, 0.50]
STATES = {"success": 150, "warning": 75, "danger": 25, "info": 245}
SPACE = [0, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128]
TYPE = [12, 14, 16, 18, 20, 24, 30, 36, 48, 60]
RADII = {"formal": (2, 4, 6), "neutral": (6, 8, 12), "friendly": (12, 16, 24)}


# ── conversions ──────────────────────────────────────────────────────────────
def hex_rgb(h):
    h = h.strip().lstrip("#")
    if len(h) == 3:
        h = "".join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def rgb_hex(rgb):
    return "#" + "".join(f"{round(max(0, min(1, c)) * 255):02x}" for c in rgb)


def _lin(c):
    return c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4


def _gam(c):
    return 12.92 * c if c <= 0.0031308 else 1.055 * (c ** (1 / 2.4)) - 0.055


def rgb_oklch(rgb):
    r, g, b = (_lin(c) for c in rgb)
    l = 0.4122214708 * r + 0.5363325363 * g + 0.0514459929 * b
    m = 0.2119034982 * r + 0.6806995451 * g + 0.1073969566 * b
    s = 0.0883024619 * r + 0.2817188376 * g + 0.6299787005 * b
    l_, m_, s_ = (x ** (1 / 3) for x in (l, m, s))
    L = 0.2104542553 * l_ + 0.7936177850 * m_ - 0.0040720468 * s_
    a = 1.9779984951 * l_ - 2.4285922050 * m_ + 0.4505937099 * s_
    bb = 0.0259040371 * l_ + 0.7827717662 * m_ - 0.8086757660 * s_
    return L, math.hypot(a, bb), math.degrees(math.atan2(bb, a)) % 360


def oklch_rgb(L, C, H):
    a, b = C * math.cos(math.radians(H)), C * math.sin(math.radians(H))
    l_ = L + 0.3963377774 * a + 0.2158037573 * b
    m_ = L - 0.1055613458 * a - 0.0638541728 * b
    s_ = L - 0.0894841775 * a - 1.2914855480 * b
    l, m, s = l_ ** 3, m_ ** 3, s_ ** 3
    r = 4.0767416621 * l - 3.3077115913 * m + 0.2309699292 * s
    g = -1.2684380046 * l + 2.6097574011 * m - 0.3413193965 * s
    bl = -0.0041960863 * l - 0.7034186147 * m + 1.7076147010 * s
    return tuple(_gam(c) if c >= 0 else -_gam(-c) for c in (r, g, bl))


def in_gamut(rgb):
    return all(-0.0005 <= c <= 1.0005 for c in rgb)


def oklch_hex(L, C, H):
    """Reduces the chroma until it fits in sRGB (keeps lightness and hue)."""
    lo, hi = 0.0, C
    if in_gamut(oklch_rgb(L, C, H)):
        return rgb_hex(oklch_rgb(L, C, H))
    for _ in range(30):
        mid = (lo + hi) / 2
        if in_gamut(oklch_rgb(L, mid, H)):
            lo = mid
        else:
            hi = mid
    return rgb_hex(oklch_rgb(L, lo, H))


def luminance(hexcolor):
    r, g, b = (_lin(c) for c in hex_rgb(hexcolor))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def contrast(a, b):
    la, lb = sorted((luminance(a), luminance(b)), reverse=True)
    return (la + 0.05) / (lb + 0.05)


# ── scales ─────────────────────────────────────────────────────────────────
def scale(H, Cbase, shift=0.0):
    """11 tones; the shift takes the dark ones to a neighboring hue (richer than just darkening)."""
    out = {}
    for i, (p, L, k) in enumerate(zip(STEPS, LIGHTNESS, CHROMA)):
        h = H + shift * max(0, (i - 5) / 5)        # only the dark ones shift
        out[p] = oklch_hex(L, Cbase * k, h % 360)
    return out


def grays(H, chroma=0.012):
    return {p: oklch_hex(L, chroma * (0.6 if p == 50 else 1.2 if p == 950 else 1), H) for p, L in zip(STEPS, LIGHTNESS)}


def type_scale():
    out = {}
    for px in TYPE:
        lh = 1.6 if px <= 14 else 1.5 if px <= 18 else 1.35 if px <= 24 else 1.2 if px <= 36 else 1.1
        tr = 0 if px < 24 else -0.01 if px < 36 else -0.02 if px < 60 else -0.03
        out[px] = {"size": f"{px / 16:g}rem", "line": lh, "tracking": f"{tr}em"}
    return out


def shadows(H):
    ink = oklch_rgb(0.25, 0.03, H)
    rgb = " ".join(str(round(max(0, min(1, c)) * 255)) for c in ink)
    c = lambda a: f"rgb({rgb} / {a})"
    return {
        1: f"0 1px 2px {c(0.06)}, 0 1px 3px {c(0.10)}",
        2: f"0 2px 4px {c(0.06)}, 0 4px 8px {c(0.10)}",
        3: f"0 4px 6px {c(0.05)}, 0 10px 20px {c(0.10)}",
        4: f"0 8px 12px {c(0.05)}, 0 20px 40px {c(0.14)}",
        5: f"0 24px 64px {c(0.22)}",
    }


def build(brand, personality="neutral", gray_hue=None, shift=None):
    L, C, H = rgb_oklch(hex_rgb(brand))
    C = max(C, 0.04)
    if shift is None:
        # dark tones go to the "deeper" neighboring hue: blue-violet for cool ones, red for warm ones
        shift = -6 if 30 < H < 200 else 6
    t = {
        "brand": brand,
        "color": {"primary": scale(H, C, shift), "gray": grays(gray_hue if gray_hue is not None else H)},
        "space": SPACE, "type": type_scale(), "shadow": shadows(H),
        "radius": dict(zip(("sm", "md", "lg"), RADII[personality]), full=9999),
    }
    for name, hue in STATES.items():
        t["color"][name] = scale(hue, 0.16 if name != "warning" else 0.15, 0)
    g, p = t["color"]["gray"], t["color"]["primary"]
    t["theme"] = {
        "light": {"background": g[50], "surface": "#ffffff", "surface-2": g[100], "border": g[200],
                  "text": g[900], "text-2": g[600], "text-3": g[500], "action": p[600], "action-text": "#ffffff",
                  "action-soft": p[100], "action-soft-text": p[800], "brand-text": p[700], "focus": p[500]},
        "dark": {"background": oklch_hex(0.17, 0.012, H), "surface": oklch_hex(0.215, 0.013, H),
                   "surface-2": oklch_hex(0.26, 0.014, H), "border": oklch_hex(0.32, 0.015, H),
                   "text": oklch_hex(0.94, 0.008, H), "text-2": oklch_hex(0.78, 0.012, H),
                   "text-3": oklch_hex(0.66, 0.014, H), "action": p[400], "action-text": g[950],
                   "action-soft": oklch_hex(0.27, C * 0.35, H), "action-soft-text": p[200], "brand-text": p[300], "focus": p[400]},
    }
    t["checks"] = check(t)
    return t


PAIRS = [("text", "background", 7.0), ("text", "surface", 7.0), ("text-2", "surface", 4.5),
         ("text-3", "surface", 3.0), ("action-text", "action", 4.5), ("action-soft-text", "action-soft", 4.5),
         ("brand-text", "background", 4.5)]


def check(t):
    out = []
    for theme, colors in t["theme"].items():
        for fg, bg, minimum in PAIRS:
            r = contrast(colors[fg], colors[bg])
            out.append({"theme": theme, "pair": f"{fg} / {bg}", "contrast": round(r, 2), "minimum": minimum, "ok": r >= minimum})
    for name, sc in t["color"].items():
        r = contrast(sc[900], sc[50])
        out.append({"theme": "scale", "pair": f"{name} 900 / 50", "contrast": round(r, 2), "minimum": 7.0, "ok": r >= 7.0})
    return out


# ── outputs ──────────────────────────────────────────────────────────────────
def css(t):
    L = [":root {"]
    for name, sc in t["color"].items():
        L += [f"  --{name}-{p}: {v};" for p, v in sc.items()]
    L += [f"  --space-{i}: {v}px;" for i, v in enumerate(t["space"])]
    for px, d in t["type"].items():
        L += [f"  --text-{px}: {d['size']}; --text-{px}-line: {d['line']}; --text-{px}-tracking: {d['tracking']};"]
    L += [f"  --radius-{k}: {v}px;" for k, v in t["radius"].items()]
    L += [f"  --shadow-{k}: {v};" for k, v in t["shadow"].items()]
    L += [f"  --{k}: {v};" for k, v in t["theme"]["light"].items()]
    L += ["}", "", ':root[data-theme="dark"], .dark {']
    L += [f"  --{k}: {v};" for k, v in t["theme"]["dark"].items()]
    L += ["  --shadow-1: 0 0 0 1px rgb(255 255 255 / 0.06); --shadow-2: 0 0 0 1px rgb(255 255 255 / 0.08);", "}"]
    return "\n".join(L) + "\n"


def tailwind(t):
    L = ["@theme {"]
    for name, sc in t["color"].items():
        L += [f"  --color-{name}-{p}: {v};" for p, v in sc.items()]
    L += [f"  --text-{px}: {d['size']}; --text-{px}--line-height: {d['line']}; --text-{px}--letter-spacing: {d['tracking']};" for px, d in t["type"].items()]
    L += [f"  --radius-{k}: {v}px;" for k, v in t["radius"].items() if k != "full"]
    L += [f"  --shadow-{k}: {v};" for k, v in t["shadow"].items()]
    L += ["  --spacing: 4px; /* use only 1,2,3,4,6,8,12,16,24,32 */", "}"]
    return "\n".join(L) + "\n"


def designmd(t, name="Product"):
    """DESIGN.md in the open format for agents: YAML front matter with the tokens + sections in a fixed order."""
    c, cl, es = t["color"], t["theme"]["light"], t["theme"]["dark"]
    y = ["---", 'version: "alpha"', f"name: {name}", "description: Tokens generated by ui-craft from the brand color.", "colors:"]
    y += [f"  primary: \"{c['primary'][600]}\"", f"  on-primary: \"{cl['action-text']}\"",
          f"  primary-soft: \"{c['primary'][100]}\"", f"  background: \"{cl['background']}\"", f"  surface: \"{cl['surface']}\"",
          f"  surface-2: \"{cl['surface-2']}\"", f"  border: \"{cl['border']}\"", f"  text: \"{cl['text']}\"",
          f"  text-muted: \"{cl['text-2']}\"", f"  success: \"{c['success'][600]}\"", f"  warning: \"{c['warning'][500]}\"",
          f"  danger: \"{c['danger'][600]}\"", f"  dark-background: \"{es['background']}\"", f"  dark-surface: \"{es['surface']}\"",
          f"  dark-text: \"{es['text']}\""]
    y.append("typography:")
    roles = {"display": 48, "h1": 36, "h2": 24, "h3": 20, "body": 16, "small": 14, "caption": 12}
    for role, px in roles.items():
        d = t["type"][px]
        y += [f"  {role}:", f"    fontSize: {px}px", f"    lineHeight: {d['line']}", f"    letterSpacing: {d['tracking']}",
              f"    fontWeight: {700 if role in ('display', 'h1') else 600 if role in ('h2', 'h3') else 400}"]
    y.append("rounded:")
    y += [f"  {k}: {v}px" for k, v in t["radius"].items()]
    y.append("spacing:")
    y += [f"  s{v}: {v}px" for v in t["space"] if v]
    y += ["components:", "  button-primary:", "    background: \"{colors.primary}\"", "    color: \"{colors.on-primary}\"",
          "    rounded: \"{rounded.md}\"", "    height: 40px", "    paddingX: 16px", "---", ""]
    md = [f"# {name}", "",
          "## Overview", "", "[Personality in one sentence: for whom, what feeling. E.g. calm and trustworthy for people who look after money.]", "",
          "## Colors", "", f"One action color ({c['primary'][600]}) and grays with the same temperature. Full 50–950 scales in the CSS generated by ui-craft. Contrast checked: text/background ≥ 7:1, secondary text ≥ 4.5:1.", "",
          "## Typography", "", "One sans family for the interface, 400 and 600 in text, 700 only in titles. At most 6 sizes per screen; line width 45–75 characters.", "",
          "## Layout", "", "Spacing only from the scale 4/8/12/16/24/32/48/64/96/128. Between sections, at least 2× the inner space of the cards. Forms up to 560 px.", "",
          "## Elevation & Depth", "", "Five levels of shadow in two layers, tinted by the brand; in dark, elevation by a lighter surface.", "",
          "## Shapes", "", f"Base radius {t['radius']['md']} px; inner radius = outer − padding.", "",
          "## Components", "", "One primary button per action area; secondary in outline or soft tone; tertiary text only. Touch targets ≥ 44 px.", "",
          "## Do's and Don'ts", "", "- Do: hierarchy in gray before color; empty, error and loading states drawn.",
          "- Don't: generic purple gradient, pure gray, border and shadow together, emoji as an icon, gray text on a colored background.", ""]
    return "\n".join(y + md)


def html(t):
    def sw(sc):
        return "".join(f'<div class="sw" style="background:{v};color:{"#fff" if luminance(v) < 0.35 else "#111"}"><b>{p}</b><span>{v}</span></div>' for p, v in sc.items())
    rows = "".join(f'<section><h3>{n}</h3><div class="row">{sw(e)}</div></section>' for n, e in t["color"].items())
    chk = "".join(f'<tr><td>{c["theme"]}</td><td>{c["pair"]}</td><td class="n">{c["contrast"]}</td><td class="n">{c["minimum"]}</td><td>{"ok" if c["ok"] else "FAIL"}</td></tr>' for c in t["checks"])
    types = "".join(f'<p style="font-size:{d["size"]};line-height:{d["line"]};letter-spacing:{d["tracking"]};margin:0 0 8px">{px}px · Aa Bb Cc 0123</p>' for px, d in t["type"].items())
    shadows_ = "".join(f'<div class="sh" style="box-shadow:{v}">level {k}</div>' for k, v in t["shadow"].items())
    return f"""<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Tokens {t['brand']}</title>
<style>body{{font:16px/1.5 Inter,system-ui,sans-serif;margin:0;padding:32px;background:{t['theme']['light']['background']};color:{t['theme']['light']['text']}}}
h1{{font-size:30px;margin:0 0 24px}}h3{{font-size:14px;margin:24px 0 8px;color:{t['theme']['light']['text-2']}}}
.row{{display:grid;grid-template-columns:repeat(11,minmax(0,1fr));gap:4px}}.sw{{border-radius:8px;padding:8px;font-size:12px;min-height:64px;display:flex;flex-direction:column;justify-content:space-between}}
.sw span{{font-family:ui-monospace,monospace;font-size:11px}}table{{border-collapse:collapse;margin-top:24px;font-size:14px}}td{{padding:6px 12px;border-bottom:1px solid {t['theme']['light']['border']}}}.n{{text-align:right;font-variant-numeric:tabular-nums}}
.shs{{display:flex;gap:24px;flex-wrap:wrap;margin-top:16px}}.sh{{background:#fff;border-radius:{t['radius']['md']}px;padding:24px 32px;font-size:14px}}</style></head>
<body><h1>Tokens · {t['brand']}</h1>{rows}<h3>Typography</h3>{types}<h3>Shadows</h3><div class="shs">{shadows_}</div>
<h3>Contrast</h3><table><tr><td>theme</td><td>pair</td><td class="n">contrast</td><td class="n">minimum</td><td></td></tr>{chk}</table></body></html>"""


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--brand", required=True, help="brand color in hex")
    ap.add_argument("--personality", choices=list(RADII), default="neutral")
    ap.add_argument("--gray-hue", type=float, default=None, help="OKLCH hue of the grays (default: that of the brand)")
    ap.add_argument("--hue-shift", type=float, default=None, help="degrees of hue shift in the dark tones")
    ap.add_argument("--format", choices=["css", "tailwind", "json", "designmd"], default="css")
    ap.add_argument("--name", default="Product", help="name of the product (for DESIGN.md)")
    ap.add_argument("--html", help="writes a page of swatches and contrast")
    a = ap.parse_args()
    try:
        hex_rgb(a.brand)
    except ValueError:
        ap.error("invalid color; use hex, e.g. #2563eb")
    t = build(a.brand, a.personality, a.gray_hue, a.hue_shift)
    if a.html:
        open(a.html, "w", encoding="utf-8").write(html(t))
    print({"css": css, "tailwind": tailwind, "json": lambda x: json.dumps(x, indent=1, ensure_ascii=False),
           "designmd": lambda x: designmd(x, a.name)}[a.format](t))
    failures = [c for c in t["checks"] if not c["ok"]]
    for c in failures:
        print(f"FAIL contrast {c['theme']} {c['pair']}: {c['contrast']} < {c['minimum']}", file=sys.stderr)
    sys.exit(1 if failures else 0)


if __name__ == "__main__":
    main()
