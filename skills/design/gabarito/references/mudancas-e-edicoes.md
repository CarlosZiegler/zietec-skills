# Mudanças, rodadas e edições (em vez de versões)

Regra do Gabarito: **depois da primeira entrega, todo pedido é uma mudança aplicada nos mesmos artifacts.** Versão nova não é o padrão. Este arquivo substitui as seções 1 a 3 de `versoes-e-paridade.md`; as seções 4 a 9 de lá (barras e dobra, prints com id estável, deck a partir dos prints, diagramas medidos, marca com pessoa real, tema por plano) continuam valendo como estão.

Por quê: na Forja a regra era "versão nova = artifacts novos". No Salles isso deu 5 rodadas em 10 dias, 21 canvases, 2.783 pranchas, 4 design systems e pelo menos 35 artifacts soltos. Cada rodada reconstruía o pacote, e a paridade conferia depois, com o status "equivalente" aceitando que 440 das 583 pranchas de uma rodada apontassem para outra coisa. O usuário pediu: mudanças sem criar versão, nada some, e versão nova só quando precisa, de forma suave.

## 1. Três nomes que não se misturam

| Nome | O que é | Exemplo |
|---|---|---|
| **Release** | Versão do produto que será construído | v1, v1.1 |
| **Rodada** | Um lote de mudanças aplicado no pacote, com data | R7 · 01/12 |
| **Edição** | Cópia congelada do pacote num momento, para alguém de fora | Edição · 26/11 · reunião com o Luiz |

Nunca use "V3", "V4" para rodadas. O título dos artifacts vivos não leva número: `<Produto> · <superfície>`.

## 2. Mudança

Todo pedido depois da primeira entrega abre uma pasta:

```
mudancas/2026-12-02-checkout-proprio/
├── proposta.md        por quê, o que entra, o que muda, o que sai, telas afetadas, perguntas
├── delta.json         a diferença sobre a spec (ADICIONA, MUDA, REMOVE, por id)
├── aprovacoes.json    cada remoção aprovada: item, motivo, quem, data
└── orcamento.txt      a tabela antes → depois que o usuário viu
```

Modelo do OpenSpec (Fission-AI/OpenSpec, MIT): a spec é a verdade de hoje, a mudança descreve só a diferença, e arquivar a mudança funde a diferença na spec.

**Tamanhos**

| Tamanho | Quando | Como |
|---|---|---|
| Ajuste | Texto, cor, um componente, um erro | Direto nos arquivos afetados; uma linha no histórico; sem pasta se não toca a spec |
| Feature | Uma feature nova ou que muda de comportamento | Pasta de mudança; página "<Feature> (aprovar)" com o flow completo; merge depois do ok |
| Rodada | Vários pedidos juntos (depois de uma reunião) | Uma pasta por pedido, aplicadas juntas; uma entrada de rodada no Hub |

**Passos de uma mudança**

1. `python3 scripts/doctor.py --produto <pasta>`. Sem o build, pare (seção 5).
2. Escreva a `proposta.md` e a spec proposta (cópia de `spec/` com o delta aplicado, em `mudancas/<id>/spec/`).
3. **Orçamento antes de construir**: `python3 scripts/budget.py --antes spec --depois mudancas/<id>/spec --so-tabela`. Mostre a tabela ao usuário, com cada item que sai. Nada cai sem o ok dele, item por item.
4. Grave os oks em `aprovacoes.json`. **Sem resposta, o item fica.** "Equivalente" não existe: um passo, uma tela, um estado ou um critério que deixa de existir é uma remoção e precisa de aprovação.
5. Construa só o que o delta toca. Liste as telas afetadas antes de mexer num componente compartilhado.
6. Publique em modo patch nos **mesmos** artifacts (`base_version`; nunca `force`).
7. Gates: `spec_check`, `budget.py` (agora sem `--so-tabela`, com `--canvas-antes/--canvas-depois`), os gates de prancha nas telas tocadas, `flow_replay` nos flows tocados, e a diferença visual (`prova.md` §5).
8. Arquive: mova a pasta para `mudancas/arquivo/`, substitua `spec/` pela spec nova, registre a rodada no manifesto e gere o Hub.

## 3. Quando criar uma edição

Só com um destes gatilhos:

- o usuário pede com essas palavras ("congela", "edição", "versão para enviar");
- um link vai para alguém de fora e precisa ficar como está (reunião, proposta);
- rebrand ou pivô, em que comparar antes e depois tem valor.

**Como**: publicar o **mesmo build** num artifact novo, com o título `<Produto> · Edição · <data> · <motivo>`. Nenhuma prancha é reconstruída, então não há o que perder. A edição entra no manifesto com `"estado": "edicao"` e vai para a pasta Arquivo.

**Os links vivos não mudam.** O usuário trabalha sempre nos mesmos links; o que vai para o cliente é a edição. Rebrand é uma mudança (tokens e kit) aplicada no vivo, com uma edição do "antes" guardada.

Se, mesmo assim, o usuário pedir uma versão nova em artifacts novos, faça por cópia (publicar o build atual nos artifacts novos) e só então aplique as mudanças. Nunca partindo do zero.

## 4. Paridade por id

`budget.py` compara duas specs por id (feature, tela, estado que vale, critério de aceite, flow, passo) e os canvases por página. É o gate que substitui o `parity_check.py` da Forja no dia a dia.

O `parity_check.py` continua na pasta para um caso só: **migrar um pacote antigo da Forja** que não tem spec. Nesse caso os status "equivalente" e "incorporada na doc" só valem com a contagem de passos e estados igual ou com aprovação do usuário, item por item.

## 5. Build que sobrevive à sessão

O build de um produto não mora no sandbox da sessão. Mora no **repositório dos produtos** (privado no GitHub; o padrão é `CarlosZiegler/gabarito-produtos`, uma pasta por produto; pergunte uma vez se o usuário quer outro).

- **Toda sessão começa por retomar**: clonar o repositório, `doctor.py --produto <pasta>`, e comparar o manifesto com o que está publicado (hash por arquivo, pelo `list_files` de cada artifact). O que divergiu é dito ao usuário antes de qualquer mudança: pode ser edição manual dele no canvas, que se preserva.
- **Toda sessão termina por guardar**: commit com a rodada e push, quando o usuário autorizou push nessa sessão; sem autorização, entregar o pacote em arquivo e dizer que o build não foi guardado.
- **Modo degradado**: produto já publicado e build inacessível. Só ajuste pontual nos arquivos publicados (baixar, editar, publicar em patch), dito na primeira linha da resposta. **Nunca reconstruir o pacote a partir do publicado em silêncio**: foi assim que telas sumiram.
- Pacote antigo da Forja sem spec: migrar é uma tarefa própria (levantar a spec a partir do canvas publicado e do mapa de features), com o orçamento aprovado pelo usuário, antes de qualquer mudança.

## 6. Entrega de uma rodada

1. Um link: o Hub. Os outros links estão nele.
2. A tabela do orçamento (antes → depois) e o que saiu com o ok de quem.
3. O que entrou e o que mudou, por feature.
4. Gates com os números, e as features por estado de prova.
5. Perguntas abertas e bloqueios.
