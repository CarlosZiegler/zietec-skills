# Forja: changelog

> From v4.0.0 on, this file is written in English. The entries below v4.0.0 are the history of the Portuguese versions: they were translated, but the file names, flags and keys they mention are the ones of their time (in Portuguese). The table of what each one is called now is in [MIGRATION-v3-to-v4.md](MIGRATION-v3-to-v4.md).

### v4.0.0 (2026-12-07) — everything in English
Carlos's request on Dec 7: "I want READMEs etc. all in English. Main language is English. Here I can talk in Portuguese, but docs and scripts all have to be in English; the artifacts can be created in Portuguese" and, about how deep to go, "build a v4 then, so there is no compatibility problem: everything in English".

- **Docs**: `SKILL.md`, `README.md`, the 27 references, the guide (`GUIDE.md`, `guide.html`, generated from `references/guide.json`) and the docs in `docs/forja/` are in English, in American spelling. The skill says at the top that the user can write in any language and that the package comes out in the languages they choose.
- **Scripts and tests**: every message, comment, identifier, gate rule id and JSON key is in English; so are the fixtures. 83 tests, all passing, with the assertions rewritten against the new output.
- **Names**: scripts, references, flags, data attributes and workspace paths were renamed (for example `entrega_check.py` → `delivery_check.py`, `--fase inicio` → `--phase start`, `data-peca` → `data-piece`, `state/publicado.json` → `state/published.json`, `build/cenarios.py` → `build/scenarios.py`). The full tables are in `MIGRATION-v3-to-v4.md`.
- **Branch**: v4 lives on `forja-v4`. `forja-v3` stays as it was, in Portuguese; a v3 workspace does not open as is in v4 (the migration doc says what to rename).
- **Partner skills**: `produto` → `product`, `nome` → `naming`, `simplificar-design` → `simplify-design`; `ui-craft` and `right-word` with scripts, flags and references in English.
- **Fixes that came along**: the Mobbin address for the logged-in check and for the flow research (`https://mobbin.com/discover/apps/ios/latest`; the old search address returns 404); the preflight says plainly that the Codex device-code step is a login, not an error; `picker.py` accepts `B` (board) besides `M`; `outside-claude.md` lists Claude Code among the agents.

### v3.2.0 (2026-12-06) — opções em peças reais, guia e modo de explicação, a Forja fora do Claude
Pedidos do Carlos em 06/12, logo depois da v3.1: "quando mostrar os elementos devemos montar elementos reais ricos em detalhes para a pessoa escolher, assim como o vídeo" (o da `extract-taste`), "mostrando componentes fica melhor de escolher", "preciso de um modo de explicação dos steps e o que a skill faz, algo detalhado", "na explicação da skill lista as skills de terceiros e como é usada, monta um diagrama de fases com nossa skill de diagramas", "pode ver como Codex e Gemini Neon fazem os artifacts e ajustar a skill para ser usada lá, ou instruir o agente", e sobre o canvas de componentes: "a parte do repositório não precisa agora, apenas carrega no handoff a skill, o link e como usar". 83 testes, 0 falhando (10 novos).

As opções em peças reais (`references/pecas-das-opcoes.md`):
- **Uma folha de peças por opção, não uma tela só.** Conjunto padrão: tela-chave, paleta com a fatia de cada cor, fontes e escala de tipo, botões, campos, seleção, lista, cartão do número-herói, navegação e momento assinatura (obrigatórias), mais sheet, feedback e aplicação; com web no escopo, a tela em 1440. Cada peça leva `data-peca` e um nome "Tipo · o que mostra"; os estados ficam lado a lado com `data-estado`. Mesmas peças, mesma ordem e mesmos dados nas 5. Vem do canvas da `extract-taste` (peças nomeadas, estados lado a lado, assinatura, aplicação), das regras de acabamento do Stageshow e do catálogo de gestos do bencho.dev; nada foi copiado.
- **Molde** (`scripts/opcoes_molde.py`): o conteúdo das peças escrito uma vez, as 5 opções como tokens por papel mais o CSS de estrutura de cada uma. Rodado direto, gera as 5 opções de um produto fictício (Vaso), que servem de régua de acabamento e de produto de teste.
- **Gate** (`scripts/pecas_check.py`): peça obrigatória faltando, conjuntos diferentes entre opções, peça sem nome ou vazia, estados de menos, controle que não é controle, texto genérico ("Button", "Label"), imagem de reserva, animação sem `prefers-reduced-motion`; avisa quando a mesma peça tem textos diferentes entre opções. O `entrega_check.py` cobra o `state/pecas.json` na primeira etapa (produto começado antes: `{"dispensado": "motivo"}`).
- **Comparar por peça no `seletor.py`**: a mesa ganhou uma pílula em cima, com "Tudo" e um botão por peça. Escolher "Botões" recorta cada opção nos botões dela e põe as cinco lado a lado; `[` e `]` trocam de peça; duplo clique abre a opção sozinha já rolada até a peça. A largura de cada opção na mesa agora cresce até o conteúdo. Por quê: uma tela só esconde quase tudo o que diferencia um estilo de outro.

Guia e modo de explicação:
- **`GUIA.md` e `guia.html`**, gerados por `scripts/guia.py` a partir de `references/guia.json` e do `terceiros.json`: o que entra e o que sai, as sete etapas (o que cada uma faz, por que existe, o que pede de você, o que sai, o que prova, o que usa de fora), o ciclo de prova, como pedir, a tabela das skills de terceiros com licença e uso, e a primeira frase de cada script. `guia.py --check` falha quando o guia gravado está atrás dos dados.
- **Dois diagramas no método da `diagram-design`** (cathrynlavery/diagram-design, MIT): as sete etapas no tipo Steps, com a etapa 3 como a única focal, e o ciclo de prova no tipo Loop, com os registros do build no centro. Papéis de cor próprios (papel frio, tinta verde-escura, um azul-cobalto), grade de 4 px, ícones Tabler; os dois passam no `self_check.py` e no `verify_geometry.py` da skill. No guia, os mesmos papéis são variáveis CSS, para o tema escuro.
- **No `SKILL.md`**: "Forja, explica" mostra o guia e o caminho do pedido, sem construir; "Forja, modo explicado" abre cada etapa com três linhas (o que vou fazer, por quê, o que sai) e fecha com o que os gates mediram.

Fora do Claude (`references/fora-do-claude.md`, `scripts/site.py`):
- **O pacote como site estático**: `site.py` monta `site/` com um índice, um visualizador por canvas (feito pelo `prototipo.py`: todas as pranchas com a lógica delas, lateral por página, busca), a mesa das opções, o handoff e o guia, e grava `state/site.json`. `--check` repassa a checagem de navegação.
- **O que troca em cada passo** no Codex, no Antigravity (onde roda o Gemini 4 Neon), no Gemini CLI e em outros: onde instalar, pergunta em texto no lugar da pergunta com opções, o subagente do próprio agente para a avaliação às cegas, imagens pelo gerador do agente, `/_blob/<md5>` para imagens sem upload, e como dar um link (Sites no Codex; hospedagem estática em qualquer um), sempre com o ok do usuário.
- `artifact_design` deixou de ser essencial no pré-voo: sem os tipos Design, a Forja segue no modo site e diz isso na pergunta única.
- Handoff: `AGENTS.md` com o mesmo conteúdo do `CLAUDE.md` (e `GEMINI.md` para o Gemini CLI).
- **Não foi provado dentro do Codex nem do Antigravity**: o que depende das ferramentas deles foi escrito a partir da documentação pública de dezembro de 2026. A primeira rodada em cada um corrige este arquivo pelo diário.

