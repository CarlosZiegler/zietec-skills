# Regras da ui-craft

Cada regra tem um id (para citar em revisão e PR), o que fazer, o número e como checar. "auto" no fim quer dizer que `scripts/auditar.py` mede sozinho.

Leia só o bloco que a tarefa pede. A ordem dos blocos é a ordem em que as decisões aparecem num projeto.

---

## A. Antes de desenhar

**A1 · Feature antes da casca.** Desenhe primeiro a tela que faz o trabalho principal (o formulário de reserva, a lista de pedidos), não a navegação, o header ou o layout geral. A casca só aparece quando já existem 3 telas reais para ela servir.
Checa: a primeira tela produzida resolve uma tarefa do usuário.

**A2 · Fidelidade baixa primeiro.** Primeiro passe em tons de cinza, sem cor nem sombra. A hierarquia tem que funcionar só com tamanho, peso, espaço e contraste. Cor entra depois, para reforçar.
Checa: screenshot em escala de cinza; o principal continua sendo visto primeiro.

**A3 · Escopo pequeno e real.** Desenhe a versão que dá para entregar e marque o que é "depois". Uma tela que funciona vale mais que cinco com estados faltando.
Checa: cada tela desenhada tem seus estados (D. Estados).

**A4 · Personalidade decidida.** Escolha antes três sinais: fonte (serifada = séria e editorial, geométrica = amigável, grotesca = neutra e técnica), raio (0–2 px formal, 6–8 px neutro, 12–16 px amigável) e cor dominante. Mantenha os três em todo lugar.
Checa: um só raio-base por app (mais o pill, se houver) e no máximo 2 famílias de fonte.

**A5 · Escolhas limitadas.** Nunca invente um valor na hora. Tamanho, espaço, cor, sombra, raio e peso saem de escalas definidas antes (`references/tokens.md`, `scripts/tokens.py`).
Checa: nenhum valor fora dos tokens no código (grep por hex e px soltos). auto (espaço e tipo)

---

## B. Hierarquia

**B1 · Nem tudo é igual.** Em cada tela há um elemento primário, alguns secundários e o resto é terciário. Escreva quais são antes de estilizar.
Checa: dá para apontar o primário em 1 segundo (teste do borrão).

**B2 · Tamanho não é a única alavanca.** Use peso (400 e 600–700; evite 300 em texto de UI) e cor (3 níveis de texto) antes de aumentar fonte. Título grande e fino perde para título médio e forte.
Checa: no máximo 3 cores de texto por tela: primária, secundária e terciária.

**B3 · Ênfase por recuo.** Quando algo não se destaca, deixe os vizinhos mais quietos em vez de gritar mais alto. Ex.: itens inativos do menu em cor secundária, não o ativo em cor berrante.
Checa: o elemento ativo é o único com a cor de destaque no grupo.

**B4 · Texto cinza em fundo colorido não.** Cinza sobre cor parece apagado e sujo. Use a cor do fundo com outro tom (mais clara ou mais escura, mesma matiz) ou branco/preto com transparência só sobre foto.
Checa: texto secundário sobre fundo colorido usa a matiz do fundo. auto (contraste)

**B5 · Rótulo é último recurso.** "Email: ana@x.com" vira só "ana@x.com"; o formato já diz o que é. Quando precisar, junte rótulo e valor ("12 pedidos abertos") em vez de "Pedidos abertos: 12". Em painéis onde o usuário procura o rótulo, deixe o rótulo pequeno e o valor forte.
Checa: nenhum par "Rótulo: valor" onde o valor se explica.

**B6 · Hierarquia visual ≠ hierarquia do documento.** Use h1/h2 pela semântica e estilize pelo papel. Título de seção de um painel muitas vezes deve ser pequeno, não grande.
Checa: a tag semântica está certa e o tamanho visual segue o papel, não a tag.

**B7 · Peso e contraste se compensam.** Ícone sólido pesa mais que texto: deixe o ícone em cor mais suave. Borda fina some: compense com mais largura (2 px) em vez de cor mais escura.
Checa: ícones ao lado de texto não roubam a atenção do texto.

**B8 · Ação pela importância, não pela semântica.** Um "Excluir" secundário numa página não é botão vermelho sólido. Vermelho sólido só na confirmação, quando excluir é a ação principal ali.
Checa: um único botão primário (sólido) por área de ação. auto

---

## C. Espaço e layout

