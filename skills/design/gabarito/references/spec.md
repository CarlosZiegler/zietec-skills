# A spec do produto: a fonte única

Tudo o que o Gabarito entrega sai de uma pasta `spec/` por produto. Canvas, documentação, pitch, páginas de flow, mapa de features, Hub e pacote do agente são **gerados** dela. Ninguém edita os gerados à mão: se algo está errado numa prancha, o conserto é na spec (ou no kit) e o build roda de novo.

Por quê: na Forja, features, telas e flows moravam em lugares diferentes (`content_*.py`, `inventario.py`, mapa de features, canvas). A cada rodada um deles ficava para trás, e a diferença só aparecia depois, como tela perdida.

## 1. Onde mora

```
<produto>/                      no repositório dos produtos (ver mudancas-e-edicoes.md §5)
├── spec/
│   ├── produto.json            nome, slug, release, idioma-base, superfícies, papéis
│   ├── telas.json              inventário de telas, com o catálogo de estados de cada uma
│   ├── features.json           features com histórias, critérios de aceite, flows e telas
│   ├── flows/FL-01.json …      um arquivo por flow, com os passos e a ficha do desenvolvedor
│   ├── perguntas.json          perguntas abertas, resolvidas e bloqueios
│   └── padroes/*.md            padrões transversais próprios do produto (opcional)
├── mudancas/                   mudanças abertas e arquivadas
├── state/                      manifesto do Hub, provas, índice de prints, mapa de imagens, artifacts
├── build/                      geradores, brand.py, kit, fontes, escala.json
├── <superfície>/project/       o que é publicado em cada canvas
└── handoff/                    pacote do agente
```

O exemplo completo e pequeno está em `examples/mini/gerar.py` (produto "Balcão"). Gere e leia antes de escrever a primeira spec.

## 2. Os arquivos

**`produto.json`**

```json
{"nome": "Balcão", "slug": "balcao", "release": "v1", "idioma_base": "pt",
 "superficies": [{"id": "app", "nome": "App do balcão", "artifact": "https://claude.ai/artifact/…"}],
 "papeis": [{"id": "atendente", "nome": "Atendente"}]}
```

**`telas.json`**: uma linha por tela do inventário.

```json
{"id": "3.1", "nome": "Pedidos de hoje", "superficie": "app", "arquivo": "A-031-Pedidos",
 "estados": {"vazio-primeira-vez": "vale: \"Nenhum pedido ainda\" + Copiar link", "offline": "não vale: só funciona online no v1", "lento": "aberto: qual o tempo máximo?"}}
```

- **Numeração estável** (craft-states): `3` é a seção, `3.1` a tela. O número não muda quando a tela muda de nome ou de lugar, porque mudanças, tickets e conversas apontam para ele.
- **Catálogo de estados inteiro**: as 20 chaves de `gab_spec.ESTADOS` (dados, sistema, atividade, pessoas), cada uma com `vale: <o que a tela mostra>`, `não vale: <porquê>` ou `aberto: <pergunta>`. Chave sem marcação reprova. É a lista que se aprova antes de desenhar.
- `"apoio": true` para tela que não pertence a feature (ex.: página de índice do canvas).

**`features.json`**

```json
{"id": "F-02", "nome": "Baixar o comprovante em PDF", "prioridade": "must", "papel": "atendente",
 "origem": "reunião de 26/11, pedido da Heloísa",
 "historias": ["Como atendente, quero baixar o comprovante de um pedido, para mandar ao cliente."],
 "aceite": [{"id": "AC-02", "dado": "um pedido pago", "quando": "toco em Baixar comprovante", "entao": "o PDF é salvo e posso abrir"}],
 "flows": ["FL-01"], "telas": ["1.2", "1.3"]}
```

- `origem` diz quem pediu e quando. Todo pedido de reunião ou de conversa vira feature com origem; **feature pedida sem tela é falha**.
- Critério de aceite sempre em Dado / Quando / Então, com id global (`AC-02`). É ele que vira cenário de teste no protótipo e no app.
- `prioridade`: `must`, `should` ou `could`. O "Won't" fica em `decisoes.md`, com o motivo.

**`flows/FL-xx.json`**: ver `fluxos-e-ficha.md`.

**`perguntas.json`**: `aberta`, `resolvida` (com `resposta`) ou `bloqueio` (com `dono`). Pergunta aberta impede o "pronto para o agente".

## 3. O que é gerado da spec

| Peça | De onde sai |
|---|---|
| Documentação (seções 02 a 04 do doc) | features (requisitos, histórias, aceite), flows (passos pessoa/sistema, exceções) |
| App completo e páginas de flow | `telas.json` e `flows/` |
| Página Estados | o catálogo de cada tela (o que "vale") |
| Mapa de features e "Onde está cada feature" do Hub | features × telas × superfícies |
| Pitch (produto, plano) | features must, contagens e cronograma |
| Pacote do agente | flows com ficha, aceite, tarefas |
| Orçamento de conteúdo | `gab_spec.contagens()` antes e depois |

As contagens fixas do doc da Forja (32 requisitos, 38 histórias…) deixam de ser alvo. O doc mostra o que a spec tem; os `assert` conferem que o doc e a spec dizem o mesmo número.

## 4. Gate

```sh
python3 scripts/spec_check.py <produto>/spec --root <superfície>/project …
```

Roda **antes de desenhar** (sem `--root`) e a cada mudança. Reprova: id repetido; feature must sem história, aceite completo, flow ou tela; tela sem o catálogo marcado ou fora de qualquer feature; flow com passo inalcançável, beco sem saída ou laço sem fim; critério de aceite de feature must que nenhum passo prova. Com `--root`, confere os arquivos das pranchas e os links de protótipo.

## 5. Ordem de trabalho

1. Pesquisa e veredito de produto (seções 0 e 1 do SKILL.md).
2. Escrever a spec: produto, features com origem e aceite, telas com o catálogo, flows com passos (a ficha pode vir depois das telas-chave).
3. `spec_check` sem `--root` até zerar. Mostrar ao usuário o resumo (features, telas, flows, passos) e as perguntas abertas.
4. Direção de arte, design system, telas e flows (seções 4 e 5 do SKILL.md), gerados da spec.
5. Fichas completas, `ready_check`, prova (`prova.md`), Hub (`hub.md`).
