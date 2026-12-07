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

### Vídeo do produto (opcional, só a pedido): anúncio ou filme

O storyboard e o `teaser.json` saem sempre. O vídeo pronto é outro passo, e há dois jeitos de fazê-lo; pergunte qual quando o usuário pedir "o vídeo":

| | `ads-video` (zietec-skills) | `filming-software` (ibelick/skills, MIT) |
|---|---|---|
| O que sai | anúncio curto com narração, música e efeitos | **filme do produto**: o app "filmado" numa tela de verdade por uma lente, com movimentos de câmera e cortes secos, sem narração |
| Serve para | anúncio em rede social, 15–30 s, 9:16 | vídeo de lançamento, trailer de feature, loop do hero da landing, capa do pitch |
| Parte de | `teaser.json` | as mesmas cenas do `L-07` como lista de planos, com as telas reais do pacote |
| Saída padrão | MP4 9:16 | MP4 1920 × 1080 a 30 fps (1080 × 1920 para social; 24 fps para um ar de cinema) |

Para o filme:

- **Pré-voo**: `ffmpeg_x264` e `chromium` precisam estar `ok` no `preflight.json`. Sem eles, fica o storyboard e a entrega diz que o filme não foi gerado e por quê.
- **É código de terceiros**: só com o ok do usuário, instalada do repositório oficial (`npx skills add ibelick/skills --skill filming-software`). Sem o ok, não instale nem reescreva a skill de memória.
- **As telas são as do pacote**: cada plano filma uma prancha real (ou o protótipo navegável, se ele existe), com o texto e os dados da verdade única (`build/scenarios.py`). Nenhuma tela é redesenhada para o filme.
- **Hardware sem marca**, como na foto do produto, e nada de pessoa real.
- **Um filme curto antes do longo**: 3 planos, 6–8 s, em 1280 × 720, para o usuário aprovar ritmo e enquadramento. O render final vem depois do ok.
- O resultado é arquivo: enviado com SendUserFile, com o caminho em `state/delivery.json`. No canvas entra só um quadro do filme como imagem (asset), com `alt` nos 3 idiomas.

## 2. Arquivos de handoff

Gere em `build/handoff/` (`DESIGN.md`, `PRD.md`, `LAWS.md`, `LENSES.md`, `CLAUDE.md`) e envie com SendUserFile. Não vão para o canvas.

**Outros agentes de código** (v3.2): o `CLAUDE.md` é lido pelo Claude Code. Se quem vai implementar é o Codex, o Antigravity ou outro, grave o mesmo conteúdo também como `AGENTS.md` (e `GEMINI.md` para o Gemini CLI), trocando só os caminhos de skills (`.claude/skills/` por `.agents/skills/`). Sem saber qual agente será usado, envie os dois: `CLAUDE.md` e `AGENTS.md`.

Antes de enviar, o bloco de gosto do `DESIGN.md` passa no gate: `python3 <forja>/scripts/taste_check.py build/handoff/DESIGN.md --min 1`.

### `LENSES.md`

Cópia do `build/lenses.md`: uma seção por épico com os traços detectados, as lentes, a decisão padrão (ajustada ao produto) e o Verify, mais os itens "Em aberto" com o padrão adotado. No repo, é o registro que o agente de código atualiza quando uma feature muda: `lentes.py -a <nova> --before <anterior>`, data, o que entrou e o que saiu.

### `DESIGN.md`

