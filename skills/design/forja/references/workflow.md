# Fluxo de trabalho: como a Forja roda na prática

Este é o jeito que a Forja foi usada em mais de 30 produtos, com as etapas novas da v2. O `SKILL.md` diz **o que** sai; este arquivo diz **como** a sessão anda.

```
Ideia → Pré-voo (ferramentas + escopo, uma pergunta) → Produto (veredito) → Nome
      → Pesquisa + checagem por outro agente + Mobbin (orquestrador) → Overview
      → 5 opções de design → escolha → leis do produto (aprovar)
      → verdade única (scenarios.py: pessoas, fatos, fluxos) → entrega_check --phase inicio
      → Subagente: direções → escolha → construção em lotes publicados (batch.py) → gate de coerência
        → passes de qualidade → avaliador às cegas → correção (verdade → gate → pranchas) → portões
      → Lançamento + handoff (DESIGN, PRD, LEIS, CLAUDE) → Entrega + lista de todos os apps
      → [só se pedido, depois dos ajustes] Protótipo navegável
```

## 0. Antes de tudo: pré-voo

Toda sessão começa com `references/preflight-and-scope.md`: o script de pré-voo, a checagem das ferramentas que só o agente vê (Mobbin no Chrome, Codex no computador do usuário, subagentes, tipos de artifact) e **uma** pergunta com o escopo (app completo mobile + web, só web, só mobile) e o que fazer com cada ferramenta que falta (dar acesso, usar outra coisa ou pular). A Forja roda também na mão de amigos do Carlos, que podem não ter Mobbin nem Codex.

## 1. A ideia chega

Formatos comuns:

- texto colado, às vezes longo, escrito por outra IA ou pelo próprio usuário;
- link de um produto parecido ("algo como isso, mas para a Alemanha", "mas para mobile");
- PDFs, prints ou vídeo de um produto existente;
- várias ideias numa mensagem só.

Regras:

- **Não pergunte o óbvio.** Mercado, idioma e público costumam estar no texto ou no histórico. Use os padrões (EN · PT · DE, pitch para sócio ou mentor) e diga o que assumiu. Escopo e ferramentas são a exceção: vão na pergunta do pré-voo quando o pedido não disser.
- **Leia o link** (WebFetch) antes de qualquer coisa. Descreva o produto de referência com fatos: público, fluxo, preço, empresa.
- **Várias ideias**: faça uma pergunta só para cada ponto em aberto (mercado, idioma) e depois construa em lote.

## 2. Pesquisa rápida + overview

Antes, rode as etapas 0.1 (skill `produto`, modo rápido) e 0.2 (skill `nome`, modo rápido) do `SKILL.md`. Depois faça 3–6 buscas para achar:

- o gancho de "por que agora" (lei, prazo, mudança de hábito), confirmado em 2 fontes;
- quem já faz exatamente isso (concorrente direto) e o que o cliente faz hoje (concorrente real);
- riscos que mudam o produto: propriedade intelectual (manuais, marcas, catálogos de terceiros), dados de crianças, saúde, AI Act, cópia privada.

Passe as afirmações (leis, prazos, preços, "ninguém faz isso") a um subagente separado que confere cada uma na fonte. Só o que voltou confirmado entra no overview.

Mande então um **overview curto** com `SendUserMessage`:

- o veredito de produto em 1 linha (Construir, Ajustar ou Parar) e o ajuste, se houver;
- o nome recomendado e as 2 alternativas;
- 1 parágrafo sobre o produto de referência;
- a versão proposta (gancho local, fluxo, o que é específico do mercado);
- **correções que mudam o plano** (ex.: "o BILT já faz isso", "não dá para usar BILLY sem licença", "o BuT não paga app");
- "Já comecei o pacote completo… no fim te mando a lista com todos os apps".

Se o usuário pediu "antes me manda um overview", **pare aqui** e espere a aprovação. Caso contrário, siga construindo.

Se o usuário corrigir a ideia depois ("não, o que eu queria era…"), confirme em 1–3 linhas o novo entendimento e os cuidados que entram no produto, e refaça no **mesmo** artifact (ver `updating-a-product.md`).

## 2b. Opções de design e leis (antes de delegar)

