# 5 opções de design (Forja v2.15.3; bloco de gosto, pacotes próprios medidos e mesa na v3.1)

Detalhe da seção 4.2 do `SKILL.md`. Substitui a escolha entre 4 paletas aplicadas numa mini tela (v2.10). O usuário escolhe entre **5 opções de design completas**: estilo e cor, não só o acento. Duas são mais vibrantes, duas mais elegantes e uma é a base da casa nas cores do produto. Todas são refinadas. "Vibrante" não quer dizer barulhenta, e "elegante" não quer dizer apagada.

Roda depois da pesquisa (seção 1) e do brief de design (4.1), antes das direções de estrutura (4.5) e de qualquer tela.

## 1. Olhar os concorrentes primeiro

Antes de desenhar, olhe a linguagem visual de 3 a 5 concorrentes e de 1 ou 2 referências de qualidade fora da categoria. Fontes:
- Mobbin, se estiver `ok` no pré-voo;
- os sites e as screenshots da App Store e do Google Play;
- vídeos de review.

Anote em `build/referencias_visuais.py`, por concorrente:
- paleta dominante;
- família de fonte;
- forma (raios, contorno ou preenchimento);
- densidade;
- tratamento de superfície (vidro, sólido, sombra);
- clima;
- o que pegar e o que evitar.

Feche com duas linhas:
- **O que a categoria repete**: por exemplo, "todos em azul-marinho com cartões brancos", ou "todos em verde-limão com fonte arredondada";
- **Onde há espaço**: o que nenhum deles faz e combina com o produto.

Nada de copiar paleta, logo ou layout de concorrente: a anotação serve para posicionar, não para imitar.

**Medir em vez de olhar: `extract-taste`** (ibelick/skills, MIT). A skill transforma um site, imagem ou vídeo num canvas do "gosto" dele, com números medidos:
- valores por papel (`--taste-ground`, `--taste-ink`, `--taste-accent`, `--taste-sans`, `--taste-radius`, `--taste-ease`);
- de 3 a 6 regras de uma linha com número ("títulos 500 em 44/46, tracking −0,025em");
- paleta com a fatia de cada cor;
- fontes e escala de tipo;
- o "momento assinatura".
Use-a nos 2 ou 3 concorrentes que mais pesam e numa referência de qualidade, e leve os valores e as regras para o `referencias_visuais.py`. As 5 opções se posicionam frente a números, não a impressões ("todos usam tinta #0B1B2B e raio 6; a opção 2 foge com…").
- **Quem roda**: é código de terceiros. Só com o ok do usuário, instalado do repositório oficial (`npx skills add ibelick/skills --skill extract-taste`), de preferência no computador dele (o modo site precisa de Node, Chrome e acesso aos sites; na nuvem o shell não alcança os sites). Na sessão, use o caminho "Without Chrome" da própria skill: os prints dos concorrentes (Chrome do usuário, Mobbin, App Store) lidos como imagem e o CSS público lido pelo WebFetch, com os valores medidos a olho marcados com `≈`.
- **Fontes**: fonte paga da fonte vira a aberta mais próxima, anotada em "Swaps". Nunca se copiam os arquivos de fonte do concorrente.
- **Imagens do concorrente**: aparecem só no canvas de referência (o `source.<ext>`, que não vai para o repositório nem para o pacote). Nenhuma peça do pacote usa nome, logo, texto ou foto deles.

**O que foi medido vira um bloco de gosto por referência** (v3.1). Em `build/referencias_visuais.py`, cada concorrente medido e cada referência de qualidade leva, além dos campos acima, o bloco no formato do cabeçalho de um canvas da `extract-taste`:

```
Feels:  denso e técnico; fundo escuro, quase sem cor; motion que mal se nota
Rules:  - Tinta #ededed / #a1a1a1 / #6e6e6e sobre #0b0b0c; nunca texto branco puro
        - Títulos 500 em 44/46, tracking -0.025em; corpo 15/24 em 400
        - Uma coluna de texto ≈ 45% da largura, à esquerda; seções 3× o espaço interno
Swaps:  nenhuma
Avoid:  acento saturado fora de status, sombra em fundo escuro, peso acima de 500
```

- De 3 a 6 regras, **uma linha cada** (até 130 caracteres), **cada uma com número**.
- Uma regra só entra se um modelo capaz, ouvindo "faça parecido com isto", erraria sem ela: um peso estranho, um tracking, um cinza tingido no lugar do cinza puro.
- Números exatos para tipo, cor, borda e tempo. **Layout em proporção e relação** ("coluna ≈ 45% da largura", "a imagem sangra na borda direita"), nunca em coordenada: a regra precisa caber numa página que a referência nunca teve.
- Valor lido a olho leva `≈`.

**Os seus pacotes também se medem** (v3.1). Antes da tabela das 5, leia os pacotes anteriores do mesmo dono que ele elogiou (`state/guardados.json`, quando o produto tem história, e o que ele disse nas conversas: "esse ficou 8", "gostei dessa tela"):