Handoff:
- **Canvas de componentes**: saiu a referência ao boilerplate. A seção do `CLAUDE.md` leva o link da skill `component-canvas`, como instalar e os quatro passos de uso.

Registro de terceiros: entrou `cathrynlavery/diagram-design` (commit `d493a68`); `ibelick/skills` e Stageshow ganharam os arquivos novos em "onde". 18 origens.

### v3.1.0 (2026-12-06) — bloco de gosto, mesa das opções, comparação 1:1, filme do produto, registro de terceiros
Pedido do Carlos em 06/12, depois de ver a `extract-taste` do ibelick: "vi que essa skill ajuda demais", "quero poder ter o filming-software como opção", "o component-canvas vai para o meu boilerplate como referência no handoff", "o create-canvas não podemos adotar para dar melhor visualização nas opções?" e "temos que verificar na Forja e atualizar as skills de terceiros usadas". A v2.15.3 já citava a `extract-taste` para medir concorrentes; esta versão leva o método dela para dentro do fluxo. 73 testes, 0 falhando (16 novos).

A `extract-taste` mais fundo (ibelick/skills, MIT; nada de lá foi copiado):
- **Bloco de gosto por opção, com gate** (`scripts/gosto_check.py`, `references/opcoes-de-design.md` §1, §2 e §5). Cada concorrente medido e cada uma das 5 opções fecha num bloco Feels / Rules / Swaps / Avoid: de 3 a 6 regras, uma linha cada, todas com número, layout em proporção. O gate falha com regra sem número, regra longa, coordenada, bloco sem Swaps ou Avoid e duas opções com as mesmas regras; regra repetida nas 5 vira aviso. O bloco da escolhida vai para o `design_brief.py` e para o `DESIGN.md`, e o `entrega_check.py` cobra o `build/gosto.md` como passo da primeira etapa (produto começado antes da v3.1: basta o bloco da opção escolhida). Por quê: a tabela das 5 descrevia a opção em palavras, e nada impedia a opção de derivar para a base da casa durante a construção.
- **Os pacotes do próprio dono se medem** (`opcoes-de-design.md` §1): os que ele elogiou entram em `referencias_visuais.py` com os valores lidos do código (`brand.py`, tokens), e a opção da casa parte deles. A primária e a marca pequena continuam sem repetir.
- **Comparação 1:1 na paridade** (`references/versoes-e-paridade.md` §3, `parity_check.py --comparadas`, `atualizar-produto.md`). Ter destino não prova que a prancha continua boa. Print antigo e novo lado a lado, primeira diferença numa ordem fixa (maior texto, entrelinha e tracking, tinta, fios e raios, espaço, estados e tempos), e cada diferença com dono: pedida, melhoria ou perda corrigida. O gate cobra o campo `comparada` de toda prancha mantida; "fora da amostra" é aceito e contado. É a resposta ao "sempre que cria uma nova versão algo se perde" para o caso em que a tela não some, só piora.
- **`taste/<produto>/` no repositório do produto** (`lancamento-e-handoff.md`): opcional, gerado pelo agente de código a partir dos tokens e dos prints do handoff, com a linha no `CLAUDE.md`. Os canvases dos concorrentes ficam fora do repositório.
- **Pré-voo** (`preflight.py`): `extract_taste_site` (Node 18+ e Chromium para o modo site) e a chave do agente `extract_taste`.

Ver as opções:
- **Mesa no `seletor.py`**: as 5 opções (ou as 3 direções) lado a lado, com zoom, pan, nome clicável que copia e altura que cresce até o conteúdo. Duplo clique ou a tecla do número abre a opção sozinha, em tamanho real e com o motion; `Esc` ou `M` volta, `0` enquadra. `--abrir sozinha` mantém o comportamento antigo; `--largura`, `--altura`, `--colunas`. A interação segue as convenções da `create-canvas`; o código é próprio. O `canvas.js` da `extract-taste` não foi usado: ele monta cada peça a partir de um `<template>` dentro da página, e as opções da Forja são páginas HTML inteiras.
- Conserto: os marcadores internos do seletor (`__R__`, `__C__`) dentro do HTML de uma variante eram substituídos junto. As variantes agora entram por último.

Lançamento e handoff (`references/lancamento-e-handoff.md`, SKILL.md §10):
- **Filme do produto como opção** (`filming-software`, ibelick/skills): o app "filmado" numa tela por uma lente, com câmera e cortes secos. Ao lado do `ads-video`, só a pedido, com o ok do usuário para instalar, telas do próprio pacote e um teste de 3 planos antes do render final. O pré-voo ganhou `ffmpeg_x264`.
- **Canvas de componentes no `CLAUDE.md`** (`component-canvas`): o canvas do boilerplate do dono é a referência; componente pronto mostra ali todos os estados da matriz do `DESIGN.md`. O repositório e a rota do boilerplate ficam como `[confirmar no setup]`.
- `DESIGN.md` com a seção **Gosto**; skills recomendadas com `extract-taste`, `component-canvas`, `create-canvas` e `npx impeccable detect src/`.

Origens de terceiros:
- **Registro e checagem** (`references/terceiros.json`, `scripts/terceiros_check.py`): 17 origens com commit conferido, licença, o que entrou e onde. O modo rápido diz quem andou; `--fundo` diz se os caminhos que a Forja usa mudaram e mostra os commits; `--marcar <id>` grava a conferência; `--tabela` imprime o registro. No pré-voo vira uma linha de **aviso**, que nunca é pergunta ao usuário (`--sem-terceiros` pula). Antes só o glossário tinha o commit de origem anotado. As skills citadas só por link do ui-skills.com e do skills.sh e os sites ficam listados como "sem versão registrada".
- **Glossário** (`references/glossario/`): cópia do commit `c2de6c2` (era `271e8b3`). De cerca de 110 para 185 termos; 4 arquivos novos (texto de interface, consistência visual e densidade, verificação e qualidade, julgamento de produto) e termos novos em 11. Ficam de fora os arquivos de jogos, gráficos e netcode. `glossario-craft.md` ganhou as rotas novas. 37 termos do `forja-extra.md` agora existem também no glossário: vale a entrada do glossário; tirar os repetidos é da `right-word`.
- **`anti-ui-slop` v14** (uizze; `references/anti-slop.md`): o contrato ganhou a linha do padrão da categoria e do oposto previsível; duas contagens a mais (controle inerte, vistas de dados com os três estados); crítica da tela-chave em outro contexto, uma diferença por vez, no máximo três rodadas, ficando com o melhor candidato. Não entrou: gerar a interface como imagem antes de implementar.
- **Impeccable** (`anti-slop.md`, `references/avaliacao-as-cegas.md`): do piso de craft, o que faltava (modal por reflexo, mono como fantasia, fonte de sistema como display, glifo no lugar de ícone, halo sem deslocamento, cinza sobre cor, limites de tracking e de medida, símbolo carregado proibido). Da rubrica de crítica: um achado por defeito, o próximo ponto de cada nota e a conferência "desde a última rodada", que nunca muda as notas da avaliação nova. O comando do detector no `CLAUDE.md` passou a `npx impeccable detect src/`.
- Sem mudança que afete a Forja: `emilkowalski/skills`, `craft`, `gridlines`, Stageshow, TanStack Oracles, Appllama, `agent-skills` da Vercel, `interface-skills`, `solid-glass`, `revenue-centric-design` e `ibelick/skills` (em dia); `MengTo/skills` e `taste-skill` (andaram fora do que usamos).

