# Estilo base da Forja: minimal nativo com vidro

**É o padrão de todo pacote.** Leia antes da direção de arte (seção 4). O produto só sai desta base se o usuário pedir outro estilo com palavras ("quero editorial", "quero retrô"). A variação entre produtos acontece **dentro** da base (seção 9).

Referências do usuário (nov/2026):
- **App novo do Claude** (iOS/Android, nov/2026): quase vazio, saudação em serifa no centro, uma marca pequena colorida, controles de vidro flutuando sobre o conteúdo, tab bar em pílula, sheets com cantos grandes, listas sem cartão.
- **Revolut**: número grande no topo, ações em círculos com rótulo embaixo, cartões agrupados com raio grande, fundo que respira.
- **Flighty**: dado em primeiro lugar, números grandes e tabulares, status com cor + texto, linha do tempo, densidade sem bagunça.
- **iOS 26 (Liquid Glass)**: vidro só no cromo que flutua sobre o conteúdo.

Não copie telas, marcas ou ícones dessas referências. Pegue a **disciplina**: pouca coisa na tela, uma hierarquia clara, vidro no lugar certo.

Esta base é a **direção**. A **disciplina** de acabamento, com número e verificação (hierarquia, escala de espaço, escala tipográfica, cor em OKLCH com cinzas tingidos, sombras em dois níveis, componentes, escuro), está na skill ui-craft (`skills/design/ui-craft/references/regras.md`). Em conflito, vale esta base para o estilo e a ui-craft para as medidas.

## 1. Cor

| Papel | Claro | Escuro |
|---|---|---|
| Fundo | `#F2F3F5` (cinza frio quase branco) | `#0B0C0E` |
| Superfície (cartão, sheet sólido) | `#FFFFFF` | `#16171A` |
| Texto | `#0F1115` | `#F4F5F7` |
| Texto secundário | `#5F6570` (≥ 4,5:1 no fundo) | `#A1A6AF` |
| Linha | `rgba(15,17,21,.08)` | `rgba(255,255,255,.08)` |
| Ação primária | **cor própria do produto** (escolhida pelo usuário, ver §9.0); tinta `#0F1115` só se ele escolher preto e nenhum outro produto já usa | branco (contraste ≥ 4,5:1) |
| **Acento do produto** | **um**, escolhido por produto (seção 6) | o mesmo, ajustado |

- O acento aparece pouco: a marca do produto, o estado ativo, o número-herói, um indicador. Nunca em blocos grandes de fundo.
- Status (erro, alerta, ok) sempre com forma + texto, nunca só cor.
- Uma família de cinzas (fria). Nada de bege, creme ou papel nesta base.

## 2. Tipografia (legibilidade primeiro)

- **Sans para toda a interface**: Inter (padrão) ou Geist, pelo Google Fonts. Corpo 16 px no mobile (mínimo 15), 15–16 px no desktop, altura de linha 1,4–1,5, peso 400/500/600.
- **Uma serifa só para momentos de display**: saudação, título de tela vazia, capa do pitch. Opções: Newsreader, Source Serif 4 ou Fraunces (opsz baixo). Nunca em botão, rótulo, tabela ou parágrafo longo de interface.
- **Números**: sans 600–700, `tabular-nums`, tracking levemente negativo nos grandes (estilo Flighty/Revolut). Um número-herói por tela, no máximo.
- **Proibido**: fonte manuscrita ou script (Caveat, Kalam, Pacifico, Dancing Script, Indie Flower, Permanent Marker, Shadows Into Light…), condensada no corpo, monoespaçada fora de produto dev, caixa-alta longa com tracking largo.
- Títulos com `text-wrap: balance`; nenhum texto abaixo de 12 px (legendas 12–13 px com contraste ≥ 4,5:1).
- **Fonte de reserva com a métrica casada, no kit.** Enquanto a fonte baixada não chega, o texto aparece na reserva; se ela é mais larga, a linha quebra diferente e a tela pula ao carregar. O kit declara, para **cada família** que usa, uma face de reserva local com `size-adjust` medido (`@font-face{font-family:"<família>-fb";src:local("Arial"),local("Liberation Sans");size-adjust:<n>%}`, uma por peso quando a diferença muda) e a põe logo depois da família em `font-family`. Uma reserva casada para a sans não serve para a serifa: meça cada uma. Título no limite da largura, que quebra em uma ou duas linhas conforme a fonte, se resolve encurtando o título. Gate: `shift_check.py`.

