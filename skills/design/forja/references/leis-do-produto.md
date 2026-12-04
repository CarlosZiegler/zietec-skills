# Leis do produto: o que prova que uma feature funciona (Forja v2.15.3)

A Forja já sabe as regras de negócio: estão no PRD (regras, requisitos, user stories) e nas decisões do usuário. O que faltava era entregar essas regras num formato que o agente de código consiga **provar**, não só ler. Este arquivo diz como escrever as leis, onde elas aparecem no pacote e como o Claude Code as usa com o [TanStack Oracles](https://github.com/TanStack/oracles) (`@tanstack/oracles`).

## 1. Por que leis e não só critérios de aceite

O Oracles define um oracle assim: uma **lei** aprovada pelo dono; o agente gera sequências de operações onde a lei importa; um **modelo independente** julga o que a produção fez; e defeitos plantados de propósito (mutantes) testam se o teste percebe a falha. Três regras dele mudam o que a Forja entrega:

- **A lei vem antes do código** e é aprovada por quem decide o produto. Lei aprovada não se pergunta de novo.
- **O que a produção faz é evidência, nunca autoridade.** Se o código e a lei discordam, vale a lei até o dono decidir. Ajustar o modelo para bater com o código é "model hacking".
- **Lei não é lista de exemplos.** A revisão do Oracles chama de atalho a lei escrita como casos ("law as examples"). Um critério Dado / Quando / Então é um exemplo: continua no PRD como teste de aceite, mas não substitui a lei.

| | Critério de aceite (US) | Lei |
|---|---|---|
| Forma | Dado um pedido pago, quando toco em Baixar, então o PDF é salvo | O comprovante baixado de qualquer pedido pago tem sempre o mesmo total e itens que o pedido no momento do pagamento |
| Cobre | um caminho | todo o domínio (qualquer pedido, qualquer sequência, offline, duas abas) |
| Prova com | e2e | oracle (gerador de históricos + modelo + mutantes); e2e onde só o app real prova |

## 2. Escrever as leis (`build/leis.py`)

Depois do PRD (seção 2 do `SKILL.md`), antes das telas. Formato no cabeçalho de `scripts/leis_check.py`. Cada lei:

| Campo | O que vai | Exemplo (Empore) |
|---|---|---|
| `lei` | **uma** frase sobre todo o domínio, com quantificador (todo, nunca, sempre, qualquer, cada, nenhum) | "Uma pessoa nunca fica escalada em dois serviços que se sobrepõem no tempo." |
| `autoridade` | os ids do PRD que decidem (RN, RF, US, RNF, ADR) | `["RN-05", "RF-11"]` |
| `dominio` | para quais entradas e sequências vale | "qualquer sequência de criar, trocar, aceitar e recusar escalas, inclusive em duas abas e offline" |
| `observacao` | o que se olha e onde (tela com número estável, endpoint, evento) | "lista Dienste (tela 4.1) e `GET /dienste?person=`" |
| `checkpoint` | quando a lei vale | "depois de cada operação confirmada pelo servidor" |
| `modelo` | o modelo independente sugerido, mais simples que a produção | "mapa pessoa → intervalos; sobreposição por comparação direta" |
| `historias` | as sequências que alcançam os estados que importam | "trocar a pessoa depois de aceitar; dois coordenadores escalando ao mesmo tempo" |
| `quebra` | o defeito plausível que a lei tem que pegar (vira mutante) | "checar só o mesmo dia e não a sobreposição; ignorar escala recusada que volta" |
| `prova` | `oracle`, `e2e`, `so-app-real` (push, pagamento real, permissão do sistema, desempenho em aparelho) ou `manual` | `oracle` |
| `termos` | 1–3 termos do glossário que nomeiam a garantia (`glossario-craft.md`, incl. `glossario/forja-extra.md`) | `["Idempotency", "Linearizability"]` |
| `status` | `proposta` até o usuário aprovar; `aprovada` depois | |
| `aberto` | perguntas que mudam a lei | "escala de 5 min de sobreposição conta?" |

**De onde tirar as leis** (nessa ordem):
1. Cada **regra de negócio** do PRD (as 12): vira lei ou entra em `SEM_LEI` com o motivo ("texto jurídico, sem comportamento observável"). O gate falha em regra sem destino.
2. **Dinheiro, contagem e soma** que aparecem numa tela (totais, saldo, recibo, limite do plano).
3. **Permissão e privacidade**: quem vê o quê, exclusão de dados (DSGVO/LGPD), papel.
4. **Concorrência e ordem**: duas pessoas, duas abas, offline e sincronização, desfazer.
5. **Limites e estados**: trial que expira, plano no limite, convite vencido.

Um v1 típico tem de 8 a 15 leis. Menos de 6 é sinal de que as regras ficaram de fora.

## 3. Aprovar

As leis vão no overview das telas-chave ou junto do PRD, numa lista curta (id, frase, prova). O usuário aprova, corta ou corrige. Só então `status="aprovada"`. Sem resposta, ficam `proposta` e a entrega diz isso. O `LEIS.md` deixa claro que lei proposta precisa do ok antes de virar oracle.

Mudança de lei depois (o usuário mudou a regra) segue o Oracles: mostre a lei antiga e a nova, com o porquê, e só então reescreva.

## 4. Onde as leis aparecem no pacote

- **Doc**: um anexo "Leis do produto" depois do PRD (id, lei, autoridade, prova), nos 3 idiomas, com o glossário dos termos usados.
- **Flows**: o sticky do passo onde a lei é observada cita o id ("L-03 vale aqui: o total muda junto").
- **Handoff**: `LEIS.md`, gerado por script, no idioma-base:
  ```sh
  python3 <forja>/scripts/leis_check.py build/leis.py --ids state/ids.json --md build/handoff/LEIS.md --lang <base> --produto "<Nome>"
  ```
  `state/ids.json` é a lista dos ids do PRD (gere a partir dos `content_*.py`). O gate roda com 0 FAIL antes da entrega.
- **`CLAUDE.md`**: a seção "Provar que funciona" (`lancamento-e-handoff.md` §2) manda o agente de código usar o Oracles a partir do `LEIS.md`.

## 5. O que a Forja NÃO faz

- Não roda o Oracles nem escreve o código do oracle: o pacote não tem código de produção. Quem roda é o Claude Code, no repositório do produto, com a skill `oracles-design` (ou `oracles-explore` para achar leis no código que já existe).
- Não inventa regra para ter lei: lei sem autoridade no PRD ou numa decisão do usuário é proposta e vai como pergunta.
- Não troca o e2e: o fluxo de ativação e os flows principais continuam com teste ponta a ponta. Lei `so-app-real` vira tarefa de verificação no aparelho.

## 6. Cuidados com o Oracles

- É recente e ainda pequeno (dezembro de 2026), e a integração mais forte é com JavaScript e TypeScript. Para Expo/React Native, as leis de domínio (backend, regras, sincronização) rodam no Node; o resto fica em e2e.
- A skill do Oracles instala `@tanstack/oracles@latest` no projeto do produto e escreve instruções de agente. Isso acontece no repositório do produto, com o usuário sabendo, nunca dentro da sessão da Forja.
