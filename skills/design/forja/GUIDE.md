# Guia da Forja

> Forja v3.2.0 (2026-12-06). Gerado por `scripts/guide.py` a partir de `references/guide.json` e `references/third-party.json`: não edite à mão. A versão para abrir no navegador, com os dois diagramas, é o `guide.html` desta pasta.

Uma ideia de app entra. Sai um pacote de produto que dá para mostrar a um sócio, a um investidor ou a um cliente, e entregar a um agente de código.

## O que entra

- a ideia em uma ou duas frases
- ou o link de um produto parecido
- ou um PDF, prints, áudios de reunião
- ou um pacote já publicado, para ajustar

## O que sai

- **Direções**: as 5 opções de design em peças reais e as 3 direções de estrutura, com as escolhidas marcadas
- **Design System**: tokens por papel, componentes e matriz de estados
- **App**: todas as telas do v1 em 390 e em 1440, com motion, nos idiomas do pacote
- **Estados e flows**: vazio, erro, offline, pior caso; uma página por flow, passo a passo
- **Documentação**: A4 paginado: Vision Board, PRD, flows, histórias, arquitetura e cronograma
- **Pitch**: 14 slides, com roteiro para o público escolhido
- **Lançamento**: screenshots de loja e o roteiro do vídeo
- **Handoff**: DESIGN.md, PRD.md, LAWS.md, LENSES.md e CLAUDE.md para o agente de código

## As sete etapas

| # | Etapa | Em uma linha | Seções do SKILL.md |
|---|---|---|---|
| 01 | Preparar | Fontes, ferramentas e uma pergunta só | 0.0 |
| 02 | Produto | Veredito, nome, pesquisa, PRD e leis do produto | 0.1, 0.2, 1 e 2 |
| 03 | Direção (onde você escolhe) | 5 opções em peças reais: você escolhe | 4 |
| 04 | Telas | App inteiro, estados e flows, em lotes | 3 e 5 |
| 05 | Documentos | Doc A4, pitch e os idiomas | 6, 7 e 8 |
| 06 | Portões | Gates, avaliação às cegas e correção | 9 |
| 07 | Entrega | Lançamento, handoff e os links | 10, 11 e 12 |

### 01 · Preparar

**O que faz.** Antes de pesquisar ou desenhar, a Forja procura tudo o que já existe sobre o produto (arquivos, conversas, pacotes anteriores, com qualquer nome), confere as ferramentas e os logins, e faz uma única pergunta com o que o pedido não respondeu.

**Por que existe.** Os dois erros mais caros de refazer nascem aqui: tratar como novo um produto que já tem história, e descobrir no fim que faltava uma ferramenta ou que o escopo era outro.

**O que pede de você.**
- Confirmar a lista de fontes, se o produto tem história
- Responder a pergunta única: app completo, só web ou só mobile; o que fazer com cada ferramenta que falta
- Entrar no Codex ou no Mobbin, se estiverem sem login

**O que sai.**
- state/sources.json com cada fonte lida e a prova
- state/preflight.json
- state/forja-log.md, o diário do processo

**O que prova.** `sources_check.py`; `preflight.py`; `delivery_check.py --phase inicio`.

### 02 · Produto

**O que faz.** Decide se vale construir (dor com evidência, quem paga, momento aha, preço como hipótese, canal), escolhe o nome, pesquisa regras do jogo, concorrentes e preços com fonte, e escreve o conteúdo como dados: Vision Board, PRD, flows, histórias, arquitetura e cronograma. As regras de negócio viram leis, e cada feature passa pelas lentes.

**Por que existe.** Tela bonita de um produto que não devia existir é o pior resultado. E número ou lei sem fonte destrói o pitch na primeira pergunta.

**O que pede de você.**
- Ler o overview curto e dizer ok, se você pediu para ver antes
- Aprovar as leis que ficaram como proposta

**O que sai.**
- product_brief.py com o veredito
- o conteúdo do documento em build/
- build/laws.py e build/lenses.md
- state/verified_facts.md, com cada afirmação conferida por outro agente

**O que prova.** `laws_check.py`; checagem das afirmações por um agente que não pesquisou.

**De fora, usado aqui.** heliocosta-dev/revenue-centric-design, Learnmore-smart/software-craft-glossary, TanStack/oracles.

### 03 · Direção

