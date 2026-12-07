# Forja (v3.2.0)

> Versão atual: **v3.2.0** (2026-12-06): as 5 opções em peças reais com comparação por peça, o guia da skill com o modo de explicação, e a Forja fora do Claude (Codex, Antigravity) com o pacote como site estático. A v3.1.0 trouxe o bloco de gosto com gate, a mesa das 5 opções, a comparação 1:1 na paridade, o filme do produto como opção e o registro das origens de terceiros. **Para entender a skill antes de usar: [GUIDE.md](GUIDE.md) ou `guide.html`.** A v3.0.0 tinha o mesmo conteúdo da v2.17.1. A v2 começou em 2026-11-22 e segue no ramo `forja-v2`. A v1 continua congelada em [forja-v1](../forja-v1/) (commit `64941bb`), para comparar ou voltar. Histórico completo: [CHANGELOG](../../../docs/forja/CHANGELOG.md).

**Da ideia ao pacote de produto, e de uma versão à próxima sem perder nada.** Uma ideia de app ou micro-SaaS entra (texto, link de um produto parecido, PDF ou print). Sai um pacote completo no Claude Design, pronto para mostrar a sócio, investidor ou cliente e para entregar ao Claude Code.

## O que ela entrega

| Parte | O que é |
|---|---|
| **Pré-voo e escopo (v2.15.3)** | Antes de tudo: checa ferramentas (Mobbin, Codex, Chrome, subagentes) e tira as dúvidas de escopo (mobile + web, só web, só mobile) numa pergunta só; o que falta vira escolha do usuário (dar acesso, usar outra coisa, pular). |
| **Veredito de produto** | Antes de qualquer tela: vale construir? ICP, ativação, preço e canal (skill `produto`). |
| **Nome** | Torneio de nomes, com checagem de conotação em PT, DE e EN (skill `nome`). |
| **Pesquisa** | Mercado, concorrentes, preços e flows reais (Mobbin, Appllama), sempre com fonte. |
| **Fontes e legado (v2.16)** | Produto com história: toda fonte lida com prova, cada prancha antiga com destino, mapa de features como escopo, o que o usuário aprovou guardado e o que saiu de propósito registrado. |
| **Verdade única e coerência (v2.17)** | Pessoas, fatos e fluxos de exemplo num arquivo só, antes das telas, e um gate que confere as telas contra ele: continuidade de fluxo, agregados que fecham, papel × dado. |
| **Avaliação às cegas (v2.17)** | Quem não construiu percorre os fluxos pelos prints (os mesmos fluxos do gate), com pedido pronto, P0 a P3, dez heurísticas e uma ordem de correção. |
| **5 opções de design (v2.15.3; v3.1)** | 2 vibrantes, 2 elegantes e 1 da casa, a partir dos concorrentes (medidos com a `extract-taste`, se aprovada) e dos pacotes anteriores que o dono elogiou. Cada opção tem um **bloco de gosto** (Feels / Rules / Swaps / Avoid, com gate) e é mostrada como uma **folha de peças reais** (tela-chave, paleta, tipo, botões, campos, lista, cartão, navegação, momento assinatura; v3.2). O seletor abre numa **mesa** com as 5 lado a lado e compara **por peça**; o usuário escolhe ou mistura. |
| **Direções** | Brief de design e 3 direções de estrutura da tela-chave no estilo escolhido, com a escolhida marcada. |
| **Design system** | Artifact do tipo Design System com tokens, componentes, matriz de estados e auditoria, instalado no canvas. |
| **Telas** | 9 telas mobile (390) e 9 desktop (1440) com motion. Os papéis são fixos: onboarding ativo, upgrade no limite e assim por diante. |
| **Estados** | Catálogo por tela (vazio, carregando, erro, offline, sem permissão, pior caso) em página própria. |
| **App completo e flows** | Todas as telas do v1 a partir do PRD e uma página por flow, passo a passo, com ramos e estados, como num arquivo de Figma. |
| **Documentação** | A4 paginado em 6 seções: Vision Board, PRD, User Flows, User Stories, ARD e Cronograma. |
| **Pitch** | 14 slides 1920×1080, com roteiro por público e portão obrigatório. |
| **Lançamento** | Screenshots de App Store e roteiro do teaser em vídeo. O vídeo pronto é opcional e só a pedido: anúncio narrado (`ads-video`) ou filme do produto (`filming-software`). |
| **Leis do produto (v2.15.3)** | Cada regra de negócio vira uma lei sobre todo o domínio, com autoridade no PRD, modelo independente e o defeito a pegar; o `LAWS.md` é a entrada do TanStack Oracles no agente de código. |
| **Handoff** | `DESIGN.md` (com o bloco de gosto), `PRD.md`, `LAWS.md` e `CLAUDE.md` (com "Provar que funciona": Oracles, e2e e a sequência de polimento do Emil; o link e o uso da `component-canvas`; `taste/<produto>/` opcional), mais a cópia `AGENTS.md` para outros agentes de código. |
| **Protótipo navegável (v2.15.3)** | No fim e só se pedido: um HTML fiel às telas, com a lógica de cada prancha, links entre telas e a checagem da navegação. |
| **Guia e modo de explicação (v3.2)** | `GUIDE.md` e `guide.html`, gerados dos dados: as sete etapas com o que cada uma faz, pede, entrega e prova, o diagrama das etapas e o do ciclo de prova, as skills de terceiros e os scripts. "Forja, explica" mostra o caminho sem construir; "modo explicado" abre cada etapa com três linhas. |
| **Fora do Claude (v3.2)** | Em Codex, Antigravity (Gemini) e outros, as mesmas pranchas saem como site estático (`scripts/site.py`), com as trocas de ferramenta em `references/outside-claude.md`. |
| **Idiomas** | Tudo em **EN · PT · DE**, com seletor de idioma em cada tela, slide e página. |
| **Ajustes e versões** | Ajuste edita o mesmo pacote, no mesmo link, sem versão nova e com paridade antes → depois (v2.15.3). Versão nova (V3, V4…) só a pedido explícito: inventário e paridade com comparação 1:1 dos prints (v3.1), artifacts organizados com índice, prints com id estável e deck gerado a partir deles. |