O que ficou de fora, de propósito: `session-reels` e `ui-skills-root` (sem lugar na Forja); um modo para rodar fora do Claude, sem o canvas do Claude Design (falta decidir); a limpeza do `forja-extra.md` (é da `right-word`).

### v3.0.0 (2026-12-06) — a linha v2.17.1 com nome e ramo novos
Mesmo conteúdo da v2.17.1, sem regra, script ou teste diferente (57 testes, 0 falhando). O que muda é o endereço.

- **Ramo `forja-v3`**: é o que o carregador da conta passa a clonar (`docs/forja/skill-da-conta/SKILL.md`). O ramo `forja-v2` fica onde estava (v2.15.2), para comparar ou voltar.
- **Por que virar v3**: desde a v2.15 entraram fontes e legado antes do build, o portão de entrega, a verdade única, a coerência entre telas como gate, a avaliação às cegas com molde, a publicação em lotes com registro e a skill sem nome de cliente. É outra forma de trabalhar, não um ajuste.
- **Para usar na conta**: o SKILL.md salvo na conta precisa apontar para `forja-v3` (uma linha).

### v2.17.1 (2026-12-06) — skill sem nome de cliente
A skill precisa servir a qualquer produto. Os arquivos anteriores à v2.17 ainda citavam o projeto em que cada regra nasceu.

- **Nome de cliente fora da skill** (30 trechos em `SKILL.md`, `README.md`, 8 references e 10 scripts): cada lição continua lá, com o número e o porquê, mas como "caso de origem" ou "num produto real". Os exemplos de `fontes-e-legado.md` usam um produto fictício (Acme).
- **Crédito a autor fora do glossário**: "Nielsen's three limits" virou "Three limits". Os nomes de leis que são o próprio termo técnico (Hick, Fitts, Jakob, Postel, Hyrum, Goodhart, Little, Doherty) ficam: o glossário é consultado por esses nomes.
- **O que não mudou**: nenhuma regra, script ou teste (57 testes, 0 falhando). A história por projeto continua neste changelog e em `docs/forja/paletas-usadas.md`, que são registro, não instrução.

### v2.17.0 (2026-12-06) — coerência entre telas como gate, fontes conferidas, retomada com registro
Nasceu da segunda rodada grande com a skill: um produto com história refeito em seis canvases, com diário do processo (146 linhas), seis avaliações às cegas (305 achados, 14 graves, todos com os gates por prancha em 0 FAIL) e quatro quedas do servidor. A análise, com a tabela de causas e a decisão por item, está em `docs/forja/analise-rodada-2.md`. Caso de origem de todos os itens: Salles Platform, rodada 2 (as linhas citadas são do diário daquele build).

O que os gates por prancha não viam:
- **Coerência entre telas vira gate da skill** (`scripts/coerencia_check.py`, `references/coerencia.md`). O projeto declara em `build/cenarios.py` as pessoas, os fatos e os **fluxos** (pessoa, papel, pranchas na ordem, estado esperado em cada passo) e, se há mais de um papel, a matriz papel × dado. O gate confere o que é genérico: toda prancha de um fluxo existe; a pessoa, o papel e o aparelho não mudam no meio; o estado segue do clique e o último passo diz o que se vê depois da ação; todo valor em dinheiro e toda data de uma pessoa existem nos fatos dela; parcela × n = total da tela; percentual × base = valor; dia da semana × data; contadores e somas da mesma tela; aviso, tela de bloqueio ou widget com nome junto de dado sensível; nome + dado sensível numa tela de papel que a matriz nega. Regras do domínio ficam em `build/gates/coerencia_regras.py`. Por quê: as avaliações acharam o que nenhum gate mede (fluxo que termina na ficha de outra pessoa, total que não soma, papel vendo o que não devia). Origem: linhas 54, 77, 78 e 80; o gate do projeto tinha 64 regras, das quais estas generalizam.
- **Os prints da avaliação saem da mesma lista de fluxos** (`prints.py --fluxos`): uma pasta por fluxo, todos os passos, `TAREFA.md`; o relatório de quem avaliou não é apagado ao refazer. Por quê: lista de prints à parte escondeu passos (corte fixo em 10) e um script apagava a pasta com o relatório. Origem: linhas 54, 62 e 79.
- **Avaliação às cegas com molde** (`references/avaliacao-as-cegas.md`): o pedido para telas (o que recebe, o que não abre, como percorrer, o que conferir), o pedido para doc e pitch (perguntas de leitura num arquivo, gabarito em outro), P0 a P3, as dez heurísticas com nota e a **regra de correção**: verdade única, depois o gate (a família do erro), depois as pranchas; o que a regra nova pegar em outro canvas corrige lá também; prints refeitos; achado por achado em `state/avaliacao.md`. Por quê: a skill pedia a avaliação e cada etapa improvisava o pedido. Origem: linhas 76, 105 e 119.

Medir com a fonte certa:
- **Fontes nos gates de layout** (`preview.py`, `_common.py`, `overlap_check.py`, `shift_check.py`, `prints.py`, `entrega_check.py --render`): o caminho de `--fonts` vira absoluto; a pasta, o `local.css` e cada arquivo declarado são conferidos antes de medir; depois de carregar, `document.fonts` diz se uma face falhou ou se uma família usada ficou sem face. Qualquer falta **para o gate** com linhas `FONTES` e código 2. Por quê: com caminho relativo o `localize` montava `url(file://build/fonts/…)`, nenhuma fonte carregava e `bars_check`, `trunc_check` e `overlap_check` mediam com a fonte de reserva, calados (o `shift_check` embute as fontes e não era afetado; ganhou a mesma conferência). Origem: linha 136 (10 falsos cortes) e, pelo mesmo defeito, linha 109 (4 rodadas num rodapé).
- `shift_check.py`: `data-shift="intencional"` vale também para o salto ao carregar. Origem: linha 138.
- Fonte de reserva com métrica casada entra no kit (`estilo-base.md` §2). Origem: linhas 39, 63, 98 e 110.

