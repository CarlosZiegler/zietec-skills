# Forja: análise da rodada 2 (base da v2.17.0)

Dado de origem: o diário do processo de um produto com história refeito em seis canvases (146 linhas, de 04/12 a 06/12/2026, Forja v2.15.3 a v2.16.3), o registro das avaliações às cegas, o changelog do build e os contornos locais que o projeto escreveu para os scripts da skill. Tudo lido inteiro. O projeto só aparece aqui e no CHANGELOG, como caso de origem; a skill continua genérica.

Como ler: cada linha do diário foi atribuída a **uma** causa (a que explica o custo). As linhas 54, 55 e 105 existem duas vezes no diário; aqui são 54a/54b, 55a/55b e 105a/105b.

## 1. Causas

| # | Causa | Linhas | Quais | Custo anotado no diário |
|---|---|---|---|---|
| C1 | **Coerência entre telas**: os gates medem prancha por prancha; nada conferia a mesma pessoa, o mesmo papel, a mesma conta e a mesma regra de privacidade de uma tela para a outra | 26 | 7, 44, 45, 54a, 54b, 59, 60, 71, 77, 78, 79, 80, 81, 83, 84, 94, 97, 104, 105b, 106, 108, 117, 119, 120, 126, 131 | 6 rodadas de correção inteiras (uma por avaliação); 40 + 25 + 25 min só para levar os números à verdade única antes de tocar em prancha |
| C4 | **Scripts e passes da skill**: bug ou aresta que deu falso achado, erro de uso ou medida errada | 22 | 9, 20, 28, 29, 36, 42, 47, 49, 55b, 68, 70, 92, 99, 100, 102, 109, 121, 122, 127, 130, 136, 143 | ~1 h 50 em minutos anotados e 12 rodadas de gate; 442 falsos problemas (linha 9), 10 falsos cortes (136), 74 falsos FAIL (68), 17 (102) |
| C9 | **Fontes e legado**: custo de ler o que já existia (ferramenta devolve texto demais, pasta de downloads misturada, contagens que não batem) | 17 | 2, 3, 15, 16, 17, 19, 21, 22, 23, 24, 25, 27, 33, 34, 66, 89, 116 | na rodada 1, o escopo errado do pacote inteiro; na 2, ~45 min e ~50 mil tokens de retorno de ferramenta |
| C11 | **Bug do build do projeto** (não da skill): substituição cega em string, `hash()` instável, módulo importado duas vezes, lista vazia tratada como falsa | 13 | 26, 40, 41, 61, 62, 64, 69, 82, 96, 111, 114, 133, 134 | ~13 builds ou folhas refeitas |
| C10 | **Imagens e Codex**: rota, login, filtro do gerador, imagem usada sem abrir | 12 | 1, 5, 12, 14, 37, 38, 56, 67, 72, 86, 90, 118 | 24 imagens à mão e 12 regeradas na rodada 1; ~50 min e 16 gerações para 7 figuras na 2 |
| C3 | **Publicação**: lotes, `canvas.json` apontando para prancha que não subiu, listar o canvas inteiro para trocar um arquivo, prancha escura esquecida num patch | 11 | 31, 32, 43, 65, 73, 87, 103, 105a, 112, 132, 139 | pouco relógio; muito contexto (60 KB de `list_files` para publicar 1 arquivo; 15 mil tokens em 5 chamadas de asset) |
| C5 | **Ordem e escopo com vários canvases**: pesquisa e referências visuais deixadas para o fim; gates do produto inteiro rodando numa etapa que só tem um canvas; portão final pensado para um canvas | 11 | 18, 35, 48, 51, 52, 53, 75, 76, 128, 129, 142 | o mesmo FAIL `referencias-visuais` em 4 etapas seguidas; 2.774 e 2.114 FAIL de outras superfícies escondendo o que era da etapa |
| C13 | **Sem causa na skill**: passo que funcionou, decisão registrada, limite do ambiente | 9 | 4, 13, 50, 58, 113, 115, 135, 140, 141 | nenhum |
| C2 | **Queda de sessão**: o servidor reiniciou quatro vezes (mais um limite de conta e um contexto cheio) | 7 | 6, 55a, 57, 88, 95, 123, 137 | 6 h 21 de relógio na rodada 2 (1 h 12 + 12 min + 29 min + 4 h 25 + 3 min) e ~1 h na rodada 1; **nenhum arquivo perdido** em nenhuma |
| C8 | **CSS do kit**: classe curta da tela colidindo com o CSS-base (`.r`, `.sub`, `.ph`), cor herdada sem contraste, estilo em linha que escapa do tema escuro | 7 | 46, 74, 85, 93, 101, 124, 125 | 7 rodadas, todas pegas na folha de contato ou no `auditar.py` |
| C7 | **Fonte de reserva e salto ao carregar**: a troca da reserva pela fonte baixada muda a quebra de linha | 5 | 39, 63, 98, 110, 138 | ~65 min e 11 rodadas de `shift_check` |
| C6 | **Altura da prancha**: o tipo Design aceita até 8.000 px e a landing passou | 3 | 30, 91, 107 | ~35 min em 7 rodadas de corte; conteúdo saiu da página para caber |
| C12 | **Passo sem portão** (rodada 1; corrigido na v2.16.0) | 3 | 8, 10, 11 | 1 h de revisão manual, handoff não enviado |
| | **Total** | **146** | | |