## 3. Vidro (regra, não enfeite)

**Onde o vidro é obrigatório** (cromo que flutua sobre conteúdo):
- botões circulares de topo (menu, perfil, fechar, ações): 40–44 px;
- **tab bar flutuante** em pílula (4–5 ícones, o ativo com uma pílula sólida por trás);
- barra de entrada ou de CTA flutuante no rodapé;
- **bottom sheets** e modais (raio 28–32 px, alça de arrasto, cabeçalho com X em círculo + título + ação);
- menus, popovers e toolbar do desktop.

**Onde o vidro é proibido**: cartões de conteúdo, linhas de lista, gráficos, tabelas, fundo de tela inteira. Conteúdo é sólido ou sem container.

**Receita** (claro). O vidro tem que *parecer material*: translúcido, com borda de luz em cima, e com conteúdo visível por trás. Branco a 90% com sombra é um cartão branco, não vidro.

```css
.glass {
  background: rgba(250,250,252,.55);
  backdrop-filter: blur(28px) saturate(190%);
  -webkit-backdrop-filter: blur(28px) saturate(190%);
  box-shadow:
    inset 0 1px 0 rgba(255,255,255,.85),   /* luz batendo na borda de cima */
    inset 0 0 0 .5px rgba(255,255,255,.5),  /* aro interno claro */
    0 0 0 .5px rgba(15,17,21,.10),          /* contorno fino de fora */
    0 10px 30px rgba(15,17,21,.12);         /* separa do conteúdo */
}
```

**Espessura e estado único** (do Solid Glass, deeplethe/solid-glass, MIT):
- **Profundidade é espessura**, em 3 níveis: *painel* fino (botão de topo, pílula, chip flutuante ≈ 45 % de opacidade), *barra/cartão* (tab bar, barra de baixo ≈ 55–60 %), *folha* grossa (sheet, menu, popover, diálogo ≈ 82–96 %). Quanto mais texto o vidro carrega, mais grosso.
- O acabamento mora **na borda**: aro de luz em cima, linha interna clara, contorno de 0,5–1 px, sombra de contato pequena e uma sombra longa só para folhas.
- **Escuro:** `blur(26–28px)` **sem** `saturate` (não infla as cores) e aro bem mais discreto (≈ 16 % de branco).
- **Um estado só:** hover, selecionado e aberto vestem o mesmo painelzinho de vidro claro (ou a mesma tinta sutil); nada de três estilos para três estados.

**Vidro como material** (glass-package do Mihir Modi, MIT; complementa a receita acima):
- **O blur cresce com a incerteza sobre o que está atrás**, não com a importância: bolso de vidro sobre cartões que devem ser reconhecidos ≈ 8 px; cromo fixo sobre conteúdo qualquer (tab bar, topo) ≈ 20 px; painel flutuante que precisa ser lido sobre qualquer coisa (menu, popover, sheet) ≈ 24 px com tinta quase opaca (≈ 97%).
- **`saturate()` não é opcional no claro**: o blur puxa as cores para o cinza; sem `saturate(1.4–1.9)` o vidro fica sujo. No escuro, continua sem saturate (acima).
- Seis propriedades juntas fazem o material: blur, saturate, tinta (legibilidade), aro fino (onde a superfície acaba), sombra em camadas (está acima de algo) e cantos contínuos. Tirar qualquer uma deixa de convencer.
- Menu e popover quase sempre pedem a tinta defensiva do painel: um quarto nível "mais leve" para menu costuma virar CSS morto.