Não perder o trabalho numa queda:
- **Retomada e publicação em lotes** (`scripts/lote.py`, `references/retomada-e-publicacao.md`): seção da etapa no `progresso.md` antes de começar; lotes pequenos com um `canvas.json` que nunca aponta para prancha que não subiu; `state/publicado.json` (canvas, lote, versão, arquivos, sha) gravado logo depois de cada publicação; linha com a hora no changelog do projeto; `--conferir` contra o publicado e contra a cópia anterior; correção de uma prancha sem listar o canvas. Por quê: o servidor caiu quatro vezes; com registro em dia a retomada custou minutos, sem ele o coordenador concluiu que nada estava publicado. Origem: linhas 57, 88, 103, 105, 123, 132 e 137; os cinco scripts de lote do projeto repetiam o mesmo padrão.

Ordem e ruído:
- **O que vale para o produto inteiro vem primeiro** (`SKILL.md` 0.0 item 0c, `entrega_check.py --fase inicio`): pesquisa, referências visuais, brief, leis e verdade única antes do primeiro canvas de telas; os canvases seguintes leem o workspace. `--canvas` acha a avaliação de cada canvas. Origem: linhas 35, 51, 75 e 128 (o mesmo FAIL em quatro etapas).
- `fontes_check.py --superficie`: a etapa de um canvas responde só pelas features dela. Origem: linhas 52 e 129 (2.774 e 2.114 FAIL de outras superfícies).
- `fontes_check.py`: `guardados.json` (o que o usuário aprovou) separado de `ficou-de-fora.json` (o que saiu de propósito, com motivo e origem). Origem: linha 102.
- `imagens_check.py`: inventário de figuras do pacote com um canvas só vira um achado que diz para passar todas as pastas. Origem: linha 68.
- `check_links.py`: a mensagem diz que `Main`, `M-` e `D-` são prefixos reservados; `data-um-idioma` na raiz; prancha fora da convenção que tem seletor passa a ter o seletor conferido; o resumo separa "na convenção", "fora da convenção com seletor" e "um idioma só". Origem: linhas 70 e 130.
- `entrega_check.py`: `--secoes` sem valor usa a lista padrão; prancha acima de 8.000 px é falha, com a regra de dividir em duas; frase de bastidor na tela conta como rascunho; cobra `state/coerencia.json` e `state/progresso.md`; a cópia confirmada para a pasta do usuário vale como handoff enviado. Origem: linhas 91, 100, 107 e 142.
- `trunc_check.py`: texto só para leitor de tela não é corte; `<details>` fechado fica de fora em `trunc_check`, `bars_check` e `overlap_check`. Origem: linhas 92 e 99.
- `slop_check.py`: a regra `hifen-em-titulo` lê só o CSS (uma tabela de 100 linhas levava ~13 s por prancha); `--base-css` avisa classe da tela que repete um nome do kit. O texto da skill passa a mandar rodar o script da skill, não a cópia em `build/`, que era a causa do WARN de gradiente por prancha. Origem: linhas 29, 93, 124, 125 e 143.
- Os scripts não deixam a pasta da skill na frente do caminho de importação (o `i18n.py` molde sombreava o do projeto) e usam um temporário por processo. Origem: linhas 47 e 122.

Regras de conteúdo (uma linha cada, na reference do assunto): custo recorrente e taxas junto do preço, com o total do período; uma moeda só por cobrança; frase de bastidor na tela conta como rascunho; sessão expirada e aviso por cima de dado ganham fundo neutro; ação que publica para o cliente tem confirmação (o que sai, para quem, quando) e desfazer; índice olhado em tamanho de leitura; imagem gerada não leva legenda que afirme autenticidade. Origem: avaliações do Site (P-01, P-03, P-09), do dono (D-02) e linhas 118 e 125.

**Diário do processo**: numerado, escrito por quem executa cada etapa (subagente inclusive), e o orquestrador registra o que ele mesmo conferiu. Origem: o próprio diário (três números repetidos, linha 105).

Testes: 57 (39 novos), com um mini-produto coerente e outro com um erro plantado de cada família. Prova com 10 pranchas reais: antes, caminho relativo e absoluto davam geometria diferente nas 10 (nenhuma fonte carregada com o relativo); agora dão a mesma.

### v2.16.3 (2026-12-05) — verdade única antes das telas
Da avaliação às cegas do App da aluna (Salles): 4 achados graves, todos de coerência entre telas. Regra nova na seção 5: dados de exemplo e regras de privacidade num arquivo só cada, com um gate de coerência do produto antes da avaliação. `entrega_check.py` ganha `rascunho-na-tela` ("[A DEFINIR]", "preço a confirmar", TODO no texto visível). `gen_images.py` roda com a entrada padrão fechada (sem terminal o Codex esperava até o timeout).

### v2.16.2 (2026-12-05) — o que o build do App da aluna (Salles) achou
- `gen_images.py`: o prompt não pede mais para salvar o arquivo (o Codex chamava outra ferramenta e esperava aprovação até o timeout de 420 s); aceita `ref` (imagens de referência) por item.
- `shift_check.py`: arquivo temporário por processo; as fatias de `--parte` rodando em paralelo escreviam no mesmo.
- `check_links.py`: pacote de um idioma só não exige seletor.
- Índice não é landing: `Main` com `data-indice` fica fora de `entrega_check.py` e `imagens_check.py`.

### v2.16.1 (2026-12-05) — diário do processo
Pedido do Carlos: "faz changelog do que está acontecendo no processo de usar a Forja, pois quero estes dados para termos análises e corrigir a skill". Todo run mantém `state/forja-log.md` (quando, etapa, esperado, aconteceu, custo, causa, correção), cobrado pelo `entrega_check.py`. Com história, as páginas Paridade e Mapa de features do último pacote são lidas primeiro. `fontes_check.py` resolve a `prova` relativa à pasta do build.

### v2.16.0 (2026-12-05) — fontes e legado, portão do workflow, figuras sem boneco
Nasceu da revisão do Salles Platform (a primeira rodada grande com a v2.15.3) e do que o Carlos disse em 05/12: "sempre que cria uma nova versão algo se perde, uma tela boa, uma foto legal, um flow", "me liste os documentos, files e conversas que você vai analisar", "imagens de bonecos têm que ter qualidade", "por que você não tem acesso ao meu Codex?". Todos os gates por prancha davam 0 FAIL e o pacote tinha 5 áudios e 4 PDFs sem ler, features encolhidas, passos pulados e metade da landing.

Não perder nada:
- **Fontes e legado** (`references/fontes-e-legado.md`, `scripts/fontes_check.py`): passo 0 da seção 0.0. Produto com história (qualquer artifact, conversa ou build anterior, com qualquer nome) não é produto novo. Toda fonte entra em `state/fontes.json`, lida com prova; a lista vai para o usuário e o build espera o "ok". Cada prancha antiga ganha destino, o mapa de features vira o escopo (feature do v1 sem tela ou flow é falha; feature que encolheu pede motivo) e o que o usuário elogia entra em `guardados.json`.
- **Pacote grande em vários canvases**: acima de 150 pranchas, um canvas por superfície mais Produto, Design System e índice.
- **Onde o build mora**: guardado fora da sessão no fim de cada rodada, com o lugar dito na entrega.