Três leituras do quadro:

1. **A causa mais cara não é a que tem mais minutos anotados.** C1 soma poucas horas no diário e custou seis rodadas de correção, porque só aparece quando alguém de fora olha.
2. **C2 mostra o que funciona.** As duas quedas com registro em dia (88 e 123) custaram 12 e 29 minutos; a que pegou 40 minutos de trabalho sem linha no changelog e sem seção no progresso (137) é a que deixou o coordenador sem saber o que estava publicado.
3. **C4 e C5 são ruído que treina a ignorar o gate.** Um FAIL que aparece igual em quatro etapas deixa de ser lido.

## 2. O que os gates não pegaram e a avaliação pegou

Seis avaliações às cegas, uma por canvas de telas e uma na rodada 1; todos os gates por prancha estavam em 0 FAIL antes de cada uma.

| Avaliação | Achados | P0 | P1 | P2 | P3 | O que era |
|---|---|---|---|---|---|---|
| Pacote da rodada 1 | 44 | 8 | 24 | 12 | — | dado diferente entre telas (não havia fonte única de exemplo) |
| App | 72 | 4 | 27 | 41 | — | privacidade dita de três jeitos, consentimento desligado com o dado em uso, fluxo com os prints cortados |
| Plataforma | 79 | 2 | 11 | 44 | 22 | 12 de 13 fluxos não fechavam: outra pessoa no print final, papel errado no topo, item enviado que some da fila; papel vendo dado que a matriz nega; agregados do mês que não somam |
| Site e checkout | 45 | 0 | 9 | 19 | 17 | taxa recorrente fora do preço, duas moedas na mesma cobrança, parcela que não bate com o total, sessão expirada com dado atrás do aviso |
| App do dono | 37 | 0 | 9 | 20 | 8 | contadores da mesma tela que se contradizem, publicar sem confirmação nem desfazer, nome e saúde no aviso da tela de bloqueio |
| Embaixadoras | 28 | 0 | 2 | 17 | 9 | uma regra de prazo dita de dois jeitos, lista de regras com contagem diferente em cada tela |
| **Total** | **305** | **14** | **82** | **153** | **56** | |

A avaliação do canvas Produto (doc, pitch e fluxos) ficou com o material pronto, sem relatório registrado em `state/avaliacao.md` até o fim do diário.

Quando as famílias de erro viraram regra no gate do projeto e rodaram contra as 117 pranchas **já publicadas** de um canvas, saíram 182 FAIL: continuidade de fluxo 48, papel × lugar 45, agregados 51 (43 + 8 do mês), calendário 19, entre canvases 6, papel × dado 5, contas 4, outros 4. Nas etapas seguintes, as regras escritas antes das telas pegaram 13, 11 e 27 FAIL na primeira rodada, antes de publicar, e a avaliação desses canvases não teve nenhum P0.

As três famílias que mais falharam, e que a skill passa a nomear:

- **Continuidade de fluxo**: a pessoa, o papel e o aparelho mudam no meio; o estado não segue do clique; falta a tela do depois de uma ação.
- **Agregados que não fecham**: total que não é a soma das partes, contador do filtro diferente das linhas, parcela × n diferente do total, dois contadores da mesma tela que se desmentem.
- **Papel × dado**: uma tela de um papel mostra nome junto de dado que a matriz de quem vê o quê nega; aviso, tela de bloqueio ou widget com nome e dado sensível.

## 3. Decisão por item

Legenda: **script** = correção num script que existe · **novo** = script novo · **regra** = texto no `SKILL.md` ou numa reference · **nada** = não entra, com o motivo.

### 3.1 Os oito itens pedidos

| Item | Linhas | Decisão | O que entra |
|---|---|---|---|
| 1. Fontes nos gates de layout | 136, 109 | **script** | `preview.localize` resolve o caminho absoluto; a pasta, o `local.css` e cada arquivo declarado são conferidos antes de medir; depois de carregar, `document.fonts` diz se alguma face declarada falhou ou se uma família usada ficou sem face. Vale para `bars_check`, `trunc_check`, `overlap_check`, `shift_check`, `prints` e o `--render` do `entrega_check`. Teste com caminho relativo, absoluto, pasta que não existe e arquivo corrompido |
| 2. Coerência como gate | C1 inteira | **novo** + **regra** | `scripts/coerencia_check.py`, `references/coerencia.md`, `prints.py --fluxos` (a avaliação lê a mesma lista que o gate) |
| 3. Avaliação às cegas com molde | 7, 54a, 54b, 62, 76, 77, 105b, 135 | **regra** | `references/avaliacao-as-cegas.md`: pedido para telas, pedido para doc e pitch (perguntas num arquivo, gabarito em outro), P0 a P3, dez heurísticas com nota, regra de correção |
| 4. Retomada depois de queda | C2 e C3 | **novo** + **regra** | `scripts/lote.py` (os cinco scripts de lote do projeto repetem o mesmo padrão), `references/retomada-e-publicacao.md`, regra curta no `SKILL.md` |
| 5. Ordem com vários canvases | C5 | **script** + **regra** | `entrega_check.py --fase inicio` antes do primeiro canvas de telas; `--canvas` para a avaliação de cada um; `fontes_check.py --superficie` para a etapa |
| 6. Pequenos consertos | C4, C6, C8 | **script** + **regra** | ver 3.2 |
| 7. Regras de conteúdo | avaliações | **regra** | sete linhas, cada uma na reference do assunto |
| 8. Diário | 105a e a própria forma do diário | **regra** | numerado, escrito por quem executa a etapa (subagente inclusive), com o que o orquestrador conferiu |

### 3.2 Scripts, linha a linha