**O que faz.** Mede a linguagem visual dos concorrentes e dos pacotes que você já elogiou, e monta 5 opções de design: 2 vibrantes, 2 elegantes e 1 da casa. Cada opção é uma folha de peças reais do seu produto (tela-chave, paleta, tipo, botões, campos, lista, cartão, navegação, momento assinatura) e tem um bloco de gosto que diz o que ela nunca faz. Depois vêm 3 direções de estrutura, o Design System e as imagens.

**Por que existe.** É a decisão que muda todas as telas seguintes, e ninguém escolhe um estilo olhando uma paleta. Vendo o mesmo botão nas 5 opções, escolhe.

**O que pede de você.**
- Escolher uma opção, ou misturar por peça: os botões da 2 com a tipografia da 4
- Escolher a direção de estrutura, se quiser essa parada

**O que sai.**
- out/options.html, a mesa com as 5 opções e a comparação por peça
- build/taste.md, o contrato de cada opção
- brand.py e o Design System
- as imagens geradas

**O que prova.** `pieces_check.py`; `taste_check.py`; `contrast.py`; `slop_check.py`; `images_check.py`.

**De fora, usado aqui.** ibelick/skills, benjitaylor/skills, diego3g/craft, uizze/uizze, Leonxlnx/taste-skill, Appllama/appllama-skills, deeplethe/solid-glass, Mihirmodi27/interface-skills, MengTo/skills.

### 04 · Telas

**O que faz.** Escreve a verdade única (as pessoas, os fatos e os fluxos de exemplo num arquivo só) e constrói a partir dela: as telas mobile e desktop, a página de estados, o app completo e uma página por flow. Publica em lotes, com registro do que já está no ar.

**Por que existe.** Cada tela certa sozinha não garante o pacote: o preço muda de uma tela para a outra, o fluxo não fecha, um papel vê o que não devia. A verdade única é o que impede isso.

**O que pede de você.**
- Nada, a menos que apareça uma dúvida que muda o que se constrói

**O que sai.**
- build/scenarios.py, a verdade única
- os canvases publicados, um por superfície quando o pacote é grande
- state/published.json e state/progress.md

**O que prova.** `coherence_check.py`; `checklogic.js`; `holes_check.py`; `overlap_check.py`; `bars_check.py`; `trunc_check.py`; `shift_check.py`; `check_links.py`; `batch.py`.

**De fora, usado aqui.** Appllama/appllama-skills, emilkowalski/skills, Learnmore-smart/software-craft-glossary.

### 05 · Documentos

**O que faz.** Monta a documentação de produto em páginas A4 com cabeçalho e rodapé, o pitch de 14 slides com o roteiro do público escolhido, e as versões em inglês, português e alemão de telas, documento e pitch.

**Por que existe.** É o que você imprime e apresenta. Página que estoura, slide pela metade e alemão no meio do inglês são os defeitos que a outra pessoa nota primeiro.

**O que pede de você.**
- Nada

**O que sai.**
- as páginas do documento, por idioma
- os slides do pitch, por idioma

**O que prova.** `verify_pages.py`; `deck_check.py`; `i18n_check.py`; `translation_check.py`; `check_links.py`.

**De fora, usado aqui.** benjitaylor/skills.

### 06 · Portões

**O que faz.** Passa o pacote pelos portões: simplificar, alinhamento medido, pior caso, anti-slop, coerência entre telas e, para produto com história, paridade com comparação dos prints. Depois um agente que não construiu percorre os fluxos pelos prints e dá nota. O que ele acha se corrige na origem, não na tela.

**Por que existe.** Na rodada que deu origem a esta etapa, os gates por prancha davam zero falhas e a avaliação às cegas achou 14 problemas graves. Quem construiu não enxerga o próprio erro.

**O que pede de você.**
- Decidir o que fica em aberto, quando a correção depende de você

**O que sai.**
- state/coherence.json
- o relatório da avaliação e state/evaluation.md, achado por achado
- build/anti_slop.md com as 6 respostas

**O que prova.** `delivery_check.py`; `slop_check.py`; `parity_check.py --compared`; `prints.py --flows`; avaliação às cegas por outro agente.

**De fora, usado aqui.** uizze/uizze, pbakaus/impeccable, Leonxlnx/taste-skill, vercel-labs/agent-skills, emilkowalski/skills, pritamux/gridlines, MengTo/skills.

### 07 · Entrega

**O que faz.** Faz a página de lançamento (screenshots de loja e o roteiro do vídeo), gera os arquivos de handoff e escreve a mensagem de entrega com os links, as contagens dos gates, o que é hipótese e o que ficou em aberto. O vídeo pronto e o protótipo navegável só saem se você pedir.

