# Lançamento e handoff (Forja v2)

Detalhe da seção 10 do `SKILL.md`. Roda depois dos portões, quando o pacote já está verificado.

## 1. Página Lançamento

### Screenshots de App Store

- 6 artboards de **1290×2796** (iPhone 6,7"/6,9"), `L-01` a `L-06`, no idioma-base.
- Cada um: título de benefício em cima (no máximo 2 linhas, 80–96 px), a tela real dentro de uma moldura de iPhone desenhada em CSS (raio externo, ilha, sombra em camadas), fundo na direção de arte do produto.
- Use o HTML interno real da tela mobile, como nos celulares do pitch: sem `sc-if`, `onClick`, `id`, `for` e `href`.
- História na ordem: 1 aha, 2 prova, 3 diferencial, 4 retenção, 5 canal/colaboração, 6 preço ou confiança.
- Títulos falam do resultado, não da feature: "Pronto para a auditoria em 30 minutos", não "Relatórios automáticos".
- Nada de dado pessoal real; marcas fictícias `.example`.

### Foto do produto num aparelho (opcional)

Para a capa do pitch, o hero da landing e a primeira screenshot de loja, uma **foto realista** do app num aparelho (laptop, monitor, tablet, celular), com profundidade de campo, luz de ambiente e acabamento de filme, rende mais que a moldura em CSS. A base é a skill `photographing-software` (ibelick/skills, MIT), e a geometria dos aparelhos vem da `device-frames` (a mesma autora):
- a captura da tela é feita no viewport real do aparelho, em 2×, emulando o dispositivo (não só redimensionando a janela);
- o aparelho e a sala são renderizados em 3D (three.js num navegador headless), e o desfoque é feito pela profundidade;
- o hardware é sem marca e não insinua parceria.
Só com o ok do usuário para instalar o three.js no workspace; sem renderizador 3D, fica a moldura em CSS, e nada de falso desfoque sobre um mockup plano. O resultado é imagem: sobe como asset (`/_blob/<id>`), como as do Codex, e entra no `prompts.json`/`img_blobs.json` com `alt` nos 3 idiomas.

### Storyboard do teaser

- Um artboard `L-07` com 6–8 cenas em grade. Cada cena: miniatura da tela, frase de narração (até 12 palavras), duração e a ação na tela.
- Total de 15–30 s, formato 9:16, primeira cena com o gancho em até 2 s, última com nome + CTA.
- Grave o roteiro também como `teaser.json` no formato de configuração da skill `ads-video` (cenas, textos, durações, telas). Gerar o vídeo é um passo à parte, só a pedido do usuário.

## 2. Arquivos de handoff

Gere em `build/handoff/` (`DESIGN.md`, `PRD.md`, `LEIS.md`, `LENTES.md`, `CLAUDE.md`) e envie com SendUserFile. Não vão para o canvas.

### `LENTES.md`

Cópia do `build/lentes.md`: uma seção por épico com os traços detectados, as lentes, a decisão padrão (ajustada ao produto) e o Verify, mais os itens "Em aberto" com o padrão adotado. No repo, é o registro que o agente de código atualiza quando uma feature muda: `lentes.py -a <nova> --antes <anterior>`, data, o que entrou e o que saiu.

### `DESIGN.md`

```markdown
# DESIGN.md · <Produto>

> Se este arquivo e o código discordarem, o código vence até o dono decidir. Anote o conflito em Perguntas em aberto.

## Produto
## Público e voz
## Clima (palavras + nunca parecer)
## Marca (cores com hex e papel, fontes, logo)
## Referências (pegar / evitar)
## Restrições (plataformas, WCAG, alvos, tema, ícones, motion)
## Contrato anti-slop (um acento, uma família de cinzas, escala de raios, conjunto de ícones, um rótulo por ação, exceções de marca com o porquê; metas do slop_check)
## Tokens
<cores por papel: text, text-muted, surface, fill-1, border, primary, focus, status-*; escala de tipo; espaçamento; raios; sombras; durações e easing>
## Componentes e matriz de estados
## Estados de tela (do catálogo, por tela, com o termo do glossário e o Verify de cada um)
## Direção escolhida (e as descartadas, com o porquê)
## Decisões (data, decisão, porquê)
## Perguntas em aberto
```

### `PRD.md`

O PRD do doc em markdown, no idioma-base: contexto, hipótese central, objetivos (com a taxa de ativação), personas, escopo, requisitos MoSCoW, RNF, regras de negócio, riscos, user stories com critério de aceite e pontos, eventos (ativação e upgrade no limite) e o critério de aceite da v1. IDs iguais aos do doc.

### `LEIS.md`

Gerado, nunca escrito à mão: `python3 <forja>/scripts/leis_check.py build/leis.py --ids state/ids.json --md build/handoff/LEIS.md --lang <base> --produto "<Nome>"` (com 0 FAIL). Uma seção por lei: a frase, autoridade, domínio, o que observar, checkpoint, modelo independente, histórias que importam, o defeito que a lei precisa pegar, a prova e o status. O texto de abertura diz ao agente de código como usar com o TanStack Oracles. Detalhes em `leis-do-produto.md`.

