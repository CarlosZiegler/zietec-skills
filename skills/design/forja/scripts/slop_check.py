#!/usr/bin/env python3
"""Forja · anti-slop pass: objective counts over the artboards (.dc.html).

Usage (always run the one in the skill; a copy in build/ ages and brings back the warnings the skill already merged):
  python3 scripts/slop_check.py <project/ folder> [--radii 4,8,12,16,999] [--max-hues 3]
                        [--allow-gradient file.dc.html ...] [--only M-,D-] [--json out.json]
                        [--base-css build/kit_base.css]

Exits with code 1 if there is a FAIL. Each finding carries id, file and example, to fix it
by the rule and not to "make it prettier".

--base-css: the base CSS of the product's kit, the part that goes the same into every artboard. With it, the CSS of each
artboard is what is left, and a class of the kit that reappears in a selector of that remainder becomes WARN
class-collides-with-kit: a short screen name (.sub, .ph, .bar) equal to a kit piece inherits its style without anyone
asking. A screen class carries the prefix of the canvas.

Where the rules come from (adapted, not copied):
- quick counts and design contract: uizze anti-ui-slop (Apache-2.0) and the AI UI Slop guide;
- slop words and phrases in English: taste-skill copy-lint (MIT, © 2026 Leonxlnx);
- typography, focus, forms, images and animation: Vercel Web Interface Guidelines (MIT);
- PT and DE lists: Forja.
"""
import argparse, colorsys, glob, html, json, os, re, sys
from collections import Counter, defaultdict

# ---------- copy lists ----------
SLOP_EN = ['delve', 'tapestry', 'testament to', 'realm', 'embark', 'beacon', 'multifaceted', 'paradigm',
           'myriad', 'plethora', 'meticulous', 'intricate', 'elevate', 'unlock', 'unleash', 'empower',
           'harness', 'supercharge', 'seamless', 'seamlessly', 'effortless', 'effortlessly', 'cutting-edge',
           'revolutionary', 'revolutionize', 'transformative', 'holistic', 'next-level', 'world-class',
           'best-in-class', 'game-changer', 'game-changing', 'state-of-the-art', 'bespoke', 'synergy',
           'leverage', 'reimagine', 'next-generation', 'robust', 'unparalleled']
SLOP_PT = ['revolucionári', 'revolucione', 'potencialize', 'alavanque', 'desbloqueie', 'eleve sua', 'eleve o seu',
           'inovador', 'inovadora', 'disruptiv', 'tecnologia de ponta', 'solução de ponta', 'sem complicação', 'sem complicações',
           'solução completa', 'experiência única', 'próximo nível', 'jornada incrível', 'transforme sua',
           'transforme seu', 'simples e rápid', 'de forma simples', 'tudo em um só lugar', 'sinergia',
           'holístic', 'robusto', 'robusta', 'perfeito para você']
SLOP_DE = ['nahtlos', 'revolutionär', 'revolutioniert', 'innovativ', 'maßgeschneidert', 'ganzheitlich',
           'nächste level', 'nächsten level', 'spielend leicht', 'aus einer hand', 'entfessle', 'synergie',
           'bahnbrechend', 'einzigartiges erlebnis', 'alles an einem ort', 'mühelos']
STOCK = [r"in today'?s (fast-paced|digital|modern|ever-changing|busy)", r'unlock the (power|potential)',
         r'harness the power', r'the future of \w+ is (here|now)', r'say goodbye to', r"whether you'?re an? ",
         r'look no further', r'join (thousands|millions|hundreds) of', r'imagine a world',
         r'ready to (transform|take your|elevate|level up)', r'one-stop shop', r'take (it|your \w+) to the next level',
         r"\b(it'?s|this is) not just (a|an|another)\b", r'\bnot only\b[^.!?]{1,60}\bbut also\b',
         r'\bat your fingertips\b', r'\b\w+ made (simple|easy)\b', r'\bwe.?ve got you covered\b',
         r'não é só (um|uma|mais)', r'chegou a hora de', r'diga adeus', r'na palma da sua mão',
         r'imagine (um|uma) (mundo|vida)', r'mais do que (um|uma) (app|aplicativo|ferramenta)',
         r'nicht nur (ein|eine)\b', r'sag (auf wiedersehen|tschüss) zu', r'stell dir (eine welt|vor, du)']
