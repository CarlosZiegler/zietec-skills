---
name: palavra-certa
description: "Troca um pedido vago pela palavra técnica certa e pelo critério que prova que ficou pronto. Junta as 12 palavras do @poteto, as 57 palavras de produto do @chenchengpro, os cards dumb→smart prompt de engenharia do @vineerpasam e o software-craft-glossary. Use ao escrever um prompt para um agente, uma spec, um critério de aceite ou uma revisão de UI e código, e sempre que o pedido for “deixa mais rápido”, “mais bonito”, “não deixa quebrar”."
---

# Palavra certa

Você só consegue pedir o que consegue nomear. “Deixa o like mais rápido” vira “optimistic UI com rollback”, e o agente sabe o que fazer **e** como provar que fez.

Esta skill guarda 66 termos de produto, movimento, texto, sistema e engenharia. Cada termo traz:

- o significado;
- um lugar do dia a dia onde você já o viu;
- o pedido vago e o pedido afiado;
- a verificação.

Por baixo vem o software-craft-glossary inteiro (MIT), com cerca de 110 termos para aprofundar.

## Arquivos

| Arquivo | Quando ler |
|---|---|
| `references/termos/README.md` | sempre primeiro: índice por grupo, uma linha por termo |
| `references/termos/<grupo>.md` | só o grupo que o pedido toca (resposta, movimento, visual, navegacao, erro, texto, produto, sistema, engenharia) |
| `references/glossario/README.md` | quando o termo pede mais fundo (Use · Ask · Moves) ou não está na lista |
| `references/fontes.md` | ao citar, ensinar ou montar material para outras pessoas |
| `scripts/buscar.py "<pedido>"` | para achar candidatos a partir das palavras do pedido |
| `scripts/termos.py` | fonte única; mude aqui e rode `scripts/gerar.py` |

Nunca carregue o glossário inteiro. Leia o índice, depois um ou dois arquivos.

## Modo 1: afiar um pedido

Use quando alguém escreve um prompt, uma tarefa ou um ticket vago.

1. **Ache o verbo vago.** É “mais rápido”, “mais bonito”, “não quebrar”, “consistente”, “melhorar”, “cuidado com”.
2. **Procure 1 a 3 termos.** Rode `python3 scripts/buscar.py "<pedido>"` e leia as entradas no arquivo do grupo. Se nenhum termo encaixar, não force.
3. **Separe os vizinhos.** Escolha entre os termos que se confundem: perceived latency não é latência real, debounce não é throttle, liveness não é safety, undo não é confirmação.
4. **Reescreva no formato smart.** Termo, número ou regra concreta, o que acontece quando falha, e a verificação:

   ```
   <termo>: <comportamento com número ou regra>; <o que acontece na falha>.
   Verify: <teste que um agente consegue rodar ou observar>.
   ```

5. **Mostre a troca.** Coloque o antes e o depois lado a lado, em uma linha cada, sem aula.

Exemplo:

> **Dumb.** Make sure we don't charge twice.
> **Smart.** Make the charge endpoint idempotent: the client sends an Idempotency-Key per checkout; the server stores the first result for 24 h and returns it for any repeat.
> **Verify.** Fire the same request three times concurrently: one charge exists and all three responses are identical.

## Modo 2: revisar

Use em revisão de tela, PR ou spec.

Escreva cada achado como **termo + evidência + ação**: “Information scent fraco: ‘Soluções’ não promete reembolso; renomear para ‘Devoluções e reembolsos’.” O termo serve para ser buscado e aprendido. Ele não deixa a crítica mais dura.

## Modo 3: especificar e provar

Use ao escrever critérios de aceite, leis de produto ou o `CLAUDE.md` de um build.

- Toda ação de dinheiro ou estoque ganha **idempotency**, **invariant** e, se houver concorrência, **linearizability**.
- Toda espera ganha uma faixa de **response time limits** e um estado desenhado (**complete state coverage**).
- Toda mudança arriscada ganha **blast radius**, **feature flag** e um plano de volta.
- Todo gate ganha a proteção contra **vacuously true**: se não checou nada, falha.
- Toda regra vira teste: **property-based test** para invariantes e **golden test** para saídas aprovadas.

## Modo 4: ensinar

Use para cards, slides ou onboarding de time. Cada termo vira um card:

- nome;
- uma linha;
- **You've met it**;
- dumb → smart.

Cite a fonte de cada termo (veja `references/fontes.md`). Não copie o texto dos posts originais. As definições daqui foram escritas para esta skill.

## Regras

- **De 1 a 3 termos por pedido.** Dez termos num prompt é ruído e o agente perde o foco.
- **Todo termo vem com Verify.** Sem verificação, o termo é só enfeite.
- **O jargão não vai para a tela.** Ele fica no prompt, na spec, na nota de flow e no código. O usuário lê “Desfazer”, não “undo over confirm”.
- **Use números.** Escreva “Debounce 250 ms” e não “debounce razoável”, “Ease-out 200 ms” e não “animação suave”.
- **Não invente termo.** Se o conceito não está aqui nem no glossário, descreva o comportamento em palavras simples.

## Junto com a Forja

A Forja usa esta lista como `references/glossario/forja-extra.md`. O arquivo é gerado daqui com `python3 scripts/gerar.py --forja` e contém os 51 termos que o glossário original não tinha. O `leis_check` da Forja aceita esses termos nas leis do produto.