**Por que existe.** O pacote só vale se alguém consegue construir a partir dele. O handoff diz ao agente de código o que fazer, o que nunca fazer e como provar que funciona.

**O que pede de você.**
- Dizer se quer o vídeo: anúncio narrado ou filme do produto
- Dizer se quer o protótipo navegável agora, depois dos ajustes ou nunca

**O que sai.**
- a página Lançamento
- DESIGN.md, PRD.md, LAWS.md, LENSES.md e CLAUDE.md
- a lista de todos os seus produtos, com os links
- state/delivery.json

**O que prova.** `delivery_check.py --phase final`; `taste_check.py no DESIGN.md`; `prototype.py --check`.

**De fora, usado aqui.** ibelick/skills, TanStack/oracles, emilkowalski/skills, pbakaus/impeccable, diego3g/craft.

## Cada lote passa pelo mesmo ciclo

**Construir** (um lote de pranchas) → **Medir** (gates por prancha) → **Cruzar** (coerência entre telas) → **Publicar** (lote com registro) → **Avaliar** (às cegas, por fluxo) → **Corrigir** (na origem, não na tela) → de volta a **Construir**.

Seis passos em volta de um centro. A linha cheia é a ordem do trabalho. A tracejada é o que cada passo grava na pasta state/: é por ela que uma sessão nova retoma depois de uma queda, e é ela que o portão de entrega lê. Corrigir é o passo em destaque porque a correção entra na verdade única e no gate, e só depois na tela.

## Como pedir

| Você diz | A Forja faz |
|---|---|
| Forja, explica | mostra este guia e o caminho que o seu pedido vai seguir, sem construir nada |
| Forja, modo explicado | roda normalmente, e cada etapa começa com três linhas: o que vai fazer, por que e o que sai |
| uma ideia, um link ou um PDF | pacote novo, começando pela etapa Preparar |
| ajusta, muda, acrescenta | edita o mesmo pacote, no mesmo link, sem versão nova e sem perder tela |
| quero a V3 | versão nova de verdade, com inventário e paridade; a Forja confirma uma vez antes |
| constrói direto | pula a parada das 3 direções; as 5 opções não se pulam com você presente |
| usa a Forja v1 | roda a versão congelada, para comparar |

## Skills e fontes de terceiros

A Forja não instala nem roda código de fora sem o seu ok. Quase tudo abaixo entrou como regra reescrita; o que é cópia leva a licença junto.