**C1 · Comece com espaço demais.** Primeiro passe com espaço generoso; depois aperte até ficar certo. Apertar é mais fácil que abrir espaço.
Checa: entre seções há pelo menos 2× o espaço que há dentro de um card.

**C2 · Escala de espaço não linear.** Os valores perto do zero ficam próximos e os grandes ficam espaçados, com saltos de ~25 % ou mais: 4, 8, 12, 16, 24, 32, 48, 64, 96, 128. Nada fora da escala.
Checa: ≥ 90 % dos espaçamentos são da escala. auto

**C3 · Agrupar pelo espaço.** O espaço entre elementos de um grupo é bem menor que o espaço entre grupos (no mínimo 2×). Rótulo de formulário fica mais perto do seu campo que do campo de cima.
Checa: nenhum espaço ambíguo (o mesmo valor dentro e entre grupos).

**C4 · Não precisa encher a tela.** Se o conteúdo pede 600 px, use 600 px. Formulários e textos têm largura máxima própria; não estique para 1440.
Checa: formulário ≤ 560 px, texto corrido ≤ 75 caracteres.

**C5 · Grade não é lei.** Barras laterais e cards têm largura fixa que faz sentido (sidebar 240–280 px), e o conteúdo flexível ocupa o resto. Não force tudo em porcentagens de 12 colunas.
Checa: a sidebar não muda de largura entre 1280 e 1920.

**C6 · Tamanho relativo não escala.** Títulos não diminuem na mesma proporção que o corpo em telas pequenas: um h1 de 48 px vira 28–32 px no celular, enquanto o corpo continua 16 px. Padding de botão não é proporcional à fonte: botões grandes ganham mais padding horizontal que vertical.
Checa: h1 no mobile entre 1,6× e 2× o corpo.

**C7 · Proximidade mostra pertença.** Espaço maior acima de um título de seção e menor abaixo, para ele se ligar ao conteúdo que introduz.
Checa: margem acima do título ≥ 2× a margem abaixo.

---

## D. Texto

**D1 · Escala tipográfica fechada.** De 5 a 7 tamanhos para o app inteiro, escolhidos à mão para dar números inteiros: 12, 14, 16, 18, 20, 24, 30, 36, 48 (escolha um subconjunto). Nunca `em` aninhado.
Checa: ≤ 6 tamanhos distintos por tela, todos da escala. auto

**D2 · Fontes boas e testadas.** Para UI, uma sans com pelo menos 5 pesos e altura-x generosa (Inter, Geist, IBM Plex Sans, Manrope, DM Sans, Figtree, Public Sans). Em dúvida, uma família só. Evite fontes de display em texto de interface.
Checa: corpo numa família com ≥ 400 e 600 disponíveis.

**D3 · Largura de linha.** Texto corrido entre 45 e 75 caracteres por linha (`max-width: 65ch` é um bom padrão).
Checa: nenhum parágrafo com mais de 80 caracteres por linha. auto

**D4 · Altura de linha proporcional.** Corpo 1,5–1,6; texto pequeno (≤ 14 px) até 1,6; títulos grandes 1,1–1,25 (quanto maior a fonte, menor a altura de linha). Linha longa pede altura de linha maior.
Checa: line-height ÷ font-size dentro da faixa do tamanho. auto

**D5 · Linha de base, não centro.** Quando textos de tamanhos diferentes ficam lado a lado (título e link "Ver tudo"), alinhe pela linha de base (`align-items: baseline`).
Checa: em cabeçalhos com dois tamanhos, `align-items: baseline`.

**D6 · Nem todo link precisa de cor.** Em listas e navegação onde quase tudo é clicável, use peso ou cor mais escura e sublinhado no hover. Cor de link fica para links dentro de texto corrido.
Checa: uma lista de links não fica toda azul.

**D7 · Alinhamento pela leitura.** Texto à esquerda (no LTR); centralizar só blocos curtos de até 2–3 linhas. Números em tabela à direita e com `tabular-nums`. Nunca justificado sem hifenização.
Checa: nenhum parágrafo centralizado com mais de 3 linhas. auto (números)

**D8 · Espaçamento entre letras.** Títulos grandes com tracking negativo: −0,01 em a partir de 24 px, −0,02 em a partir de 36 px e até −0,04 em em display (≥ 60 px). Texto em CAIXA ALTA pequeno com tracking positivo (+0,05 a +0,12 em) e peso ≥ 500; nunca caixa alta em frases longas. Corpo no padrão da fonte.
Checa: todo `text-transform: uppercase` tem letter-spacing ≥ 0,05 em. auto