**Tab bar de vidro (padrão iOS 26 / app do Claude / Lightyear)**:
- cápsula flutuante a 8–12 px da borda inferior, altura 60–64, 3–5 itens;
- item ativo = **pílula clara e sutil** (`rgba(15,17,21,.07)`, ou vidro mais claro) com ícone em tinta ou acento, **nunca um bloco preto sólido**; inativos em cinza `#5F6570`;
- rótulos de 10–11 px sob os ícones quando há 4+ abas (Apple: nome específico, não "Início");
- **sempre** com conteúdo rolando por trás na artboard (foto, cartão, lista), e um esmaecido suave (scroll edge) entre o conteúdo e a barra.

**CTA flutuante**: o botão sólido flutua **sozinho** (pílula em tinta, sombra macia `0 8px 24px rgba(15,17,21,.18)`), com um esmaecido do fundo por baixo. **Nunca** coloque um botão sólido dentro de outra cápsula de vidro ou com aro cinza (vira "borda dupla"). Apple: nunca empilhe uma superfície translúcida sobre outra.

Escuro: `rgba(28,29,33,.62)` com borda `rgba(255,255,255,.08)`. O vidro precisa de algo atrás para aparecer: deixe o conteúdo rolar por baixo da tab bar e dos botões de topo; nas artboards estáticas, mostre conteúdo passando por trás. Se o navegador não suportar `backdrop-filter`, o fallback é a superfície sólida a 94%.

## 4. Layout e componentes

- **Respiro**: margem lateral 20 px no mobile; grade de 4/8 px; uma ação primária por tela.
- **Listas como no app do Claude**: linhas simples com ícone de traço à esquerda, texto, metadado discreto à direita; cabeçalho de seção pequeno e cinza; nada de cartão por linha.
- **Cartões só para agrupar** (estilo Revolut): raio 20–24 px, superfície branca, sem borda pesada, sombra quase nula; no máximo 2 níveis de caixa.
- **Topo**: título grande à esquerda (34 px, 700) ou serifa centralizada em tela vazia; botões circulares de vidro nos cantos.
- **Ações rápidas** (estilo Revolut): círculos de 52–56 px com ícone e rótulo de 12–13 px embaixo.
- **Dados** (estilo Flighty): número grande + unidade pequena, linha do tempo vertical, chip de status com ponto colorido + texto, comparação "antes → agora".
- **Estado vazio**: quase nada na tela, uma frase em serifa, a marca pequena, a ação na barra de baixo.
- **Ícones**: um conjunto de traço 1,5–1,75 px (estilo Lucide), em SVG inline. Sem emoji.
- **Raios**: 12 (campos e chips), 20–24 (cartões), 28–32 (sheets), 999 (pílulas e círculos).
- **Pitch e doc**: a mesma base. Slides e páginas brancas ou cinza frio, Inter no texto, a serifa de display nos títulos grandes, um número-herói por slide, fotos do Codex em cartões de raio 20–24. Nada de fonte manuscrita nem textura de papel.
- **Desktop**: mesma base; sidebar clara e silenciosa (lista como no mobile), conteúdo com largura máxima, toolbar e diálogos de vidro, tabelas densas com `tabular-nums`.

## 5. Detalhes que separam 8 de 10 (Emil Kowalski, Apple, Appllama)

Aplique em toda tela antes de olhar a captura final:

- **Raio concêntrico**: elemento dentro de outro arredondado usa `raio interno = raio externo − espaçamento`. Cartão 24 com respiro 6 → linha selecionada 18. Nada de seleção encostando na borda do cartão.
- **Seleção em lista (planos, opções)**: a linha selecionada fica *inset* (margem de 6 px dentro do cartão), com fundo sutil (`rgba(15,17,21,.04)`) **ou** anel de 1,5 px em tinta/acento, nunca os dois pesados juntos. Marcador = círculo preenchido no acento com check branco (estilo iOS), não um "donut" grosso. Separadores finos (0,5 px) entre linhas não selecionadas, recuados do lado do texto.
- **Uma borda só**: nada de borda cinza em volta de botão sólido, cartão com borda + sombra forte, ou contorno dentro de contorno.
- **Cinzas**: preenchimentos cinza só como camada sutil (≤ 6% de tinta) ou superfície #F2F3F5; um bloco cinza médio chapado parece desabilitado.
- **Pressionar**: `scale(.97)` no `:active` em 100–160 ms; linhas de lista ganham fundo (não escala).
- **Easing**: `cubic-bezier(.23,1,.32,1)` para entrar, `cubic-bezier(.32,.72,0,1)` para sheets; nunca `ease-in`; nada nasce de `scale(0)` (use .95 + opacidade); popover cresce a partir do gatilho.
- **Tipo**: títulos grandes com tracking `-0.02em` e entrelinha 1.05–1.15; corpo com entrelinha 1.45 e no máximo ~65 caracteres; ênfase pelo peso da mesma família (não misture serifa dentro de um título sans).
- **Números**: `tabular-nums` em tudo que conta; "R$ 799" com o centavo/sufixo menor quando for número-herói (estilo Revolut `$19.98`).
- **Avatar e ícone** com `flex-shrink: 0`; nada esmagado.
- **Datas**: relativas até 7 dias, depois absolutas.
- **Plural certo** ("1 aluna", "2 alunas").
- **Toque**: alvos ≥ 44 px; ações destrutivas longe da ação principal.
- **Rótulo de botão centralizado e numa linha só** (regra, não gosto): `.btn`, `.btn2`, pílulas e chips têm `text-align:center; white-space:nowrap`. Se dois botões lado a lado não cabem com o texto inteiro, **empilhe** (coluna de largura total) ou encurte o rótulo; nunca deixe quebrar em duas linhas nem alinhar à esquerda. Vale nos 3 idiomas: alemão é o pior caso.
- **Constância de marcadores**: um só jeito de dizer "feito" no produto inteiro: círculo na cor primária do produto com check branco, em série, exercício, passo, item de lista e confirmação. Verde (`success`) fica para status **com texto** (pílula "Enviado", mensagem "Código certo"), nunca para o círculo de concluído. Seleção (rádio, plano) é outra coisa e tem o seu marcador próprio, também igual em toda parte. Antes de entregar, procure duas formas diferentes para o mesmo significado (check verde aqui, preto ali; pílula num lugar, texto no outro) e una.

### 5b. Acabamento que vale em toda tela, mobile e web (do Stageshow, `craft.md`)

O enquadramento do Stageshow é só da vitrine (`vitrine-stageshow.md`); o acabamento vale no app inteiro:
- **Texto nunca encosta:** ≥ 12 px de respiro de qualquer borda de cartão, linha ou painel (8 px em lista densa); vizinhos com `gap` fixo de 8–12 px, nunca sobra de `space-between`.
- **Nada quase encostando:** bordas a 1–3 px uma da outra parecem acidente; alinhe exato ou afaste ≥ 8 px. E nada termina "quase" na borda: ou respiro inteiro, ou sai dela de propósito.
- **Título e subtítulo são um item** (4–6 px entre eles); o respiro vem do padding da linha. Mais espaço acima de um título do que abaixo.
- **Rótulo centrado na letra, não na caixa:** `text-box: trim-both cap alphabetic` em pílula, botão com ícone, inicial no avatar e campo.
- **Formas aninhadas com padding igual** e raio externo = raio interno + padding (já é a regra concêntrica).
- **Controle abraça o conteúdo** (nada de `flex: 1` com o conteúdo numa ponta); ícone e chip com `flex: none`.
- **Colunas alinhadas:** linhas de uma lista dividem a mesma grade; valor à direita muda contra a borda direita.
- **Um número grande por tela;** os outros são linhas. Valor centralizado centra os dígitos, com o símbolo da moeda pendurado.
- **Ícones de um conjunto só, um traço, um tamanho;** pequenos (≤ 14 px) preenchidos; nenhum glifo desenhado à mão; emoji não é ícone.
- **IA sem brilhinho, varinha, estrela ou roxo;** mostre o que ela faz. **Nada de logo inventado** (letra em quadrado colorido).
- **Ponto, selo e anel ficam dentro da borda** do conteúdo, nunca cortados.
- **Botão cheio mantém a cor no hover** (um passo da própria cor, nunca vira cinza).
- **Lista é feita de uma linha-padrão só;** linha montada à mão é onde o padding desanda.
- **Toda mudança se move** (número rola, rótulo do botão muda no próprio botão, texto digitado vira chip no lugar) e o resultado aparece cheio, nunca uma superfície vazia por um quarto de segundo.
- **Simplifique antes de polir:** o menor número de superfícies e textos que explicam a tela; borda e selo só quando ganham o lugar.

