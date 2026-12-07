# Coerência entre telas: a verdade única e o gate (v2.17)

Os gates por prancha (links, barras, truncamento, saltos, slop) dizem se **cada tela** está bem feita. Nenhum deles diz se as telas contam **a mesma história**. É aí que um pacote com 0 FAIL em tudo ainda engana: o fluxo segue uma pessoa e termina na ficha de outra, o total do mês não é a soma das linhas, o papel que não vê saúde aparece lendo um relato de dor. Quem pega isso é quem olha de fora, tarde e caro.

A regra tem duas partes: **uma verdade única antes de qualquer tela** e **um gate que confere as telas contra ela**, rodado antes da avaliação às cegas.

```sh
python3 scripts/coherence_check.py --ws . --project app/project plataforma/project --json state/coherence.json
```

Num pacote em vários canvases, passe **todas** as pastas `project` juntas: a pessoa e os fatos são os mesmos em todos.

## 1. O que o projeto declara (`build/scenarios.py`)

É um módulo Python comum. As telas leem dele; nenhum valor é digitado na tela. O que é derivado (total do período, data de validade, soma do mês) é **calculado ali**, com `assert` no próprio arquivo, e entra nos fatos.

```python
HOJE = (10, 3, 2027)                     # o dia em que a história acontece (dia, mês, ano)
TAXA, PACOTE = 25.00, 1200.00

PESSOAS = {                              # quem aparece nas telas; a chave é o data-scenario das pranchas
    "ana": dict(nome="Ana Souza", total=PACOTE, periodo=round(PACOTE + 12 * TAXA, 2),
                pago_em=(10, 3, 2027), consulta=(15, 3, 2027)),
    "equipe": dict(nome=""),             # telas do time sem uma pessoa em foco
}
FATOS = dict(catalogo=[PACOTE, 780.00], taxa=TAXA, vendido_hoje=PACOTE + 780.00)   # vale em qualquer tela

FLUXOS = [
    dict(id="01-comprar", canvas="app", pessoa="ana", papel=None,
         tarefa="Você quer o pacote de 4 consultas. Compre e diga até quando a primeira consulta acontece.",
         passos=[dict(prancha="A-Planos", pessoa="", tem=["R$ 1.200"]),
                 dict(prancha="A-Pagar", vem="Comprar o pacote", tem=["6x de R$ 200,00"]),
                 dict(prancha="A-Pago", vem="Pagar R$ 1.200", tem=["Pagamento confirmado"], nao=["Pagar R$"])]),
]

# opcionais (podem morar em build/privacy.py)
MATRIZ = {"Recepção": dict(saude=False, pagamentos=True, documentos="só com motivo registrado")}   # papel × dado
SENSIVEIS = dict(saude=[r"diagn[oó]stico", r"\blaudo\b"], documentos=[r"foto do documento"])       # como o dado aparece no texto
```

| Nome | O que é | Como o gate lê |
|---|---|---|
| `PESSOAS[id]` | uma pessoa e tudo o que é verdade sobre ela | todo número e toda data dentro do dicionário, em qualquer nível, é um **fato** dela; `nome` é o nome que aparece na tela |
| `FATOS` | o que vale para todos (catálogo, taxas, totais do período) | mesma leitura; `HOJE` entra sozinho |
| data | tupla `(dia, mês, ano)`, `datetime.date` ou texto `"AAAA-MM-DD"` | a tela pode mostrar "10 mar", "10 de março de 2027", "10/03/2027", "Mar 10, 2027" |
| `FLUXOS[i]` | `id`, `canvas` (se houver mais de um), `pessoa`, `papel`, `tarefa`, `passos` | ver a seção 3 |
| passo | `prancha`; `tem` e `nao` (textos que a tela tem de ter, ou ainda não pode ter); `vem` (rótulo da ação, na tela anterior, que traz até aqui) ou `salto` (motivo, quando não há clique: chegou um aviso, passou um dia); `pessoa` e `papel` só quando mudam de propósito | `pessoa=""` = tela sem dado de pessoa (entrada, página pública) |
| `MATRIZ[papel][dado]` | `True` vê, `False` não vê, texto = vê com condição | o papel é o `data-viewer-role` da prancha |
| `SENSIVEIS[dado]` | expressões que denunciam o dado no texto | frase que nega ("a Recepção não vê laudo") não conta |

