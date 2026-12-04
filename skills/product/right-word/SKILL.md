---
name: right-word
description: "Lentes de engenharia e produto aplicadas sozinhas: lê uma feature, um fluxo ou uma decisão, reconhece o que ela envolve (pagamento, offline, lista, exclusão, colaboração, integração…) e aplica as decisões certas (idempotency, optimistic UI, undo over confirm, local-first, blast radius…) com o teste que prova cada uma, sem interrogar o usuário. Também audita UI e performance com evidência e troca pedidos vagos pelo termo certo. Junta as palavras do @poteto, do @chenchengpro, as duas séries de cards do @vineerpasam (código e UI) e o software-craft-glossary. Use ao planejar ou mudar uma feature, escrever ADR, critério de aceite, nota de flow ou prompt, revisar uma tela ou PR, e quando o pedido for “deixa mais rápido”, “mais bonito” ou “não deixa quebrar”."
---

# right-word

Você só consegue pedir o que consegue nomear. Aqui cada nome é também uma **lente**: uma pergunta, uma decisão e uma prova. O pagamento pede idempotency, a busca pede debounce, excluir pede undo over confirm e o app de campo pede local-first. A skill reconhece isso sozinha, decide pelo padrão e registra.

O que tem dentro:

- 69 termos, cada um com significado, **Ask** (a pergunta de diagnóstico), onde você já viu, pedido vago → afiado e **Verify**;
- 22 traços de feature, cada um ligado às lentes que pede, com a decisão padrão;
- o software-craft-glossary inteiro (MIT, 113 termos) para aprofundar.

## Princípio: decida, não interrogue

- **Não faça rodada de perguntas.** Detecte os traços, aplique a decisão padrão de cada lente e escreva o que decidiu, com o porquê e o Verify.
- **Pergunte só quando três coisas valem juntas:** a decisão é cara de desfazer, há duas opções razoáveis e o padrão pode estar errado para este produto. Mesmo assim, siga com o padrão e marque como **Em aberto**. O `lentes.py` já faz isso (ex.: conflito de edição offline fica LWW por campo até o dono dizer outra coisa).
- **Uma lente que não se aplica fica de fora, com o motivo.** Ex.: “sem optimistic UI em dinheiro: estado pendente explícito”.

## Arquivos

| Arquivo | Quando ler |
|---|---|
| `scripts/lentes.py` | toda feature, fluxo ou decisão: devolve as lentes com a decisão e o Verify |
| `references/lentes.md` | para ver o mapa traço → lentes ou ajustar uma decisão padrão |
| `references/termos/README.md` | índice dos 69 termos por grupo; depois só o `<grupo>.md` que importa |
| `scripts/auditar.py` | UI no ar ou build local: mede e nomeia o que achou |
| `scripts/buscar.py "<pedido>"` | achar o termo a partir das palavras de um pedido vago |
| `references/glossario/README.md` | quando o termo pede mais fundo (Use · Ask · Moves) ou não está nos 69 |
| `references/fontes.md` | ao citar, ensinar ou montar material para outras pessoas |
| `scripts/instalar.py <repo>` | levar a skill para o repo de um produto |
| `scripts/termos.py` | fonte única: termos, Ask, traços e decisões; mude aqui e rode `scripts/gerar.py --forja` |

Nunca carregue o glossário inteiro. Leia o índice, depois um ou dois arquivos.

## Modo 1: lentes de uma feature (planejar)

Use ao idealizar, especificar ou quebrar em tarefas qualquer feature: PRD, história, ticket, nota de flow.

1. Rode `python3 scripts/lentes.py -a <arquivo>` ou `python3 scripts/lentes.py "<descrição>"`.
2. Leia os traços detectados. Se um traço óbvio não apareceu, force com `--tracos id`. Se apareceu um que não vale, tire com `--sem id` e diga por quê.
3. Aplique as lentes **Sempre** (job to be done, Kano, pit of success, escape hatch) e as de cada traço. Ajuste cada decisão padrão ao produto, sem perder o número e o Verify.
4. Escreva o resultado onde ele será lido. O `--formato` escolhe a saída:

   | Destino | `--formato` |
   |---|---|
   | Nota de desenvolvimento de um flow | `nota` |
   | Critério de aceite | `criterios` |
   | Plano completo | `plano` |
   | Decisão de arquitetura | `adr` |

5. Os estados que as lentes pedem entram na lista de estados da tela: Offline, Sincronizando, Pendente, Desfazer, Vazio de primeiro uso.

## Modo 2: arquitetura e ADR

Use ao escolher stack, modelo de dados, fila, sincronização, provedor ou integração.

- Rode `lentes.py --formato adr --adr <nº> --titulo "<decisão>"` sobre o texto do problema. O ADR sai com contexto (traços), decisão (as lentes), consequências e verificação. Complete o custo (−) de cada decisão.
- As lentes de sistema decidem a arquitetura:
  - **idempotency** em toda escrita que pode repetir;
  - **linearizability** onde dois não podem vencer;
  - **local-first** + **last-write-wins** por campo em app de campo;
  - **backoff with jitter** em toda chamada externa;
  - **liveness** em fila e job;
  - **seam** e **deep module** em provedor;
  - **single source of truth** em regra e preço.
- Uma lei do produto que vira invariante ganha **property-based test**. Uma saída aprovada ganha **golden test**.