| Linha | Script | Achado | Decisão |
|---|---|---|---|
| 136 | `preview.py` | `url(file://build/fonts/…)` com caminho relativo: as fontes não carregam e ninguém avisa | **script** (item 1) |
| 109 | `bars_check.py` | "cortado embaixo" só em espanhol, 4 rodadas; "o gate mede antes das fontes assentarem" | **script**: é o mesmo defeito da 136. A medida do projeto usava caminho absoluto (fontes carregadas) e o gate, relativo (fonte de reserva). Na prova (seção 5), essa mesma prancha tem 2 linhas de texto a mais e 73 px a mais de altura com a fonte de reserva |
| 99 | `trunc_check.py` | texto só para leitor de tela (caixa de 1 px com `clip`) acusado como corte | **script**: ancestral visualmente escondido fica de fora |
| 70 | `check_links.py` | o prefixo `D-` é lido como tela com todos os idiomas, sem aviso | **script** + **regra**: a mensagem diz que `Main`, `M-` e `D-` são reservados; `data-um-idioma` na raiz tira a prancha da exigência; os prefixos entram em `build-e-publicacao.md` |
| 130 | `check_links.py` | resumo "com seletor 3" num canvas com 12 arquivos com seletor | **script**: o resumo separa "na convenção de nomes" de "com seletor"; prancha fora da convenção que tem seletor passa a ter o seletor conferido (antes não era) |
| 28, 121 | `check_links.py` | pacote de um idioma exigia seletor | **nada**: corrigido na v2.16.2 e confirmado na linha 121 |
| 100 | `entrega_check.py` | `--secoes` sem valor dá erro de uso | **script**: sem valor = lista padrão; a ajuda diz o que cada forma faz |
| 42 | `entrega_check.py`, `imagens_check.py` | `Main` de índice tratado como landing | **nada**: corrigido na v2.16.2 (`data-indice`) |
| 51 | `entrega_check.py` | `preflight-r2.json` não é achado | **nada**: caso único (o nome com sufixo foi escolha do projeto) |
| 142 | `entrega_check.py` | portão final supõe um canvas e SendUserFile | **script**: a mensagem aceita a cópia confirmada para a pasta do usuário; a fase final continua uma por workspace, e a reference diz isso |
| 122 | `prints.py`, `_common.py` e os gates | a pasta de scripts entra na frente do `sys.path`; o `i18n.py` da skill (um molde) sombreia o do projeto | **script**: os scripts importam os irmãos e devolvem a pasta para o fim do caminho; regra em `build-e-publicacao.md` para script do projeto |
| 29, 143 | `slop_check.py` | um WARN de gradiente por prancha | **regra**: o agregado existe desde a v2.16.0; o projeto rodava uma cópia antiga em `build/` porque a skill mandava `python3 build/slop_check.py`. O texto passa a mandar rodar o da skill, nunca uma cópia |
| 143 | `slop_check.py` | ~13 s por prancha longa | **script**: a regra `hifen-em-titulo` varria o HTML inteiro com uma expressão de custo quadrático; passa a ler só o CSS |
| 68 | `imagens_check.py` | 74 FAIL `figura-sem-prancha` porque o inventário é do pacote e só um canvas foi passado | **script**: um achado só, dizendo para passar as pastas de todos os canvases |
| 102 | `fontes_check.py` | `guardados.json` com dois sentidos | **script** + **regra**: `guardados.json` = o que o usuário aprovou; `ficou-de-fora.json` = o que saiu de propósito, com motivo e origem |
| 52, 129 | `fontes_check.py` | 2.774 FAIL do produto inteiro numa etapa de um canvas | **script**: `--superficie` conta como FAIL só o que é da etapa e resume o resto numa linha |
| 20 | `fontes_check.py` | prova com caminho do workspace antigo | **regra**: `state/`, `contexto/` e as provas viajam juntos ao trocar de workspace (`fontes-e-legado.md`) |
| 23 | `fontes_check.py` | ignora imagens enviadas | **nada**: caso único; o índice de prints como fonte já é possível listando o arquivo de índice |
| 92 | `overlap_check.py`, `bars_check.py` | medem o conteúdo de `<details>` fechado | **script**: conteúdo de `details` fechado fica de fora nos dois |
| 47 | `shift_check.py` | fatias paralelas no mesmo temporário | **script**: já corrigido na v2.16.2; o mesmo cuidado entra em `_common.py`, `overlap_check.py` e `prints.py`, que tinham o mesmo nome fixo |
| 138 | `shift_check.py` | `data-shift="intencional"` não vale ao carregar | **script**: a exceção declarada passa a valer também para o salto ao carregar (o elemento marcado sai da soma) |
| 39, 63, 98, 110 | kit | reserva sem métrica casada | **regra**: fallback com `size-adjust` casado por família entra em `estilo-base.md` como parte do kit; título no limite da largura é corrigido encurtando |
| 49 | gridlines | o probe junta cartões aninhados | **regra**: a medida por caixa (coluna da tela e centro das linhas) vale como critério, com os desvios de tinta justificados por categoria |
| 127 | `trunc_check.py` | acusou o link cortado, com razão | **nada**: o gate funcionou |
| 9, 36, 55b | `check_links.py`, `gen_images.py` | idiomas fixos, prompt que pedia para salvar, entrada padrão aberta | **nada**: corrigidos na v2.16.0, v2.16.2 e v2.16.3 |
| 30, 91, 107 | altura | landing acima de 8.000 px, encolhida em 7 rodadas | **script** + **regra**: `entrega_check.py` reprova prancha acima do limite; a regra é dividir em duas pranchas com a costura dita, não cortar conteúdo |
| 93, 124, 125 | CSS | `.sub`, `.r` e `.ph` da tela colidindo com o kit | **regra** + **script**: prefixo próprio por canvas; `slop_check.py --base-css` avisa quando o CSS da tela reusa um nome do kit (só com a opção; medir sem ela dava um aviso em toda prancha) |
| 46, 74, 85, 101 | CSS | contraste de cor herdada e de estilo em linha | **nada**: o `auditar.py` da ui-craft pegou as quatro antes de publicar |

