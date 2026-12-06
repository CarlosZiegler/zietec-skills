# Forja: análise da rodada 2 (base da v2.17.0)

Dado de origem: o diário do processo de um produto com história refeito em seis canvases (146 linhas, de 04/12 a 06/12/2026, Forja v2.15.3 a v2.16.3), o registro das avaliações às cegas, o changelog do build e os contornos locais que o projeto escreveu para os scripts da skill. Tudo lido inteiro. O projeto só aparece aqui e no CHANGELOG, como caso de origem; a skill continua genérica.

Como ler: cada linha do diário foi atribuída a **uma** causa (a que explica o custo). As linhas 54, 55 e 105 existem duas vezes no diário; aqui são 54a/54b, 55a/55b e 105a/105b.

## 1. Causas

| # | Causa | Linhas | Quais | Custo anotado no diário |
|---|---|---|---|---|
| C1 | **Coerência entre telas**: os gates medem prancha por prancha; nada conferia a mesma pessoa, o mesmo papel, a mesma conta e a mesma regra de privacidade de uma tela para a outra | 26 | 7, 44, 45, 54a, 54b, 59, 60, 71, 77, 78, 79, 80, 81, 83, 84, 94, 97, 104, 105b, 106, 108, 117, 119, 120, 126, 131 | 6 rodadas de correção inteiras (uma por avaliação); 40 + 25 + 25 min só para levar os números à verdade única antes de tocar em prancha |
| C4 | **Scripts e passes da skill**: bug ou aresta que deu falso achado, erro de uso ou medida errada | 22 | 9, 20, 28, 29, 36, 42, 47, 49, 55b, 68, 70, 92, 99, 100, 102, 109, 121, 122, 127, 130, 136, 143 | ~1 h 50 em minutos anotados e 12 rodadas de gate; 442 falsos problemas (linha 9), 10 falsos cortes (136), 74 falsos FAIL (68), 17 (102) |
| C9 | **Fontes e legado**: custo de ler o que já existia (ferramenta devolve texto demais, pasta de downloads misturada, contagens que não batem) | 17 | 2, 3, 15, 16, 17, 19, 21, 22, 23, 24, 25, 27, 33, 34, 66, 89, 116 | na rodada 1, o escopo errado do pacote inteiro; na 2, ~1 h e ~60 mil tokens de retorno de ferramenta |
| C11 | **Bug do build do projeto** (não da skill): substituição cega em string, `hash()` instável, módulo importado duas vezes, lista vazia tratada como falsa | 13 | 26, 40, 41, 61, 62, 64, 69, 82, 96, 111, 114, 133, 134 | ~13 builds ou folhas refeitas |
| C10 | **Imagens e Codex**: rota, login, filtro do gerador, imagem usada sem abrir | 12 | 1, 5, 12, 14, 37, 38, 56, 67, 72, 86, 90, 118 | 24 imagens à mão e 12 regeradas na rodada 1; ~50 min e 16 gerações para 7 figuras na 2 |
| C3 | **Publicação**: lotes, `canvas.json` apontando para prancha que não subiu, listar o canvas inteiro para trocar um arquivo, prancha escura esquecida num patch | 11 | 31, 32, 43, 65, 73, 87, 103, 105a, 112, 132, 139 | pouco relógio; muito contexto (60 KB de `list_files` para publicar 1 arquivo; 15 mil tokens em 5 chamadas de asset) |
| C5 | **Ordem e escopo com vários canvases**: pesquisa e referências visuais deixadas para o fim; gates do produto inteiro rodando numa etapa que só tem um canvas; portão final pensado para um canvas | 11 | 18, 35, 48, 51, 52, 53, 75, 76, 128, 129, 142 | o mesmo FAIL `referencias-visuais` em 4 etapas seguidas; 2.774 e 2.114 FAIL de outras superfícies escondendo o que era da etapa |
| C13 | **Sem causa na skill**: passo que funcionou, decisão registrada, limite do ambiente | 9 | 4, 13, 50, 58, 113, 115, 135, 140, 141 | nenhum |
| C2 | **Queda de sessão**: o servidor reiniciou quatro vezes (mais um limite de conta e um contexto cheio) | 7 | 6, 55a, 57, 88, 95, 123, 137 | 6 h 21 de relógio na rodada 2 (1 h 12 + 12 min + 29 min + 4 h 25 + 3 min) e ~1 h na rodada 1; **nenhum arquivo perdido** em nenhuma |
| C8 | **CSS do kit**: classe curta da tela colidindo com o CSS-base (`.r`, `.sub`, `.ph`), cor herdada sem contraste, estilo em linha que escapa do tema escuro | 7 | 46, 74, 85, 93, 101, 124, 125 | 7 rodadas, todas pegas na folha de contato ou no `auditar.py` |
| C7 | **Fonte de reserva e salto ao carregar**: a troca da reserva pela fonte baixada muda a quebra de linha | 5 | 39, 63, 98, 110, 138 | ~65 min e 12 rodadas de `shift_check` |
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
| 109 | `bars_check.py` | "cortado embaixo" só em espanhol, 4 rodadas; "o gate mede antes das fontes assentarem" | **script**: é o mesmo defeito da 136 (o gate media com a fonte de reserva, mais larga); a prova com as pranchas reais confirma ou desmente |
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

O resultado dos testes e da prova com pranchas reais está no fim deste arquivo, na seção 5, escrita depois das mudanças.
