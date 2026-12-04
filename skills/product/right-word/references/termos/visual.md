# Consistência visual

Nada parece por acaso.

### Concentric radius

*Raio de dentro = raio de fora − espaçamento.*

**Meaning.** Nested rounded corners look right only when inner radius equals outer radius minus the padding between them.

**Ask.** Do nested rounded corners follow inner = outer − padding?

**You've met it.** O ícone de app dentro do card da App Store: as curvas acompanham uma à outra.

**Dumb prompt.** “The card corners look weird.”

**Smart prompt.** “Make nested radii concentric: inner = outer − padding (card 20, padding 8 → inner 12); never the same radius inside and out.”

**Verify.** Script over the tokens: every nested pair satisfies inner = outer − gap ± 1.

**Adjacent.** Design tokens, optical alignment.

**Source.** @chenchengpro (57 words).

### Tabular numerals

*Números com largura fixa para não dançar.*

**Meaning.** Digits that all share one width (font-variant-numeric: tabular-nums), so changing numbers don't shift and columns align.

**Ask.** Do changing or aligned numbers shift width as they update?

**You've met it.** Um cronômetro em que os dígitos não pulam a cada segundo.

**Dumb prompt.** “The price jitters when it updates.”

**Smart prompt.** “Use tabular numerals on every changing or aligned number (prices, timers, tables, counters) and right-align numeric columns.”

**Verify.** shift_check on a counter tick reports no movement; columns align at the decimal.

**Adjacent.** Layout shift, visual hierarchy.

**Source.** @chenchengpro (57 words).

### Design tokens

*Decisões visuais com nome, usadas no lugar de valores soltos.*

**Meaning.** Named design decisions (color.surface.raised, space.3, radius.card) used everywhere instead of raw values, so the system changes in one place.

**Ask.** Are there raw colours, spacings or radii outside the token file?

**You've met it.** Trocar o tema escuro de um app inteiro mudando um arquivo.

**Dumb prompt.** “Make the styles consistent.”

**Smart prompt.** “Replace raw values with design tokens: no hex, px spacing or radius literals outside tokens.css; components read semantic tokens, not palette tokens.”

**Verify.** Grep the components for #hex and bare px: zero hits outside the token file.

**Adjacent.** Single source of truth, concentric radius.

**Source.** @chenchengpro (57 words).

### Optical alignment

*Alinhar pelo olho, não pela caixa.*

**Meaning.** Adjusting position so shapes look aligned even when their bounding boxes are not (a play triangle nudged right, a round icon slightly larger).

**Ask.** Does any icon or glyph look off-centre even though its box is centred?

**You've met it.** O ▶ do player levemente deslocado para a direita parece centralizado.

**Dumb prompt.** “The icon looks off-center.”

**Smart prompt.** “Optically align icons in buttons: nudge asymmetric glyphs by their visual centroid (play +1.5 px right) and scale circles ~6% larger than squares.”

**Verify.** Overlay screenshots at 400%: perceived centers line up.

**Adjacent.** Concentric radius, visual hierarchy.

**Source.** @chenchengpro (57 words).

### Information density

*Quanto cabe por tela sem cansar.*

**Meaning.** How much useful information a surface shows per unit of space; tools want more, first-run wants less.

**Ask.** Does this surface show the right amount for its user: an operator or a first-timer?

**You've met it.** Um terminal de trading denso versus a tela de boas-vindas com uma frase.

**Dumb prompt.** “The dashboard feels empty / cluttered.”

**Smart prompt.** “Set information density per surface: the operator table shows 20 rows at 36 px with inline actions; onboarding shows one decision per screen.”

**Verify.** Count rows above the fold at 1440×900 and decisions per onboarding screen against the target.

**Adjacent.** Progressive disclosure, cognitive load.

**Source.** @chenchengpro (57 words).

### Stable identity

*Cada coisa tem a mesma cara em todo lugar.*

**Meaning.** An object keeps the same name, icon, color and position everywhere it appears, so people recognize it instead of re-reading it.

