# Forja: migrating from v3 to v4

Forja v4.0.0 (2026-12-07) is v3.2.0 with **everything in English**: documentation, script messages and comments, file names, command-line flags, JSON keys, data attributes, gate rule ids and the workspace paths. Nothing changed in what the skill does or in the order it does it.

- **You can still talk to Forja in any language**, and the packages still come out in the languages you choose (EN · PT · DE by default). English is the language of the skill, not of the product.
- **v3 is not removed.** The branch `forja-v3` stays as it was, in Portuguese. A package that is in the middle of a build with v3 can finish with v3.
- **A v3 workspace does not open as is in v4.** The state files and the build files have new names and new keys (tables below). To continue a v3 product with v4, rename the files, the keys and the data attributes of the artboards by these tables, then run the gates: they say what is still missing.
- **Published packages are not affected**: what is on the canvas keeps working. The data attributes only matter when the artboards go through the v4 gates again.

The partner skills were renamed too: `produto` → `product`, `nome` → `naming`, `simplificar-design` → `simplify-design`; in `ui-craft` and `right-word` the scripts, flags and references are in English (their own READMEs list the changes). The full tables for those two are in the "Renamed in v4" section of [`ui-craft/README.md`](../../skills/design/ui-craft/README.md) and [`right-word/README.md`](../../skills/product/right-word/README.md).

## 1. Files of the skill

| v3 (Portuguese) | v4 (English) |
|---|---|
| `GUIA.md` | `GUIDE.md` |
| `guia.html` | `guide.html` |
| `scripts/coerencia_check.py` | `scripts/coherence_check.py` |
| `scripts/entrega_check.py` | `scripts/delivery_check.py` |
| `scripts/fontes_check.py` | `scripts/sources_check.py` |
| `scripts/gosto_check.py` | `scripts/taste_check.py` |
| `scripts/guia.py` | `scripts/guide.py` |
| `scripts/imagens_check.py` | `scripts/images_check.py` |
| `scripts/leis_check.py` | `scripts/laws_check.py` |
| `scripts/lote.py` | `scripts/batch.py` |
| `scripts/opcoes_molde.py` | `scripts/options_template.py` |
| `scripts/pecas_check.py` | `scripts/pieces_check.py` |
| `scripts/prototipo.py` | `scripts/prototype.py` |
| `scripts/seletor.py` | `scripts/picker.py` |
| `scripts/terceiros_check.py` | `scripts/third_party_check.py` |
| `scripts/traducao_check.py` | `scripts/translation_check.py` |
| `tests/rodar.py` | `tests/run.py` |
| `tests/prova_mesa.py` | `tests/board_proof.py` |
| `references/atualizar-produto.md` | `references/updating-a-product.md` |
| `references/avaliacao-as-cegas.md` | `references/blind-evaluation.md` |
| `references/brief-novo-produto.md` | `references/new-product-brief.md` |
| `references/build-e-publicacao.md` | `references/build-and-publishing.md` |
| `references/coerencia.md` | `references/coherence.md` |
| `references/estados-e-qualidade.md` | `references/states-and-quality.md` |
| `references/estilo-base.md` | `references/base-style.md` |
| `references/figuras-e-imagens.md` | `references/figures-and-images.md` |
| `references/fluxo-de-trabalho.md` | `references/workflow.md` |
| `references/fontes-e-legado.md` | `references/sources-and-legacy.md` |
| `references/fora-do-claude.md` | `references/outside-claude.md` |
| `references/glossario-craft.md` | `references/craft-glossary.md` |
| `references/guia.json` | `references/guide.json` |
| `references/imagens-codex.md` | `references/codex-images.md` |
| `references/lancamento-e-handoff.md` | `references/launch-and-handoff.md` |
| `references/leis-do-produto.md` | `references/product-laws.md` |
| `references/opcoes-de-design.md` | `references/design-options.md` |
| `references/padroes-ui.md` | `references/ui-patterns.md` |
| `references/pecas-das-opcoes.md` | `references/option-pieces.md` |
| `references/preflight-e-escopo.md` | `references/preflight-and-scope.md` |
| `references/prototipo-navegavel.md` | `references/navigable-prototype.md` |
| `references/retomada-e-publicacao.md` | `references/resuming-and-publishing.md` |
| `references/terceiros.json` | `references/third-party.json` |
| `references/versoes-e-paridade.md` | `references/versions-and-parity.md` |
| `references/vitrine-stageshow.md` | `references/showcase-stageshow.md` |
| `references/glossario/FONTE.md` | `references/glossary/SOURCE.md` |
| `references/glossario/forja-extra.md` | `references/glossary/forja-extra.md` |
| `scripts/prints.py` | `scripts/screenshots.py` |