## 2. O que cada prancha declara (atributos na raiz)

| Atributo | Quando | Para quê |
|---|---|---|
| `data-scenario="<id>"` | toda tela com dado de uma pessoa | de quem são os dados; liga a prancha aos fatos |
| `data-viewer-role="<papel>"` | produto com mais de um papel | quem está olhando (o papel que o topo da tela mostra) |
| `data-kind="notificacao"` \| `"bloqueio"` \| `"widget"` | avisos fora do app (ou nome de arquivo `N-…`) | regra do aviso discreto |
| `data-condition="<dado>"` | o papel vê o dado só com condição e esta é a tela do caso | a condição também aparece escrita na tela |
| `data-coherence="livre"` | pior caso, tela de exemplo de outro mundo | sai da conferência de fatos; diga o porquê na nota da prancha |
| `data-coherence="fora"` num elemento | calendário, eixo de gráfico, histórico longo | o trecho não entra no texto conferido |

Contadores e somas da **mesma tela** são declarados onde aparecem, porque só quem desenhou sabe o que conta o quê:

```html
<h1 data-count="fila">2 na fila</h1>            <!-- todo data-count="fila" da tela diz o mesmo número -->
<a data-item="fila" …>Ana Souza</a>             <!-- e a tela lista esse tanto de itens (ou diz "mostrando 5 de 18") -->
<b data-sum="dia">R$ 1.980</b> = <span data-installment="dia">R$ 1.200</span> + <span data-installment="dia">R$ 780</span>
```

## 3. O que o gate confere

| Regra | O que reprova |
|---|---|
| `fluxo-sem-prancha` | um passo aponta para uma prancha que não existe |
| `fluxo-pessoa` | a prancha de um passo é de outra pessoa (ou não diz de quem é) |
| `fluxo-papel` | o papel da prancha não é o do fluxo |
| `fluxo-estado` | falta um `tem`, ou um `nao` já está na tela |
| `fluxo-clique` | a tela anterior não tem a ação `vem` levando a esta |
| `fluxo-aparelho` | o fluxo mistura larguras (a pessoa usa um aparelho só) |
| `fluxo-sem-depois` | o último passo não diz o que a pessoa vê depois da última ação |
| `valor-fora-dos-fatos`, `data-outside-facts` | numa prancha com `data-scenario`, um valor em dinheiro ou uma data que não está nos fatos da pessoa nem em `FATOS` |
| `parcela-x-total` | "6x de R$ 215,00" numa tela cujo total é R$ 1.200 |
| `percentual-x-base` | "10% de R$ 1.200 = R$ 130,00" |
| `dia-da-semana` | "ter, 15 mar" num dia que é segunda |
| `contadores`, `soma` | dois `data-count` iguais com números diferentes; número diferente da quantidade de `data-item`; partes que não somam o total |
| `aviso-indiscreto` | notificação, tela de bloqueio ou widget com nome de pessoa junto de dado sensível |
| `papel-x-dado` | nome (ou tela de uma pessoa) + dado sensível numa tela de um papel que a matriz nega, ou sem a condição declarada |
| `cenario-desconhecido`, `sem-pessoas`, `sem-fluxos` | o contrato está pela metade |

Avisos (WARN): `fluxo-sem-clique` (passo sem `vem` nem `salto`), `contadores-texto` ("nenhum atrasado" e "1 atrasado" na mesma tela, sem marca), `sem-sensiveis`, `papel-desconhecido`.

O script lê o **estado inicial** de cada prancha, com os holes preenchidos pelo `renderVals()` dela, como os gates de layout. Imprime quantas pranchas, fluxos, passos e fatos mediu; 0 FAIL sem medir não vale. O `delivery_check.py` cobra o `state/coherence.json` com 0 FAIL.