**D9 · Pesos com intenção.** Dois pesos no texto normal (400 e 600), um terceiro (700) só para títulos. Nada abaixo de 400 em tamanhos de UI.
Checa: nenhum texto < 16 px com peso < 400.

---

## E. Cor

**E1 · Pense em matiz, saturação e luz.** Ajuste cor em HSL ou OKLCH, nunca "no olho" em hex. Para gerar tons perceptualmente uniformes, prefira OKLCH (`scripts/tokens.py`).
Checa: a paleta vem de um gerador ou de tokens, não de hex escolhidos um a um.

**E2 · Mais cores do que parece, todas definidas antes.** Cinzas: 9–11 tons. Primária: 9–11 tons. Cores de estado (sucesso, aviso, erro, info): 5–9 tons cada. Nunca `lighten()` ou `darken()` na hora.
Checa: todas as cores usadas estão nos tokens; ≤ 3 matizes além dos cinzas. auto (contagem)

**E3 · Construa os tons a partir das pontas.** Escolha o tom-base (bom como fundo de botão), o mais escuro (bom para texto) e o mais claro (bom para fundo de alerta), e preencha o meio. Ajuste no olho depois; os números são ponto de partida.
Checa: o tom 50 serve de fundo de alerta e o 900 serve de texto sobre ele, com contraste ≥ 7:1.

**E4 · Luz mata saturação.** Tons muito claros e muito escuros perdem cor: aumente a saturação (ou o croma) nas pontas. Para escurecer, gire a matiz um pouco em direção ao vermelho ou ao azul escuro; para clarear, em direção ao amarelo. Fica mais rico que só mudar a luz.
Checa: o tom 900 ainda parece da mesma família, não marrom ou cinza.

**E5 · Cinzas com temperatura.** Cinza puro parece morto. Dê 2–10 % de saturação para o lado da cor da marca (azul = frio, amarelo/laranja = quente) e mantenha a mesma temperatura em todos os tons.
Checa: cinzas com croma > 0 e a mesma matiz em toda a escala.

**E6 · Contraste com bom gosto.** Texto normal ≥ 4,5:1 e texto grande (≥ 24 px, ou ≥ 18,66 px em negrito) ≥ 3:1. Em APCA (guia de projeto, não norma), mire Lc 75 para corpo (ideal 90), Lc 60 para texto de conteúdo secundário, Lc 45 só para títulos grandes e nunca abaixo de Lc 30. Elementos de interface que não são texto (borda de input, ícone de ação) ≥ 3:1. Quando texto branco num fundo colorido não passa, inverta: fundo claro da matiz e texto escuro da matiz.
Checa: todo texto visível passa no contraste. auto

**E7 · Cor nunca sozinha.** Status, erro, positivo/negativo e séries de gráfico também dizem com ícone, texto ou forma. Cores que precisam ser distinguidas diferem também na luminosidade.
Checa: cada badge de status tem texto; cada erro tem mensagem.

**E8 · Uma cor de destaque por área.** A cor primária marca ações e estado ativo; se ela está em tudo, nada se destaca. Fundo de seção colorido conta como destaque.
Checa: a cor primária cobre < 10 % da área da tela (fora fotos).

---

## F. Profundidade

**F1 · Uma fonte de luz.** A luz vem de cima. Elementos elevados ganham borda/sombra mais clara em cima (inset de 1 px com branco a 10–20 %) e sombra mais escura embaixo. Elementos afundados (inputs, trilhos) invertem.
Checa: todas as sombras deslocam para baixo (offset-y > 0), nunca para o lado.

**F2 · Sombra mostra elevação.** Sombra tingida com a matiz da marca (não preto puro) e opacidade baixa (0,04–0,14). Defina 5 níveis e use pela altura do elemento: 1 botão/card em repouso, 2 dropdown, 3 popover sticky, 4 modal, 5 toast acima de tudo. Mais alto = sombra maior, mais difusa e mais longe.
Checa: ≤ 5 sombras distintas no app, cada uma de um nível. auto (contagem)

**F3 · Sombra em duas camadas.** Uma sombra grande e suave (luz ambiente) e uma pequena, curta e mais escura (contato com a superfície). Em níveis altos, a camada de contato some.
Checa: os níveis 1–3 têm duas camadas.

