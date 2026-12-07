# Avaliação às cegas: os moldes (v2.17)

Quem construiu não avalia: já sabe onde tocar, o que cada número quer dizer e qual tela vem depois. A avaliação é feita por **um agente novo (ou uma pessoa) que não viu a construção** e recebe só o que um usuário receberia. Ela acontece depois dos gates, com o `coherence_check.py` em 0 FAIL, e antes da entrega; num pacote em vários canvases, uma por canvas de telas e uma para o doc e o pitch.

Este arquivo tem os dois pedidos (telas; doc e pitch), a escala, as heurísticas e a regra de correção. Sem agente separado, a entrega diz que a avaliação foi feita por quem construiu.

## 1. Preparar o material

```sh
python3 scripts/screenshots.py app=app/project --flows build/scenarios.py --out out/evaluation-app --fonts build/fonts --blobs build/blob_files.json
```

- Os prints saem de `FLUXOS`, a **mesma lista** que o `coherence_check.py` confere (`references/coherence.md`). Avaliação e gate leem a mesma coisa; uma lista de prints montada à parte envelhece e esconde passos.
- Uma pasta por fluxo, com `TASK.md` e os prints `01.png`, `02.png`… na ordem, **todos os passos**, inclusive a tela do depois de cada ação. Se um fluxo não fecha na pasta, ele não fecha no produto.
- Prints com as fontes e as imagens reais, estado final, sem retoque.
- Um canvas: `--out out/evaluation`. Vários: `out/evaluation-<canvas>`.
- Refazer os prints não apaga o relatório: o script só mexe nas pastas de fluxo. `--before` guarda os prints anteriores em `antes/`, para o antes e depois da correção.
- A tarefa é escrita em `scenarios.py` como a pessoa falaria, com o contexto que ela teria ("Chegou um aviso de que…") e **sem nome de botão nem de tela**.

Para o doc e o pitch, os prints são das páginas e dos slides (`screenshots.py produto=produto/project --only 'Doc-|Pitch-' --out out/evaluation-produto`) e o material leva dois arquivos, descritos na seção 3.

## 2. O pedido para telas (copie e preencha)

```
Você vai avaliar um produto que não viu ser construído. Não é uma revisão de código nem de design system:
é o que uma pessoa de verdade encontraria ao usar.

O que você recebe: a pasta <out/evaluation-…>. Cada subpasta é um fluxo: TASK.md (quem você é e o que
quer fazer) e os prints 01.png, 02.png… na ordem em que as telas aparecem.

O que você NÃO abre: nada fora dessa pasta. Nem o build, nem o PRD, nem os arquivos de estado, nem o
changelog, nem a pasta _folhas/ ou antes/, se existirem. Se a resposta para uma dúvida não está na tela,
isso é um achado.

Como percorrer cada fluxo:
1. Leia a tarefa. Abra o primeiro print em tamanho de leitura (não em miniatura) e diga, antes de olhar o
   seguinte: onde tocaria, e o que espera que aconteça.
2. Abra o print seguinte. Aconteceu o que você esperava? Se não, o que mudou sem explicação?
3. No fim: a tarefa foi cumprida? Como você sabe (o que a tela diz que confirma)?

Em toda tela, confira:
- Contas: some as partes e compare com o total; multiplique a parcela pelo número de parcelas; refaça todo
  percentual; compare contadores (o número do filtro com as linhas, o resumo com a lista).
- Datas: o dia da semana bate com a data? Prazos em dias batem com as datas mostradas? A ordem faz sentido?
- Coerência: é a mesma pessoa do começo ao fim? O mesmo papel no topo? Os mesmos valores de uma tela para
  a outra? O que foi feito num passo aparece feito no seguinte?
- Privacidade: quem está vendo este dado deveria ver? Um aviso ou tela de bloqueio mostra nome junto de
  assunto delicado? O que a tela promete sobre quem vê o quê é igual em todas?
- Clareza: alguma palavra precisa de explicação? Algum texto fala com quem construiu em vez de falar com
  quem usa? Há duas ações que parecem a principal? Dá para voltar e desfazer?
- Dinheiro: o preço mostra tudo o que será cobrado, e por quanto tempo? Em que moeda é a cobrança?
- Figuras e imagens: alguma parece amadora, repetida ou fora do lugar? Alguma legenda afirma o que a imagem
  não pode provar?
- Celular: algo cortado, pequeno demais para tocar, coberto por barra, ou que não cabe na largura?

O que você entrega: EVALUATION.md na raiz da pasta, com
(a) uma tabela de achados: id, fluxo e print, o que você viu, por que é problema, gravidade P0 a P3;
(b) por fluxo: terminou ou não, onde hesitou, quantos passos a mais do que parecia necessário;
(c) as dez heurísticas com nota de 0 a 4 e uma frase de evidência cada;
(d) o que faltou para cumprir a tarefa (telas, informação, caminho de volta).
Escreva o que viu, com o print, sem sugerir a solução de implementação. Não arredonde: se não abriu um
print em tamanho de leitura, diga qual.
```