Cada produto tem **direção de arte própria**: estilo e cor escolhidos entre 5 opções, sem repetir produtos anteriores. A base visual padrão é minimal nativa com vidro. A Forja foi usada em mais de 30 produtos.

## Como ela roda

0. **Pré-voo**: ferramentas e escopo numa pergunta só.
1. **Overview antes de construir**, com as correções que a pesquisa trouxe. Se o usuário pedir, a sessão para aqui até o "ok".
2. **Um subagente por produto**. Em lote, a Forja faz o primeiro, espera a aprovação e só então replica.
3. **Gates locais antes de publicar**: tudo é medido no Chromium. Nada é verificado depois de publicado.
3b. **Progresso e retomada**: a seção de cada etapa no `state/progress.md` antes de começar, publicação em lotes pequenos com `batch.py` e `state/published.json` a cada um; uma queda de sessão retoma pelo disco.
3c. **O que vale para o produto inteiro vem primeiro**: pesquisa, referências, leis e verdade única antes do primeiro canvas de telas (`delivery_check.py --phase inicio`).
4. **Atualização no mesmo link** para ajuste, pivô ou feature nova, sem versão nova. **Versão nova** só a pedido explícito: abre artifacts novos, e as versões antigas ficam congeladas.
4b. **Protótipo navegável** por último, só se o usuário pedir.
5. **Entrega** com a lista de todos os links, agrupados por versão.

## Estrutura

