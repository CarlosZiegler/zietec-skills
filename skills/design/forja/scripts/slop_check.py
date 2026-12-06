#!/usr/bin/env python3
"""Forja · passe anti-slop: contagens objetivas sobre os artboards (.dc.html).

Uso (rode sempre o da skill; uma cópia em build/ envelhece e volta a dar os avisos que a skill já juntou):
  python3 scripts/slop_check.py <pasta project/> [--radii 4,8,12,16,999] [--max-hues 3]
                        [--allow-gradient arquivo.dc.html ...] [--only M-,D-] [--json saida.json]
                        [--base-css build/kit_base.css]

Sai com código 1 se houver FAIL. Cada achado traz id, arquivo e exemplo, para corrigir
pela regra e não "deixar mais bonito".

--base-css: o CSS-base do kit do produto, o que entra igual em toda prancha. Com ele, o CSS próprio de cada prancha
é o que sobra, e uma classe do kit que reaparece num seletor desse resto vira WARN classe-colide-com-o-kit: nome curto
da tela (.sub, .ph, .bar) igual ao de uma peça do kit herda o estilo dela sem ninguém pedir. Classe de tela leva o
prefixo do canvas.

Origem das regras (adaptadas, não copiadas):
- contagens rápidas e contrato de design: uizze anti-ui-slop (Apache-2.0) e o guia AI UI Slop;
- palavras e frases de slop em inglês: taste-skill copy-lint (MIT, © 2026 Leonxlnx);
- tipografia, foco, formulários, imagens e animação: Vercel Web Interface Guidelines (MIT);
- listas PT e DE: Forja.
"""
import argparse, colorsys, glob, html, json, os, re, sys
from collections import Counter, defaultdict