## 3. O pedido para doc e pitch

O que se mede aqui é **se quem lê entende e acha**, sem o autor ao lado. São dois arquivos, e o segundo nunca vai para quem avalia:

- `PERGUNTAS.md`: 10 a 15 perguntas de leitura, escritas como alguém de fora perguntaria ("Quanto a pessoa paga, no total, se ficar um ano?", "Quem consegue ver X?", "O que este material pede que eu decida?"). Cobrem preço e custo total, o que o produto faz e não faz, quem vê o quê, prazos, o que é hipótese e o que se pede a quem lê.
- `GABARITO.md`: a resposta esperada de cada pergunta e a página ou o slide onde ela está. As respostas saem de `scenarios.py`, do mesmo jeito que as telas. Fica com quem construiu.

```
Você vai ler um documento de produto e um pitch que não viu serem escritos, como leria quem vai decidir
com base neles.

O que você recebe: a pasta <out/evaluation-…> com doc/ (uma página por arquivo, na ordem), pitch/ (um slide
por arquivo) e PERGUNTAS.md.
O que você NÃO abre: nada fora dessa pasta; em especial, nenhum arquivo de gabarito.

Como ler: primeiro o pitch inteiro, de uma vez, como numa apresentação sem apresentador. Depois o documento.
Depois responda às perguntas, uma a uma, só com o que está nas páginas: a resposta, a página ou o slide
onde a achou, e quanto procurou (achei de primeira · procurei · não achei). Não deduza o que não está
escrito: pergunta sem resposta no material é um achado, não uma falha sua.

Além das perguntas, anote: página quase vazia ou apertada demais para ler impressa; print pequeno demais
para entender a tela; palavra que precisou de explicação; slide que só faz sentido com alguém apresentando;
número que aparece com dois valores; afirmação sem fonte; o que o material pede que o leitor decida, e se
isso está dito com clareza.

O que você entrega: EVALUATION.md com as respostas (pergunta, resposta, onde, esforço), os achados com
gravidade P0 a P3 e as dez heurísticas com nota (leia "sistema" como "documento").
```

Depois, quem construiu compara as respostas com o gabarito. Resposta diferente do gabarito é defeito do documento: ou a informação não está lá, ou está onde ninguém procura, ou está dita de dois jeitos.

## 4. Gravidade

| | O que é | O que se faz |
|---|---|---|
| **P0** | impede a tarefa ou engana: a pessoa conclui algo falso (valor, prazo, quem vê um dado), ou não consegue terminar | corrige antes da entrega |
| **P1** | atrasa ou confunde: hesitação, caminho mais longo que o necessário, informação que existe mas não se acha | corrige antes da entrega |
| **P2** | parece descuidado: incoerência pequena, rótulo vago, alinhamento, figura fraca | corrige o que couber; o resto vai listado |
| **P3** | gosto | registra |

Caminho mais longo que o previsto, desvio ou desistência é achado, mesmo que a tarefa termine.

## 5. As dez heurísticas (nota de 0 a 4, com evidência)

0 = falha em quase todo fluxo · 2 = funciona com tropeços que se repetem · 4 = nenhum achado.