RESIDUE = [r'lorem ipsum', r'\[(your|seu|sua|dein)[^\]]*\]', r'\bTODO\b', r'\bTBD\b', r'\bcertainly!', r'as an ai',
           r'\[insert', r'placeholder text', r'texto de exemplo']

EMOJI = re.compile('[\U0001F300-\U0001FAFF\U00002600-\U000027BF\U0001F000-\U0001F2FF⭐⬆↔-↪]')
HEX = re.compile(r'#([0-9a-fA-F]{6}|[0-9a-fA-F]{3})\b')
RGB = re.compile(r'rgba?\(\s*(\d+)[ ,]+(\d+)[ ,]+(\d+)')


def strip_code(src):
    s = re.sub(r'<script\b.*?</script>', ' ', src, flags=re.S | re.I)
    s = re.sub(r'<style\b.*?</style>', ' ', s, flags=re.S | re.I)
    s = re.sub(r'<svg\b.*?</svg>', ' ', s, flags=re.S | re.I)
    return s


def visible_text(src):
    s = strip_code(src)
    s = re.sub(r'<[^>]+>', ' ', s)
    s = re.sub(r'\{\{[^}]*\}\}', ' ', s)
    return html.unescape(re.sub(r'\s+', ' ', s))


def hexrgb(h):
    h = h.lower()
    if len(h) == 3:
        h = ''.join(c * 2 for c in h)
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


def hue_of(rgb):
    h, l, s = colorsys.rgb_to_hls(*rgb)
    return h * 360, l, s


def colors_in(src):
    out = [hexrgb(m.group(1)) for m in HEX.finditer(src)]
    out += [tuple(int(x) / 255 for x in m.groups()) for m in RGB.finditer(src)]
    return out


from html.parser import HTMLParser

VOID = {'area', 'base', 'br', 'col', 'embed', 'hr', 'img', 'input', 'link', 'meta', 'source', 'track', 'wbr'}