**F4 · Profundidade sem sombra.** Mais claro que o fundo = mais perto; mais escuro = mais longe. Em design plano, use tons de fundo e sombras sólidas curtas (sem blur) para dar camada.
Checa: cards sobre fundo cinza-claro são mais claros que o fundo.

**F5 · Sobrepor cria camadas.** Um card que sai do limite do bloco de fundo, uma imagem que cruza duas seções ou um avatar com anel da cor do fundo sobre outro dão profundidade sem sombra.
Checa: (de gosto) pelo menos um ponto de sobreposição em telas de marketing.

**F6 · Sombra no modo escuro.** No escuro, sombra quase não aparece: mostre elevação clareando a superfície (um tom acima por nível) e com uma borda sutil de 1 px.
Checa: no dark, superfícies elevadas são mais claras que o fundo.

---

## G. Separação e acabamento

**G1 · Menos bordas.** Antes de pôr borda, tente: sombra de nível 1, fundos de tons diferentes, ou mais espaço. Borda em tudo deixa a tela poluída.
Checa: no máximo um tipo de separador por região; cards sem borda E sombra ao mesmo tempo (escolha um).

**G2 · Melhore os padrões.** Lista com marcadores vira ícones ou checks; citação ganha aspas grandes decorativas; link ganha sublinhado customizado; checkbox e radio ganham a cor da marca (`accent-color`).
Checa: nenhum `<ul>` de features com marcador padrão numa landing.

**G3 · Cor com bordas de destaque.** Uma faixa de 3–4 px na cor da marca no topo de um card, à esquerda de um alerta ou sob o item ativo do menu dá cor sem tingir a tela.
Checa: (de gosto) alertas usam borda lateral ou fundo tingido, não ambos fortes.

**G4 · Fundos com intenção.** Para quebrar a monotonia: alterne fundos de seção (dois tons), use um gradiente de duas matizes próximas (≤ 30° de distância) ou um padrão repetido em baixo contraste. Nada de gradiente arco-íris.
Checa: gradientes com matizes próximas.

**G5 · Estado vazio é a primeira impressão.** Toda lista e painel tem estado vazio desenhado: ilustração ou ícone, uma frase do que vai aparecer ali e a ação que cria o primeiro item. Esconda filtros e abas que não servem com zero itens.
Checa: cada lista tem empty state com ação.

**G6 · Pense fora da caixa.** Nem todo dado é tabela. Dropdown pode ter seções e ícones; tabela pode ter linhas com duas linhas de texto e avatar; opções de rádio podem ser cards selecionáveis.
Checa: (de gosto) as escolhas importantes usam cards selecionáveis em vez de select nativo.

---

## H. Imagens e ícones

**H1 · Fotos boas ou nenhuma.** Foto genérica de banco de imagem parece falsa. Use foto real, ilustração consistente ou nada. Na Forja, imagens via Codex (`references/imagens-codex.md`).
Checa: todas as imagens de um conjunto têm o mesmo estilo e luz.

**H2 · Texto sobre imagem com contraste estável.** Sobreposição escura (preto a 40–60 %), gradiente na região do texto, imagem com menos contraste/brilho ou sombra de texto bem difusa. O texto passa 4,5:1 em qualquer ponto da foto.
Checa: contraste medido no pior ponto da imagem atrás do texto.

**H3 · Tudo tem tamanho certo.** Ícone desenhado para 16–24 px fica tosco em 64 px: para tamanhos grandes, coloque o ícone pequeno dentro de uma forma com fundo. Logo e screenshots não são reduzidos a ponto de não dar para ler; use um recorte.
Checa: ícones de UI em 16, 20 ou 24 px; acima de 32 px, ícone dentro de um container.

**H4 · Conteúdo do usuário é imprevisível.** Avatares e fotos enviados ficam numa caixa de proporção fixa com `object-fit: cover`. Fotos com fundo parecido com o da UI ganham uma sombra interna sutil (inset 1 px, preto a 10 %) para não vazarem.
Checa: toda imagem de usuário com `aspect-ratio` e `object-fit`. auto

**H5 · Ícones de uma família só.** Um conjunto (Lucide, Phosphor, Heroicons) com o mesmo traço (1,5 ou 2 px) e o mesmo estilo (linha ou sólido). Nada de emoji como ícone de interface.
Checa: nenhum emoji em botão, menu ou título.

---

## I. Componentes

**I1 · Hierarquia de botões.** Primário (sólido, 1 por área), secundário (contorno ou fundo suave), terciário (só texto). Destrutivo segue a mesma hierarquia. Altura 40 px no desktop, 44–48 px no toque; padding horizontal ≈ 2× o vertical.
Checa: um sólido por grupo de ações. auto

