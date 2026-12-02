# Prova por feature, de ponta a ponta

Os gates de prancha (overflow, sobreposição, barras, truncamento, slop, contraste) dizem que cada tela está bem desenhada. Não dizem que **a feature fecha**: que alguém sai do gatilho e chega ao resultado, por todos os ramos, sem se perder. Este arquivo cobre essa parte. Vem do harness da Têmpera (reproduzir, instrumentar, corrigir, repetir, prevenir), que entra aqui como módulo.

Regra: **obtenha evidência por ferramenta.** Um passo que não pôde rodar fica "não verificado", com o motivo. Nunca "ok".

## 1. Cenários de aceite

Cada feature tem critérios em Dado / Quando / Então na spec (`spec.md`). Cada critério é provado por pelo menos um passo de flow (`ficha.aceite`). O `spec_check` reprova critério de feature must sem passo.

## 2. Réplica do flow

```sh
python3 scripts/flow_replay.py <produto>/spec --root <superfície>/project … --fonts build/fonts \
        --out verify/flows --provas state/provas.json
```

Para cada passo de cada flow: abre a prancha, guarda um print (`verify/flows/<flow>/<n>-<passo>.png`), anota erro de console, e para cada próximo toca no link de protótipo e confere a chegada. Alvo invisível ou menor que 24 px reprova.

Resultado por feature em `state/provas.json`: **provada** (todos os passos ok e todos os critérios citados por passos ok), **parcial** ou **não verificada**. O Hub mostra.

Depois de rodar, **olhe os prints em sequência** (uma contact sheet por flow): a história se entende sem ler as notas? O dado é o mesmo de um passo para o outro (a mesma pessoa, o mesmo pedido, o mesmo valor)?

## 3. Grafo do flow

O `spec_check` confere na spec: todo passo alcançável; nenhum beco sem saída; de todo passo se chega a um fim; todo flow com pelo menos um ramo. Acrescente à mão, olhando as telas: **voltar** funciona em todo passo; todo erro diz o que fazer e quem faz.

## 4. Avaliador às cegas

Quem construiu não avalia. Depois dos gates, abra **um subagente novo, que não viu a construção**, e dê a ele só:

- os prints dos flows (sem as notas e sem a spec);
- uma tarefa por flow, escrita como a persona falaria ("você é a Camila; renove o plano de 6 meses"), sem nomes de botão.

Ele responde, por tarefa: onde tocaria em cada tela e por quê; onde hesitou; onde não soube voltar; o que esperava ver e não viu. Compare o caminho dele com o caminho principal da spec: passo a mais, desvio ou desistência é achado.

Depois ele dá nota por heurística (as dez de Nielsen, de 0 a 4) e classifica os achados:

| Nível | Significa | O que fazer |
|---|---|---|
| P0 | Impede a tarefa ou engana | Corrigir antes de entregar |
| P1 | Atrasa ou confunde | Corrigir antes de entregar |
| P2 | Parece descuidado | Corrigir se couber; senão, listar |
| P3 | Gosto | Listar |

A rubrica completa está em `anti-slop.md` (crítica com rubrica). Sem ferramenta de subagente, diga isso na entrega e marque a avaliação como "feita por quem construiu".

## 5. Diferença visual entre rodadas

Antes de uma mudança, `prints.py` guarda os prints com id estável. Depois, compare antes e depois de cada tela tocada (lado a lado e com os pixels mudados marcados) e monte a página "O que mudou nesta rodada". Duas leituras:

- a tela tocada mudou como a proposta dizia?
- **alguma tela fora da mudança mudou?** Isso é regressão, e reprova.

Modelo: a skill ui-diff (imuratalpay/ui-diff), que faz o mesmo para pull requests.

## 6. Evidência

`state/provas.json` e os prints são o pacote de evidências. Na entrega:

- features por estado: quantas provadas, parciais e não verificadas;
- cada "não verificada" com o motivo (transição sem link, depende do app real, sem prancha);
- os achados P0 e P1 e o que foi feito com cada um.

"Pronto" só com zero P0, zero P1 em aberto e nenhuma feature must "não verificada" sem motivo.

## 7. Ponte para o código

O protótipo prova fluxo e interface. **Backend, pagamento real, push, permissão do sistema e desempenho em aparelho real só o app prova.** Esses itens saem marcados "só no app real" e viram tarefas de verificação no pacote do agente.

O pacote leva a prova para o app:

- `tests/aceite/`: um cenário por critério, com o mesmo id.
- `verify-<app>/`: uma skill de verificação do produto, no modelo da create-verification-skill (e2e-inc/e2e): como subir o app, a checagem de saúde, o mapa de features (o mesmo da spec), como percorrer cada flow e o que guardar como evidência.
- Web: os agentes de teste do Playwright (planner, generator, healer) partem do plano em Markdown; o plano é o `flows/FL-xx.md`.
- A regra para o agente: uma tarefa só é "pronta" quando o cenário de aceite passa no app, com print ou trace. Duas tentativas falhas na mesma checagem: parar e reportar.

Depois que o app existe, o design e o código se comparam em três vias (craft-sync): último acordado, guia, código. Divergência nos dois lados vira pergunta para o usuário.

## 8. Fatos e números

`scripts/check_claims.py` (da Têmpera) confere valores com moeda, percentuais e magnitudes do conteúdo contra um registro `claims.json` com fonte e data. Use quando o pacote tem pesquisa de mercado, preço ou regra legal: é o que impede número inventado de chegar ao pitch.

## 9. Limites

- Duas tentativas falhas na mesma checagem: pare e reporte o que tentou e o que viu.
- Ferramenta externa de revisão que envia o design para fora só com pedido explícito.
- Correção que se repete vira checagem em script ou regra na skill, com data, na lista abaixo.

## Lições registradas

- 2026-12 · Salles: paridade com "equivalente" livre deixou os flows passo a passo virarem diagramas → remoção por id com aprovação (`budget.py`).
- 2026-12 · Salles: revisão feita só por quem construiu → avaliador às cegas.
