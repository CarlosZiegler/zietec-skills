# Brief para o subagente: produto novo

Modelo do prompt que o orquestrador manda a um subagente para construir **um** pacote Forja. Troque `<…>` e mantenha o resto. `<WS>` é a pasta de trabalho da sessão (scratchpad); `<forja>` é a pasta desta skill.

---

Construa e publique o pacote Forja v2 completo de UMA ideia nova: Direções (as 5 opções de design com a escolhida marcada + 3 direções de estrutura), Mobile (9 telas), Desktop (9), Estados, o **app completo e os flows** nas superfícies <app completo mobile + web | só web | só mobile>, Pitch (14 slides), Documentação de Produto (A4, 6 seções + anexo Leis do produto) e Lançamento, **em EN · PT · DE desde o início** (Direções, Estados, App completo, Flows e Lançamento só no idioma-base), com seletor de idioma, num canvas novo do tipo Design. Gere também os arquivos de handoff (`DESIGN.md`, `PRD.md`, `LAWS.md`, `CLAUDE.md`). O protótipo navegável **não** é seu: ele vem no fim, só se o usuário pedir.

## Leia primeiro, nesta ordem

1. `<forja>/SKILL.md`, a skill autoritativa. Siga à risca, principalmente a seção 4 (direção de arte própria), a 7 (portão do pitch) e a 8 (idiomas).
2. `<forja>/references/build-and-publishing.md`: motor, verificação, publicação e notas aprendidas.
2b. `<forja>/references/states-and-quality.md`, `<forja>/references/launch-and-handoff.md`, `<forja>/references/flows.md`, `<forja>/references/product-laws.md` e `<forja>/references/craft-glossary.md`.
2c. `<WS>/state/preflight.json`: o que existe e o que o usuário mandou pular. Ferramenta `falta` ou `pulado` não se usa; diga na entrega o que isso tirou.
3. `<forja>/scripts/`: ferramentas reutilizáveis.
4. Referência de código, se existir na sessão: `<WS>/forja/<produto-mais-recente>/build/`. Reaproveite a **mecânica** (preview, medição, paginação, verificação, lógica, i18n), **não o visual**.
5. A documentação do tipo Design que o `quickstart` devolver (`format.md`, `print.md`).

## Pasta

`<WS>/forja/<slug>/build/` com o motor e `<WS>/forja/<slug>/project/` vazia.

- Crie `brand.py` com os tokens próprios e reescreva os componentes de que precisar.
- No fim, procure sobras de produtos anteriores (nomes, fontes, cores) em `build/*.py project/`; o resultado deve voltar vazio, salvo menção justificada.

## A ideia

<Descrição completa: produto de referência (link e fatos), versão proposta, fluxo, mercado, quem paga, preço de referência.>

**Núcleo já comunicado ao usuário (mantenha):** <bullets do overview>

**Correções já comunicadas (aprofunde com pesquisa):** <concorrente direto, PI, regra legal…>

**Pesquise (2 fontes para afirmação legal; preços com fonte; nada inventado):** <lista específica>

**Brief de produto (etapa 0.1, mantenha):** <cole o `product_brief.py` ou o resumo: ICP, aha, evento de ativação, preço, retenção, canal, hipótese mais arriscada, veredito>

## Idiomas e público

- Telas: idioma-base <EN|DE|PT>, com os outros 2 pelo seletor. Alemão "<du|Sie>" (consumidor: du; B2B: Sie).
- Pitch e doc: base PT, com EN e DE. Público do pitch: <sócio ou mentor>. Contato só "<Nome do usuário>", nunca e-mail.

## Telas

<O que as 9 telas mobile e as 9 desktop devem cobrir neste produto, com no mínimo 3 interações reais. Se houver 3D ou gráfico, peça CSS 3D / SVG, sem CDN.>

## Nome

<Nome escolhido na etapa 0.2 e as 2 alternativas.> Use o escolhido em tudo. Se não houver nome ainda, rode a skill `nome` em modo rápido (ou: curto, funciona em EN/DE/PT, checagem de conflito na App Store e na web, DPMA/EUIPO [A DEFINIR] sem busca formal, conotações nos 3 idiomas) e justifique.

## Direção de arte (caprichar)

Opção de design escolhida pelo usuário (`design-options.md`): <nome, família, paleta por papel com hex, fontes, forma, superfície, motion>; `out/options.html` e `build/options.py` estão em `<WS>`. As 5 entram na página Direções, com a escolhida marcada. Referências de concorrentes e de flows já pesquisadas pelo orquestrador: `build/visual_references.py`, `build/flow_references.py` (o Mobbin é do orquestrador; você não tem o Chrome do usuário). Pode refinar, mas:

- evite o "conjunto a evitar": leia o `brand.py` de todos os produtos anteriores e não repita fonte + paleta + arquétipo;
- meça o contraste por script; alvos ≥ 44 px (≥ 48–56 px quando a mão está ocupada ou o público é infantil); sem emoji e sem gradiente de fundo.

## Direções

<"Pare nas direções": construa as 3 direções da tela-chave (SKILL.md 4.5), devolva o `directions.html` e a tabela de eixos e espere a escolha. Ou: "Siga a recomendada" (lote ou usuário ausente).>