- os valores vêm **do código, não do print**: o `brand.py` e o `tokens.json` do pacote dizem a tinta, a escala de tipo, os raios, as sombras e as curvas. Código que você tem vale mais que qualquer medição;
- escreva um bloco de gosto para cada pacote elogiado em `referencias_visuais.py`, com `origem: "proprio"`, e o que o dono disse dele em uma linha;
- uso: a opção **da casa** parte desses números (o que ele já aprovou em tipo, densidade, raio e motion) e troca o que é do produto (primária, marca pequena, figura). As outras quatro dizem em `posição` como se afastam dela;
- o que **não** se repete continua valendo: a primária e a marca pequena de um pacote anterior não voltam (`docs/forja/paletas-usadas.md`).

Sem pacote anterior elogiado, a opção da casa parte do `estilo-base.md`, como antes.

## 2. A tabela das 5 (antes de desenhar)

Escreva em `build/opcoes.py` uma linha por opção:

| Campo | O que vai |
|---|---|
| nome | descritivo e curto ("Coral e tinta", "Editorial noturno"), nunca "A/B/C" |
| família | `vibrante`, `elegante` ou `casa` |
| clima | 2 a 3 palavras + "nunca parecer" |
| posição | como ela se coloca frente aos concorrentes (segue a categoria, foge dela, ocupa o espaço vazio) |
| paleta | fundo, superfície, texto, texto secundário, primária, acento, sucesso, erro; claro e, se fizer sentido, escuro |
| fontes | interface + display (serifa, grotesca, mono) |
| forma | escala de raios, contorno ou preenchimento, espessura de traço dos ícones |
| superfície | vidro (onde), sólido, sombra; nunca vidro em conteúdo |
| densidade | arejada, média ou densa |
| motion | a assinatura (ex.: "número que conta", "sheet com mola curta", "corte seco") |
| custo/risco | o que ela exige ou arrisca (ex.: "foto forte para funcionar", "contraste do coral no branco") |
| gosto | o bloco **Feels / Rules / Swaps / Avoid** da opção (formato da seção 1), em `build/gosto.md`: um título `## <n> · <nome>` e o bloco embaixo |

Regras da mistura:
- **2 vibrantes**: cor saturada como identidade, em blocos, no número-herói, em superfícies inteiras, em duotons. Nunca em gradiente de lavagem, glow ou texto em gradiente. Exemplos de direção (não de valor): cor primária forte com tinta escura; dois tons complementares em blocos; fundo colorido com cartões brancos.
- **2 elegantes**: contenção. Neutros profundos ou quentes, um acento discreto (metal, vinho, petróleo, oliva), serifa editorial no display, mais respiro, linhas finas. Exemplos: editorial claro; escuro de verdade (noturno, premium); monocromático com um acento.
- **1 da casa**: a base do `estilo-base.md` (minimal nativo com vidro, Inter/Geist, cinza frio, estilo Claude, Revolut e Flighty) com a primária própria do produto.
- **Diferença real**: cada par de opções difere em pelo menos 3 destes eixos: família de cor, par de fontes, forma, densidade, superfície e modo (claro ou escuro). Duas opções que só trocam a cor são uma opção só.
- **Sem repetir produtos anteriores**: a primária e a marca pequena não repetem os pacotes recentes (`docs/forja/paletas-usadas.md` e o `brand.py` dos builds locais).
- **Pedido do usuário manda**: se ele disse "cores vivas ligadas à igreja" ou "algo premium", as 5 continuam diferentes, mas todas respondem ao pedido; diga como cada uma responde.

**O bloco de gosto é o contrato da opção** (v3.1). A tabela descreve; o bloco é o que quem constrói obedece, e é ele que impede a opção de derivar para a base da casa na décima tela. Escreva os 5 em `build/gosto.md` **antes** de desenhar e confira:

```sh
python3 <forja>/scripts/gosto_check.py build/gosto.md --min 5
```

O gate falha com regra sem número, regra de mais de uma linha, coordenada no lugar de proporção, menos de 3 ou mais de 6 regras, bloco sem `Swaps` ou sem `Avoid`, e duas opções com as mesmas regras (são uma opção só). Regra que aparece nas 5 é piso da casa (seção 3), não o que diferencia: o gate avisa e ela sai do bloco. Cada tela-chave é construída **a partir do bloco**, não o contrário; se a tela pedir algo que o bloco proíbe, mude o bloco e diga por quê. O `entrega_check.py` cobra o `build/gosto.md` como passo da primeira etapa.

## 3. O piso de refinamento (vale para as 5)