**I2 · Alvos de toque.** No mínimo 44×44 px no toque e 24×24 px com ponteiro; se o visual é menor, aumente a área clicável. Entre dois alvos, pelo menos 8 px.
Checa: auto (com `--mobile`)

**I3 · Formulários.** Uma coluna; rótulo acima do campo; placeholder não substitui rótulo; campo com altura de 40–48 px e fonte ≥ 16 px no celular; largura do campo sugere o tamanho da resposta (CEP curto, nome longo); erro abaixo do campo, em texto, sem apagar o que foi digitado; botão de enviar diz o resultado.
Checa: nenhum input sem `<label>`; fonte de input ≥ 16 px no mobile.

**I4 · Tabelas.** Números alinhados à direita com `tabular-nums`; cabeçalho em texto secundário, não em negrito pesado; linhas com 44–56 px; separadores leves ou zebra suave, não grade completa; ação da linha à direita.
Checa: auto (números)

**I5 · Cards.** Padding de 16–24 px; raio interno = raio externo − padding; uma ação primária no máximo; título, metadado e ação em três níveis de hierarquia.
Checa: raios aninhados concêntricos.

**I6 · Modais e sobreposições.** Largura 400–640 px; fundo escurecido de 40–60 %; título que diz a ação; botões no rodapé com o primário no fim; fecha com Esc e clique fora (exceto em formulário com dado digitado).
Checa: foco vai para o modal e volta ao fechar.

**I7 · Navegação.** Item ativo com 2 sinais (peso + cor, ou fundo + cor); no máximo 7 itens no primeiro nível; ícones na sidebar todos com rótulo.
Checa: o ativo se distingue em escala de cinza.

**I8 · Estados de todo componente.** Repouso, hover, foco visível (anel de 2 px com 2 px de afastamento), ativo, desabilitado (opacidade 40–50 % e sem ponteiro), carregando (mantém o rótulo e mostra spinner), erro.
Checa: foco visível em todo controle (Tab pela tela).

---

## J. Modo escuro

**J1 · Não é inverter.** Fundo cinza muito escuro (não preto puro): #0B0B0C a #18181B. Texto principal em 90–95 % de luminosidade, não branco puro.
Checa: fundo do dark com luminosidade entre 4 % e 10 %.

**J2 · Saturação menor.** Cores de marca ficam 10–20 % menos saturadas e um pouco mais claras no escuro, senão vibram.
Checa: a primária do dark é um tom mais claro da mesma matiz.

**J3 · Elevação pela luz.** Cada nível de superfície é um tom mais claro (ver F6). Bordas de 1 px com branco a 6–10 %.
Checa: 3–4 tons de superfície no dark.

**J4 · Contraste nos dois temas.** Todo par texto/fundo passa no claro e no escuro. Teste os dois.
Checa: auto (rode a auditoria nos dois temas).

---

## K. Os erros de "UI feita por IA"

| Sintoma | Regra | Correção |
|---|---|---|
| Gradiente roxo-azul em tudo, fundo com "glow" | E8, G4 | Uma cor dominante da marca; gradiente só de matizes vizinhas e num lugar |
| Todos os cards iguais, em grade de 3, com ícone em círculo | B1, G6 | Um destaque; varie o tamanho; ícone dentro de forma só quando ajuda |
| Tudo centralizado | D7 | Texto à esquerda; centro só para blocos de até 3 linhas |
| Cinco tamanhos de título parecidos | D1 | Escala fechada, saltos ≥ 25 % |
| Cinza puro, sem temperatura | E5 | Cinzas tingidos pela marca |
| Borda E sombra E fundo em cada card | G1 | Um separador por região |
| Botões sólidos lado a lado | I1, B8 | Um primário; o resto secundário ou texto |
| Espaços 13, 17, 22 px | C2 | Escala de espaço |
| Texto cinza-claro ilegível | E6 | 4,5:1 |
| Emoji como ícone | H5 | Uma família de ícones |
| Eyebrow em caixa alta sobre todo título | B1, D8 | Só quando ajuda a navegar; com tracking |
| Rótulo "Label: valor" em tudo | B5 | O valor se explica |
| Raio de 24 px em tudo, inclusive inputs | A4, I5 | Um raio-base; concêntrico |
| Página esticada em 1440 px | C4 | Largura máxima por conteúdo |