Provar que os passos aconteceram:
- **Portão do workflow** (`scripts/entrega_check.py`): cada passo deixa um arquivo (referências visuais com 3 concorrentes de fora, simplificar com contagens, gridlines fechado, anti-slop, avaliação às cegas). Confere também a landing por `data-sec` e o menu sem seção, a amostra do app com uma história só (`data-cenario`), página de doc quase vazia, slide pela metade e, na fase final, handoff enviado, lista de produtos, Fontes, pergunta do protótipo e onde o build ficou.

Figuras e Codex:
- **Rota da nuvem antes de desistir** (`preflight.py`: `codex_nuvem`): a ponte não alcançar o Mac não é "Codex inacessível". O login por código roda em segundo plano de verdade. Trocar de rota é escolha do usuário (`codex_escolha`); sem ela, `imagens_check.py` falha.
- **Nenhum boneco desenhado** (`imagens_check.py`: `figura-desenhada`): corpo ou pessoa em SVG em qualquer prancha. Anatomia com o grupo destacado em pontos medidos e inventário de figuras com o veredito de quem olhou (`--figuras`).

Gates corrigidos:
- `check_links.py`: qualquer conjunto de idiomas (`--langs`, `--screen-base`, `--doc-base`); doc com contagem diferente por idioma pede `--doc-pages` numa falha só; diz quantas pranchas existem num idioma só. Antes era fixo em EN · PT · DE (442 falsos problemas no Salles).
- `overlap_check.py`: `moldura-sobre-texto` (celular ou tela de mockup cobrindo título ou rodapé).
- `shift_check.py`: `--parte i/n` para rodar em fatias paralelas; amostra não é gate.
- `slop_check.py`: o mesmo gradiente em mais da metade das pranchas vira um aviso só (`gradiente-no-kit`).

### v2.15.3 (2026-12-04) — pré-voo, 5 opções, ajuste sem versão, leis do produto, protótipo no fim
Nasceu da análise do Empore (a primeira rodada com a v2.15.2) e dos pedidos do Carlos de 04/12: "ajustes não criam versão nova", "5 opções de design, vibrantes e elegantes", "checar se tem tudo antes de começar (um amigo pode não ter Mobbin)", "o app todo, mobile e web, tirando as dúvidas antes" e "um HTML fiel às telas para verificar a navegação, só no final".

Fluxo:
- **Pré-voo e escopo** (`references/preflight-e-escopo.md`, `scripts/preflight.py`): antes de tudo, checar a máquina e as ferramentas (tipos de artifact, subagentes, Chrome + Mobbin, Appllama, Codex no computador do usuário) e fazer **uma** pergunta. Ela cobre as superfícies (app completo mobile + web por padrão, só web, só mobile) e, para cada ferramenta que falta, dar acesso, usar outra coisa ou pular.
- **5 opções de design** (`references/opcoes-de-design.md`, `scripts/seletor.py`): no lugar das 4 paletas. São 2 vibrantes, 2 elegantes e 1 da casa, a partir dos concorrentes, com a tela-chave real e um piso de refinamento. As 3 direções de estrutura vêm depois, no estilo escolhido.
- **Ajuste não cria versão nova** (`atualizar-produto.md` §0b): mesmo artifact, mesmo link, cópia de `project/` antes e paridade antes → depois. Versão nova só a pedido explícito e confirmado.
- **Protótipo navegável no fim, só se pedido** (`references/prototipo-navegavel.md`, `scripts/prototipo.py`, `scripts/forja_runtime.js`): HTML fiel às telas, com a lógica de cada prancha. A checagem dá link quebrado e erro ao tocar (FAIL) e telas inalcançáveis ou sem saída (lista).

Provar que funciona:
- **Leis do produto** (`references/leis-do-produto.md`, `scripts/leis_check.py`): as regras de negócio viram leis sobre todo o domínio, com autoridade no PRD, observação, checkpoint, modelo independente e o defeito a pegar. O `LEIS.md` é a entrada do TanStack Oracles (`oracles-design`), e o `CLAUDE.md` ganha a seção "Provar que funciona".
- **Glossário de craft** (`references/glossario/`, cópia MIT do software-craft-glossary; `references/glossario-craft.md`): termo e verificação em estados, notas de flow, leis e handoff.
- **Avaliador às cegas** (§9, passe 6): um subagente que não construiu percorre os flows pelos prints e classifica os achados em P0–P3.

Correções do Empore:
- **Queda de sessão** (1h06 de build, 3 arquivos publicados): publicação em lotes e `state/progresso.md` a cada etapa, com a retomada a partir dele (`fluxo-de-trabalho.md` §3b, `build-e-publicacao.md`).
- **Itens de paridade em alemão no doc EN e PT**: novo gate `traducao_check.py`.
- **Preço com imposto ao lado de preços sem**: cada preço registra com ou sem imposto, a periodicidade e o plano, e a matriz usa uma base só.
- **Mobbin não pesquisado** (o subagente não tem o Chrome): a pesquisa passa a ser do orquestrador, antes de delegar.
- **Telas, doc e flows sem revisão humana-like**: entra o avaliador às cegas.
- **Imagens como espaço reservado**: as rotas agora passam pelo pré-voo (`device_bash` no computador do usuário, ChatGPT no Chrome dele, ou pular).
- **Cópia antiga da skill na conta**: carregador em `docs/forja/skill-da-conta/SKILL.md`, que clona o ramo e segue o `SKILL.md` completo.

Acabamento visual (skill nova `ui-craft`, mesmo dia):
- Direção de arte pode partir do `tokens.py` da ui-craft (escalas OKLCH, cinzas tingidos, tipo, espaço, raio, sombras, claro e escuro, contraste checado).
- §9 e o passe anti-slop rodam o `auditar.py` da ui-craft nas telas-chave (desktop, celular e escuro), com o id da regra em cada achado.

Lentes automáticas (right-word v2, mesmo dia):
- Depois do PRD, cada épico passa pelo `lentes.py` da right-word: traços da feature (pagamento, reserva, offline, lista, exclusão, colaboração, integração, job, regra…) → lentes com decisão padrão e Verify. Sem rodada de perguntas; só "Em aberto" vai para o dono, já com o padrão.
- As decisões alimentam as notas de dev dos flows, os estados, os ADRs do ARD e os critérios de aceite; o handoff ganha `LENTES.md` e a instrução de instalar a right-word no repo do produto (`instalar.py`), com o bloco "Lentes" no `CLAUDE.md`.

Vocabulário (entrou no mesmo dia, com a skill nova `right-word`):
- `references/glossario/forja-extra.md`: 54 termos que o glossário não tinha, da lista de 57 palavras do @chenchengpro e das duas séries de cards dumb→smart do @vineerpasam (código e UI) (idempotency, invariant, tracer bullet, blast radius, response time limits, undo over confirm, tabular numerals, time to value…). Cada termo traz Prompt, Verify e onde entra na Forja. O `leis_check` aceita os termos nas leis.
- O arquivo é gerado pela `right-word` (`scripts/gerar.py --forja`), que é a fonte única.