```
forja/
├── SKILL.md                         # o que sai e as regras (conteúdo, canvas, direção de arte, telas, doc, pitch, idiomas, verificação, entrega)
├── references/
│   ├── preflight-and-scope.md        # v2.15.3: ferramentas (Mobbin, Codex…) e escopo numa pergunta só, antes de tudo
│   ├── design-options.md          # v2.15.3: 5 opções de design (2 vibrantes, 2 elegantes, 1 da casa) a partir dos concorrentes
│   ├── product-laws.md           # v2.15.3: leis que provam que cada feature funciona; LAWS.md para o TanStack Oracles
│   ├── craft-glossary.md           # v2.15.3: como usar o glossário em estados, flows, leis e handoff
│   ├── glossary/                   # v2.15.3: cópia do software-craft-glossary (MIT)
│   ├── figures-and-images.md         # v2.15.3: Codex por padrão, figura híbrida, padrão mínimo de qualidade, superfícies obrigatórias
│   ├── navigable-prototype.md       # v2.15.3: protótipo HTML navegável, último passo, só se pedido
│   ├── sources-and-legacy.md           # v2.16: inventário de fontes, destino de cada prancha antiga, mapa de features, guardados × ficou de fora
│   ├── coherence.md                 # v2.17: a verdade única (scenarios.py), o que cada prancha declara e o gate de coerência entre telas
│   ├── blind-evaluation.md        # v2.17: pedidos prontos (telas; doc e pitch), P0 a P3, dez heurísticas, regra de correção
│   ├── resuming-and-publishing.md     # v2.17: os quatro registros, batch.py, retomar depois de queda, corrigir uma prancha publicada
│   ├── workflow.md         # como a sessão anda: ideia → overview → subagente → portões → entrega
│   ├── new-product-brief.md        # modelo de prompt para o subagente que constrói um produto
│   ├── updating-a-product.md         # ajuste, pivô, links/referências, retrofit de idiomas (mesmo link)
│   ├── versions-and-parity.md        # v2.15: versão nova (V3, V4…) sem perder telas, artifacts organizados, prints, deck, diagramas
│   ├── build-and-publishing.md        # motor local, contagens, ordem de build, publicação, notas aprendidas
│   ├── base-style.md               # base visual padrão: minimal nativo com vidro, legibilidade, componentes, o que varia
│   ├── design-system.md             # craft-system: fundamentos, regras, componentes com matriz de estados, auditoria
│   ├── states-and-quality.md       # catálogo de estados, pior caso, mobile-native, coreografia, gridlines, auto-revisão
│   ├── flows.md                     # inventário do app, página por flow, pesquisa no Mobbin/Appllama
│   ├── ui-patterns.md                # régua, gráficos, quadro de fila, estados de IA, papéis, configurações, página de IA
│   ├── anti-slop.md                 # contrato de design, catálogo Impeccable, contagens e as 6 perguntas
│   ├── showcase-stageshow.md         # enquadramento de UI para pitch, landing, bento, loja e teaser
│   ├── codex-images.md             # imagens geradas com o Codex CLI do usuário
│   └── launch-and-handoff.md      # screenshots de loja, storyboard do teaser, DESIGN.md/PRD.md/CLAUDE.md
├── scripts/                         # veja a tabela abaixo
└── tests/                           # fixture.py e fixture_v217.py (produtos de teste com defeitos plantados) e run.py (57 testes)
```

## Scripts

Os gates saem com código 1 quando há falha, e com código 2 e linhas `FONTES` quando não dá para medir com as fontes do produto (v2.17). A entrega só sai com todos em zero. Rode sempre os scripts desta pasta; uma cópia em `build/` envelhece.