## 6. Fluxos de entrada (login e cadastro)

Estude 10–20 telas reais antes (seção 8). O padrão que funciona (Revolut, Lightyear, app do Claude):
1. **Boas-vindas**: 2–3 slides curtos (título grande + 1 linha + imagem), indicador de progresso em segmentos no topo, e **dois botões empilhados de largura total**: primário "Criar conta" e secundário "Entrar".
2. **Entrar**: Apple / Google primeiro (botões de largura total com o ícone da marca do provedor), depois e-mail; ou só telefone/e-mail com **link mágico ou código de 6 dígitos** (campos separados, colar preenche tudo, reenviar com contagem).
3. **Código**: teclado numérico, foco automático, erro inline ("Código incorreto. Faltam 2 tentativas"), sem botão "Continuar" quando o 6º dígito já envia.
4. **Permissões** (notificações, fotos) pedidas **no momento do uso**, com uma tela de pré-pedido explicando o ganho.
5. Navegação: login é porta de mão única (voltar não volta ao login); login pedido por uma ação abre como modal e conclui a ação.
Todo pacote tem esse fluxo no mobile (dentro da tela 6, Onboarding ativo, ou como telas 6a–6c) e um login simples no desktop quando houver painel.

## 7. Motion (com as skills do Emil)

- Sheets sobem com mola curta (`cubic-bezier(.32,.72,0,1)`, 380–450 ms), fundo escurece 20%.
- Botões: escala 0,97 no toque, 120 ms. Tab bar: a pílula do ativo desliza entre ícones.
- Números mudam com rolagem de dígitos; nada de fade-in em cada cartão ao rolar.
- `prefers-reduced-motion` respeitado em tudo.
- **Escada de durações pela área que muda** (glass-package, MIT), não pela importância: pressionar e foco 0 ms; hover de link 100 ms; estado (cor, fundo, troca de ícone) 150 ms; popover e chevron 200 ms; overlay e região que recolhe 300 ms; **troca de página 260 ms** (no caminho crítico até o conteúdo; é o menor crossfade que não parece piscar); tema inteiro 400 ms. Peça vista poucas vezes na sessão (abertura, foto que é o assunto) pode ter tempo próprio. Uma curva da casa para tudo deixa elementos diferentes parecendo um sistema.

## 8. Pesquisa de referência antes da tela-chave

Antes das direções (§4.5 da skill), estude telas reais do mesmo tipo:
- **Mobbin**, se o pré-voo marcou `mobbin=ok` (`preflight-e-escopo.md`; senão, a alternativa que o usuário escolheu): busque o app de referência (Revolut, Lightyear, Flighty…) e o tipo de tela/fluxo (Onboarding, Logging in, Paywall, Home). Anote o *padrão* (esqueleto, hierarquia, onde fica o CTA, como mostra progresso), nunca copie pixels nem marcas.
- **Appllama** (MCP pago, opcional; skills MIT em github.com/Appllama/appllama-skills): 20–30 telas da categoria quando o MCP estiver conectado.
- Registre em `design_brief.py` → Referências: "pegar: …; evitar: …" com o app e a tela.
- Para os **flows** (app completo), a pesquisa é por flow e obrigatória: `flows.md` §1b.

## 9. O que varia de produto para produto

