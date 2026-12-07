# ui-craft

An interface that looks like a well-designed product, not like AI. It has four parts:

- **66 visual rules**, each with a number and a check.
- **Token generator** from one color, with contrast checked in the light and dark themes.
- **Audit in the browser**, which points to the broken rule.
- **MIT catalog** of palettes, font pairs and UX rules.

```
python3 scripts/tokens.py --brand "#2563eb"                          # CSS with scales, themes, type, spacing, radius, shadows
python3 scripts/tokens.py --brand "#2563eb" --format designmd --name "App" > DESIGN.md
python3 scripts/tokens.py --brand "#2563eb" --format tailwind        # @theme of Tailwind v4
python3 scripts/tokens.py --brand "#2563eb" --html preview.html      # swatches + contrast table
python3 scripts/audit.py http://localhost:3000 --mobile --theme dark
python3 scripts/search.py palette "fintech"                          # also: font, ux, style, landing, chart, product, motion
python3 tests/run.py
```

`references/data/` and `references/web-guide/` are third-party material under the MIT license. The licenses stay next to the files.

`assets/page/template.html` is the page of the skill (before and after, live tokens, rules, symptoms). `python3 scripts/page.py <folder>` builds it from `references/rules.md`, `references/symptoms.md` and `assets/examples/bank.js`.

## Renamed in v4 (English)

| Before | Now |
|---|---|
| `scripts/auditar.py`, `scripts/buscar.py`, `tests/rodar.py` | `scripts/audit.py`, `scripts/search.py`, `tests/run.py` |
| `references/regras.md`, `sintomas.md`, `dados/`, `guia-web/` | `references/rules.md`, `symptoms.md`, `data/`, `web-guide/` |
| `assets/exemplos/banco.js`, `assets/pagina/modelo.html` | `assets/examples/bank.js`, `assets/page/template.html` |
| `bank.js` fields `a`, `d`, `mud`, `largo`; page placeholder `__BANCO__`; `feia.jpg`, `boa.jpg` | `before`, `after`, `change`, `wide`; `__BANK__`; `bad.jpg`, `good.jpg` |
| `--marca`, `--personalidade formal\|neutra\|amigavel`, `--cinza-matiz`, `--giro`, `--formato`, `--nome` | `--brand`, `--personality formal\|neutral\|friendly`, `--gray-hue`, `--hue-shift`, `--format`, `--name` |
| `--tema dark`, `--esperar` (audit) | `--theme dark`, `--wait` |
| search domains `paleta fonte estilo grafico produto` | `palette font style chart product` (`ux`, `landing`, `motion` unchanged) |
| CSS variables `--primaria-*`, `--cinza-*`, `--sucesso-*`, `--aviso-*`, `--erro-*`, `--espaco-n`, `--texto-n`, `--raio-*`, `--sombra-n`, `--fundo`, `--superficie`, `--borda`, `--texto`, `--acao`, `--foco`, `--marca-texto` | `--primary-*`, `--gray-*`, `--success-*`, `--warning-*`, `--danger-*`, `--space-n`, `--text-n`, `--radius-*`, `--shadow-n`, `--background`, `--surface`, `--border`, `--text`, `--action`, `--focus`, `--brand-text` |
| JSON keys `marca cor espaco tipo sombra raio tema(claro/escuro) checagens`; audit `nivel regra evidencia correcao medidas achados` | `brand color space type shadow radius theme(light/dark) checks`; audit `level rule evidence fix measures findings` |