| Script | O que faz |
|---|---|
| `preflight.py` | **v2.15.3.** O que a máquina do build tem (Python, Chromium, Node, git, rede, Codex) e o que o agente viu (Mobbin, Codex remoto, subagentes), em `state/preflight.json`. |
| `sources_check.py` | **v2.16.** Gate: toda fonte lida com prova, cada prancha antiga com destino, cada feature com tela e flow, guardados no pacote. **v2.17**: `left-out.json` (o que saiu de propósito, com motivo) e `--surface` para a etapa de um canvas. |
| `delivery_check.py` | **v2.16.** Portão do workflow: cada passo deixou seu arquivo; landing completa, amostra com uma história só, doc e pitch ocupados, fase final. **v2.17**: `--phase inicio` (antes do primeiro canvas de telas), `--canvas`, prancha acima de 8.000 px, frase de bastidor na tela, `state/coherence.json`. |
| `coherence_check.py` | **v2.17.** Gate de coerência entre telas contra `build/scenarios.py`: continuidade de fluxo, valor e data fora dos fatos da pessoa, parcela × total, percentual × base, dia da semana, contadores e somas, aviso indiscreto, papel × dado; carrega as regras do produto de `build/gates/coherence_rules.py`. |
| `batch.py` | **v2.17.** Publicação em lotes: monta cada lote com um `canvas.json` que só aponta para o que já subiu, grava `state/published.json` (versão e sha por arquivo), confere o disco contra o publicado e contra a cópia anterior. |
| `fetch_fonts.py` | Baixa as fontes do Google Fonts para woff2 e gera um `local.css`, para medir e fotografar sem rede. |
| `preview.py` | Renderizador mínimo de `.dc.html`: preenche holes (escapados, como no runtime), `sc-for` e `sc-if`, e mede no Playwright. **v2.17**: caminho de fontes absoluto, pasta e arquivos conferidos, e `document.fonts` conferido em cada prancha. |
| `verify_pages.py` | Overflow das páginas de tamanho fixo (doc A4 e pitch), com screenshots. |
| `checklogic.js` | Roda cada `class Component` no Node: JSON do `data-props`, holes do template contra `renderVals()` e todos os handlers. |
| `check_links.py` | Links entre arquivos, seletor de idioma (qualquer conjunto, `--langs`), `<html lang>`, `{{` solto e sobras do idioma errado. **v2.17**: prefixos reservados ditos na mensagem, `data-single-language`, seletor conferido também fora da convenção de nomes. |
| `contrast.py` | Contraste WCAG dos pares de cor declarados em `brand.py`. |
| `i18n.py` | `T(pt, en, de)`, nomes de arquivo por idioma e formatos de número, data e moeda. |
| `i18n_check.py` | Gate: `T()` no topo do módulo congela o idioma (EN/DE saíam em PT). |
| `holes_check.py` | Gate: hole com HTML no valor (um `<svg>` de ícone) aparece como código na tela. |
| `overlap_check.py` | Gate: texto sobre texto, controle sobre texto, elemento absoluto com lista cobrindo a tela, moldura de mockup sobre texto. **v2.17**: `<details>` fechado fica de fora. |
| `bars_check.py` | **v2.15.** Gate: conteúdo atrás de tab bar, dock, composer, CTA fixo ou home indicator, e elemento cortado pela dobra ou pela lateral. |
| `trunc_check.py` | **v2.15.** Gate: texto cortado por largura, por reticências ou pelo recorte de cartão, pílula ou nó. **v2.17**: texto só para leitor de tela e `<details>` fechado não são corte. |
| `parity_check.py` | **v2.15.** Gate entre versões: cada prancha antiga tem destino (mantida, equivalente, descontinuada com motivo…). Zero "faltando". |
| `screenshots.py` | **v2.15.** Prints 2x de todas as pranchas com id estável em `prints/index.json`, e versão longa das telas que rolam. **v2.17**: `--flows build/scenarios.py` gera o material da avaliação às cegas (uma pasta por fluxo, todos os passos, `TASK.md`). |
| `deck_check.py` | **v2.15.** Gate do deck (tipo Slides): área segura, `object-fit: cover` que corta a tela, imagem cortada, celulares encavalados. Grava um PNG por slide. |
| `_common.py` | **v2.15.** Base dos gates por prancha: pré-visualização, fontes locais (conferidas, v2.17), `/_blob/<id>` trocado pelo arquivo local. |
| `slop_check.py` | Passe anti-slop: contagens objetivas de gradiente, sombra, cartão dentro de cartão, travessão etc. **v2.15.3**: eyebrow, palavra em itálico no título, seções numeradas em landing e pitch, seta no fim de link (Frontier Design Benchmark).  **v2.17**: tabela longa sem custo quadrático; `--base-css` avisa classe da tela que repete um nome do kit. |
| `forja_runtime.js` | **v2.15.3.** Runtime mínimo das pranchas fora do canvas (holes, `sc-for`, `sc-if`, eventos, `setState`, `<dc-import>`, links), com reconciliação de nós. Base do protótipo e do `shift_check`. |
| `shift_check.py` | **v2.15.3.** Gate: salto de layout ao carregar (CLS) e depois de cada toque (controle que muda de tamanho ou sai do lugar, conteúdo acima que se mexe). Base: `fix-layout-shift` do Emil.  **v2.17**: `data-shift="intentional"` vale também ao carregar. |
| `translation_check.py` | **v2.15.3.** Gate: trecho de outro idioma nas versões EN · PT · DE (o defeito dos itens de paridade em alemão no Empore). |
| `laws_check.py` | **v2.15.3.** Gate das leis do produto (lei-exemplo, regra sem lei, autoridade, campos) e gerador do `LAWS.md`. |
| `images_check.py` | **v2.15.3.** Gate: landing, boas-vindas, estado vazio, capa do pitch e loja com imagem gerada (`/_blob/`) quando o Codex estava ok no pré-voo; nada de caminho local. Nasceu no Heimo (0 imagens).  **v2.16**: nenhum corpo desenhado em SVG, inventário de figuras. **v2.17**: pacote em vários canvases, todas as pastas juntas. |
| `picker.py` | **v2.15.3.** Junta N variantes (5 opções, 3 direções) num HTML com a pílula de troca. |
| `prototype.py` | **v2.15.3.** Protótipo navegável num HTML só e a checagem da navegação (links quebrados, erros ao tocar, telas inalcançáveis). |
| `gen_images.py` | Gera as imagens do pacote com o Codex CLI do usuário. |