## Estados, onboarding e upgrade

- Marque o catálogo de estados por tela e desenhe a página Estados, com o pior caso da lista.
- Tela 6 = onboarding ativo até o evento de ativação; tela 7 = upgrade no limite com os 3 planos.

## Imagens e figuras

Codex: <ok · rota | faltou: alternativa escolhida>. Com o Codex ok, as figuras grandes são **imagens geradas** (`figures-and-images.md`): hero da landing, boas-vindas, estado vazio, objeto central do produto como figura híbrida, capa do pitch e fundos da loja, de 10 a 16 no total. Nada de figura com cara de clipart. Gate `images_check.py` com 0 FAIL.

## Leis do produto

`build/laws.py` com as leis (aprovadas: <lista> · propostas: <lista>), em `product-laws.md`. Anexo "Leis do produto" no doc, nos 3 idiomas; a lei que vale num passo de flow aparece no sticky dele; `LAWS.md` gerado por `laws_check.py --md`.

## Verdade única e coerência (obrigatório, antes da primeira tela)

`build/scenarios.py` com `PESSOAS`, `FATOS` e `FLUXOS` (e `MATRIZ` e `SENSIVEIS` se há mais de um papel), em `coherence.md`. As telas leem dali. A cada lote, `python3 scripts/coherence_check.py --ws . --project <pastas> --json state/coherence.json` com 0 FAIL.

## Progresso, publicação e diário (obrigatório)

- **Antes de começar**, escreva a seção desta etapa em `state/progress.md` (o que entra, Feito, Falta, próximo passo exato). Atualize a cada passo.
- Publique em lotes com `python3 scripts/batch.py <canvas> <lote>`; logo depois de cada publicação, `batch.py … --mark <versão>` e uma linha com a hora no `CHANGELOG.md` do projeto. Detalhe em `resuming-and-publishing.md`. Se você for interrompido, quem retomar começa por esses arquivos.
- **O diário é seu também**: cada desvio do que a skill manda (script que deu falso achado, passo que não coube, ferramenta que faltou) vira uma linha numerada em `state/forja-log.md`, na hora, com o trecho do script quando for o caso. Continue a numeração que estiver lá.

## Portões (obrigatórios)

- Renderize e **olhe** os 42 slides: matriz sem "?", 8 riscos visíveis, Gantt visual, próximo passo com data posterior a hoje, nenhum miolo vazio ou texto cortado.
- Doc: todas as páginas com `main.scrollHeight ≤ 948` nos 3 idiomas.
- Telas: `checklogic.js` passa em todas, links e seletor corretos, sem overflow; `shift_check.py` (saltos), `translation_check.py` (nada de outro idioma, `--keep state/do_not_translate.txt`) e `laws_check.py` com 0 FAIL. Informe quantas pranchas, trechos e leis cada um mediu.
- Passes de qualidade feitos, nesta ordem: simplificar, gridlines, pior caso, anti-slop (`scripts/slop_check.py` da skill, sem cópia em `build/`, até zerar os FAIL + as 6 perguntas de `references/anti-slop.md` em `build/anti_slop.md`), auto-revisão. Guarde o que mudou.
- Contrato anti-slop no `design_brief.py` antes da primeira tela.
- Lançamento: 6 screenshots 1290×2796 e o storyboard; `teaser.json` no formato do `ads-video`.
- Handoff: `DESIGN.md`, `PRD.md`, `LAWS.md`, `CLAUDE.md` em `build/handoff/`. O avaliador às cegas (SKILL.md §9, passe 6) é do orquestrador: deixe o material pronto com `screenshots.py <canvas>=<pasta> --flows build/scenarios.py --out out/evaluation[-<canvas>]` (`blind-evaluation.md`).

## Publicação

1. `Artifact action=quickstart intent=design design_systems=false` → `type_url`.
2. Publish com `type_url`, `title` = "<Nome> · <descrição curta em PT>" e `auto_open: "after_first_write"`. Siga as instruções do tipo.
3. `project/canvas.json` com 11 páginas: direcoes, mobile, desktop, estados, pitch, pitch-en, pitch-de, doc, doc-en, doc-de e lancamento.
4. Publish com `url` do artifact, `root` = `<WS>/forja/<slug>` e chaves `"project/..."` (em duas chamadas se o tipo pedir `canvas.json` + `Main` primeiro).
5. `action=list scope=files` para confirmar. Não verifique visualmente depois de publicar.

## Retorno (curto, em português)

- URL do artifact.
- Nome e por quê.
- Direção de arte em 2 linhas (hex, fontes, arquétipo, motion) e a direção de estrutura escolhida.
- O que os passes de qualidade mudaram e os estados em aberto.
- Caminhos dos arquivos de handoff e do `teaser.json`.
- 3–5 hipóteses.
- Correções factuais em relação à ideia.
- Contagens por idioma (telas, slides, páginas do doc), app completo (telas, flows, passos), leis (total, aprovadas, propostas), contagens medidas pelos gates e problemas conhecidos.
- Fontes (URLs).
- **Descrição de 1 linha do produto** para a lista de apps.