- **5 opções de design** (`design-options.md`): o orquestrador olha os concorrentes, monta as 5 com o seletor e pergunta. Com o usuário presente, a escolha acontece antes de delegar; o subagente recebe a opção escolhida, não as 5.
- **Leis do produto** (`product-laws.md`): saem do PRD; a lista curta vai ao usuário para aprovar junto do overview ou logo depois da escolha da opção.
- **Verdade única** (`coherence.md`): `build/scenarios.py` com as pessoas, os fatos e os fluxos sai do PRD e dos flows, antes de qualquer tela; o subagente recebe o arquivo pronto ou a tarefa de escrevê-lo primeiro.
- **O que vale para o produto inteiro fecha aqui.** Num pacote em vários canvases, pesquisa, referências visuais, brief, leis e verdade única são da primeira etapa (o canvas Produto abre o trabalho). `python3 scripts/delivery_check.py --ws . --phase inicio` com 0 FAIL antes de delegar o primeiro canvas de telas; os seguintes leem o workspace e não repetem nada.
- **Mobbin e Chrome são do orquestrador.** O subagente não tem o Chrome do usuário: a pesquisa de flows no Mobbin (`flows.md` §1b) e de referências visuais é feita aqui, antes de delegar, e vai para o subagente como `build/flow_references.py` e `build/visual_references.py`. No Empore isso não foi feito e os flows saíram sem referência real.

## 3. Delegar a construção

Cada pacote é grande: ~220 arquivos, pesquisa, 3 idiomas, verificação. Delegue a construção a **um subagente por produto** (Agent tool, tipo general-purpose), com o brief de `new-product-brief.md` preenchido:

- a ideia com os fatos já levantados e as correções comunicadas ao usuário ("mantenha esse núcleo");
- idioma-base das telas, tom do alemão (du/Sie), público do pitch;
- slug da pasta e onde copiar o motor (o build mais recente);
- direção de arte inicial, diferente das anteriores, e o "conjunto a evitar";
- o `product_brief.py` e o nome escolhido;
- se há parada de direções (usuário presente, fora de lote) ou se deve seguir a recomendada;
- os portões obrigatórios (pitch completo, doc sem overflow, checklogic, links);
- o formato do retorno, incluindo uma descrição de 1 linha para a lista de apps.

Em **lote** (2–5 produtos), dispare os subagentes juntos, cada um com uma direção de arte inicial diferente (fonte + paleta + arquétipo).

**Pacote em vários canvases** (acima de 150 pranchas): pergunte no pré-voo como rodar e, por padrão, use **um subagente por canvas, em sequência**, todos no mesmo workspace. A ordem é: o que vale para o produto inteiro (fontes, pesquisa, referências, leis, verdade única; `delivery_check.py --phase inicio`), depois cada canvas de telas com o gate de coerência rodando sobre **todos** os canvases que já existem, e por último o doc, o pitch e os flows de ponta a ponta. A avaliação às cegas de cada canvas é pedida pelo orquestrador, por fora do subagente que construiu.

**Parada de direções**: com o usuário presente e fora de lote, o subagente devolve primeiro o `directions.html` e a tabela das 3 direções. Envie o arquivo ao usuário (SendUserFile, `display: render`), pergunte com AskUserQuestion e retome o mesmo subagente com a escolha.

### 3b. Progresso e retomada

Um build leva mais de uma hora e a sessão pode cair (o Empore caiu com 1h06 de trabalho e só 3 arquivos publicados). Por isso:

Detalhe em `resuming-and-publishing.md`. O essencial:

- O subagente **publica cedo e em lotes pequenos** com `scripts/batch.py`: Design System assim que existir; depois Direções, Mobile no idioma-base, os outros idiomas, Desktop, Estados, doc, pitch, app e flows, cada bloco logo que fica pronto. O `canvas.json` de cada lote só aponta para o que já subiu.
- **Antes de começar** cada etapa, ele escreve a seção dela em `state/progress.md` (o que entra, feito, falta); logo depois de cada publicação, `batch.py --mark <versão>` grava `state/published.json` e uma linha com a hora vai para o changelog do projeto. Comandos longos rodam separados, com a saída em arquivo.
- **O diário é de quem executa**: o subagente escreve as linhas dele em `state/forja-log.md`, numeradas, na hora; o orquestrador acrescenta o que ele mesmo conferiu (o que abriu e rodou, não só o que leu no relatório).
- **Retomada**: se a sessão ou o subagente cair, leia `state/progress.md`, as últimas linhas do changelog e `batch.py --status`; `batch.py <canvas> --verify` diz se o disco é igual ao publicado. Não liste os arquivos de um canvas grande. Retome o mesmo subagente (`SendMessage`) se ele existir; senão, um novo com o brief original + "retome a partir de state/progress.md". Nunca recomece do zero com arquivos no disco.