### `CLAUDE.md`

```markdown
# <Produto>

Antes de mexer em UI, leia DESIGN.md. Antes de mexer em escopo, leia PRD.md.

## Stack
<web: TanStack Start + React + TS, PostgreSQL + Drizzle, fila no Postgres>
<ou app: Expo + Expo UI, mesmo backend>

## Comandos
<dev, test, lint, typecheck, e2e>

## Regras
- Tokens só por papel; nenhum hex solto em componente.
- Contrato anti-slop do DESIGN.md vale no código: nada de gradiente de lavagem, emoji como ícone, raio fora da escala, palavra de slop ou rótulo novo para uma ação existente.
- Toda tela com os estados do DESIGN.md.
- Interface em EN · PT · DE; nenhum texto fixo fora dos arquivos de tradução.
- Mudou algo compartilhado: liste as telas afetadas antes.
- Falhe alto: "pronto" só com a verificação abaixo passando.

## Provar que funciona
- **Leis do produto** (`LEIS.md`): para cada lei com prova `oracle`, use o TanStack Oracles (`@tanstack/oracles`; skill `oracles-design`, que parte destas leis aprovadas; para código que já existe, `oracles-explore`). Lei `aprovada` não se pergunta de novo; lei `proposta` precisa do ok do dono. Se o código e a lei discordarem, vale a lei até o dono decidir: nunca ajuste o modelo para bater com a produção. "Corrigido" só com um mutante (o defeito original) que o oracle pega.
- Leis `e2e` e `so-app-real`: viram teste ponta a ponta ou tarefa de verificação no aparelho, listadas no PR.
- Flows: implemente flow por flow (F1…Fn); cada um está pronto quando o e2e percorre o caminho principal e os ramos.
- Estados: cada termo citado no DESIGN.md (Optimistic UI, Skeleton screen, Undo…) tem o seu Verify testado (rede lenta, envio duplicado, offline, rejeição do servidor).
- Polimento, nesta ordem, antes de dizer pronto (skills do Emil Kowalski, `npx skills@latest add emilkowalski/skills`): `break-ui` (pior caso realista) → `fix-layout-shift` (rede lenta, cache frio, 390 e 1440) → `mobile-native` (hover preso, 100dvh, zoom do input, safe area; num aparelho real) → `review-animations` → `emil-design-eng`. No fim de cada sessão, `learn-taste` grava as correções do dono no DESIGN.md.
- "0 falhas" só vale com a contagem do que foi medido (testes que rodaram, telas, leis): zero testes rodados não é aprovação.

## Lentes (right-word)
- A skill está em `.claude/skills/right-word` (instalada com `instalar.py`). O registro por feature é o `LENTES.md`.
- Nova feature ou mudança de fluxo: `python3 .claude/skills/right-word/scripts/lentes.py -a <spec>` (mudança: `--antes <versão anterior>`). Aplique as decisões padrão sem perguntar; "Em aberto" é decisão do dono, já com o padrão.
- Mudou uma decisão: atualize o ADR, o `LENTES.md` e a nota do flow; rode os Verify das lentes que continuam.
- UI no ar: `python3 .claude/skills/right-word/scripts/auditar.py <url> --mobile` antes do polimento do Emil.

## Verificar o próprio trabalho
- Teste e2e do fluxo de ativação (do primeiro acesso ao evento de ativação).
- Screenshot antes e depois em toda mudança de UI.
- Revisão de interface com o `web-design-guidelines` da Vercel (foco, rótulos, `alt`, `transition: all`, `…`, tabular-nums) antes de dizer pronto.
- Itens que só um aparelho real confirma (hover preso, teclado, safe area): listar no PR.

## Skills recomendadas
- web: emil-design-eng, fix-layout-shift, break-ui, gridlines, simplificar-design; ui-sdk.dev para comportamentos acessíveis (popup, seleção, foco, typeahead); de ibelick/skills: `fixing-accessibility`, `fixing-motion-performance`, `fixing-metadata` (títulos, canonical, Open Graph e cards da landing) e, se o projeto usa Tailwind, `baseline-ui`
- produto que já existe: `improve-ui` (ibelick/skills) audita a superfície contra o próprio design e escreve planos de correção sem tocar no código
- app: expo/skills, animate-expo, mobile-native, gestures
- verificação: @tanstack/oracles (leis), create-verification-skill, security-audit-skill
```

Depois de criar o repo do produto, instale a right-word nele: `python3 <zietec-skills>/skills/product/right-word/scripts/instalar.py <repo>`. Ela copia a skill para `.claude/skills/right-word` e mantém (sem duplicar) o bloco de lentes no `CLAUDE.md`. Se o repo ainda não existe, deixe a linha no `CLAUDE.md` como primeiro passo do setup.

Ajuste o `CLAUDE.md` à stack escolhida no ARD. Não invente comandos: se o projeto ainda não existe, escreva os comandos padrão da stack e marque `[confirmar no setup]`.