### 3.3 O que mais entra (não estava na lista)

| Linhas | Decisão | O que entra |
|---|---|---|
| 62 | **novo** | `prints.py --fluxos` só refaz as pastas de fluxo; o relatório de quem avaliou fica onde está |
| 54b | **novo** | todos os passos de cada fluxo viram print; não há corte por quantidade |
| 131 | **novo** | o gate de coerência lê bloco a bloco (frase negada não conta como dado na tela) |
| 80, 97 | **regra** | regra nova de coerência roda primeiro contra o que já está publicado e os falsos positivos são acertados antes de mexer em prancha |
| 132 | **novo** | `lote.py --conferir` compara o disco com o que foi publicado, em todo canvas, ao fim de cada etapa |
| 105a, 112 | **regra** | a correção de uma prancha usa o caminho do `publicado.json`; não se lista o canvas inteiro |
| 73 | **regra** | lote novo sobe só o que é novo; o que mudou por causa dos links sobe de uma vez no fim da etapa |
| 118, 125 | **regra** | abrir toda imagem antes de usar, mesmo as do kit; índice olhado em tamanho de leitura |
| 15, 66, 89, 116 | **regra** | legado: uma pasta por artifact, nunca `list_files` em canvas grande, índice em `state/legado/` |
| 21 | **regra** | página montada no navegador: ler o pacote que a página serve ou abrir no navegador |
| 34 | **regra** | o inventário do legado marca `variante_de` (tema, idioma, cor) para quem lê saber o que pode pular |

### 3.4 O que não entra, e por quê

| Linhas | Motivo |
|---|---|
| C11 inteira (26, 40, 41, 61, 62, 64, 69, 82, 96, 111, 114, 133, 134) | bugs do motor do projeto; duas lições gerais saem dali como uma linha em `build-e-publicacao.md` (id estável com `zlib.crc32`, CSS novo no fim do bloco e nunca por substituição cega), o resto é caso único |
| 13, 113 | limites do ambiente (interrupção, `rm` com curinga) |
| 140 | o Hub é saída de outra skill; um `hub.json` gravado pela Forja fica como proposta em aberto |
| 141 | PRD sem sprint e pontos foi pedido deste cliente; o molde continua |
| 139 | folhas de sprites para subir menos assets: ideia boa, um caso só, e depende do limite de uma ferramenta que pode mudar |
| 17, 19 | leitura de docs por aba e conversor de XML: dependem de uma ferramenta de fora; fica a linha "aba → nó → disco" em `fontes-e-legado.md`, sem script |
| 27 | `telas-plano.json` com gate próprio: funcionou num projeto; fica como proposta em aberto |
| 22, 24, 25, 33, 44, 45, 59, 60, 106 | fatos do domínio do cliente |
| 37 | relógio do ambiente que só anda com comando rodando |
| 56 | filtro do gerador de imagem em figura de corpo: sem regra geral que valha para outro produto |
| 72 | mapa a partir de dado geográfico aberto: usa um pacote de terceiros, e a skill não ganha dependência nova; fica uma linha em `figuras-e-imagens.md` dizendo o caminho, sem código |

## 4. O que muda na skill (resumo)

- **Scripts novos**: `coerencia_check.py`, `lote.py`.
- **Scripts corrigidos**: `preview.py`, `_common.py`, `overlap_check.py`, `bars_check.py`, `trunc_check.py`, `shift_check.py`, `prints.py`, `check_links.py`, `entrega_check.py`, `slop_check.py`, `imagens_check.py`, `fontes_check.py`.
- **References novas**: `coerencia.md`, `avaliacao-as-cegas.md`, `retomada-e-publicacao.md`.
- **Regras**: `SKILL.md` (0.0 diário, 3 publicação, 5 verdade única, 9 gates e avaliação, 11 entrega) e uma linha em cada reference de assunto.