**9.0 Cinco opções de design, escolhidas pelo usuário** (v2.15.3; antes eram 4 paletas numa mini tela). O produto ganha estilo e cor próprios a partir de 5 opções completas: 2 vibrantes, 2 elegantes e 1 da casa (esta base com a primária do produto). O passo a passo está em `opcoes-de-design.md`. O que vale aqui:
- `docs/forja/paletas-usadas.md`: nenhum produto novo repete a primária de outro (preto já é do Salles Squad);
- a escolhida vai para o `design_brief.py`, o `tokens.json` e uma linha nova de `paletas-usadas.md`;
- nas opções fora da casa, fundo, fontes, raios e superfície podem sair desta base (fundo colorido, escuro de verdade, serifa editorial, contorno no lugar de sombra), mas este arquivo continua valendo como **piso**: legibilidade (§2), vidro só no cromo e nunca em conteúdo (§3), detalhes (§5 e 5b), fluxo de entrada (§6), motion (§7) e o checklist (§10).

Dentro da opção escolhida, grave no `design_brief.py`:
1. **Acento** (um), com contraste medido; diferente dos últimos pacotes do conjunto a evitar.
2. **Marca pequena**: símbolo, monograma ou glifo próprio, usado como o "spark" do Claude, pequeno e raro.
3. **Serifa de display** ou nenhuma.
4. **Fotografia** do Codex: luz e tratamento coerentes com o produto, sempre recortadas em cartões de raio 20–24 ou sangrando sob o vidro.
5. **Número-herói e vocabulário de dados** do produto.
6. **Modo**: claro por padrão na casa; escuro quando o uso é noturno ou de "cabine" (ex.: viagem, foco, monitoramento), ou quando a opção escolhida é escura.

A página Direções guarda as 5 opções e, abaixo, as 3 direções de estrutura no estilo escolhido: elas variam em estrutura (o que é o herói da tela, onde fica a ação, densidade), não em estética.

## 10. Checklist da base (entra no passe anti-slop)

- [ ] Toda figura grande é imagem gerada (Codex ok) ou SVG no padrão mínimo de `figuras-e-imagens.md` §3; nada de clipart (casa de triângulo com chaminé, boneco de bolinha, contorno grosso em forma simples)
- [ ] Legenda de figura ou gráfico numa grade ou numa linha só, sem item órfão na segunda linha
- [ ] Título sem hífen automático (`hyphens: auto` só em corpo de texto longo)

- [ ] Fundo cinza frio quase branco (ou escuro) e superfícies brancas; nada de creme ou papel.
- [ ] Inter/Geist em toda a interface; serifa só em display; nenhuma fonte manuscrita.
- [ ] Corpo ≥ 15 px no mobile; contraste medido.
- [ ] Vidro em todo cromo flutuante (topo, tab bar, barra de baixo, sheets, menus) e em nenhum conteúdo.
- [ ] Primária própria do produto (escolhida, não repetida de outro produto) e um acento usado pouco.
- [ ] Listas sem cartão por linha; cartões só para agrupar.
- [ ] Um número-herói por tela, no máximo.
- [ ] Tab bar de vidro de verdade (translúcida, aro de luz, conteúdo por trás, ativo em pílula clara, não bloco preto).
- [ ] CTA sólido flutuando sozinho, sem cápsula/aro em volta.
- [ ] Seleções inset com raio concêntrico; nenhuma seleção encostando na borda.
- [ ] Fluxo de entrada (boas-vindas → entrar → código) desenhado.
- [ ] Detalhes da §5 conferidos na captura em 2× (zoom), não só no tamanho normal.
- [ ] Nenhum rótulo de botão quebrando linha ou estourando (portão no navegador: `scrollWidth > clientWidth` em `.btn,.btn2,.gpill,.chip,.pill`, ignorando selos e `::after`), nos 3 idiomas.
- [ ] Um marcador de "feito" só (primária + check branco); verde de status não se confunde com a primária.

## 11. Padrões de componentes e pesquisa de flows

- Vitrine (pitch, landing, bento, cards, teaser): `vitrine-stageshow.md`.

- Componentes reutilizáveis (régua numérica, gráficos com linha de base, heatmap, anel com parciais, quadro de fila, estados de IA, anatomia de componente): `padroes-ui.md`.
- Estrutura de cada flow pesquisada no Mobbin e no Appllama antes de desenhar: `flows.md` §1b. O visual já está decidido aqui; a pesquisa é para passos, ramos, erro e desfazer.