# ---------- listas de copy ----------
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
    """True se um elemento de classe card/s-card estiver DENTRO de outro (pilha real de tags, não regex)."""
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
    ap.add_argument('--radii', default='', help='escala de raios em px, ex.: 4,8,12,16,999')
    ap.add_argument('--max-hues', type=int, default=4, help='matizes saturados aceitos: acento + 1 apoio de marca + erro + ok')
    ap.add_argument('--allow-gradient', nargs='*', default=[])
    ap.add_argument('--only', default='', help='prefixos de arquivo separados por vírgula (ex.: M-,D-,Main)')
    ap.add_argument('--json', default='')
    ap.add_argument('--base-css', default='', help='arquivo com o CSS-base do kit: avisa quando o CSS da prancha reusa um nome de classe dele')
    a = ap.parse_args()
    base_css = open(a.base_css, encoding='utf-8').read().strip() if a.base_css else ''
    base_cls = set(re.findall(r'\.([A-Za-z_][\w-]*)(?=[^{}]*\{)', re.sub(r'/\*.*?\*/', ' ', base_css, flags=re.S)))

    files = sorted(glob.glob(os.path.join(a.project, '*.dc.html')))
    if a.only:
        pre = tuple(p.strip() for p in a.only.split(',') if p.strip())
        files = [f for f in files if os.path.basename(f).startswith(pre)]
    radii = {float(x) for x in a.radii.split(',') if x.strip()}

    finds = []  # (nivel, id, arquivo, exemplo)
    grad = []   # (arquivo, n): gradientes de lavagem, somados no fim (v2.16)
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

        # cor: matizes saturados (acento único + semânticos)
        for rgb in colors_in(src):
            h, l, s = hue_of(rgb)
            if s > 0.35 and 0.18 < l < 0.82:
                b = int(h // 20) * 20
                hues[b] += 1
                hue_ex.setdefault(b, '#%02x%02x%02x' % tuple(int(c * 255) for c in rgb))
                if 235 <= h <= 295 and s > 0.3:
                    add('WARN', 'cor-violeta', f, hue_ex[b] + ' (índigo, violeta ou lavanda só com motivo de marca)')

        # gradientes, vidro
        # só gradiente "de lavagem" conta: repeating-* e paradas duras (réguas, pautas, máscaras) são desenho
        ng = 0
        for m in re.finditer(r'(?<!repeating-)(linear|radial|conic)-gradient\(([^;"]{0,200})', low):
            stops = re.findall(r'(\d+(?:\.\d+)?%)', m.group(2))
            cols = re.findall(r'#[0-9a-f]{3,8}\b|rgba?\([^)]*\)|transparent', m.group(2))
            if len(stops) != len(set(stops)) or len(set(cols)) <= 1:
                continue  # parada dura ou cor chapada
            # esmaecido (scroll edge, sombra de leitura sobre foto): um tom só variando a opacidade não é lavagem de cor
            rgbs = {tuple(re.findall(r'\d+', c)[:3]) for c in cols if c.startswith('rgb')}
            if rgbs and len(rgbs) == 1 and all(c.startswith('rgb') or c == 'transparent' for c in cols):
                continue
            ng += 1
        if ng and os.path.basename(f) not in a.allow_gradient:
            grad.append((f, ng))
        # vidro: obrigatório no cromo flutuante, proibido em conteúdo (estilo-base.md §3)
        for m in re.finditer(r'class="([^"]*\b(card|row|item|cell|tile)[^"]*)"[^>]*style="[^"]*backdrop-filter', low):
            add('WARN', 'vidro-no-conteudo', f, f'backdrop-filter em .{m.group(2)}: vidro só no cromo flutuante')
        if re.search(r'<nav\b', low) and 'backdrop-filter' not in low:
            add('WARN', 'cromo-sem-vidro', f, 'tela com navegação e nenhum vidro: tab bar, topo e sheets levam vidro na base')
        # fontes manuscritas ou script: proibidas (ruins de ler)
        for fam in ('caveat', 'kalam', 'pacifico', 'dancing script', 'dancing+script', 'indie flower', 'indie+flower',
                    'permanent marker', 'permanent+marker', 'shadows into light', 'shadows+into+light', 'gloria hallelujah',
                    'patrick hand', 'patrick+hand', 'great vibes', 'great+vibes', 'homemade apple', 'reenie beanie'):
            if fam in low:
                add('FAIL', 'fonte-manuscrita', f, f'{fam}: proibida na base (ilegível); use a sans ou a serifa de display')
                break

        # raios fora da escala
        if radii:
            for m in re.finditer(r'border-radius\s*:\s*([0-9.]+)px', low):
                v = float(m.group(1))
                if v not in radii and v < 999:
                    add('FAIL', 'raio-fora-da-escala', f, f'{v:g}px (escala: {a.radii})')

        # emoji em navegação, botões e títulos
        for tag in ('button', 'a', 'nav', 'h1', 'h2', 'h3', 'h4', 'label'):
            for m in re.finditer(rf'<{tag}\b[^>]*>(.*?)</{tag}>', src, flags=re.S | re.I):
                inner = re.sub(r'<[^>]+>', '', strip_code(m.group(1)))
                if EMOJI.search(inner):
                    add('FAIL', 'emoji-como-icone', f, f'<{tag}> {inner.strip()}')

        # rótulos diferentes para o mesmo destino
        for m in re.finditer(r'<a\b[^>]*href="([^"#][^"]*)"[^>]*>(.*?)</a>', src, flags=re.S | re.I):
            lbl = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', strip_code(m.group(2)))).strip()
            if lbl and len(lbl) < 40 and not re.fullmatch(r'(EN|PT|DE)', lbl):
                labels_by_href[m.group(1)].add(lbl)

        # tipografia (Vercel)
        for m in re.finditer(r'\w\.\.\.(?!\w)', text):
            add('FAIL', 'reticencias', f, text[max(0, m.start() - 30):m.end() + 5] + '  → use …')
        sq = re.findall(r'(?<![=\w])"[^"<>{}]{3,60}"', text)
        if sq:
            add('WARN', 'aspas-retas', f, sq[0] + '  → “ ” (PT/EN) ou „ “ (DE)')
        if re.search(r'<(table|th)\b', low) and 'tabular-nums' not in low:
            add('WARN', 'tabular-nums', f, 'tabela sem font-variant-numeric: tabular-nums')

        # foco, animação, imagens, formulários (Vercel)
        if re.search(r'transition\s*:\s*all\b', low):
            add('FAIL', 'transition-all', f, 'transition: all → liste as propriedades')
        if re.search(r'outline\s*:\s*(none|0)\b', low) and 'focus-visible' not in low:
            add('FAIL', 'foco-removido', f, 'outline removido sem :focus-visible substituto')
        if 'user-scalable=no' in low or 'maximum-scale=1' in low:
            add('FAIL', 'zoom-bloqueado', f, 'viewport bloqueia zoom')
        for m in re.finditer(r'<img\b[^>]*>', src, flags=re.I):
            t = m.group(0).lower()
            if 'alt=' not in t:
                add('FAIL', 'img-sem-alt', f, m.group(0))
            if not ('width=' in t or 'width:' in t) or not ('height=' in t or 'height:' in t or 'aspect-ratio' in t):
                add('WARN', 'img-sem-dimensao', f, m.group(0))
        for m in re.finditer(r'<button\b([^>]*)>(.*?)</button>', src, flags=re.S | re.I):
            attrs, inner = m.group(1).lower(), m.group(2)
            if not re.sub(r'<[^>]+>|\s|\{\{[^}]*\}\}', '', strip_code(inner)) and '{{' not in inner \
                    and 'aria-label' not in attrs and 'title=' not in attrs:
                add('FAIL', 'botao-icone-sem-nome', f, '<button' + m.group(1)[:80] + '>')
        for m in re.finditer(r'<input\b([^>]*)>', src, flags=re.I):
            attrs = m.group(1).lower()
            if 'type="hidden"' in attrs:
                continue
            idm = re.search(r'\bid="([^"]+)"', attrs)
            has_label = 'aria-label' in attrs or (idm and f'for="{idm.group(1)}"' in low)
            if not has_label:
                # rótulo envolvendo o input
                before = low[:m.start()]
                if before.rfind('<label') <= before.rfind('</label>'):
                    add('FAIL', 'campo-sem-rotulo', f, '<input' + m.group(1)[:80] + '>')
        for m in re.finditer(r'<(div|span|li)\b[^>]*\bonclick=', low):
            add('FAIL', 'clique-em-div', f, f'<{m.group(1)} onclick>: use <button> ou <a>')
        if 'intersectionobserver' in low:
            add('WARN', 'fade-no-scroll', f, 'IntersectionObserver: nada de cartão aparecendo ao rolar')
        if re.search(r'<h[12]\b', low) and 'text-wrap' not in low and 'balance' not in low:
            add('WARN', 'titulo-sem-balance', f, 'h1/h2 sem text-wrap: balance')

        # Impeccable (pbakaus/impeccable, Apache-2.0): tiques de UI gerada
        if re.search(r'(-webkit-)?background-clip\s*:\s*text', low):
            add('FAIL', 'texto-gradiente', f, 'background-clip: text: ênfase vem de peso ou tamanho, não de gradiente')
        for m in re.finditer(r'box-shadow\s*:\s*(-?\d+)px\s+(-?\d+)px\s+0(px)?\s', low):
            if max(abs(int(m.group(1))), abs(int(m.group(2)))) >= 4:
                add('FAIL', 'sombra-dura', f, m.group(0) + ' (sombra sem desfoque deslocada: fantasia neobrutalista)')
        for m in re.finditer(r'border-(left|right)\s*:\s*([3-9])px\s+solid', low):
            add('WARN', 'faixa-lateral', f, m.group(0) + ': barra num lado do cartão; use borda inteira, tinta ou ícone')
        for m in re.finditer(r'cubic-bezier\(\s*[0-9.]+\s*,\s*(-?[0-9.]+)\s*,\s*[0-9.]+\s*,\s*(-?[0-9.]+)\s*\)', low):
            if float(m.group(1)) > 1 or float(m.group(2)) > 1:
                add('WARN', 'mola-overshoot', f, m.group(0) + ': overshoot só em celebração, nunca em ação de rotina')
        # Frontier Design Benchmark (Contra Labs, 2026): os sinais que os designers mais notaram em páginas de IA
        base = os.path.basename(f)
        for m in re.finditer(r'<(span|p|div|small|strong|b|label)\b([^>]*)>\s*([^<]{1,40}?)\s*</\1>\s*(<[^h/][^>]*>\s*){0,2}<h[1-3]\b', src, flags=re.I):
            at = m.group(2).lower()
            if re.search(r'text-transform\s*:\s*uppercase|letter-spacing\s*:\s*\.?[0-9.]+(em|px)', at) or \
                    re.search(r'class="[^"]*\b(eyebrow|kicker|overline|pretitle|tagline)\b', at):
                add('FAIL', 'eyebrow', f, f'rótulo pequeno acima do título: “{m.group(3).strip()}” (93% das páginas de IA, 11% das humanas)')
                break
        for m in re.finditer(r'<(h[1-3])\b[^>]*>(.*?)</\1>', src, flags=re.S | re.I):
            if re.search(r'<(em|i)\b|font-style\s*:\s*italic', m.group(2), flags=re.I):
                add('FAIL', 'italico-no-titulo', f, re.sub(r'<[^>]+>', '', m.group(2)).strip()[:60] + ' (palavra em itálico no título)')
        if re.match(r'(Main|Pitch|L-|Landing|D-Landing|M-Landing)', base):
            nums = re.findall(r'<h[1-4]\b[^>]*>\s*(?:<[^>]+>\s*)*(0?\d{1,2})\s*[·.:\-—|/]\s', src, flags=re.I)
            if len(nums) >= 2:
                add('WARN', 'secao-numerada', f, f'{len(nums)} títulos numerados (01 · …) em landing ou pitch: o número do slide no rodapé basta')
        for tag in ('a', 'button'):
            for m in re.finditer(rf'<{tag}\b[^>]*>(.*?)</{tag}>', src, flags=re.S | re.I):
                inner = re.sub(r'<[^>]+>', '', strip_code(m.group(1))).strip()
                if re.search(r'(→|↗|⟶|->|&rarr;)\s*$', inner):
                    add('FAIL', 'seta-em-link', f, f'<{tag}> {inner[:50]} (seta no fim do rótulo: tique de IA; o rótulo basta)')

        # só o CSS (blocos <style>) e regra a regra: varrer o HTML inteiro com um seletor aberto custava segundos por prancha
        # numa tabela longa (v2.17)
        css = ' '.join(re.findall(r'<style\b[^>]*>(.*?)</style>', low, flags=re.S))
        if 'hyphens' in css:
            for m in re.finditer(r'([^{}]+)\{([^{}]*)\}', css):
                sel = m.group(1)
                if re.search(r'hyphens\s*:\s*auto', m.group(2)) and re.search(r'(^|[\s,>+~])h[1-3]\b|\.(t1|title|tit|titulo|headline|hero)\b|\.[\w-]*(title|titulo)\b', sel):
                    add('WARN', 'hifen-em-titulo', f, sel.strip()[-60:] + ' { hyphens: auto }: título quebra com hífen ("1º an-dar"); use text-wrap: balance e &shy; só onde precisar')
                    break
        if base_cls:
            proprio = ' '.join(re.findall(r'<style\b[^>]*>(.*?)</style>', src, flags=re.S)).replace(base_css, ' ')
            proprio = re.sub(r'/\*.*?\*/', ' ', proprio, flags=re.S)
            rep = sorted({c for sel in re.findall(r'([^{}]+)\{', proprio) for c in re.findall(r'\.([A-Za-z_][\w-]*)', sel) if c in base_cls})
            if rep:
                add('WARN', 'classe-colide-com-o-kit', f, '.' + ', .'.join(rep[:6]) + ': nome do kit-base reusado no CSS da prancha; se não é sobrescrita de propósito, dê à classe o prefixo do canvas')

        nd = len(re.findall(r'\w\s?—\s?\w', text))  # só travessão entre palavras (o "—" sozinho de valor vazio não conta)
        if nd > 2:
            add('WARN', 'travessao-demais', f, f'{nd} travessões: reescreva com ponto, vírgula ou dois-pontos')
        for p in (r'\bnot just [^.]{2,40}, ', r'\bnão é só [^.]{2,40}, é\b', r'\bnicht nur [^.]{2,40}, sondern\b'):
            m = re.search(p, tlow)
            if m:
                add('WARN', 'contraste-forcado', f, text[max(0, m.start() - 5):m.end() + 25] + ' (slogan "não X, Y")')
        if nested_cards(src):
            add('WARN', 'cartao-dentro-de-cartao', f, 'cartão dentro de cartão: agrupe por espaço ou divisória')

        # copy
        for w in SLOP_EN + SLOP_PT + SLOP_DE:
            if re.search(r'(?<![\w-])' + re.escape(w), tlow):
                i = tlow.find(w)
                add('FAIL', 'palavra-slop', f, f'“{w}” em: …{text[max(0, i - 30):i + 40]}…')
        for p in STOCK:
            m = re.search(p, tlow)
            if m:
                add('FAIL', 'frase-pronta', f, text[max(0, m.start() - 10):m.end() + 20])
        for p in RESIDUE:
            m = re.search(p, tlow)
            if m:
                add('FAIL', 'residuo', f, text[max(0, m.start() - 10):m.end() + 20])

    # agregados
    sat = [(b, n) for b, n in hues.most_common() if n >= 3]
    if len(sat) > a.max_hues:
        finds.append(('FAIL', 'matizes-demais', '(todos)',
                      'matizes saturados: ' + ', '.join(f'{b}°×{n} {hue_ex[b]}' for b, n in sat)))
    for href, lbls in labels_by_href.items():
        if len(lbls) > 2:
            finds.append(('INFO', 'rotulos-diferentes', '(todos)', f'{href}: ' + ' | '.join(sorted(lbls))[:120]))

    # o mesmo gradiente em mais da metade das pranchas vem do kit: um aviso só, para resolver na origem
    # (Salles Platform: 417 de 422 pranchas com o mesmo WARN, que deixou de informar)
    if grad and len(grad) > max(3, len(files) // 2):
        add('WARN', 'gradiente-no-kit', os.path.basename(grad[0][0]),
            f'gradiente de lavagem em {len(grad)} de {len(files)} pranchas: vem do CSS comum; tire na origem ou escreva o motivo de marca uma vez no design_brief')
    else:
        for gf, ng in grad:
            add('WARN', 'gradiente', gf, f'{ng} gradiente(s) de lavagem: mantenha só com motivo de marca escrito no design_brief')
    # relatório
    by = Counter((l, i) for l, i, _, _ in finds)
    print(f'slop_check · {len(files)} artboards')
    print('contagens: ' + ', '.join(f'{b}°×{n}' for b, n in sat) + f'  (máx. {a.max_hues} matizes)')
    for (lvl, fid), n in sorted(by.items(), key=lambda x: (x[0][0] != 'FAIL', -x[1])):
        ex = [x for x in finds if x[0] == lvl and x[1] == fid][:3]
        print(f'{lvl:4} {fid:22} {n:4}  ' + ' ; '.join(f'{e[2]}: {e[3]}' for e in ex))
    nf = sum(n for (l, _), n in by.items() if l == 'FAIL')
    print(f'\n{nf} FAIL, {sum(n for (l, _), n in by.items() if l == "WARN")} WARN '
          '(INFO = confira à mão: um rótulo por ação, nav à parte)')
    if a.json:
        json.dump([dict(nivel=l, id=i, arquivo=f, exemplo=e) for l, i, f, e in finds],
                  open(a.json, 'w'), ensure_ascii=False, indent=1)
    sys.exit(1 if nf else 0)


if __name__ == '__main__':
    main()