```markdown
# DESIGN.md · <Produto>

> Se este arquivo e o código discordarem, o código vence até o dono decidir. Anote o conflito em Perguntas em aberto.

## Produto
## Público e voz
## Clima (palavras + nunca parecer)
## Marca (cores com hex e papel, fontes, logo)
## Gosto
<o bloco Feels / Rules / Swaps / Avoid da opção escolhida, igual ao do build/taste.md: 3 a 6 regras de uma linha, cada uma com número, layout em proporção. É a primeira coisa que o agente de código lê antes de mexer em UI; os tokens abaixo dizem os valores, o bloco diz o que não pode derivar>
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

### `taste/<produto>/` no repositório do produto (opcional)

O `DESIGN.md` descreve o gosto em palavras e números. Um canvas da `extract-taste` mostra o mesmo gosto **em código que roda**: os valores em `:root`, as regras no cabeçalho e um template por peça (paleta, fontes, escala de tipo, o momento assinatura, botão e mais dois ou três elementos com os estados lado a lado, e uma peça de aplicação). É o que o agente de código consulta quando precisa de um componente que o pacote não desenhou.

- **Quem gera**: o agente de código, no repositório do produto, se o dono aprovar instalar a skill (`npx skills add ibelick/skills --skill extract-taste`). A fonte é **código que ele tem**, não medição: os tokens do Design System (`ds/tokens.json`), o `DESIGN.md` e os prints das telas-chave que a Forja envia no handoff.
- **Onde fica**: `taste/<produto>/index.html` + `canvas.js`. O `source.*` (os prints) não é versionado; o `.gitignore` que a skill cria cuida disso.
- **Só o gosto do próprio produto vai para o repositório.** Os canvases dos concorrentes medidos na seção 4.2 ficam no build, fora do repositório e fora do pacote: têm imagem, nome e marca de terceiros.
- **A linha no `CLAUDE.md`** (já está no molde abaixo): antes de mexer em UI, ler o `:root`, as regras do cabeçalho e as peças do tipo que o trabalho pede.

Sem a skill, o `DESIGN.md` com o bloco de gosto e os tokens cobre o essencial; o `CLAUDE.md` fica sem a linha do `taste/`.

### `PRD.md`

O PRD do doc em markdown, no idioma-base: contexto, hipótese central, objetivos (com a taxa de ativação), personas, escopo, requisitos MoSCoW, RNF, regras de negócio, riscos, user stories com critério de aceite e pontos, eventos (ativação e upgrade no limite) e o critério de aceite da v1. IDs iguais aos do doc.

### `LAWS.md`

Gerado, nunca escrito à mão: `python3 <forja>/scripts/laws_check.py build/laws.py --ids state/ids.json --md build/handoff/LAWS.md --lang <base> --product "<Nome>"` (com 0 FAIL). Uma seção por lei: a frase, autoridade, domínio, o que observar, checkpoint, modelo independente, histórias que importam, o defeito que a lei precisa pegar, a prova e o status. O texto de abertura diz ao agente de código como usar com o TanStack Oracles. Detalhes em `product-laws.md`.

### `CLAUDE.md`

```markdown
# <Produto>

Antes de mexer em UI, leia DESIGN.md, a começar pelo bloco Gosto. Antes de mexer em escopo, leia PRD.md.
<se o repositório tem taste/<produto>/: Antes de mexer em UI, leia também o canvas em taste/<produto>: os valores do :root, as regras do cabeçalho e as peças do tipo que o trabalho pede.>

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
- **Leis do produto** (`LAWS.md`): para cada lei com prova `oracle`, use o TanStack Oracles (`@tanstack/oracles`; skill `oracles-design`, que parte destas leis aprovadas; para código que já existe, `oracles-explore`). Lei `aprovada` não se pergunta de novo; lei `proposta` precisa do ok do dono. Se o código e a lei discordarem, vale a lei até o dono decidir: nunca ajuste o modelo para bater com a produção. "Corrigido" só com um mutante (o defeito original) que o oracle pega.
- Leis `e2e` e `so-app-real`: viram teste ponta a ponta ou tarefa de verificação no aparelho, listadas no PR.
- Flows: implemente flow por flow (F1…Fn); cada um está pronto quando o e2e percorre o caminho principal e os ramos.
- Estados: cada termo citado no DESIGN.md (Optimistic UI, Skeleton screen, Undo…) tem o seu Verify testado (rede lenta, envio duplicado, offline, rejeição do servidor).
- Polimento, nesta ordem, antes de dizer pronto (skills do Emil Kowalski, `npx skills@latest add emilkowalski/skills`): `break-ui` (pior caso realista) → `fix-layout-shift` (rede lenta, cache frio, 390 e 1440) → `mobile-native` (hover preso, 100dvh, zoom do input, safe area; num aparelho real) → `review-animations` → `emil-design-eng`. No fim de cada sessão, `learn-taste` grava as correções do dono no DESIGN.md.
- "0 falhas" só vale com a contagem do que foi medido (testes que rodaram, telas, leis): zero testes rodados não é aprovação.