ibelick/skills (MIT, entrou no mesmo dia):
- `extract-taste` nas 5 opções: os concorrentes viram valores medidos (paleta com fatias, fontes, escala de tipo, regras com número), não impressões. Sem ela, prints e CSS lidos a olho com `≈`.
- `photographing-software` + `device-frames`: a foto realista do produto num aparelho, opcional, para a capa do pitch, o hero da landing e a loja.
- `create-design-md` e `improve-ui`: produto que já existe em código (ex.: Vilonio) parte do design real e de uma auditoria com prova (`atualizar-produto.md` §0c).
- `fixing-accessibility`, `fixing-motion-performance`, `fixing-metadata` e `baseline-ui`: entram nas skills recomendadas do `CLAUDE.md`.
- Código de terceiros: só roda com o ok do usuário. A geometria nova dos aparelhos (iPhone 17/18 com 402×874) **não** mudou o padrão de 390×844; fica para decisão do Carlos.

Imagens e figuras (pedido do Carlos depois do Heimo, que saiu com 0 imagens e figuras em CSS com cara de clipart; o login do Codex foi pedido só no fim do build):
- **Codex por padrão** (`references/figuras-e-imagens.md`): com o Codex logado, toda figura grande é imagem gerada (hero, boas-vindas, estado vazio, objeto central como figura híbrida, capa do pitch, fundos da loja; 10 a 16 por pacote). Sem Codex, SVG no padrão mínimo; nunca clipart.
- **Figura híbrida**: a imagem é o fundo, e os estados são botões HTML em pontos medidos (`pontos.json`).
- **Login no começo**: o pré-voo só marca `ok` serviço logado e respondendo (`codex login status`, Mobbin abrindo a busca, Chrome respondendo); o login do Codex na nuvem acontece no pré-voo e as imagens são geradas logo depois da opção escolhida.
- `imagens_check.py`: superfícies obrigatórias sem imagem gerada = FAIL com o Codex ok (no Heimo, 6 FAIL); `slop_check.py`: `hifen-em-titulo` ("1º an-dar") e clipart no catálogo anti-slop.

Gates e scripts:
- `shift_check.py` (base: `fix-layout-shift`, Emil Kowalski): CLS ao carregar e, depois de cada toque, controle que muda de tamanho ou sai do lugar, e conteúdo acima que se mexe. Roda as pranchas com a lógica delas.
- `slop_check.py`, regras do Frontier Design Benchmark (Contra Labs): `eyebrow`, `italico-no-titulo`, `secao-numerada` (landing e pitch) e `seta-em-link`.
- `checklogic.js`: os handlers recebem um evento falso (`target.value`, `preventDefault`), e `onInput`/`onChange` param de dar falso erro.
- `estilo-base.md`: vidro como material (blur pela incerteza do fundo, `saturate` obrigatório no claro) e a escada de durações (150/200/300 ms, página 260 ms), do glass-package (MIT).
- **Testes**: `tests/fixture.py` (produto de teste com defeitos plantados) e `tests/rodar.py` (15 testes; cada gate novo pega o seu defeito, as telas boas passam e os gates antigos continuam rodando).




### v2.15.2 (2026-11-27)
- `prints.py` aceita `uid` com e sem `.png` no índice antigo, para não trocar ids de prints já usados no deck. Achado no Salles V5.1.

### v2.15.1 (2026-11-27)
- Correção: o `CTX_JS` do `overlap_check.py` lia `process.argv[1]` (o próprio script) em vez de `process.argv[2]` (a prancha). Com isso, o estado de `renderVals()` nunca entrava, e os gates de sobreposição, barras e truncamento mediam as telas sem estado. Achado no Salles V5.

### v2.15 (2026-11-27) — versões sem perder conteúdo, barras e dobra, deck a partir dos prints
Nasceu no Salles Club. Foram 4 versões em 5 dias, mais de 500 pranchas e um deck de 73 slides para reunião com o cliente. As reclamações do usuário viraram regra: "não quero a cada versão perder conteúdos", "quero os artifacts organizados", "imagens do celular encavaladas, telas cortando" e "diagramas feios".
- Novo `references/versoes-e-paridade.md`, que cobre:
  - alinhar o que vai ser entregue antes de começar;
  - inventário das versões anteriores e Mapa de features (feature pedida em reunião sem tela = falha);
  - versão nova em artifacts novos, com títulos `<Produto> · V<n> · <superfície>`, páginas em ordem fixa e um artifact "Índice de entregas";
  - paridade com status fechados;
  - barras fixas ocupando espaço no fluxo e encaixe da dobra;
  - prints com id estável e deck a partir deles (chave → id do print, caixa na proporção do print, nada encavalado);
  - diagramas medidos (grid, nós com altura automática, conectores ortogonais com raio limitado);
  - marca com pessoa real (só molduras);
  - tema por plano.
- Novos scripts:
  - `bars_check.py`: barras e dobra; no Salles foram 323 achados → 0;
  - `trunc_check.py`: truncamento; 27 → 0;
  - `parity_check.py`: rascunho e validação do mapa de paridade;
  - `prints.py`: prints 2x com `index.json` estável e versões longas;
  - `deck_check.py`: área segura, cover que corta, imagem cortada, celulares encavalados;
  - `_common.py`: base comum.
- SKILL.md: descrição cobre "versão nova"; §9 ganha os gates de barras, truncamento, paridade e deck; tabela de referências e de scripts atualizada.
- README reescrito: o que a skill entrega, como roda, tabela de todos os scripts e comparação v1 × v2.

### v2.14 (2026-11-24) — sobreposição vira gate
- Achado no Corner: a tabela de “Quem vê o quê” usava `class="tbl pm"`; `.pm` é o marcador de progresso global (absoluto, com translateX), e a tabela cobria a barra lateral. Nenhum gate via, porque overflow e botões medem bordas, não camadas.
- Novo `scripts/overlap_check.py`: renderiza com o preview (holes escapados) e marca texto sobre texto (caixas de texto visíveis que se cruzam, fora de pais comuns, tolerância de 2 px), controle sobre texto e elemento absoluto/fixo com tabela ou lista cobrindo texto de fora. Ignora badge, knob, celular do pitch, camadas (dialog, sheet, menu, toast, dock, abas, painel lateral) e mede só a parte visível de texto cortado por overflow.
- SKILL.md §9: o gate entra nas checagens, com a regra de nomes de classe com prefixo da tela.
- Rodado no Corner (0 FAIL após renomear `pm`, `kv`, `wk`, `.d`, `h2`, `.msgb` e um rótulo de segmento), Lumbo e Mossy (0 FAIL) e Salles (3 FAIL reais: pílula de prazo sobre o nome da treinadora em Pedidos de troca; não corrigido, só relatado).

### v2.13 (2026-11-24) — hole é texto e idioma congelado
- Achado no Mossy: o `<svg>` do ícone ia como valor de hole (`{{ x.i }}`); o runtime escapa e o código aparecia na tela. A pré-visualização local não escapava, então nenhum gate viu.
- `preview.py`: escapa todo hole, como o runtime.
- Novo `scripts/holes_check.py`: hole de texto cujo valor no bloco de lógica é HTML → FAIL. Ícone por item vai no template, escolhido por classe (`ic-{{ x.c }}`) ou `sc-if`.
- Novo `scripts/i18n_check.py`: lista com `T()` no topo do módulo congela o idioma da importação (EN/DE saíam em PT). Use função ou `lambda`.
- SKILL.md §9: os dois gates entram nas checagens.