## 5. Resultado (depois das mudanças)

### 5.1 Testes da skill

`python3 skills/design/forja/tests/rodar.py`: **57 testes, 0 falhando** (eram 18, com 1 falhando desde a v2.16.0: o teste de `imagens_check` sem a escolha do usuário no pré-voo, corrigido). Os 39 novos:

| Tema | Testes | O que provam |
|---|---|---|
| Fontes | 14 | caminho relativo e absoluto dão o mesmo resultado em `bars_check`, `trunc_check`, `overlap_check`, `shift_check` e `prints`; pasta que não existe, arquivo declarado que falta e arquivo corrompido param o gate (código 2, linhas `FONTES`); sem `--fonts` o gate avisa e mede |
| Consertos dos gates | 15 | texto só para leitor de tela e `<details>` fechado não são corte, e o corte de verdade continua pego; `data-shift` ao carregar; `check_links` (prefixo reservado, um idioma declarado, seletor fora da convenção); `slop_check` numa tabela de 4.000 linhas em menos de 10 s e `--base-css`; `imagens_check` com um canvas e com todos; `fontes_check` (guardado com dois sentidos, ficou de fora sem motivo, `--superficie`); `entrega_check` (`--fase inicio`, `--secoes` de três jeitos, prancha alta, frase de bastidor) |
| Coerência | 4 | mini-produto coerente (2 canvases, 2 fluxos, matriz papel × dado, regra do produto) passa com 0 FAIL e 64 fatos medidos; o mesmo com um erro plantado de cada família dá 30 FAIL em 18 regras, com 21 achados conferidos um a um; sem `cenarios.py` é falha; o `entrega_check` lê o resultado |
| Prints por fluxo | 2 | uma pasta por fluxo com todos os passos e `TAREFA.md`; o relatório de quem avaliou e os prints anteriores (`--antes`) ficam |
| Lotes | 4 | o `canvas.json` do lote só lista o que sobe nele (pranchas, páginas e notas); `--marcar` grava versão e sha; o segundo lote fecha o canvas; a correção de uma prancha sobe 1 arquivo, sem o `canvas.json` |

### 5.2 Prova com pranchas reais (cópias; o projeto não foi alterado)

Dez pranchas copiadas do projeto para uma pasta temporária, com a cópia das fontes: duas do App, duas do dono, uma da Plataforma, três do Site (entre elas a landing em espanhol da linha 109) e duas do Produto (uma página de doc e uma de paridade). Medidas: faces da pasta carregadas, soma das larguras das linhas de texto, número de linhas e base do último texto.

| | Caminho relativo | Caminho absoluto |
|---|---|---|
| **Antes** (scripts da v2.16.3) | 0 faces carregadas nas 10 pranchas (44 com erro de carga); geometria **diferente da absoluta nas 10** | 43 faces carregadas |
| **Depois** (v2.17.0) | 41 faces carregadas; geometria **igual à absoluta nas 10** | 42 faces carregadas; geometria igual à de antes com caminho absoluto |

(A contagem de faces varia em uma ou duas por execução, conforme o momento em que o navegador marca uma face de símbolos como carregada; largura, linhas e altura são idênticas.)

Com a fonte de reserva, a landing em espanhol tinha 217 linhas de texto em vez de 215 e terminava 73 px mais abaixo; uma tela da Plataforma, 131 linhas em vez de 130 e 16 px a mais. É o tamanho de erro que faz um rodapé "cortar" só no gate.

Os quatro gates corrigidos, nas mesmas dez pranchas, com `--fonts build/fonts` e com o caminho absoluto: `bars_check` 0 falhas e 0 falhas; `trunc_check` 0 cortes e 0 cortes; `overlap_check` 0 e 0; `shift_check` 0 FAIL e 0 FAIL; em todos, "carregadas nas 10 pranchas que as usam".

O `shift_check` não tinha o defeito do caminho (ele embute as fontes na página), ao contrário do que a linha 136 supôs; ganhou a mesma conferência de pasta e de carga.