Folder: `references/glossario/` → `references/glossary/`. Test fixtures and their folders are in English too (`tests/run.py`, `tests/board_proof.py`).

## 2. Command-line flags

| v3 (Portuguese) | v4 (English) |
|---|---|
| `--abrir` | `--open` |
| `--agente` | `--agent` |
| `--altura-max` | `--max-height` |
| `--altura` | `--height` |
| `--antes` | `--before` |
| `--cenarios` | `--scenarios` |
| `--colunas` | `--columns` |
| `--comparadas` | `--compared` |
| `--conferir` | `--verify` |
| `--copia` | `--copy` |
| `--diagramas` | `--diagrams` |
| `--estado` | `--status` |
| `--estrito` | `--strict` |
| `--fase` | `--phase` |
| `--figuras` | `--figures` |
| `--fluxos` | `--flows` |
| `--fundo` | `--deep` |
| `--historico` | `--history` |
| `--largura` | `--width` |
| `--marcar` | `--mark` |
| `--motivo` | `--reason` |
| `--pag` | `--page` |
| `--parte` | `--part` |
| `--pecas` | `--pieces` |
| `--produto` | `--product` |
| `--recomendada` | `--recommended` |
| `--registro` | `--registry` |
| `--secoes` | `--sections` |
| `--sem-terceiros` | `--no-third-party` |
| `--so-fontes` | `--sources-only` |
| `--so-novos` | `--new-only` |
| `--superficie` | `--surface` |
| `--tabela` | `--table` |
| `--titulo` | `--title` |
| `--falta` | `--missing` |
| `--bloco-ink` | `--block-ink` |
| `--bloco` | `--block` |
| `--peso-titulo` | `--title-weight` |

Values that changed: `--phase inicio|pre|final` → `--phase start|pre|final`; `--open mesa|sozinha` → `--open board|single`; `--agent chave=ok|sem-login|falta|pulado|alternativa:x` → `--agent key=ok|no-login|missing|skipped|alternative:x`; `batch.py` takes the batch name as the second positional argument (`batch.py <canvas> <batch>`).

## 3. Data attributes of the artboards

| v3 (Portuguese) | v4 (English) |
|---|---|
| `data-peca-nome` | `data-piece-name` |
| `data-peca` | `data-piece` |
| `data-estado` | `data-state` |
| `data-cenario-nota` | `data-scenario-note` |
| `data-cenario` | `data-scenario` |
| `data-conta` | `data-count` |
| `data-soma` | `data-sum` |
| `data-parcela` | `data-installment` |
| `data-coerencia` | `data-coherence` |
| `data-papel` | `data-viewer-role` |
| `data-um-idioma` | `data-single-language` |
| `data-sobrepoe` | `data-overlays` |
| `data-figura` | `data-figure` |
| `data-tipo` | `data-kind` |
| `data-indice` | `data-index-page` |
| `data-fora-dos-fatos` | `data-outside-facts` |
| `data-rolagem` | `data-scroll` |
| `data-destaque` | `data-highlight` |
| `data-condicao` | `data-condition` |
| `data-interno` | `data-internal` |
| `data-capa` | `data-cover` |
| `data-rodape` | `data-footer` |
| `data-camada` | `data-layer` |

Values that changed: `data-coherence="livre"|"fora"` → `"free"|"skip"`; `data-kind="notificacao"|"bloqueio"|"widget"` → `"notification"|"lock-screen"|"widget"|"push"`; `data-scroll="intencional"` and `data-shift="intencional"` → `"intentional"`; `data-figure="guia-de-camera"` → `"camera-guide"`; landing `data-sec`: `hero · prova · como-funciona · diferencial · planos · faq · cta-final` → `hero · proof · how-it-works · differentiator · plans · faq · final-cta`; piece ids (`data-piece`): `tela paleta tipo acoes campos selecao lista cartao navegacao assinatura sheet feedback aplicacao web` → `screen palette type actions fields selection list card navigation signature sheet feedback application web`.

## 4. Workspace paths