### v2.12 (2026-11-24) — acabamento do Stageshow em todas as telas
- `estilo-base.md` §5b: o acabamento do Stageshow (respiro ≥ 12 px, nada a 1–3 px, título+subtítulo como um item, rótulo centrado na letra, controle que abraça o conteúdo, colunas alinhadas, um número grande, um conjunto de ícones, IA sem brilhinho, toda mudança se move) vale no app inteiro, mobile e web. O enquadramento continua só na vitrine.

### v2.11 (2026-11-24) — Stageshow, Impeccable, Solid Glass e outras fontes
- Novo `references/vitrine-stageshow.md` (Stageshow, Benji Taylor, MIT): enquadramento de UI de mentira para pitch, landing, bento, cards e teaser; 3–7 palavras reais; herói saindo pela borda com satélites; regras de bento; loop de 10–16 s com pôster.
- `anti-slop.md`: catálogo do Impeccable (eyebrow proibido, cartão fantasma, faixa lateral, sombra dura, texto em gradiente, bege por reflexo, ponto pulsando, mola em rotina, travessão demais, slogan "não X, Y", superfícies do navegador com tema) e onde a Forja diverge; crítica com rubrica (carga cognitiva, Nielsen 0–4, P0–P3), revisão de movimento e checagem de originalidade.
- `estilo-base.md`: vidro com espessura em 3 níveis e estado único (Solid Glass); escuro sem saturate.
- `slop_check.py`: texto-gradiente, sombra-dura, faixa-lateral, mola-overshoot, travessao-demais, contraste-forcado, cartao-dentro-de-cartao.
- SKILL.md: pitch e landing usam a vitrine; fontes externas listadas (aiforui.dev, MengTo/skills, Open Design).

### v2.10 (2026-11-24) — cor primária própria por produto
- O preto virou identidade do Salles Squad; o Carlos pediu cores novas para o Mossy. Agora cada produto tem a sua primária, escolhida pelo usuário entre 4 paletas aplicadas numa mini tela, sem repetir produtos anteriores (`docs/forja/paletas-usadas.md`).
- `estilo-base.md`: tabela da base, §9.0, regra de marcador de "feito" e checklist atualizados.

### v2.9 (2026-11-23) — papéis, configurações em 3 níveis e página de IA
- `padroes-ui.md` §9: papéis como conjuntos de permissão (uma pessoa, vários papéis; registro profissional libera o que a lei reserva); configurações em 3 níveis (plano → equipe → usuário) com limiares ajustáveis; perguntar cedo se o produto é de um cliente ou de muitos (multi-tenant desde a v1).
- `padroes-ui.md` §10: features de IA numa página própria, uma linha por feature, com onde roda, guarda, quem aprova e onde liga/desliga; regras (nunca prescreve, estimado marcado e editável, aprovação humana, estatística em código).

### v2.8 (2026-11-23) — padrões das bibliotecas na skill e pesquisa de flows
- Novo `references/padroes-ui.md`: régua numérica, stepper; gráficos (linha de base pessoal, heatmap com Semanal/Mensal/Anual, anel com parciais, barras por período, barra empilhada); quadro "precisa de você · em andamento · feito"; estados de espera e de IA; microinterações por gesto; anatomia de componente com `data-slot` e `prompt.md`; o que não trazer.
- `flows.md` §1: checklist de cobertura por categoria (entrada, núcleo, comunicação, pagamento, perfil, estados). Nova §1b obrigatória: antes de cada flow, 3–5 flows reais no Mobbin (Chrome do usuário, URL de busca de flows) e no Appllama; notas em `build/referencias_flows.py`; sticky "Referências" na página; comparar passos e ramos. Sem copiar telas.
- SKILL.md: 4b e tabela de referências apontam para os dois.

### v2.7 (2026-11-23) — constância de UI e bibliotecas de referência
- Feedback do usuário no Salles Squad: rótulos de botão quebrando em duas linhas e alinhados à esquerda; check verde na lista de exercícios e preto nas séries.
- `estilo-base.md` §5: rótulo de botão centralizado e numa linha (empilhar ou encurtar quando não cabe, conferir em alemão); um marcador de "feito" só (tinta + check branco), verde só em status com texto. Checklist com o portão de botões no navegador.
- Nova §11: o que pegar de libraries.dev, pro.beui.dev, uiarc.dev, bencho.dev, boardui.com, affectui.com, kobra.systems e ui.watermelon.sh.
- `design-system.md`: README de componente com anatomia (partes nomeadas e `data-slot`).

### v2.6 (2026-11-23) — design system com craft
- Novo `references/design-system.md` (craft-system/setup/sync de diego3g/craft, MIT): fundamentos por papel, regras de interação únicas, componentes com matriz de estados e índice; artifact do tipo Design System + instalado no canvas (`project/ds/…`, `designSystems`) + páginas "Design system" + `var(--token)` nas telas + auditoria de hex soltos.
- SKILL.md: entregável 1b.

### v2.5 (2026-11-23) — app completo e flows
- Novo `references/flows.md`: inventário de telas a partir do PRD (`build/inventario.py`), página do app completo (mobile e desktop), uma página por flow no padrão do AutoFolio (linhas: caminho principal, ramos/estados, alternativos; tela inteira por passo com o alvo marcado; sticky com ação → resultado, regra e falha; links de protótipo; perguntas no fim) e mapa de flows. Feature nova = página "<Feature> (aprovar)".
- SKILL.md: entregável 4b; app completo e flows só no idioma-base.
- O padrão visual do Salles Squad v3 (v2.3–v2.4) fica como padrão da Forja v2.

### v2.4 (2026-11-23) — detalhes (Emil/Apple/Appllama), vidro de verdade, login
- Feedback do usuário no Salles Squad v3 (nota 8): CTA preto dentro de cápsula com aro cinza, seleção de plano encostando na borda e cinza chapado, tab bar "branca" e não de vidro.
- `estilo-base.md`: receita de vidro com aro de luz e conteúdo por trás; tab bar iOS 26 (ativo em pílula clara, rótulos); CTA sólido flutuando sozinho; nova §5 "Detalhes" (raio concêntrico, seleção inset, uma borda só, press, easing, tipo, números, plural, datas); nova §6 fluxo de entrada (boas-vindas → entrar → código); nova §8 pesquisa no Mobbin/Appllama antes da tela-chave; checklist ampliado.
- SKILL.md: tela 6 passa a incluir o fluxo de entrada (6a–6c); §4.5 pede pesquisa antes e detalhes depois.
- Fontes: emilkowalski/skills (emil-design-eng, apple-design, ui-cheatsheet; MIT), Appllama skills (MIT), Mobbin (padrões de Revolut e Lightyear, sem copiar).

