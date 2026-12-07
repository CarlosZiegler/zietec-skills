# As opções em peças reais (Forja v3.2)

Detalhe da seção 4.2 do `SKILL.md`, depois do `design-options.md`. Vale para as 5 opções de design e, no estilo escolhido, para as 3 direções de estrutura.

**Ninguém escolhe um estilo olhando uma paleta.** Escolhe vendo os componentes do próprio produto naquele estilo: o botão que ele vai apertar todo dia, o campo com erro, a linha da lista, o número grande. Uma tela só esconde quase tudo isso. Por isso cada opção é mostrada como uma **folha de peças**: a tela-chave e, ao lado, os elementos reais, ricos em detalhe, com os estados lado a lado, do jeito de um canvas da `extract-taste` (ibelick/skills, MIT).

Três fontes, destiladas aqui (nada copiado):
- **`extract-taste`**: peça com nome "Tipo · o que mostra", estados lado a lado, valor em legenda só na paleta e no tipo, um momento assinatura e uma peça de aplicação;
- **Stageshow** (`showcase-stageshow.md`): parece produto real, simplificado ao que quem olha precisa; 3 a 7 palavras reais por peça onde o olho pousa; um número grande; ícones de um conjunto só; nada de logo inventado nem cromo de sistema de cabeça;
- **bibliotecas de componentes** (`ui-patterns.md`; bencho.dev como checklist de gesto): cada peça responde ao gesto dela (press, drag, type, select, loading).

## 1. O conjunto padrão

Um `<section data-piece="<id>" data-piece-name="Tipo · o que mostra">` por peça, nesta ordem. As dez primeiras são obrigatórias num app mobile; com web no escopo, `web` também.

| id | Peça | O que mostra | Mínimo |
|---|---|---|---|
| `tela` | Tela-chave | a tela que mais vende o produto, em 390, com os dados da verdade única e o motion | a tela inteira, sem barra de status desenhada |
| `paleta` | Paleta | uma faixa com cada cor na largura da fatia que ela ocupa na tela-chave; embaixo, hex, papel e fatia | todas as cores que a tela usa, nenhuma a mais |
| `tipo` | Fontes e escala | um "Aa" por família, com para que ela serve; depois cada estilo de texto em uso, do maior ao menor, numa linha de texto real, com `papel · peso · tamanho/linha · tracking` | todos os estilos da tela-chave |
| `acoes` | Botões | a ação primária e a secundária do produto, com o rótulo de verdade, em repouso, pressionado, foco e carregando ou desabilitado; mais a ação quieta e a destrutiva | 4 estados (`data-state`), `<button>` de verdade |
| `campos` | Campos | um campo vazio, um em foco preenchido, um com erro e a mensagem, busca e seletor | 3 estados, `<input>` ou `<select>` de verdade |
| `selecao` | Seleção | controle segmentado, chips, e a troca (toggle) com o texto que a explica | 2 estados |
| `lista` | Lista | a linha do produto em repouso, selecionada, concluída (com Desfazer) e o estado vazio | 2 estados |
| `cartao` | Cartão de dado | o número-herói do produto e um dado com gráfico pequeno | o número é o da tela-chave |
| `navegacao` | Navegação | topo e barra de abas (mobile); lateral e topo (web) | `<a>` ou `<button>`, o item atual marcado |
| `assinatura` | Momento assinatura | o movimento que é desta opção, em loop calmo com pausa entre as voltas e um botão Pausar | `prefers-reduced-motion` mostra o fim parado |
| `sheet` | Sheet ou diálogo | a confirmação da ação principal | recomendada |
| `feedback` | Feedback | toast com Desfazer, aviso (offline), skeleton no formato do conteúdo, progresso | recomendada |
| `aplicacao` | Aplicação | a opção em algo que a tela-chave não tem: notificação, widget, e-mail, estado vazio | recomendada |
| `web` | Tela web | a mesma tela em 1440, tamanho real | obrigatória com web no escopo |

Peça a mais é bem-vinda quando o produto pede (um mapa, um player, um gráfico de fila), desde que esteja nas 5.

**Só web**: `tela` é a tela em 1440; `navegacao` é a lateral e o topo; acrescente `tabela` se o produto vive em tabelas, e a `tela` em 390 entra como `mobile`.

## 2. O que torna a peça real