O orquestrador (você) não reconstrói nada: lê o retorno, confere se os portões foram cumpridos e, se faltar algo, **retoma o mesmo subagente** com `SendMessage` (ele mantém o contexto e o build). Exemplos de retomada:

- "olhe todos os 28 slides EN e DE, não só uma amostra";
- "alinhe o slide 10 ao novo risco R2";
- "o selo 'Aguardando assinatura' estoura a pulseira no desktop".

## 4. Portões antes de dar como pronto

- Pitch completo nos 3 idiomas (ver o portão no `SKILL.md`).
- Doc: todas as páginas com `main.scrollHeight ≤ 948`, sumário com números certos.
- Telas: lógica testada, links e seletor de idioma corretos, nenhum overflow.
- Estados: catálogo marcado por tela, página Estados com os de tela inteira e o pior caso da lista.
- Passes de qualidade feitos (simplificar, gridlines, pior caso, anti-slop, auto-revisão) e a lista do que mudou, com as contagens do `slop_check.py` e as 6 respostas.
- Saltos de layout (`shift_check.py`), tradução (`translation_check.py`), leis (`laws_check.py`) e imagens (`images_check.py`) com 0 FAIL, com as contagens do que cada um mediu.
- Coerência entre telas (`coherence_check.py`, todas as pastas `project` juntas) com 0 FAIL e as contagens.
- Avaliador às cegas feito por um subagente que não construiu, com o pedido de `blind-evaluation.md` e os prints de `screenshots.py --flows` (P0 e P1 corrigidos na ordem verdade única → gate → pranchas, cada achado registrado em `state/evaluation.md`), ou a entrega diz que não houve.
- Lançamento: 6 screenshots e storyboard; handoff: `DESIGN.md`, `PRD.md`, `LAWS.md`, `CLAUDE.md` gerados.
- Nenhum e-mail do usuário em lugar nenhum; contato no pitch = só o nome.
- `Artifact action=list scope=files` confirma tudo sob `project/`.

## 5. Entrega

Resposta curta, no idioma do usuário:

1. O que é o produto em 1 frase, o veredito, o nome e o que o canvas tem.
2. Correções da pesquisa (concorrente direto, regra legal, dado antigo).
3. Hipótese principal e preço (marcados como hipótese).
4. Direção escolhida e direção de arte em 1 linha; o que os passes de qualidade corrigiram.
5. Arquivos de handoff enviados.
6. Leis (quantas aprovadas, quais esperam o ok) e o que faltou no pré-voo.
7. **Lista de todos os apps Forja**, com link e 1 linha cada (o mais novo primeiro).
8. Fontes com links.
9. Por último, a pergunta do protótipo navegável (**Depois dos ajustes**, recomendado · **Agora** · **Não precisa**).

Não descreva cada tela; o usuário abre o canvas.

## 6. Pedidos depois da entrega

| Pedido | O que fazer |
|---|---|
| "Ajusta a ideia e referencia os links que te passei" | `updating-a-product.md`: reposicionamento + seção "Referências e links" no doc + slides afetados |
| "Não, o que eu queria era…" (pivô) | Mesmo artifact, mesmo build; refaça telas, doc e pitch; remova órfãos com `null` |
| Qualquer ajuste, correção ou feature nova | **Mesmo pacote, mesmo link, sem versão nova** (`updating-a-product.md` §0b): cópia de `project/` antes, paridade antes → depois com 0 problemas |
| "Faz uma V3" / "versão nova" | Confirme uma vez (ajustar no mesmo link é o recomendado); só com a confirmação, `versions-and-parity.md` |
| "Monta o protótipo" / "quero navegar" | `navigable-prototype.md`: protótipo do idioma-base, `--check --clicks`, artifact próprio no mesmo slug a cada rodada |
| "Adiciona seletor de idioma" (pacote antigo) | Retrofit de idiomas em `updating-a-product.md` |
| "Compara com este concorrente / meu repositório" | Leia (WebFetch, `gh api`, ou o navegador do usuário se o repositório for privado), compare em tabela, recomende e ofereça atualizar o pacote |
| "Quais outros nichos?" | Responda no chat com opções e ofereça construir |
| "Gera o vídeo" | Skill `ads-video` com o `teaser.json` da página Lançamento |
| "Volta para a Forja v1" / não gostou do resultado | Use a skill `forja-v1` (pasta `skills/design/forja-v1`, commit `64941bb`) |