## Modo 3: mudar um fluxo ou uma decisão

Use num repo que já existe, quando uma feature muda ou uma decisão é revista.

1. Rode `lentes.py -a <nova versão> --antes <versão anterior>`.
2. **APLICAR**: lentes que entram, cada uma com decisão e Verify.
3. **REVISAR**: lentes que saem. Não remova teste nem garantia sem confirmar que a feature não precisa mais deles.
4. Atualize o ADR (data, decisão, porquê), o `LENTES.md` e a nota do flow.
5. Rode os Verify das lentes que continuam. Uma invariante que quebrou é regressão, não mudança de decisão.

## Modo 4: auditar UI e performance

Use com a UI no ar (URL, localhost ou build em arquivo).

- Rode `python3 scripts/auditar.py <url> [--mobile] [--busca "<seletor>"]`. Ele mede:
  - CLS e quem pulou;
  - LCP e tarefas longas;
  - pedidos repetidos;
  - pedidos por digitação na busca;
  - rótulos genéricos;
  - números sem tabular-nums;
  - imagens sem medida;
  - alvos de toque pequenos no celular.
- Cada achado sai com termo, evidência, pedido de correção afiado e Verify. Sai com código 1 se houver FAIL.
- A auditoria nunca é vacuamente verde. Se não achou controles nem números, ela falha.
- Depois, revise à mão o que script não mede (Modo 5), usando as lentes **Sempre, em toda revisão** de `references/lentes.md`.

## Modo 5: revisar (tela, PR, spec)

Escreva cada achado como **termo + evidência + ação**. Exemplo: “Information scent fraco: ‘Soluções’ não promete reembolso; renomear para ‘Devoluções e reembolsos’.”

Use o **Ask** do termo como pergunta de revisão. O termo serve para ser buscado e aprendido, não para deixar a crítica mais dura.

## Modo 6: afiar um pedido

Use quando alguém escreve um prompt, tarefa ou ticket vago.

1. **Ache o verbo vago:** “mais rápido”, “mais bonito”, “não quebrar”, “consistente”, “cuidado com”.
2. **Busque de 1 a 3 termos** com `buscar.py`. Se nenhum encaixar, não force.
3. **Separe os vizinhos:**
   - perceived latency não é latência real;
   - debounce não é throttle;
   - liveness não é safety;
   - undo não é confirmação.
4. **Reescreva** no molde e mostre o antes e o depois, uma linha cada:

   ```
   <termo>: <comportamento com número ou regra>; <o que acontece na falha>.
   Verify: <teste que um agente consegue rodar ou observar>.
   ```

> **Dumb.** Make sure we don't charge twice.
> **Smart.** Make the charge endpoint idempotent: the client sends an Idempotency-Key per checkout; the server stores the first result for 24 h and returns it for any repeat.
> **Verify.** Fire the same request three times concurrently: one charge exists and all three responses are identical.

## Modo 7: ensinar

Para cards, slides ou onboarding de time, cada termo vira um card com quatro partes:

- o nome;
- uma linha de explicação;
- **You've met it**;
- o par dumb → smart.

Cite a fonte de cada termo (`references/fontes.md`). Não copie o texto dos posts.

## No repo do produto

Rode `python3 scripts/instalar.py <repo>`. Ele faz três coisas:

- copia a skill para `.claude/skills/right-word`;
- coloca no `CLAUDE.md` um bloco curto dizendo quando usar as lentes;
- cria o `LENTES.md`, o registro por feature.

Rodar de novo atualiza a cópia e o bloco sem duplicar. A partir daí, todo agente que mexer numa feature passa pelo Modo 1 ou pelo Modo 3.

## Regras

- **Lentes pelo traço, não pela lista.** Só as que a feature pede, mais as do bloco Sempre. Passar as 69 em tudo é ruído.
- **De 1 a 3 termos por pedido** no Modo 6. Dez termos num prompt fazem o agente perder o foco.
- **Todo termo vem com Verify.** Sem verificação, o termo é só enfeite.
- **O jargão não vai para a tela.** Ele fica no prompt, na spec, na nota de flow, no ADR e no código. O usuário lê “Desfazer”, não “undo over confirm”.
- **Use números.** Escreva “Debounce 250 ms”, não “debounce razoável”, e “Ease-out 200 ms”, não “animação suave”.
- **Não invente termo.** Se o conceito não está aqui nem no glossário, descreva o comportamento em palavras simples.

## Junto com a ui-craft

O traço “layout” puxa as lentes visuais (hierarchy, whitespace, 8-point grid, type scale, tokens). As medidas e a auditoria visual estão na skill ui-craft (`skills/design/ui-craft`): `tokens.py` gera os tokens com contraste checado e `auditar.py` aponta a regra quebrada. O `auditar.py` daqui mede comportamento e performance (CLS, LCP, debounce, pedidos repetidos). Rode os dois.

## Junto com a Forja

A Forja usa a right-word em quatro pontos:

- **Glossário:** `references/glossario/forja-extra.md` (54 termos, gerado com `gerar.py --forja`).
- **Plano:** o passo de lentes depois do PRD gera o `build/lentes.md`.
- **Pranchas:** as notas de flow e os ADRs do ARD usam as decisões das lentes.
- **Handoff:** o `LENTES.md` vai no pacote e a skill é instalada no repo do produto.

O `leis_check` da Forja aceita os termos nas leis do produto.