Requisitos: Python 3.11+, Playwright com Chromium e Node 18+ (para `checklogic.js` e para o contexto de holes dos gates).

## Uso rápido

```sh
python3 scripts/fetch_fonts.py "family=Space+Grotesk:wght@400..700&family=Martian+Mono:wght@400..600" build/fonts
node scripts/checklogic.js project build/logic_tests.js
python3 scripts/check_links.py project --screen-base de --doc-pages build/doc_pages.json
cd build && python3 ../scripts/verify_pages.py ../project "Pitch-*" all && cd ..
python3 scripts/contrast.py build
FORJA_FONTS=build/fonts python3 scripts/overlap_check.py project/*.dc.html
python3 scripts/bars_check.py project --fonts build/fonts --blobs build/blobmap.json
python3 scripts/trunc_check.py project --fonts build/fonts
python3 scripts/shift_check.py project --fonts build/fonts
python3 scripts/coherence_check.py --ws . --project project --json state/coherence.json
python3 scripts/translation_check.py project --screen-base de --doc-base de --keep state/do_not_translate.txt
python3 scripts/laws_check.py build/laws.py --ids state/ids.json --md build/handoff/LAWS.md --lang de --product "Nome"

# portão do workflow: antes das telas, antes de publicar, antes da mensagem de entrega
python3 scripts/delivery_check.py --ws . --phase inicio
python3 scripts/delivery_check.py --ws . --project project --render
python3 scripts/delivery_check.py --ws . --project project --phase final

# publicação em lotes e material da avaliação às cegas
python3 scripts/batch.py app l1 --n 15            # depois de publicar: batch.py app l1 --mark <versão>
python3 scripts/batch.py --status
python3 scripts/screenshots.py app=app/project --flows build/scenarios.py --out out/evaluation-app --fonts build/fonts

# antes de tudo, e no fim (só se pedido)
python3 scripts/preflight.py --out state/preflight.json --agent mobbin=ok codex=falta
python3 scripts/prototype.py app/project --out out/prototype.html --lang de --check --clicks

# testes dos scripts
python3 tests/run.py

# versão nova de um pacote
python3 scripts/parity_check.py --old ../v3/app/project --new app/project --map state/parity.json
python3 scripts/screenshots.py app=app/project painel=painel/project --out prints --fonts build/fonts
python3 scripts/deck_check.py deck --blobs deck/blobs_local.json --shots /tmp/deck
```

