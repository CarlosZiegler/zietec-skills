# Protótipo navegável fiel às telas (Forja v2.15.3, último passo)

Detalhe da seção 12 do `SKILL.md`. É um HTML só, publicado como artifact próprio, em que as telas do pacote rodam com a lógica delas e os links levam de uma tela à outra. Serve para o usuário (e quem ele mostrar) **percorrer o app** e para a Forja **checar a navegação** inteira de uma vez.

## 1. Quando

- **Só no fim**, depois da entrega e **só se o usuário pedir**. Logo depois da entrega, pergunte com AskUserQuestion: **Depois dos ajustes (recomendado)** · **Agora** · **Não precisa**. O motivo cabe em uma linha: "ainda pode haver ajustes, e montar e checar o protótipo leva tempo".
- Se ele escolher "depois dos ajustes", não pergunte de novo a cada rodada; espere ele pedir ("monta o protótipo").
- Um ajuste depois do protótipo pronto: refaça o protótipo no fim da rodada, no **mesmo** artifact (mesmo link).

## 2. Montar

As fontes são as pranchas que já estão em `project/` (o protótipo não redesenha nada):

```sh
python3 <forja>/scripts/prototipo.py <superfície>/project [<outra>/project …] --out out/prototipo.html \
        --title "<Produto> · protótipo navegável" --fonts build/fonts --blobs build/blob_files.json \
        [--lang <idioma-base>] [--only "^(Main|M-|D-|F\d)"] --check --clicks --json state/prototipo_check.json
```

- `--blobs`: mapa `{"<id do blob>": "build/imagens/<arquivo>"}` (o inverso do `img_blobs.json`); sem ele as imagens aparecem vazias.
- Um idioma por protótipo (`--lang`), normalmente o idioma-base. Os outros só se o usuário pedir: o seletor EN · PT · DE leva para pranchas de outro idioma, que só existem num protótipo sem `--lang`.
- Acima de 16 MB não publica: separe por superfície (app, painel) ou por idioma.
- O que entra: as telas-amostra, o app completo e as páginas de flow. Pitch, doc, Direções e Estados ficam de fora (`--only`), a não ser que o usuário peça.

O que funciona: toques, sheets, filtros, toggles, campos (o runtime `forja_runtime.js` roda `renderVals()`, `setState`, `sc-for`, `sc-if`, `<dc-import>` e os eventos). Links `href="X.dc.html"` navegam; voltar, avançar, endereço `#/<tela>`, busca e "leva para / vem de" ficam na lateral. Estado não atravessa telas (como no canvas: cada prancha tem o seu).

## 3. Checar (portão)

`--check --clicks` abre cada tela no Chromium, toca em cada controle com handler e falha com:
- **link-quebrado**: link para prancha que não existe;
- **erro-de-runtime**: lógica que lança erro ao abrir ou ao tocar.

E lista, para olhar:
- **telas que a entrada não alcança**: tela sem caminho a partir de `Main` (às vezes é certo: página de flow, tela de estado; às vezes é tela órfã);
- **telas sem saída**: fim de flow ou beco sem saída;
- quantos controles cada tela tem: 0 controles numa tela que devia ser interativa é achado.

Pronto = 0 FAIL, inalcançáveis e sem saída explicados um a um. Depois abra o protótipo e percorra o fluxo de ativação e os flows principais (Playwright: `window.__forja.go('<tela>')` navega; `window.__forja.errors` lista erros).

## 4. Publicar e entregar

- Artifact **próprio**, feito à mão (não é do tipo Design): `publish_files` com o `out/prototipo.html` como `index.html`, título "<Produto> · protótipo navegável". Republicar sempre no mesmo slug.
- No canvas do produto, um sticky na página Mobile com o link do protótipo.
- Na entrega: o link, as contagens (telas, links, controles tocados), os inalcançáveis explicados e o que o protótipo não faz (backend, pagamento real, push, estado entre telas).