| # | Heurística | A pergunta |
|---|---|---|
| 1 | Estado do sistema à vista | sei o que aconteceu depois de cada ação, e o que está pendente? |
| 2 | Linguagem do mundo de quem usa | as palavras, as unidades e a ordem são as da pessoa, não as de quem construiu? |
| 3 | Controle e liberdade | consigo voltar, cancelar e desfazer sem perder o que fiz? |
| 4 | Consistência | a mesma coisa tem o mesmo nome, o mesmo lugar e o mesmo valor em toda tela? |
| 5 | Prevenção de erro | a ação que não tem volta pede confirmação com o que vai acontecer? |
| 6 | Reconhecer em vez de lembrar | preciso guardar de cabeça algo que vi em outra tela? |
| 7 | Atalhos para quem usa todo dia | a tarefa frequente tem caminho curto? |
| 8 | Só o que importa na tela | há texto, número ou ação que disputa atenção sem ajudar a tarefa? |
| 9 | Erros que se entendem e se resolvem | a mensagem diz o que houve e o que fazer, na língua da pessoa? |
| 10 | Ajuda no lugar certo | quando travo, a explicação está ali, curta? |

Nota 2 ou menos em qualquer uma vira item da correção, mesmo sem um P0.

**O próximo ponto de cada nota** (rubrica de crítica do Impeccable, relida em 06/12/2026). Para cada heurística abaixo de 4, quem avalia diz quais achados, se corrigidos, levam a nota ao ponto seguinte, com os P0 e P1 primeiro: `H4: 2 → 3 com A-07, A-12`. Nota sem esse caminho é opinião; com ele, a correção sabe por onde começar e a rodada seguinte sabe o que conferir.

**Um achado por defeito, sem teto e sem pacote.** Dez telas com o mesmo erro de valor são dez achados com a mesma família, não um achado "vários valores errados": a rodada seguinte confere cada um. O agrupamento por família acontece na correção (§6, passo 2), não no relatório.

## 6. A regra de correção (nesta ordem)

1. **Na verdade única primeiro.** Achado de valor, data, prazo, contagem, regra ou de quem vê o quê é corrigido em `build/scenarios.py` (ou `privacidade.py`), com o `assert` que o prende. Corrigir a tela deixa a próxima tela errar igual.
2. **Depois no gate.** Cada achado pertence a uma família (fluxo que não fecha, conta que não bate, papel × dado, aviso indiscreto, regra dita de dois jeitos). Estenda o gate para a **família**, não para o caso: declare o fluxo que faltava, marque o contador, acrescente a regra em `build/gates/coherence_rules.py`. Rode contra o que está publicado: o que a regra pegar além do achado é correção da mesma rodada.
3. **Só então as pranchas.** Reconstrua, rode os gates da skill e o de coerência até 0 FAIL.
4. **Outros canvases.** Regra nova que pega um canvas já publicado: corrija lá também (`batch.py <canvas> <lote> --ids …`) ou registre como pendência com o motivo. Uma incoerência corrigida num canvas e viva em outro é a mesma incoerência.
5. **Refaça os prints** (`screenshots.py --flows … --before`) e olhe os fluxos corrigidos em tamanho de leitura.
6. **Registre achado por achado** em `state/evaluation.md`: id, **corrigido** (o que mudou e onde), **em parte** (o que falta e por quê) ou **em aberto** (o que precisa: fonte, decisão do cliente, outra etapa). No fim da seção, o placar por gravidade e "o que as regras novas pegaram" (quantos FAIL, em quais canvases). O `delivery_check.py` cobra o arquivo quando existe um `EVALUATION.md`.

7. **Rodada seguinte: avaliação nova primeiro, conferência depois.** Quem avalia de novo **não recebe** o relatório anterior nem o `state/evaluation.md`: percorre os fluxos como da primeira vez e dá as notas. Só com o relatório novo entregue é que se abre o anterior e se confere achado por achado: **resolvido**, **continua** ou **não conferido** (a tela não foi vista nesta rodada). Essa lista "desde a última rodada" vai no fim do `state/evaluation.md` e **nunca** muda as notas nem os achados da avaliação nova. Achado antigo que continua e a avaliação nova não viu entra como achado dela, com a mesma gravidade.

P0 e P1 fecham antes da entrega. O que fica em aberto vai dito na mensagem de entrega, com o motivo, sem arredondar.