| Origem | Licença | Como é usada | O que entrou | Etapas | Onde na Forja |
|---|---|---|---|---|---|
| [ibelick/skills](https://github.com/ibelick/skills) | MIT | regras reescritas, nada copiado | extract-taste (medir concorrentes e pacotes próprios; formato Feels/Rules/Swaps/Avoid; comparação 1:1; as opções em peças reais com nome, estados lado a lado, assinatura e aplicação), create-canvas (convenções da mesa do seletor), photographing-software, device-frames, filming-software, create-design-md, improve-ui, component-canvas, fixing-*, baseline-ui | Direção, Entrega | references/design-options.md, references/option-pieces.md, scripts/options_template.py, scripts/pieces_check.py, scripts/taste_check.py, scripts/picker.py, references/versions-and-parity.md §3, references/launch-and-handoff.md, references/updating-a-product.md §0c |
| [Learnmore-smart/software-craft-glossary](https://github.com/Learnmore-smart/software-craft-glossary) | MIT | copiada, com a licença | 18 arquivos de terms/ (sem game-craft, graphics e netcode) | Produto, Telas | references/glossary/, references/craft-glossary.md |
| [uizze/uizze](https://github.com/uizze/uizze) | Apache-2.0 | regras reescritas, nada copiado | v14 (plugin 1.4.0): contrato com o padrão da categoria e o oposto previsível, contagens do acabamento, crítica em outro contexto com no máximo 3 rodadas | Direção, Portões | references/anti-slop.md |
| [pbakaus/impeccable](https://github.com/pbakaus/impeccable) | Apache-2.0 | regras reescritas, nada copiado | catálogo anti-slop, piso de craft e rubrica de crítica (um achado por defeito, o próximo ponto de cada heurística, conferência desde a última rodada); `npx impeccable detect` no CI do produto | Portões, Entrega | references/anti-slop.md, references/blind-evaluation.md, references/launch-and-handoff.md |
| [emilkowalski/skills](https://github.com/emilkowalski/skills) | MIT | regras reescritas, nada copiado | prototype, mobile-native, choreograph, break-ui, fix-layout-shift, review-animations, learn-taste, emil-design-eng | Telas, Portões, Entrega | references/base-style.md, references/states-and-quality.md, scripts/shift_check.py, references/launch-and-handoff.md |
| [diego3g/craft](https://github.com/diego3g/craft) | MIT | regras reescritas, nada copiado | craft-system (design system em camadas), brief DESIGN.md, catálogo de estados, eixos de divergência | Direção, Entrega | references/design-system.md, references/launch-and-handoff.md |
| [pritamux/gridlines](https://github.com/pritamux/gridlines) | MIT | regras reescritas, nada copiado | passe de alinhamento medido (probe.js) | Portões | references/states-and-quality.md |
| [benjitaylor/skills](https://github.com/benjitaylor/skills) | MIT | regras reescritas, nada copiado | vitrine de UI para marketing; a regra de riqueza das peças das opções (parece produto real, 3 a 7 palavras reais, um número grande) | Direção, Documentos | references/showcase-stageshow.md, references/option-pieces.md |
| [Appllama/appllama-skills](https://github.com/Appllama/appllama-skills) | MIT (nome e marca não) | regras reescritas, nada copiado | leis anti-slop, fidelidade nativa e navegação; MCP pago opcional | Direção, Telas | references/anti-slop.md, references/flows.md |
| [TanStack/oracles](https://github.com/TanStack/oracles) | MIT | recomendada; quem roda é o agente de código ou você | o agente de código prova as leis do LAWS.md | Produto, Entrega | references/product-laws.md, references/launch-and-handoff.md |
| [Leonxlnx/taste-skill](https://github.com/Leonxlnx/taste-skill) | MIT | regras reescritas, nada copiado | palavras e frases de slop, regras de copy | Direção, Portões | references/anti-slop.md, scripts/slop_check.py |
| [vercel-labs/agent-skills](https://github.com/vercel-labs/agent-skills) | MIT | regras reescritas, nada copiado | regras de interface (foco, formulários, imagens, animação, copy) | Portões | references/anti-slop.md §4 |
| [Mihirmodi27/interface-skills](https://github.com/Mihirmodi27/interface-skills) | MIT | regras reescritas, nada copiado | glass-package: vidro como material e a escada de durações | Direção | references/base-style.md |
| [MengTo/skills](https://github.com/MengTo/skills) | MIT | regras reescritas, nada copiado | ordem dos prompts de imagem, pontuar até a meta, auditoria de originalidade | Direção, Portões | references/codex-images.md, references/anti-slop.md §5 |
| [deeplethe/solid-glass](https://github.com/deeplethe/solid-glass) | MIT | regras reescritas, nada copiado | espessura do vidro em 3 níveis | Direção | references/base-style.md |
| [heliocosta-dev/revenue-centric-design](https://github.com/heliocosta-dev/revenue-centric-design) | própria | regras reescritas, nada copiado | base da skill `produto` (veredito, ICP, ativação) | Produto | skills/product/produto |
| [cathrynlavery/diagram-design](https://github.com/cathrynlavery/diagram-design) | MIT | regras reescritas, nada copiado | os dois diagramas do guia: tipo Steps (as sete etapas) e tipo Loop (o ciclo de prova), papéis de cor, grade de 4 px e os ícones (Tabler, MIT) | — | scripts/guide.py, guide.html |
| [nexu-io/open-design](https://github.com/nexu-io/open-design) | Apache-2.0 | recomendada; quem roda é o agente de código ou você | estúdio local, só citado como alternativa para explorar direções | — | SKILL.md (Referências de design) |

**Skills citadas só pelo link do ui-skills.com ou do skills.sh**: frontend-design, apple-design, beautiful-shadows, accessibility, design-review, shadcn, adapt, better-interface, interaction-design, minimalist-ui, brandkit, critique, seo-audit, ai-seo. A forja não anotou de qual commit cada uma foi lida; na próxima releitura, registre o repositório e o commit aqui em `origens`.

**Sites e artigos**: aiforui.dev, transitions.dev, ui-sdk.dev, thinkui.xyz/skills, contralabs.com/research/frontier-design-benchmark, impeccable.style/slop, bibliotecas de componentes do ui-patterns.md. Sem repositório para comparar; releia quando a etapa que depende deles der resultado estranho.

**Serviços**: Mobbin, Appllama (MCP), Codex CLI. Não têm versão a registrar; o pré-voo checa se estão logados.

## Os scripts

| Script | O que faz |
|---|---|
| `bars_check.py` | Fixed bar and cut at the fold (a gate born in a real product, 323 findings → 0). |
| `batch.py` | Publicação em lotes pequenos, com registro do que está no ar (v2.17). |
| `check_links.py` | Checa links, seletor de idioma, <html lang> e sobras de idioma num project/ com vários idiomas. |
| `checklogic.js` | Tests the logic of each .dc.html screen in Node, without a browser. |
| `coherence_check.py` | O que os gates por prancha não veem (v2.17). |
| `contrast.py` | WCAG contrast measured by script. |
| `deck_check.py` | Review of a Slides-type deck before publishing (born in the deck of a real product). |
| `delivery_check.py` | O portão do workflow. |
| `fetch_fonts.py` | Downloads fonts from Google Fonts for local use (measuring and screenshots in Chromium with no network). |
| `forja_runtime.js` | Runtime mínimo de pranchas .dc.html fora do canvas. |
| `gen_images.py` | Gera as imagens de um pacote Forja com o Codex CLI do usuário (geração de imagem nativa do Codex). |
| `guide.py` | Gera o Guia da Forja (guide.html e GUIDE.md) a partir de dados, para o modo de explicação. |
| `holes_check.py` | Finds a hole {{ a.b }} in a text position whose value, in the logic block, is HTML (e.g. |
| `i18n.py` | I18n EN · PT · DE construído no próprio build. |
| `i18n_check.py` | Finds T(...) evaluated at module load (a top-level constant such as REG = [(..., T(...))]). |
| `images_check.py` | As superfícies que pedem imagem têm imagem gerada (references/figures-and-images.md §4). |
| `laws_check.py` | Valida as leis do produto (build/laws.py) e gera o LAWS.md do handoff. |
| `options_template.py` | MOLDE das 5 opções de design mostradas em peças reais (SKILL.md 4.2, references/option-pieces.md). |
| `overlap_check.py` | Finds overlap that overflow does not catch (nothing leaves the artboard, but something covers something else). |
| `parity_check.py` | Nenhuma versão nova perde conteúdo da anterior (regra nascida num produto real: "não quero a cada versão perder conteúdos"). |
| `picker.py` | Junta N variantes (as 5 opções de design ou as 3 direções) num HTML só, com duas vistas. |
| `pieces_check.py` | As 5 opções de design são mostradas em peças reais, as mesmas nas 5 (references/option-pieces.md). |
| `preflight.py` | O que esta máquina tem para rodar a Forja, antes de começar (SKILL.md §0.0). |
| `preview.py` | Minimal local preview renderer for .dc.html (holes, sc-for, sc-if) — only for measuring and reviewing. |
| `prints.py` | Fotografa todas as pranchas (2x, sem margem, estado final com movimento reduzido) e mantém prints/index.json com ids ESTÁVEIS: quem já estava no índice (mesmo canvas/arquivo) mantém o id, mesmo que a |
| `prototype.py` | Protótipo navegável fiel às telas, num HTML só, e a checagem da navegação. |
| `shift_check.py` | Saltos de layout, ao carregar e depois de um toque (base: fix-layout-shift, Emil Kowalski, MIT). |
| `site.py` | O pacote como site estático, para rodar a Forja fora do Claude (references/outside-claude.md). |
| `slop_check.py` | Passe anti-slop: contagens objetivas sobre os artboards (.dc.html). |
| `sources_check.py` | Nada entra no build sem ter sido lido, e nada do que já existia some (v2.16). |
| `taste_check.py` | O bloco de gosto (Feels / Rules / Swaps / Avoid) de cada opção de design e do DESIGN.md. |
| `third_party_check.py` | As origens de terceiros que a Forja usa andaram desde a última conferência? |
| `translation_check.py` | Texto que ficou sem traduzir nas versões EN · PT · DE. |
| `trunc_check.py` | Clipped text (a gate born in a real product, 27 findings → 0: ellipsis in the "Later" list, chips and carousels cut off, a payment code, Before/After labels under the divider, a "Week 2 of 4" pill glued to the top). |
| `verify_pages.py` | Checks overflow of fixed-size artboards (Doc and Pitch) and takes screenshots (reduced-motion). |