- Contraste medido (`scripts/contrast.py`): texto ≥ 4,5:1, texto grande e UI ≥ 3:1, em cada paleta. Cor de marca clara nunca vira texto em branco; crie a variante escura.
- Legibilidade da base: corpo ≥ 15 px (16–17 no mobile), nada manuscrito, `tabular-nums`, sem rótulo em caixa alta.
- Contrato anti-slop (`anti-slop.md`): um acento por tela, uma família de cinzas, escala de raios, um conjunto de ícones de traço, sem emoji, sem eyebrow, sem palavra em itálico no título, sem seta no fim de link.
- Detalhes do `estilo-base.md` §5 (os que separam 8 de 10) em todas, não só na da casa.
- Vibrante bem-feita usa cor com intenção: um campo de cor, um número, uma superfície; o resto segura. Elegante bem-feita tem hierarquia por tamanho e peso, não por cor.

## 4. Construir e mostrar

- **Uma folha de peças por opção, não uma tela só** (v3.2; `pecas-das-opcoes.md`): a tela-chave (a que mais vende o produto: primeiro valor ou visão geral), em tamanho real e com motion, e ao lado os componentes reais do produto naquele estilo, com os estados lado a lado: paleta com a fatia de cada cor, fontes e escala de tipo, botões, campos, seleção, lista, cartão do número-herói, navegação e o momento assinatura (mais sheet, feedback e aplicação; com escopo web, a mesma tela em 1440). Mesmas peças, mesma ordem e mesmos dados nas 5. O molde é `scripts/opcoes_molde.py` e o gate, `scripts/pecas_check.py`.
- Um HTML autocontido por opção (`build/opcoes/<n>-<nome>.html`), juntos com o seletor:
  ```sh
  python3 <forja>/scripts/seletor.py out/opcoes.html build/opcoes/1-coral.html:"Coral e tinta · vibrante" … --titulo "<Produto> · 5 opções" --recomendada 3
  ```
- **O arquivo abre na mesa** (v3.1): as 5 lado a lado, cada uma com o nome em cima, com zoom (⌘/Ctrl + rolagem ou pinça) e pan (arrastar ou rolar). É onde se compara e se mistura: clicar no nome copia "2 · Dois tons" para colar na resposta. Duplo clique numa opção, ou a tecla do número, abre ela **sozinha**, em tamanho real e com o motion; `Esc` ou `M` volta para a mesa, `0` enquadra tudo. A mesa é para comparar; **a escolha se confirma olhando a opção sozinha**, porque reduzida ninguém julga tipo nem motion.
  - `--largura` e `--altura` dão o tamanho de cada opção na mesa (padrão 1280 × 860; a altura cresce até o conteúdo). Só mobile: `--largura 520`.
  - **Por peça** (v3.2): a pílula de cima tem "Tudo" e um botão por peça. Escolher "Botões" recorta cada opção nos botões dela e põe as cinco lado a lado; `[` e `]` trocam de peça. Convide a pessoa a olhar por peça antes de responder, e aceite a mistura por peça ("os botões da 2 com a tipografia da 4").
  - `--abrir sozinha` volta ao comportamento antigo (uma por vez). As 3 direções de estrutura (4.5) usam o mesmo seletor.
- Rode `slop_check.py` e `contrast.py` nas 5 antes de mostrar, o `gosto_check.py` no `build/gosto.md` e o `pecas_check.py build/opcoes/*.html --json state/pecas.json`.
- **Parada** (usuário presente): envie `out/opcoes.html` com SendUserFile (`display: render`) e pergunte com AskUserQuestion. A recomendada vai primeiro, com o porquê em 1 linha. Ele pode misturar ("paleta da 2 com a fonte da 4"): aplique a mistura numa sexta tela e confirme antes de seguir.
- **Rejeitou as 5**: pergunte o que incomodou, reescreva a tabela com o motivo e diverja de novo. Não ajuste as mesmas.
- **Ninguém para responder** ou lote: siga a recomendada e diga isso na entrega.

## 5. Depois da escolha

- Os tokens da opção escolhida viram o `brand.py` (cores por papel, fontes, raios, sombras, motion) e o Design System (`design-system.md`).
- O **bloco de gosto** da escolhida vai para o `design_brief.py` e, no handoff, para a seção "Gosto" do `DESIGN.md` (`lancamento-e-handoff.md`). Numa mistura ("paleta da 2 com a fonte da 4"), reescreva o bloco da sexta tela e passe o `gosto_check.py` de novo. Os blocos das descartadas ficam em `build/gosto.md`, com o motivo em Decisões.
- Registre em `design_brief.py` → Decisões ("Opção 3 · Coral e tinta, escolhida em <data>; descartadas: …, porque …") e acrescente a primária em `docs/forja/paletas-usadas.md`.
- No canvas, a página **Direções** guarda as 5 opções numa linha (a escolhida marcada na legenda) e, abaixo, as 3 direções de estrutura (4.5).
- As 3 direções de estrutura são feitas já no estilo escolhido. Se o usuário pedir menos paradas ("constrói direto"), pule a parada das direções e siga a estrutura recomendada; as 5 opções nunca se pulam com o usuário presente.