## 4. As três famílias que mais falham

São as três que a avaliação às cegas mais achou em pacotes com todos os gates por prancha em 0 FAIL. Escritas como regra **depois** das telas, pegam dezenas de pranchas já publicadas; escritas **antes**, pegam o erro na primeira rodada, e a avaliação fica com o que só uma pessoa vê.

**Continuidade de fluxo.** Cada tela é desenhada no seu lote, com o exemplo que estava à mão; no fluxo, a tarefa segue a Ana e o print final é o da Bia, o topo mostra outro papel, o item enviado some da fila de quem aprova. A forma mais comum é **faltar a tela do depois**: a ação existe ("Enviar para revisão", "Publicar", "Pagar") e ninguém desenhou o que a pessoa vê em seguida. Por isso todo fluxo é declarado com o estado de cada passo, e o último passo sempre diz o que se vê depois da última ação. Uma prancha só não serve para quatro momentos: o estado "já respondido" é outra prancha.

**Agregados que não fecham.** O total do mês digitado numa tela e as linhas digitadas em outra; "Hoje 4" com três pedidos na lista; a parcela do cartão calculada sobre o preço sem o item que a pessoa acrescentou. O conserto não é acertar o número na tela: é fazer o agregado **sair das partes** em `scenarios.py` (uma lista de pedidos, e o total é a soma dela, com `assert`) e marcar na tela o que conta o quê (`data-count`, `data-sum`).

**Papel × dado.** A matriz de quem vê o quê é desenhada numa página e esquecida nas outras: quem atende comenta um dado de saúde que o papel dela não vê, o administrador abre o menu completo, o aviso na tela de bloqueio traz o nome e o assunto. A matriz mora num lugar só (`MATRIZ`), toda prancha diz o papel de quem olha, e o que é dito de um jeito numa tela ("só você e a sua médica veem") é a mesma frase, vinda do mesmo arquivo, em todas.

## 5. Regras do produto

O que é do domínio não entra no script da skill. Fica em `build/gates/coherence_rules.py`, que o gate carrega se existir:

```python
import re

def regras(pranchas, cenarios, F, W):
    """pranchas[nome] = dict(texto, blocos, src, cenario, papel, tipo, largura, lang, links, canvas…). Devolve quantos fatos mediu."""
    n = 0
    for nome, b in pranchas.items():
        for m in re.finditer(r"Taxa de agendamento:? R\$ [\d.,]+(.{0,12})", b["texto"]):
            n += 1
            if "por mês" not in m.group(1):
                F("taxa-sem-periodo", nome, "a taxa aparece sem “por mês”")
    return n
```

Com mais de um canvas, a chave é `canvas/nome`. Exemplos do que costuma morar aqui: o preço de cada canal, a frase única de uma regra de prazo, o que cada plano dá, o nome de um papel.

## 6. Como usar ao longo do build

1. **Antes de qualquer canvas de telas**: `scenarios.py` com as pessoas, os fatos e os fluxos (o `delivery_check.py --phase inicio` cobra). Os fluxos saem dos flows do PRD; as tarefas são as que a avaliação vai usar.
2. **A cada lote de telas**: rode o gate. Uma regra que falha em 40 pranchas é uma correção em `scenarios.py` ou no kit, não 40 edições.
3. **Regra nova** (do produto, ou depois de um achado da avaliação): rode primeiro contra o que já está publicado, acerte os falsos positivos da regra, e só então mexa em prancha. Regra larga demais ensina a ignorar o gate.
4. **Regra nova que pega outro canvas já publicado**: corrija lá também, na mesma rodada (`batch.py <canvas> <lote> --ids …`), ou liste como pendência com o motivo. Nunca fica só no canvas da vez.
5. **Antes da avaliação às cegas**: 0 FAIL, e os prints saem da mesma lista de fluxos (`screenshots.py --flows`, em `blind-evaluation.md`).