## Canvas de componentes
- Skill: `component-canvas` (ibelick/skills, MIT) · https://github.com/ibelick/skills/blob/main/skills/component-canvas/SKILL.md
- Instalar, com o ok do dono: `npx skills add ibelick/skills --skill component-canvas`
- Pedir: "use a component-canvas para montar o canvas dos componentes de <pasta dos componentes>". Ela cria uma rota (ou página) só para isso, com os componentes reais lado a lado, zoom e pan.
- Como usar aqui:
  1. Comece por um grupo e um componente, confirme que a rota abre, e só então acrescente os outros.
  2. Mostre só as variantes que existem na API pública do componente; compare uma propriedade por vez (mesmo texto, mesmo dado, mesmo tema).
  3. Dados de teste, sem chamada real; o canvas envolve os componentes e nunca muda o código deles.
  4. Componente novo ou alterado está pronto quando o canvas mostra todos os estados da matriz do DESIGN.md (repouso, hover, pressionado, foco, desabilitado, carregando, selecionado) e eles batem com o Design System do pacote.
- Diferença entre o canvas e o Design System é defeito do código, não do design, até o dono decidir o contrário.

## Lentes (right-word)
- A skill está em `.claude/skills/right-word` (instalada com `instalar.py`). O registro por feature é o `LENSES.md`.
- Nova feature ou mudança de fluxo: `python3 .claude/skills/right-word/scripts/lentes.py -a <spec>` (mudança: `--before <versão anterior>`). Aplique as decisões padrão sem perguntar; "Em aberto" é decisão do dono, já com o padrão.
- Mudou uma decisão: atualize o ADR, o `LENSES.md` e a nota do flow; rode os Verify das lentes que continuam.
- UI no ar: `python3 .claude/skills/right-word/scripts/auditar.py <url> --mobile` antes do polimento do Emil.

## Verificar o próprio trabalho
- Teste e2e do fluxo de ativação (do primeiro acesso ao evento de ativação).
- Screenshot antes e depois em toda mudança de UI.
- Revisão de interface com o `web-design-guidelines` da Vercel (foco, rótulos, `alt`, `transition: all`, `…`, tabular-nums) antes de dizer pronto.
- Itens que só um aparelho real confirma (hover preso, teclado, safe area): listar no PR.

## Skills recomendadas
- web: emil-design-eng, fix-layout-shift, break-ui, gridlines, simplificar-design; ui-sdk.dev para comportamentos acessíveis (popup, seleção, foco, typeahead); de ibelick/skills: `fixing-accessibility`, `fixing-motion-performance`, `fixing-metadata` (títulos, canonical, Open Graph e cards da landing) e, se o projeto usa Tailwind, `baseline-ui`
- gosto e componentes (ibelick/skills): `extract-taste` para o canvas em `taste/<produto>/`; `component-canvas` para o canvas de componentes; `create-canvas` para comparar variações de uma tela lado a lado antes de escolher
- anti-slop no código: `npx impeccable detect src/` no CI (regras: `npx impeccable detect --list-rules`); em app nativo, os playbooks de controles, estado e desempenho e verificação nativa da `anti-ui-slop` v14 (uizze)
- produto que já existe: `improve-ui` (ibelick/skills) audita a superfície contra o próprio design e escreve planos de correção sem tocar no código
- app: expo/skills, animate-expo, mobile-native, gestures
- verificação: @tanstack/oracles (leis), create-verification-skill, security-audit-skill
```

Depois de criar o repo do produto, instale a right-word nele: `python3 <zietec-skills>/skills/product/right-word/scripts/instalar.py <repo>`. Ela copia a skill para `.claude/skills/right-word` e mantém (sem duplicar) o bloco de lentes no `CLAUDE.md`. Se o repo ainda não existe, deixe a linha no `CLAUDE.md` como primeiro passo do setup.

Ajuste o `CLAUDE.md` à stack escolhida no ARD. Não invente comandos: se o projeto ainda não existe, escreva os comandos padrão da stack e marque `[confirmar no setup]`.