def nested_cards(src):
    """True if an element of class card/s-card is INSIDE another one (a real tag stack, not a regex)."""
    class P(HTMLParser):
        def __init__(self):
            super().__init__(convert_charrefs=True)
            self.stack, self.hit = [], False

        def handle_starttag(self, tag, attrs):
            if tag in VOID:
                return
            cls = (dict(attrs).get('class') or '').split()
            card = 'card' in cls or 's-card' in cls
            if card and any(c for _, c in self.stack):
                self.hit = True
            self.stack.append((tag, card))

        def handle_endtag(self, tag):
            for i in range(len(self.stack) - 1, -1, -1):
                if self.stack[i][0] == tag:
                    del self.stack[i:]
                    break
    p = P()
    try:
        p.feed(strip_code(src) if 'strip_code' in globals() else src)
    except Exception:
        return False
    return p.hit


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('project')
    ap.add_argument('--radii', default='', help='radius scale in px, e.g. 4,8,12,16,999')
    ap.add_argument('--max-hues', type=int, default=4, help='saturated hues accepted: accent + 1 brand support + error + ok')
    ap.add_argument('--allow-gradient', nargs='*', default=[])
    ap.add_argument('--only', default='', help='file prefixes separated by commas (e.g. M-,D-,Main)')
    ap.add_argument('--json', default='')
    ap.add_argument('--base-css', default='', help='file with the base CSS of the kit: warns when the CSS of the artboard reuses one of its class names')
    a = ap.parse_args()
    base_css = open(a.base_css, encoding='utf-8').read().strip() if a.base_css else ''
    base_cls = set(re.findall(r'\.([A-Za-z_][\w-]*)(?=[^{}]*\{)', re.sub(r'/\*.*?\*/', ' ', base_css, flags=re.S)))

    files = sorted(glob.glob(os.path.join(a.project, '*.dc.html')))
    if a.only:
        pre = tuple(p.strip() for p in a.only.split(',') if p.strip())
        files = [f for f in files if os.path.basename(f).startswith(pre)]
    radii = {float(x) for x in a.radii.split(',') if x.strip()}

    finds = []  # (level, id, file, example)
    grad = []   # (file, n): wash gradients, added up at the end (v2.16)
    hues = Counter()
    hue_ex = {}
    labels_by_href = defaultdict(set)

    def add(level, fid, f, ex):
        finds.append((level, fid, os.path.basename(f), ex[:140]))

    for f in files:
        src = open(f, encoding='utf-8').read()
        low = src.lower()
        text = visible_text(src)
        tlow = text.lower()

        # color: saturated hues (single accent + semantic ones)
        for rgb in colors_in(src):
            h, l, s = hue_of(rgb)
            if s > 0.35 and 0.18 < l < 0.82:
                b = int(h // 20) * 20
                hues[b] += 1
                hue_ex.setdefault(b, '#%02x%02x%02x' % tuple(int(c * 255) for c in rgb))
                if 235 <= h <= 295 and s > 0.3:
                    add('WARN', 'violet', f, hue_ex[b] + ' (indigo, violet or lavender only with a brand reason)')

        # gradients, glass
        # only a "wash" gradient counts: repeating-* and hard stops (rulers, lines, masks) are drawing
        ng = 0
        for m in re.finditer(r'(?<!repeating-)(linear|radial|conic)-gradient\(([^;"]{0,200})', low):
            stops = re.findall(r'(\d+(?:\.\d+)?%)', m.group(2))
            cols = re.findall(r'#[0-9a-f]{3,8}\b|rgba?\([^)]*\)|transparent', m.group(2))
            if len(stops) != len(set(stops)) or len(set(cols)) <= 1:
                continue  # hard stop or flat color
            # fade (scroll edge, reading shadow over a photo): a single tone varying only in opacity is not a color wash
            rgbs = {tuple(re.findall(r'\d+', c)[:3]) for c in cols if c.startswith('rgb')}
            if rgbs and len(rgbs) == 1 and all(c.startswith('rgb') or c == 'transparent' for c in cols):
                continue
            ng += 1
        if ng and os.path.basename(f) not in a.allow_gradient:
            grad.append((f, ng))
        # glass: required on floating chrome, forbidden on content (base-style.md §3)
        for m in re.finditer(r'class="([^"]*\b(card|row|item|cell|tile)[^"]*)"[^>]*style="[^"]*backdrop-filter', low):
            add('WARN', 'glass-on-content', f, f'backdrop-filter on .{m.group(2)}: glass only on floating chrome')
        if re.search(r'<nav\b', low) and 'backdrop-filter' not in low:
            add('WARN', 'chrome-without-glass', f, 'screen with navigation and no glass: tab bar, top bar and sheets carry glass in the base style')
        # handwritten or script fonts: forbidden (hard to read)
        for fam in ('caveat', 'kalam', 'pacifico', 'dancing script', 'dancing+script', 'indie flower', 'indie+flower',
                    'permanent marker', 'permanent+marker', 'shadows into light', 'shadows+into+light', 'gloria hallelujah',
                    'patrick hand', 'patrick+hand', 'great vibes', 'great+vibes', 'homemade apple', 'reenie beanie'):
            if fam in low:
                add('FAIL', 'handwritten-font', f, f'{fam}: forbidden in the base style (illegible); use the sans or the display serif')
                break

        # radii off the scale
        if radii:
            for m in re.finditer(r'border-radius\s*:\s*([0-9.]+)px', low):
                v = float(m.group(1))
                if v not in radii and v < 999:
                    add('FAIL', 'radius-off-scale', f, f'{v:g}px (scale: {a.radii})')

        # emoji in navigation, buttons and titles
        for tag in ('button', 'a', 'nav', 'h1', 'h2', 'h3', 'h4', 'label'):
            for m in re.finditer(rf'<{tag}\b[^>]*>(.*?)</{tag}>', src, flags=re.S | re.I):
                inner = re.sub(r'<[^>]+>', '', strip_code(m.group(1)))
                if EMOJI.search(inner):
                    add('FAIL', 'emoji-as-icon', f, f'<{tag}> {inner.strip()}')

        # different labels for the same destination
        for m in re.finditer(r'<a\b[^>]*href="([^"#][^"]*)"[^>]*>(.*?)</a>', src, flags=re.S | re.I):
            lbl = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', strip_code(m.group(2)))).strip()
            if lbl and len(lbl) < 40 and not re.fullmatch(r'(EN|PT|DE)', lbl):
                labels_by_href[m.group(1)].add(lbl)

        # typography (Vercel)
        for m in re.finditer(r'\w\.\.\.(?!\w)', text):
            add('FAIL', 'ellipsis', f, text[max(0, m.start() - 30):m.end() + 5] + '  → use …')
        sq = re.findall(r'(?<![=\w])"[^"<>{}]{3,60}"', text)
        if sq:
            add('WARN', 'straight-quotes', f, sq[0] + '  → “ ” (EN/PT) or „ “ (DE)')
        if re.search(r'<(table|th)\b', low) and 'tabular-nums' not in low:
            add('WARN', 'tabular-nums', f, 'table without font-variant-numeric: tabular-nums')

        # focus, animation, images, forms (Vercel)
        if re.search(r'transition\s*:\s*all\b', low):
            add('FAIL', 'transition-all', f, 'transition: all → list the properties')
        if re.search(r'outline\s*:\s*(none|0)\b', low) and 'focus-visible' not in low:
            add('FAIL', 'focus-removed', f, 'outline removed without a :focus-visible replacement')
        if 'user-scalable=no' in low or 'maximum-scale=1' in low:
            add('FAIL', 'zoom-blocked', f, 'the viewport blocks zoom')
        for m in re.finditer(r'<img\b[^>]*>', src, flags=re.I):
            t = m.group(0).lower()
            if 'alt=' not in t:
                add('FAIL', 'img-without-alt', f, m.group(0))
            if not ('width=' in t or 'width:' in t) or not ('height=' in t or 'height:' in t or 'aspect-ratio' in t):
                add('WARN', 'img-without-size', f, m.group(0))
        for m in re.finditer(r'<button\b([^>]*)>(.*?)</button>', src, flags=re.S | re.I):
            attrs, inner = m.group(1).lower(), m.group(2)
            if not re.sub(r'<[^>]+>|\s|\{\{[^}]*\}\}', '', strip_code(inner)) and '{{' not in inner \
                    and 'aria-label' not in attrs and 'title=' not in attrs:
                add('FAIL', 'icon-button-without-name', f, '<button' + m.group(1)[:80] + '>')
        for m in re.finditer(r'<input\b([^>]*)>', src, flags=re.I):
            attrs = m.group(1).lower()
            if 'type="hidden"' in attrs:
                continue
            idm = re.search(r'\bid="([^"]+)"', attrs)
            has_label = 'aria-label' in attrs or (idm and f'for="{idm.group(1)}"' in low)
            if not has_label:
                # label wrapping the input
                before = low[:m.start()]
                if before.rfind('<label') <= before.rfind('</label>'):
                    add('FAIL', 'field-without-label', f, '<input' + m.group(1)[:80] + '>')
        for m in re.finditer(r'<(div|span|li)\b[^>]*\bonclick=', low):
            add('FAIL', 'click-on-div', f, f'<{m.group(1)} onclick>: use <button> or <a>')
        if 'intersectionobserver' in low:
            add('WARN', 'fade-on-scroll', f, 'IntersectionObserver: no cards appearing on scroll')
        if re.search(r'<h[12]\b', low) and 'text-wrap' not in low and 'balance' not in low:
            add('WARN', 'title-without-balance', f, 'h1/h2 without text-wrap: balance')

        # Impeccable (pbakaus/impeccable, Apache-2.0): tics of generated UI
        if re.search(r'(-webkit-)?background-clip\s*:\s*text', low):
            add('FAIL', 'gradient-text', f, 'background-clip: text: emphasis comes from weight or size, not from a gradient')
        for m in re.finditer(r'box-shadow\s*:\s*(-?\d+)px\s+(-?\d+)px\s+0(px)?\s', low):
            if max(abs(int(m.group(1))), abs(int(m.group(2)))) >= 4:
                add('FAIL', 'hard-shadow', f, m.group(0) + ' (offset shadow with no blur: neo-brutalist costume)')
        for m in re.finditer(r'border-(left|right)\s*:\s*([3-9])px\s+solid', low):
            add('WARN', 'side-stripe', f, m.group(0) + ': a bar on one side of the card; use a full border, ink or an icon')
        for m in re.finditer(r'cubic-bezier\(\s*[0-9.]+\s*,\s*(-?[0-9.]+)\s*,\s*[0-9.]+\s*,\s*(-?[0-9.]+)\s*\)', low):
            if float(m.group(1)) > 1 or float(m.group(2)) > 1:
                add('WARN', 'spring-overshoot', f, m.group(0) + ': overshoot only in celebration, never in a routine action')
        # Frontier Design Benchmark (Contra Labs, 2026): the signs designers noticed most on AI pages
        base = os.path.basename(f)
        for m in re.finditer(r'<(span|p|div|small|strong|b|label)\b([^>]*)>\s*([^<]{1,40}?)\s*</\1>\s*(<[^h/][^>]*>\s*){0,2}<h[1-3]\b', src, flags=re.I):
            at = m.group(2).lower()
            if re.search(r'text-transform\s*:\s*uppercase|letter-spacing\s*:\s*\.?[0-9.]+(em|px)', at) or \
                    re.search(r'class="[^"]*\b(eyebrow|kicker|overline|pretitle|tagline)\b', at):
                add('FAIL', 'eyebrow', f, f'small label above the title: “{m.group(3).strip()}” (93% of the AI pages, 11% of the human ones)')
                break
        for m in re.finditer(r'<(h[1-3])\b[^>]*>(.*?)</\1>', src, flags=re.S | re.I):
            if re.search(r'<(em|i)\b|font-style\s*:\s*italic', m.group(2), flags=re.I):
                add('FAIL', 'italic-in-title', f, re.sub(r'<[^>]+>', '', m.group(2)).strip()[:60] + ' (a word in italics in the title)')
        if re.match(r'(Main|Pitch|L-|Landing|D-Landing|M-Landing)', base):
            nums = re.findall(r'<h[1-4]\b[^>]*>\s*(?:<[^>]+>\s*)*(0?\d{1,2})\s*[·.:\-—|/]\s', src, flags=re.I)
            if len(nums) >= 2:
                add('WARN', 'numbered-section', f, f'{len(nums)} numbered titles (01 · …) on a landing or pitch: the slide number in the footer is enough')
        for tag in ('a', 'button'):
            for m in re.finditer(rf'<{tag}\b[^>]*>(.*?)</{tag}>', src, flags=re.S | re.I):
                inner = re.sub(r'<[^>]+>', '', strip_code(m.group(1))).strip()
                if re.search(r'(→|↗|⟶|->|&rarr;)\s*$', inner):
                    add('FAIL', 'arrow-in-link', f, f'<{tag}> {inner[:50]} (arrow at the end of the label: an AI tic; the label is enough)')

        # only the CSS (<style> blocks) and rule by rule: scanning the whole HTML with an open selector cost seconds per
        # artboard on a long table (v2.17)
        css = ' '.join(re.findall(r'<style\b[^>]*>(.*?)</style>', low, flags=re.S))
        if 'hyphens' in css:
            for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', css):
                sel = m.group(1)
                if re.search(r'hyphens\s*:\s*auto', m.group(2)) and re.search(r'(^|[\s,>+~])h[1-3]\b|\.(t1|title|tit|titulo|headline|hero)\b|\.[\w-]*(title|titulo)\b', sel):
                    add('WARN', 'hyphen-in-title', f, sel.strip()[-60:] + ' { hyphens: auto }: the title breaks with a hyphen ("1st fl-oor"); use text-wrap: balance and &shy; only where needed')
                    break
        if base_cls:
            own = ' '.join(re.findall(r'<style\b[^>]*>(.*?)</style>', src, flags=re.S)).replace(base_css, ' ')
            own = re.sub(r'/\*.*?\*/', ' ', own, flags=re.S)
            rep = sorted({c for sel in re.findall(r'([^{}]+)\{', own) for c in re.findall(r'\.([A-Za-z_][\w-]*)', sel) if c in base_cls})
            if rep:
                add('WARN', 'class-collides-with-kit', f, '.' + ', .'.join(rep[:6]) + ': a name of the base kit reused in the CSS of the artboard; if it is not an override on purpose, give the class the prefix of the canvas')

        nd = len(re.findall(r'\w\s?—\s?\w', text))  # only a dash between words (the lone "—" of an empty value does not count)
        if nd > 2:
            add('WARN', 'too-many-dashes', f, f'{nd} dashes: rewrite with a full stop, a comma or a colon')
        for p in (r'\bnot just [^.]{2,40}, ', r'\bnão é só [^.]{2,40}, é\b', r'\bnicht nur [^.]{2,40}, sondern\b'):
            m = re.search(p, tlow)
            if m:
                add('WARN', 'forced-contrast', f, text[max(0, m.start() - 5):m.end() + 25] + ' (slogan "not X, Y")')
        if nested_cards(src):
            add('WARN', 'card-inside-card', f, 'card inside a card: group by spacing or a divider')

        # copy
        for w in SLOP_EN + SLOP_PT + SLOP_DE:
            if re.search(r'(?<![\w-])' + re.escape(w), tlow):
                i = tlow.find(w)
                add('FAIL', 'slop-word', f, f'“{w}” in: …{text[max(0, i - 30):i + 40]}…')
        for p in STOCK:
            m = re.search(p, tlow)
            if m:
                add('FAIL', 'stock-phrase', f, text[max(0, m.start() - 10):m.end() + 20])
        for p in RESIDUE:
            m = re.search(p, tlow)
            if m:
                add('FAIL', 'residue', f, text[max(0, m.start() - 10):m.end() + 20])

    # aggregates
    sat = [(b, n) for b, n in hues.most_common() if n >= 3]
    if len(sat) > a.max_hues:
        finds.append(('FAIL', 'too-many-hues', '(all)',
                      'saturated hues: ' + ', '.join(f'{b}°×{n} {hue_ex[b]}' for b, n in sat)))
    for href, lbls in labels_by_href.items():
        if len(lbls) > 2:
            finds.append(('INFO', 'different-labels', '(all)', f'{href}: ' + ' | '.join(sorted(lbls))[:120]))

    # the same gradient on more than half of the artboards comes from the kit: a single warning, to solve at the source
    # (real case: 417 of 422 artboards with the same WARN, which stopped informing)
    if grad and len(grad) > max(3, len(files) // 2):
        add('WARN', 'gradient-in-kit', os.path.basename(grad[0][0]),
            f'wash gradient on {len(grad)} of {len(files)} artboards: it comes from the common CSS; remove it at the source or write the brand reason once in design_brief')
    else:
        for gf, ng in grad:
            add('WARN', 'gradient', gf, f'{ng} wash gradient(s): keep them only with a brand reason written in design_brief')
    # report
    by = Counter((l, i) for l, i, _, _ in finds)
    print(f'slop_check · {len(files)} artboards')
    print('counts: ' + ', '.join(f'{b}°×{n}' for b, n in sat) + f'  (max. {a.max_hues} hues)')
    for (lvl, fid), n in sorted(by.items(), key=lambda x: (x[0][0] != 'FAIL', -x[1])):
        ex = [x for x in finds if x[0] == lvl and x[1] == fid][:3]
        print(f'{lvl:4} {fid:26} {n:4}  ' + ' ; '.join(f'{e[2]}: {e[3]}' for e in ex))
    nf = sum(n for (l, _), n in by.items() if l == 'FAIL')
    print(f'\n{nf} FAIL, {sum(n for (l, _), n in by.items() if l == "WARN")} WARN '
          '(INFO = check by hand: one label per action, nav aside)')
    if a.json:
        json.dump([dict(level=l, id=i, file=f, example=e) for l, i, f, e in finds],
                  open(a.json, 'w'), ensure_ascii=False, indent=1)
    sys.exit(1 if nf else 0)


if __name__ == '__main__':
    main()