**Ask.** Does this entity keep one name, icon, colour and place on every screen?

**You've met it.** O projeto sempre com a mesma cor e emoji, na barra lateral, nas notificações e na busca.

**Dumb prompt.** “Users get confused between screens.”

**Smart prompt.** “Give each entity a stable identity: one name, one icon, one color token, reused in lists, detail, search and notifications; never rename between screens.”

**Verify.** Table of entities × surfaces: every cell uses the same name and icon.

**Adjacent.** Spatial consistency, Jakob's law.

**Source.** @chenchengpro (57 words).

### Visual hierarchy

*O olho sabe o que ler primeiro.*

**Meaning.** Order of attention created by size, weight, color and space, so the most important thing is seen first.

**Ask.** What is seen first on this screen, and is it the most important thing?

**You've met it.** Num recibo, o total é a primeira coisa que você vê.

**Dumb prompt.** “Make it pop.”

**Smart prompt.** “Establish visual hierarchy: one primary per screen (the total, 32/600), secondary at 15/500, metadata at 13/400 muted; only one filled button.”

**Verify.** Squint test / blur screenshot: the primary element is still the first thing seen.

**Adjacent.** Information density, tabular numerals.

**Source.** @chenchengpro (57 words), @vineerpasam (ugly UIs cards).

### Whitespace

*O espaço vazio é parte do design, não sobra.*

**Meaning.** The empty space around and between elements; it groups, separates and gives the eye a place to rest, so content reads as calm and deliberate.

**Ask.** Is any space filled just because it was empty, and do sections have room to breathe?

**You've met it.** Sites de marcas premium parecem meio vazios de propósito.

**Dumb prompt.** “Make it look modern.”

**Smart prompt.** “Double the whitespace between sections (64 → 128 px on desktop), keep 24–32 px inside cards, and let one element per section breathe; never fill a gap just because it is there.”

**Verify.** Screenshot at 1440 and 390: section gaps are at least 2× the gaps inside cards, and no card touches another or the viewport edge.

**Adjacent.** 8-point grid, Visual hierarchy, Information density.

**Source.** @vineerpasam (ugly UIs cards).

### 8-point grid

*Todo espaçamento é múltiplo de 8 (ou de 4 nos detalhes).*

**Meaning.** Every margin, padding, gap and size is a multiple of 8 px (4 px for fine adjustments), so spacing decisions repeat and things line up.

**Ask.** Are there spacing values that are not on the scale (13, 17, 22 px)?

**You've met it.** A maioria dos apps bem acabados espaça tudo em degraus de 8.

**Dumb prompt.** “Fix the spacing.”

**Smart prompt.** “Use an 8-point grid: every margin, padding and gap comes from the spacing tokens 4, 8, 16, 24, 32, 48, 64; no 13, 17 or 22 px anywhere.”

**Verify.** Audit computed spacing on the main screens: at least 90 % of values are multiples of 4, and none are outside the token list.

**Adjacent.** Design tokens, Whitespace, Concentric radius.

**Source.** @vineerpasam (ugly UIs cards).

### Type scale

*Poucos tamanhos de fonte, com uma razão fixa entre eles.*

**Meaning.** A fixed set of font sizes, each a set ratio (e.g. 1.25) above the last, used everywhere instead of inventing a size when one is needed.

**Ask.** How many font sizes does this screen use, and do they come from one scale?

**You've met it.** Boa documentação e bons blogs usam só um punhado de tamanhos.

**Dumb prompt.** “Make the text look better.”

**Smart prompt.** “Use a type scale with a 1.25 ratio and at most 5 sizes (e.g. 14, 16, 20, 25, 31); emphasis comes from weight and colour, never from a new size.”

**Verify.** Count distinct computed font sizes per screen: 5 or fewer, all from the scale.

**Adjacent.** Visual hierarchy, Design tokens.

**Source.** @vineerpasam (ugly UIs cards).
