# right-word

Engineering and product lenses applied on their own: the feature says what it involves (payment, offline, list, deletion…) and the skill applies the right decisions, each with the test that proves it. It also audits UI and performance and swaps vague requests for the right term.

It gathers four sources in one place:

- the 12 words of [@poteto](https://x.com/poteto/status/2128224903812006072);
- the list of 57 product words of [@chenchengpro](https://x.com/chenchengpro/status/2128692083011789077);
- the 12 dumb→smart engineering prompt cards of [@vineerpasam](https://x.com/vineerpasam/status/2128536866387636702);
- the [software-craft-glossary](https://github.com/Learnmore-smart/software-craft-glossary) (MIT), published as a skill by [@noah_z_zhang](https://x.com/noah_z_zhang/status/2128679297741095391).

See `references/sources.md` for the origin of each part.

```
python3 scripts/lenses.py -a feature.md                    # lenses of the feature: default decision + Verify
python3 scripts/lenses.py -a new.md --before old.md        # it changed: what comes in and what leaves
python3 scripts/lenses.py "checkout with pix" --format adr # also: plan, note, criteria, json
python3 scripts/audit.py http://localhost:3000 --mobile    # UI and performance with evidence
python3 scripts/search.py "do not let it charge twice"     # finds the term of a vague request
python3 scripts/install.py ~/code/product                  # takes the skill into the product repo
python3 scripts/generate.py --forja                        # regenerates refs, JSON and Forja's forja-extra.md
python3 tests/run.py                                       # tests
```

The skill is in English. The feature text and the search request can be in English, Portuguese or German: the trait keywords cover the three.

The single source is `scripts/terms.py`. The files in `references/terms/`, `references/lenses.md`, `references/sources.md`, `assets/terms.json` and Forja's `forja-extra.md` are generated from it.

Material to share (generated from the same source):

- `assets/page/template.html`: the explainer page (anatomy, modes, the terms and the glossary index). To generate it, replace `__DATA__` with `assets/terms.json`.
- `assets/deck/project/`: the 12-slide deck in the Claude Slides format (deck.json, deck.css and one HTML per slide).

## Renamed in v4

| Before | Now |
|---|---|
| `scripts/termos.py` | `scripts/terms.py` |
| `scripts/lentes.py` | `scripts/lenses.py` |
| `scripts/auditar.py` | `scripts/audit.py` |
| `scripts/buscar.py` | `scripts/search.py` |
| `scripts/instalar.py` | `scripts/install.py` |
| `scripts/gerar.py` | `scripts/generate.py` |
| `tests/rodar.py`, `bom.html`, `ruim.html` | `tests/run.py`, `good.html`, `bad.html` |
| `references/lentes.md`, `fontes.md`, `termos/`, `glossario/` | `references/lenses.md`, `sources.md`, `terms/`, `glossary/` |
| `assets/termos.json`, `assets/pagina/modelo.html` | `assets/terms.json`, `assets/page/template.html` |
| `--formato plano\|nota\|adr\|criterios` | `--format plan\|note\|adr\|criteria` |
| `--antes`, `--titulo`, `--tracos`, `--sem` | `--before`, `--title`, `--traits`, `--without` |
| `--busca` (audit) | `--search` |
| `LENTES.md` (product repo) | `LENSES.md` |
| trait ids `dinheiro`, `destrutiva`, `lista`… | `money`, `destructive`, `list`… (see `references/lenses.md`) |
| JSON keys `tracos`, `lentes`, `achados`, `medidas`, `termo` | `traits`, `lenses`, `findings`, `measures`, `term` |