## v1 × v2: o que mudou

| | v1 (2026-10-20, congelada) | v2 (2026-11-22 → v2.15) |
|---|---|---|
| **Antes das telas** | Pesquisa e telas | Veredito de produto, nome, pesquisa, brief e **3 direções** da tela-chave |
| **Visual** | Direção de arte por produto, livre | Base minimal nativa com vidro, primária própria entre 4 paletas, contrato anti-slop |
| **Design system** | Implícito no CSS | Artifact Design System com tokens, componentes, matriz de estados e auditoria |
| **Telas** | 9 mobile + 9 desktop | As mesmas 9 + 9, com onboarding ativo e upgrade no limite, **página Estados**, pior caso, **app completo e flows** passo a passo |
| **Doc e pitch** | 6 seções A4 e 14 slides | Iguais, mais ativação, canal, 10 primeiros pagantes, papéis, configurações em 3 níveis e página de IA |
| **Depois do pitch** | — | **Lançamento** (loja e teaser) e **handoff** (`DESIGN.md`, `PRD.md`, `CLAUDE.md`) |
| **Verificação** | Overflow, lógica, links, contraste | Isso e mais: simplificar, gridlines, pior caso, anti-slop, holes, idioma congelado, sobreposição, **barras e dobra, truncamento, paridade e deck** |
| **Scripts** | 7 | 35 (v3.2.0), com 83 testes |
| **Versões** | Atualizar no mesmo link | Isso e mais: **versão nova sem perder conteúdo** (paridade), artifacts organizados com índice, prints com id estável, deck a partir dos prints, diagramas medidos |
| **Imagens** | Geradas no fluxo | Codex CLI do usuário, como assets `/_blob/`; pessoa real só em moldura |

Resumo por versão da v2:
- **2.1–2.4**: imagens com o Codex, passe anti-slop, base visual nativa com vidro.
- **2.5–2.6**: app completo e flows, design system com craft.
- **2.7–2.9**: constância de UI, bibliotecas de referência, papéis, configurações e página de IA.
- **2.10–2.12**: cor própria por produto, Stageshow, Impeccable, Solid Glass.
- **2.13–2.14**: gates de hole, idioma e sobreposição.
- **2.15**: versões, paridade, barras e dobra, truncamento, prints e deck.
- **2.15.3**: pré-voo e escopo, 5 opções de design, ajuste sem versão nova, leis do produto (TanStack Oracles), glossário de craft, saltos de layout, tradução, regras do benchmark da Contra, avaliador às cegas, progresso e retomada, protótipo navegável no fim, testes dos gates.
- **2.16**: fontes e legado com prova de leitura, portão do workflow, figuras sem boneco, diário do processo, verdade única antes das telas.
- **2.17**: fontes conferidas nos gates de layout, coerência entre telas como gate, moldes da avaliação às cegas, retomada e publicação em lotes com registro, ordem em pacote de vários canvases.

## Voltar para a v1

- **No chat**: diga "usa a Forja v1". A skill `forja-v1` existe ao lado da `forja`.
- **No repositório**: `git checkout 64941bb -- skills/design/forja`.
- **Via skills.sh**: `npx skills@latest add CarlosZiegler/zietec-skills --skill forja-v1`.

## Requisitos de ambiente

- Ferramenta **Artifact** com os tipos **Design**, **Design System** e **Slides**.
- Agent tool, para delegar cada produto a um subagente. É recomendado, mas dá para rodar sem.
- WebSearch/WebFetch para a pesquisa. Opcionais: o Chrome do usuário (Mobbin) e o Codex CLI (imagens). O pré-voo checa os dois e pergunta o que fazer se faltarem.
- A cópia da skill salva na conta deve ser o carregador em `docs/forja/skill-da-conta/SKILL.md`, que clona este ramo e segue o `SKILL.md` completo.

A [Têmpera](../tempera/) parte da Forja e acrescenta registro de evidências, rastreabilidade e réplica de fluxos. As duas existem lado a lado para comparar.