- **Conteúdo do produto.** Pessoas, valores e rótulos vêm de `build/scenarios.py`. O rótulo de uma ação é o mesmo em toda peça ("um rótulo por ação"). Nada de "Button", "Label", "Lorem ipsum" ou "Título".
- **Os mesmos dados nas 5.** Mesma ordem, mesmo texto, mesmo número. Com dados diferentes, compara-se o conteúdo, não o estilo.
- **Elementos de verdade.** `<button>`, `<input>`, `<select>`, `<a>`: hover, pressionado e foco funcionam de fato. Os estados que não se veem sem interagir aparecem também parados, lado a lado, cada um com `data-state` e uma legenda pequena.
- **Rica, não cheia.** Cada peça mostra uma coisa. 3 a 7 palavras reais onde o olho pousa; um número grande por peça; o resto é apoio.
- **Valor em legenda só na paleta e no tipo.** As outras peças mostram a coisa em si: nunca "opacidade 0 → 1" ou "#0A0A0A" no lugar do conteúdo.
- **Nada de caixa cinza.** Figura é imagem gerada (`codex-images.md`), desenho no padrão de `figures-and-images.md`, ou não existe. Skeleton só na peça `feedback`, no formato do conteúdo.
- **A opção muda a forma, não só a cor.** Raio, densidade, superfície, par de fontes, como o cartão se separa do fundo (borda, sombra, fio ou nada). O bloco de gosto (`taste_check.py`) diz o que muda; as peças mostram.
- **Tamanho de uso.** Peças de 320 a 720 px de largura; a `tela` em 390; a `web` em 1440. Nada reduzido para caber.
- **Piso da casa** em todas: contraste medido, alvo de toque de 44 px, foco visível, `tabular-nums`, um conjunto de ícones de traço, sem emoji.

## 3. Como construir sem refazer cinco vezes

O molde está em `scripts/options_template.py`. Copie para `build/options/pieces.py`:

1. Escreva o **conteúdo das peças uma vez**, com os dados do produto.
2. Escreva as **5 opções** como tokens por papel (cores, fontes, raios, unidade de espaço, curva e duração) mais o CSS de estrutura de cada uma (o que ela faz diferente no cartão, na lista, na barra).
3. Gere os 5 HTML e junte no seletor.

```sh
python3 build/options/pieces.py build/options
python3 <forja>/scripts/pieces_check.py build/options/*.html            # com web no escopo: --web
python3 <forja>/scripts/taste_check.py build/taste.md --min 5
python3 <forja>/scripts/picker.py out/options.html build/options/1-….html:"Nome · família" … --recommended 3 --width 1380
```

Rodado direto, o molde gera as 5 opções de um produto fictício (Vaso, rega de plantas), que servem de régua de acabamento. **Não copie as cores, as fontes nem o conteúdo dele.**

## 4. Como a pessoa vê e escolhe

O `picker.py` abre na mesa com as 5 folhas lado a lado. Em cima, uma pílula com **Tudo** e um botão por peça:

- escolher **Botões** recorta cada opção nos botões dela e põe os cinco lado a lado. É aqui que a escolha acontece: o mesmo componente, cinco estilos, mesmo dado;
- `[` e `]` passam para a peça anterior e a seguinte; `0` enquadra;
- clicar no nome de uma opção copia o nome ("2 · Dois tons"), para a mistura ("os botões da 2 com a tipografia da 4");
- duplo clique abre a opção sozinha, já rolada até a peça que estava em foco.

Na pergunta (AskUserQuestion), convide a olhar por peça antes de escolher, e aceite mistura **por peça**: a sexta folha junta as peças escolhidas, o bloco de gosto é reescrito e os dois gates rodam de novo.

## 5. O gate

`scripts/pieces_check.py` lê os HTML (sem navegador) e falha com: peça obrigatória faltando, opções com conjuntos ou ordens diferentes, peça sem nome no formato, peça vazia, estados de menos, controle que não é controle, texto genérico, imagem de reserva, e animação sem `prefers-reduced-motion`. Avisa quando a mesma peça tem textos diferentes entre opções.

O `delivery_check.py` cobra o `state/pieces.json` (a saída `--json` do gate, com 0 FAIL) como passo da primeira etapa.

## 6. Depois da escolha

As peças da opção escolhida são o começo do Design System (`design-system.md`): cada uma vira um componente com anatomia e matriz de estados. As das descartadas ficam em `build/options/`, e a página **Direções** do canvas guarda a folha da escolhida e uma linha com as outras quatro.