| v3 (Portuguese) | v4 (English) |
|---|---|
| `state/coerencia.json` | `state/coherence.json` |
| `state/publicado.json` | `state/published.json` |
| `state/pecas.json` | `state/pieces.json` |
| `state/progresso.md` | `state/progress.md` |
| `state/paridade.json` | `state/parity.json` |
| `state/paridade-` | `state/parity-` |
| `state/avaliacao.md` | `state/evaluation.md` |
| `state/entrega.json` | `state/delivery.json` |
| `state/nao_traduzir.txt` | `state/do_not_translate.txt` |
| `state/fontes.json` | `state/sources.json` |
| `state/figuras.json` | `state/figures.json` |
| `state/ficou-de-fora.json` | `state/left-out.json` |
| `state/guardados.json` | `state/keepers.json` |
| `state/simplificar.md` | `state/simplify.md` |
| `state/gosto.json` | `state/taste.json` |
| `state/fatos_conferidos.md` | `state/verified_facts.md` |
| `state/legado/` | `state/legacy/` |
| `state/prototipo_check.json` | `state/prototype_check.json` |
| `state/prototipo.json` | `state/prototype.json` |
| `state/conflitos.md` | `state/conflicts.md` |
| `state/antes-` | `state/before-` |
| `state/prints_mudancas_<rodada>.json` | `state/prints_changes_<round>.json` |
| `state/prova.md` | `state/proof.md` |
| `build/cenarios.py` | `build/scenarios.py` |
| `build/leis.py` | `build/laws.py` |
| `build/gosto.md` | `build/taste.md` |
| `build/referencias_visuais.py` | `build/visual_references.py` |
| `build/referencias_flows.py` | `build/flow_references.py` |
| `build/lentes.md` | `build/lenses.md` |
| `build/opcoes.py` | `build/options.py` |
| `build/opcoes/pecas.py` | `build/options/pieces.py` |
| `build/opcoes/` | `build/options/` |
| `build/opcoes` | `build/options` |
| `build/handoff/LEIS.md` | `build/handoff/LAWS.md` |
| `build/gates/coerencia_regras.py` | `build/gates/coherence_rules.py` |
| `build/imagens/pontos.json` | `build/images/points.json` |
| `build/imagens/` | `build/images/` |
| `build/imagens` | `build/images` |
| `build/simplificar.md` | `build/simplify.md` |
| `build/privacidade.py` | `build/privacy.py` |
| `build/painel_kit.py` | `build/panel_kit.py` |
| `build/inventario.py` | `build/inventory.py` |
| `out/opcoes.html` | `out/options.html` |
| `out/opcoes-molde` | `out/options-template` |
| `out/prototipo.html` | `out/prototype.html` |
| `out/avaliacao` | `out/evaluation` |
| `out/pecas.html` | `out/pieces.html` |
| `out/pecas2.html` | `out/pieces2.html` |
| `out/mesa.html` | `out/board.html` |

Other build files:

| v3 (Portuguese) | v4 (English) |
|---|---|
| `cenarios.py` | `scenarios.py` |
| `leis.py` | `laws.py` |
| `gosto.md` | `taste.md` |
| `opcoes.py` | `options.py` |
| `opcoes.html` | `options.html` |
| `direcoes.html` | `directions.html` |
| `coerencia_regras.py` | `coherence_rules.py` |
| `referencias_visuais.py` | `visual_references.py` |
| `referencias_flows.py` | `flow_references.py` |
| `LEIS.md` | `LAWS.md` |
| `LENTES.md` | `LENSES.md` |
| `TAREFA.md` | `TASK.md` |
| `AVALIACAO.md` | `EVALUATION.md` |
| `publicado.json` | `published.json` |
| `paridade.json` | `parity.json` |
| `fontes.json` | `sources.json` |
| `figuras.json` | `figures.json` |
| `guardados.json` | `keepers.json` |
| `ficou-de-fora.json` | `left-out.json` |
| `pecas.json` | `pieces.json` |
| `coerencia.json` | `coherence.json` |
| `progresso.md` | `progress.md` |
| `avaliacao.md` | `evaluation.md` |
| `entrega.json` | `delivery.json` |
| `lentes.md` | `lenses.md` |
| `produto_brief.py` | `product_brief.py` |
| `prototipo.html` | `prototype.html` |
| `pontos.json` | `points.json` |
| `paletas-usadas.md` | `used-palettes.md` |

## 5. Keys inside the files