### v2.3 (2026-11-23) — base visual padrão: minimal nativo com vidro
- Novo `references/estilo-base.md`: padrão de todo pacote, na linha do app novo do Claude (nov/2026), Revolut, Flighty e iOS 26. Fundo cinza frio quase branco, Inter/Geist na interface, serifa só em display, vidro obrigatório no cromo flutuante (topo, tab bar, barra de baixo, sheets, menus) e proibido no conteúdo, listas sem cartão por linha, número-herói por tela, ação primária em tinta.
- Seção 4 reescrita: a variação entre produtos acontece dentro da base (acento, marca pequena, serifa de display, fotografia, número-herói, modo). Estilo fora da base só com pedido do usuário.
- Proibidas fontes manuscritas (Caveat e afins): o usuário achou ilegível a nota manuscrita do Salles Squad v2. `slop_check.py` dá FAIL nelas e avisa vidro em conteúdo ou navegação sem vidro.

### v2.2 (2026-11-22) — passe anti-slop
- `references/anti-slop.md`: contrato de design (um acento, uma família de cinzas, escala de raios, um conjunto de ícones, um rótulo por ação, exceção só com porquê), catálogo do que é slop, regras de copy e de interface, metas e portão de 6 perguntas.
- `scripts/slop_check.py`: contagens objetivas nos `.dc.html` (matizes, violeta, gradiente de lavagem, vidro, raios, emoji, rótulos, `...`, aspas, `transition: all`, foco, zoom, `img`, botão de ícone, campo sem rótulo, `onclick` em div, fade no scroll, palavras e frases de slop em EN/PT/DE, resíduo).
- Seção 9 ganha o passe 4 (anti-slop) entre pior caso e auto-revisão; contrato no `design_brief.py`; `DESIGN.md`/`CLAUDE.md` do handoff levam o contrato e a revisão Vercel para o código.
- Fontes: uizze anti-ui-slop (Apache-2.0), ThinkUI (só a ideia, reescrita), Taste Skill (MIT), Vercel Web Interface Guidelines (MIT), Emil Kowalski (MIT, já integrado).
- Testado no Salles Squad v2: 193 artboards, 1 FAIL real ("Unlocks" no doc EN), corrigido; 7 WARN legítimos (shimmer do carregando e fundos das screenshots de loja).

### v2.1.1 (2026-11-22) — aprendido no Salles Squad v2
- Imagens do Codex publicadas como assets do canvas (`/_blob/<id>`), com o mapa em `build/img_blobs.json`. Imagem solta em `project/img/` não aparece.
- Nomes das ferramentas de artifact do servidor `claude-artifacts` (`create_from_type`, `publish_files` em modo patch, `upload_asset`).
- O Codex do Mac do usuário está sempre autorizado. O `device_bash` remoto é uma VM Linux e não chega nele: use device-auth na nuvem.
- Nota de layout: rótulos com `nowrap` em tabelas de 390 px.

## v2.1 (2026-11-22)

- **Imagens com o Codex CLI** (seção 4.6): fotos, cenas e modelos 3D gerados com a geração de imagem do Codex do usuário, no lugar de silhuetas e placeholders. Script `scripts/gen_images.py` e `references/imagens-codex.md` com rotas (Mac, nuvem com `codex login --device-auth`, espaço reservado), prompts e regras.

## v2 (2026-11-22)

A v2 parte da v1 e acrescenta etapas antes das telas (produto e nome), durante (direções e estados) e depois (qualidade, lançamento e handoff). Nada da v1 foi removido.

**Antes das telas**

- **0.1 Produto**: skill `produto` em modo rápido. Dor com evidência, ICP, aha e evento de ativação, preço, retenção, canal, hipótese mais arriscada e veredito Construir, Ajustar ou Parar.
- **0.2 Nome**: skill `nome` em modo rápido. Torneio, checagem em PT/DE/EN e sinal de disponibilidade; top 3 no overview.
- **Checagem por outro agente**: um subagente confere cada afirmação de pesquisa na fonte antes do conteúdo.

**Design**

- `design_brief.py` (formato DESIGN.md do craft) junto da direção de arte.
- **4.5 Três direções da tela-chave** em eixos de estrutura, com protótipo e seletor (prototype do Emil Kowalski) e parada para escolha.
- Coreografia de motion: papéis, escalonamento que encolhe, uma entrada por contêiner, saídas mais curtas.
- Base mobile-native no kit de CSS.

**Telas**

- Tela 6 vira **onboarding ativo** e tela 7 vira **upgrade no limite**.
- **Página Estados** com catálogo por tela e **pior caso** da lista.

**Conteúdo**

- Taxa de ativação nos objetivos do PRD; canal principal e 10 primeiros pagantes no PRD e no slide 8.
- Opção de stack Expo + Expo UI para app de consumo mobile-first.
- Evento de ativação e de upgrade no ARD.

**Verificação**

- Passes em ordem: simplificar, gridlines, pior caso, auto-revisão por grupos.

**Depois dos portões**

- **Página Lançamento**: 6 screenshots de App Store e storyboard do teaser (`teaser.json` para a skill `ads-video`).
- **Handoff**: `DESIGN.md`, `PRD.md` e `CLAUDE.md` para o Claude Code.
- Regras novas a partir das correções do usuário, propostas como edição da skill.

**Arquivos novos**: `references/estados-e-qualidade.md`, `references/lancamento-e-handoff.md`.

**Fontes**: [craft](https://github.com/diego3g/craft), [emilkowalski/skills](https://github.com/emilkowalski/skills), [gridlines](https://github.com/pritamux/gridlines), [impeccable](https://github.com/pbakaus/impeccable), [revenue-centric-design](https://github.com/heliocosta-dev/revenue-centric-design) e o [levantamento dos salvos do X](../referencias/2026-11-skills-salvas-no-x.md).

## v1 (2026-10-20)

A Forja que gerou mais de 30 pacotes: pesquisa, 9 + 9 telas com motion, doc A4 em 6 seções, pitch de 14 slides, EN · PT · DE, direção de arte própria por produto, subagente por produto, portão do pitch e atualização no mesmo link. Congelada em `skills/design/forja-v1/` e na commit `64941bb`.

## Snapshot do claude.ai

A cópia da Forja que estava salva na conta do claude.ai antes da v2 (mais simples que a v1 do repositório, com as edições de 22/11 vindas de craft, emilkowalski/skills e gridlines) está em [`snapshots/forja-claude-ai-2026-11-22.SKILL.md`](./snapshots/forja-claude-ai-2026-11-22.SKILL.md).

## Como voltar para a v1

- **No chat**: diga "usa a Forja v1". A skill `forja-v1` existe ao lado da `forja`.
- **No claude.ai**: a skill `forja-v1` fica salva na sua conta junto da `forja`. Para voltar de vez, troque o conteúdo da `forja` pelo SKILL.md de `skills/design/forja-v1/`.
- **No repositório**: `git checkout 64941bb -- skills/design/forja` restaura a pasta da v1 no lugar da v2. Para ter uma tag: `git tag forja-v1.0 64941bb && git push origin forja-v1.0`.
- **Instalação via skills.sh**: `npx skills@latest add CarlosZiegler/zietec-skills --skill forja-v1`.