### 5.3 Os mesmos gates em todas as pranchas (cópias dos seis canvases, 796 pranchas, caminho relativo)

| Gate | Antes (v2.16.3) | Depois (v2.17.0) |
|---|---|---|
| `bars_check` | 0 falhas, medindo com a fonte de reserva | 0 falhas, fontes carregadas nas 796 |
| `trunc_check` | 0 cortes, idem | 0 cortes, fontes carregadas nas 796 |
| `overlap_check` | (não rodado antes) | 0 FAIL, fontes carregadas nas 796 |

Nenhuma prancha boa passou a falhar, e nenhuma parada por fonte apareceu onde as fontes existem. O resultado de hoje é o mesmo nos dois caminhos porque as pranchas foram endurecidas durante a rodada (respiro no rodapé, células em fonte do sistema); o que mudou é que agora o 0 foi medido com a fonte certa.

### 5.4 Outras conferências no projeto real (só leitura)

- `slop_check.py`: saída idêntica à anterior em dois canvases (171 pranchas); o canvas de 117 pranchas com as tabelas de paridade roda em 1,4 s (o diário anotou ~20 min).
- `check_links.py`: no canvas com 4 telas em 3 idiomas fora da convenção de nomes, o resumo passa de "com seletor 3" para "na convenção 3 · fora da convenção com seletor 9", com os 9 seletores agora conferidos e 0 problemas.
- `imagens_check.py`: com um canvas, 1 achado (`figura-de-outro-canvas`, 211 de 227 pranchas do inventário) no lugar de 74; com os cinco, 0 FAIL.
- `fontes_check.py`: mesmo resultado de antes sem a opção nova; com `--superficie` e um canvas, 0 FAIL e uma linha de pendentes no lugar de 2.431 FAIL.
- `entrega_check.py`: a frase de bastidor não acusa nenhuma das 679 pranchas de telas; acusa 5 páginas internas do canvas Produto (decisões, conflitos e três flows com nota), que passam a levar `data-interno`.
- `coerencia_check.py` em volume: 679 pranchas, 37 fluxos e 176 passos em 7 s, lidos por um adaptador temporário (o `cenarios.py` do projeto não está no contrato genérico). As regras que não dependem da declaração de fatos deram 0 em continuidade de fluxo, parcela, percentual e dia da semana, e 4 `fluxo-sem-depois` (quatro fluxos cujo último passo não declara o estado final). Um falso positivo de percentual apareceu aqui e foi corrigido (dois elementos vizinhos lidos como um número só). Os achados de valor e data fora dos fatos nesse teste vêm do adaptador, que não declara os fatos de todas as pessoas, e não dizem nada sobre o projeto.

## 6. Em aberto

- **O projeto de origem ainda não está no contrato da v2.17**: o `cenarios.py` dele usa outros nomes (`CEN`, passos com `id` e `aluna`) e o gate próprio de 64 regras. Migrar é trabalho do projeto: declarar `PESSOAS`, `FATOS` e `FLUXOS` no contrato e levar as regras do domínio para `coerencia_regras.py`.
- **Menções antigas ao projeto e créditos a autores** em arquivos da skill escritos antes desta versão (casos de origem dentro do `SKILL.md` e dos cabeçalhos de scripts; créditos de licença a skills de terceiros) não foram mexidos. O que entrou na v2.17 não cita projeto, livro nem autor.
- **`telas-plano.json` com gate próprio** (linha 27), **`hub.json` para o Hub** (linha 140) e **folhas de sprites para assets** (linha 139): boas ideias com um caso só; ficam como propostas.
- **Colisão de classe** continua dependendo de o projeto gravar o CSS-base do kit num arquivo e passar `--base-css`; sem isso não há aviso.
- **Avaliação do canvas Produto** (doc e pitch) da rodada: material pronto, sem relatório no registro. O molde novo pede perguntas e gabarito em arquivos separados; o material daquela rodada tem os dois no mesmo `README.md`.
- **O carregador em `docs/forja/skill-da-conta/SKILL.md`** clona o ramo `forja-v2`; a v2.17.0 está no ramo de trabalho `forja-v2.15.3` até o merge.
