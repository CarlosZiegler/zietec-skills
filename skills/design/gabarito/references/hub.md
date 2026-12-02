# O Hub do produto

Cada produto tem **um Hub**: um artifact em HTML que é a única porta de entrada. Substitui o "Índice de entregas" escrito à mão e a lista de links no fim da resposta.

Por quê: o Salles tinha índice, mas agrupado por versão, escrito à mão e sem dizer o que era cada link de arquivo. O usuário não conseguia navegar: "não sei o que é cada link, precisamos de um índice com cada tópico".

## 1. O que o Hub mostra

1. **Links por assunto**, nesta ordem: Apresentar, App, Painel, Site, Documentos, Design system, Decisões (outros assuntos entram depois). Só os vivos. Cada link diz o que é, em uma linha, e quando mudou.
2. **Onde está cada feature**: feature → telas (com link para o canvas da superfície) → origem → estado da prova.
3. **Perguntas e bloqueios** que ainda não fecharam.
4. **Histórico de rodadas**: o que entrou, mudou e saiu em cada uma, da mais nova para a mais antiga.
5. **Arquivo**: edições congeladas e pacotes antigos, recolhidos.

Uma busca filtra links e features ao mesmo tempo.

## 2. Como é gerado

```sh
python3 scripts/fetch_ui_sdk.py build/ui-sdk                      # uma vez por build (ver ui-sdk-e-skullet.md)
python3 scripts/hub.py --manifest state/manifest.json --spec spec --provas state/provas.json \
        --ui-sdk build/ui-sdk --out hub/index.html
```

O Hub **nunca é editado à mão**. Mudou um link, um título ou uma rodada: mude `state/manifest.json` e rode de novo.

`state/manifest.json`:

```json
{"produto": "Balcão", "rodada": {"id": "R1", "data": "2026-12-02"},
 "marca": {"primaria": "#2B2E33", "sobre_primaria": "#FFFFFF"},
 "itens": [
  {"assunto": "App", "titulo": "App do balcão", "url": "https://claude.ai/artifact/…", "tipo": "canvas",
   "oque": "Todas as telas e o flow do comprovante, passo a passo", "estado": "vivo", "atualizado": "2026-12-02", "superficie": "app"}],
 "rodadas": [{"id": "R1", "data": "2026-12-02", "titulo": "Primeira entrega", "entrou": ["F-01 …"], "mudou": [], "saiu": []}]}
```

- `estado`: `vivo`, `edicao` ou `arquivo`.
- `oque`: uma linha que responde "o que eu acho aqui?". Sem ela o gate reprova.
- `superficie` liga o item às telas da spec, para o link de cada tela na tabela de features.
- `tipo`: canvas, deck, doc, planilha, design-system, hub. Há um item `hub` só.
- Link de fora do claude.ai (repositório, site no ar): `"externo": true`.

Publicação: leia o guia de páginas do servidor de artifacts antes do primeiro publish da sessão. O Hub é publicado sempre no **mesmo** artifact (`<Produto> · Hub`).

## 3. Organização na conta

- **Uma pasta por produto** na página de Artifacts, com uma subpasta **Arquivo**. Vivos na pasta, edições e pacotes antigos no Arquivo. Confira as pastas que já existem antes de criar; ao mover, diga ao usuário o que saiu de onde.
- **Hub fixado** na barra lateral.
- Títulos: `<Produto> · <superfície>` para os vivos; `<Produto> · Edição · <data> · <motivo>` para as edições.
- O painel de todos os produtos do usuário ("Projetos ZieTec" / "Meus apps") aponta para o Hub de cada produto, não para cada canvas.

## 4. Gate

```sh
python3 scripts/hub_check.py --manifest state/manifest.json --artifacts state/artifacts.json --produto "<Nome>" [--tambem "<nome antigo>"]
```

`state/artifacts.json` é a lista de artifacts da conta filtrada pelo nome do produto, com todas as páginas. Reprova: artifact do produto fora do manifesto (link espalhado); item do manifesto que não existe mais (link morto); item sem assunto, título, url, `oque` ou estado; dois vivos com a mesma url; mais de um Hub.

## 5. Na entrega

A resposta termina com **um link: o Hub**. Não liste os outros links no chat. Se o usuário pedir "todos os links", a resposta é o Hub.

A lista de todos os produtos já criados (pedido antigo do usuário) continua no fim da entrega de um produto novo, com uma linha por produto e o link do **Hub** de cada um; produto antigo sem Hub aparece com o link do canvas e a nota "sem Hub".