| File | v3 | v4 |
|---|---|---|
| `build/scenarios.py` | `HOJE`, `PESSOAS` (`nome`), `FATOS`, `FLUXOS` (`pessoa`, `papel`, `tarefa`, `passos`: `prancha`, `tem`, `nao`, `vem`, `salto`), `MATRIZ`, `SENSIVEIS` | `TODAY`, `PEOPLE` (`name`), `FACTS`, `FLOWS` (`person`, `role`, `task`, `steps`: `artboard`, `has`, `lacks`, `via`, `jump`), `MATRIX`, `SENSITIVE` |
| `build/gates/coherence_rules.py` | `def regras(pranchas, cenarios, F, W)`; artboard keys `texto`, `blocos`, `cenario`, `papel`, `tipo`, `largura` | `def rules(artboards, scenarios, F, W)`; `text`, `blocks`, `scenario`, `role`, `kind`, `width` |
| `build/laws.py` | `LEIS` (`lei`, `autoridade`, `dominio`, `observacao`, `modelo`, `historias`, `quebra`, `prova`, `termos`, `aberto`; `status`: `proposta`/`aprovada`; `prova`: `so-app-real`), `SEM_LEI` | `LAWS` (`law`, `authority`, `domain`, `observation`, `model`, `stories`, `defect`, `proof`, `terms`, `open`; `status`: `proposed`/`approved`; `proof`: `real-app-only`), `NO_LAW` |
| `build/images/prompts.json` | `estilo`, `evitar` | `style`, `avoid` |
| `state/preflight.json` | `agente`, `codex_escolha`, `codex_nuvem`, `terceiros` | `agent`, `codex_choice`, `codex_cloud`, `third_party` |
| `state/sources.json` | `fontes` (`tipo`: `arquivo`/`conversa`/`memoria`; `titulo`, `caminho`, `status`: `lida`/`duplicata`/`fora`/`nao_lida`; `prova`, `itens`, `de`, `decisao`, `buscado_em`, `resumo_de`, `tipo_artifact`), `confirmado_pelo_usuario` | `sources` (`kind`: `file`/`conversation`/`memory`; `title`, `path`, `status`: `read`/`duplicate`/`out`/`unread`; `proof`, `items`, `of`, `decision`, `fetched_at`, `summary_of`, `artifact_type`), `confirmed_by_user` |
| `state/legacy/<slug>.json` | `pranchas` (`arquivo`, `titulo`, `pagina`, `variante_de`) | `artboards` (`file`, `title`, `page`, `variant_of`) |
| `state/features.json` | `nome`, `origem`, `superficie`, `telas`, `pranchas_antes`, `motivo_reducao`, `motivo`; `status`: `fase 2`/`descontinuada`/`em aberto` | `name`, `source`, `surface`, `screens`, `artboards_before`, `reduction_reason`, `reason`; `status`: `phase 2`/`discontinued`/`open` |
| `state/keepers.json` | `guardados` (`arquivo`, `frase`, `substituido_por`, `ok_do_usuario`) | `keepers` (`file`, `quote`, `replaced_by`, `user_ok`) |
| `state/left-out.json` | `itens` (`o_que`, `motivo`, `origem`, `para_onde`) | `items` (`what`, `reason`, `source`, `moved_to`) |
| `state/parity.json` | statuses `mantida · trazida de volta · equivalente · incorporada na doc · mudou de canvas · descontinuada · fora do canvas · em aberto · faltando`; `comparada`: `igual`/`pedida:`/`melhoria:`/`perda corrigida:`/`fora da amostra` | `kept · brought back · equivalent · folded into the doc · moved canvas · discontinued · off canvas · open · missing`; `compared`: `same`/`requested:`/`improvement:`/`loss fixed:`/`outside the sample` |
| `state/published.json` | `versao`, `arquivos`, `lotes` (`lote`, `quando`, `removidos`, `motivo`) | `version`, `files`, `batches` (`batch`, `when`, `removed`, `reason`) |
| `state/figures.json` | `figuras` (`tipo`: `pessoa`/`anatomia`/`objeto`; `pranchas`, `olhada`) | `figures` (`kind`: `person`/`anatomy`/`object`; `artboards`, `reviewed`) |
| `state/pieces.json` | `opcoes`, `medidos`, `dispensado` | `options`, `measured`, `waived` |
| `state/gridlines.json` | `desvios`, `justificados` | `deviations`, `justified` |
| `state/delivery.json` | `guardado_em` | `saved_at` |
| `references/third-party.json` | `origens` (`licenca`, `uso`: `copia`/`destilada`/`citada`; `caminhos`, `o_que`, `onde`, `revisado`), `sem_versao` | `sources` (`license`, `use`: `copy`/`distilled`/`cited`; `paths`, `what`, `where`, `reviewed`), `unversioned` |
| `references/guide.json` | `titulo`, `frase`, `entra`, `sai`, `fases`, `ciclo`, `pedidos` | `title`, `sentence`, `inputs`, `outputs`, `stages`, `cycle`, `requests` |

## 6. Gate output

Every message is in English. The levels `FAIL`, `WARN` and `INFO` did not change; the rule ids did (for example `fluxo-sem-prancha` → `flow-missing-artboard`, `passo-sem-registro` → `step-without-record`, `link-quebrado` → `broken-link`, `italico-no-titulo` → `italic-in-title`). The header of each script lists its ids. Status words: `ok`, `missing`, `warning`, `skipped`, `no-login`. A script that parsed the old output needs its patterns updated; `tests/run.py` has the new ones.

## 7. What did not change

The order of the stages, the gates and what each one measures, the canvas format, the artboard file prefixes (`Main`, `M-`, `D-`, `N-`, `Pitch-NN`, `Doc-NN`), the `/_blob/<id>` assets, and the handoff files (`DESIGN.md`, `PRD.md`, `LAWS.md`, `LENSES.md`, `CLAUDE.md`, `AGENTS.md`).
