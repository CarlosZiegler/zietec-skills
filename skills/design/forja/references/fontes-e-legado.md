# Fontes e legado: ler tudo antes, não perder nada depois (v2.16)

Detalhe da seção 0.0 do `SKILL.md` (passo 0). Vale em **todo** pacote; pesa mais quando o produto já tem história.

Nasceu no Salles Platform (2026-12-05). O produto tinha 40 artifacts em cinco gerações (Salles Squad v1 e v2, Salles Club V3, V4 e V5, CRM), 2 conversas, 6 PDFs, 10 áudios e um site. O build partiu de um resumo. Ficaram sem ler 5 áudios, 4 PDFs e o site novo; features que tinham canvas inteiro (loja, embaixadora, cursos, app do dono) viraram uma prancha ou sumiram. Todos os gates por prancha davam 0 FAIL. O dono resumiu: "sempre que cria uma nova versão algo se perde, uma tela boa, uma foto legal, um flow".

## 1. Produto novo ou produto com história

Antes de qualquer coisa, procure o cliente e o produto **por todos os nomes** (o Salles teve quatro) em três lugares: artifacts (`list` com o nome), conversas anteriores e memória. Achou qualquer artifact, build ou conversa: é **produto com história**, mesmo que o pedido diga "refazer", "criar o novo X" ou traga um nome novo. Nome novo não zera o passado.

Produto com história liga três obrigações, que não dependem de o usuário dizer "versão":

1. o inventário de fontes (§2) vai para o usuário **antes** da pesquisa e do build, e o build só começa com o "ok" dele;
2. o legado é inventariado e cada prancha antiga ganha destino (§3, mesma regra de `versoes-e-paridade.md` §3);
3. o mapa de features (§4) é a lista de escopo. Tela nenhuma é desenhada fora dele.

## 2. Inventário de fontes (`state/fontes.json`)

Uma linha por fonte. Fonte é tudo de onde sai requisito, decisão, preço, texto ou imagem:

| tipo | o que entra | como ler |
|---|---|---|
| `arquivo` | cada arquivo enviado em qualquer rodada (PDF, áudio, txt, planilha, json) | texto extraído ou transcrição num arquivo de `contexto/fontes/` |
| `conversa` | cada conversa anterior sobre o produto | busca por tema, com as decisões do usuário copiadas (quem disse o quê) |
| `artifact` | cada artifact do produto, de todas as gerações | `list_files` gravado em `state/legado/<slug>.json`; docs e decks lidos |
| `site` | cada página do site do cliente e dos concorrentes | buscada **nesta rodada**, com a data; preço e prazo mudam |
| `memoria` | arquivos de memória do produto | lidos |

```json
{"produto": "Salles Platform", "nomes": ["Salles Squad", "Salles Club", "Salles Club CRM"],
 "confirmado_pelo_usuario": "2026-12-05",
 "fontes": [
  {"id": "f07", "tipo": "arquivo", "titulo": "Manual técnico do app (16 págs)", "caminho": "/mnt/user-data/uploads/d15da3de-…pdf",
   "sha": "ab12…", "status": "lida", "prova": "contexto/fontes/manual-tecnico.txt", "itens": 18},
  {"id": "f21", "tipo": "artifact", "titulo": "Salles Club · V5 · App da aluna", "slug": "b8e20d49-…", "tipo_artifact": "Design",
   "status": "lida", "prova": "state/legado/b8e20d49-….json", "itens": 96},
  {"id": "f30", "tipo": "site", "titulo": "luizsalles.com.br/loja", "status": "lida", "prova": "contexto/fontes/site.md",
   "buscado_em": "2026-12-05", "itens": 9},
  {"id": "f02", "tipo": "arquivo", "titulo": "Projeto Transversal (cópia)", "status": "duplicata", "de": "f01"}
 ]}
```

Regras:

- **`lida` tem prova.** O campo `prova` aponta para o arquivo de extração (não para o original) e `itens` diz quantos requisitos, telas, regras ou preços saíram dali. Fonte sem extração não foi lida.
- **Resumo não substitui a fonte.** Um arquivo de contexto consolidado é uma fonte a mais (`resumo_de: [ids]`), nunca o lugar das originais. O Salles Platform foi construído sobre um `CONTEXTO.md` de 9 KB.
- **`nao_lida` é falha.** Ou lê, ou marca `fora` com a frase do usuário em `decisao`.
- **Arquivo repetido** (mesmo hash) entra como `duplicata` apontando para o primeiro.
- **Mostre a lista e espere.** Com história, mande ao usuário a lista agrupada (arquivos, conversas, artifacts por geração, site) com o status de cada item e o que ainda não foi lido, e **pare**. O build começa quando ele confirmar; grave a data em `confirmado_pelo_usuario`. Sem ninguém para responder, o build não começa: prepare tudo e deixe a pergunta.
- **Contradições entre fontes** vão para `state/conflitos.md` com as duas versões e a origem de cada uma, e viram pergunta. A fonte mais nova **do cliente** ganha por padrão (o site hoje diz 3 dias úteis; a pesquisa de novembro dizia 8), mas pedido do usuário mais novo que tudo ganha de todas ("centralizar na plataforma" derruba as telas que ainda mandam para o WhatsApp).

Gate antes do build: `python3 scripts/fontes_check.py --state state --so-fontes --uploads <pasta dos envios>` com 0 FAIL.

## 3. Legado: cada prancha antiga tem destino

Para cada artifact do tipo Design do inventário, grave `state/legado/<slug>.json` com `{"pranchas": [{"arquivo": "A-Loja-01", "titulo": "Loja · vitrine", "pagina": "Club"}]}` (saída do `list_files` mais o título do `canvas.json`). Depois preencha `state/paridade.json` com o destino de cada uma, nos status de `versoes-e-paridade.md` §3. `descontinuada` exige o motivo **do usuário ou do cliente**, com a fonte; "simplificamos" não é motivo.

Antes de desenhar, **olhe** as pranchas antigas das features que continuam (renderize ou abra): o que estava bom entra como ponto de partida, não é redesenhado do zero pior.

Ler o legado sem gastar o contexto:

- **Uma pasta por artifact.** Baixe as pranchas de cada artifact para uma pasta própria (a pasta de downloads da sessão mistura tudo) e renderize de lá.
- **Não liste os arquivos de um canvas grande** para saber o que ele tem: o índice já está em `state/legado/`. Para o inventário, bastam o `canvas.json` e as páginas de mapa.
- **`variante_de`**: no inventário, marque a prancha que é a mesma tela em outro tema, idioma ou cor de plano (`"variante_de": "A-Loja-01"`). Quem vai olhar o legado sabe o que pode pular; a paridade continua cobrando o destino de todas.
- **Documento longo** (doc de outra ferramenta): leia aba por aba, nó por nó, gravando em disco, na etapa que usa o documento.
- **Página montada no navegador**: quando a leitura normal devolve só título e descrição, leia os textos no pacote que a própria página serve ou abra no navegador; não é bloqueio do site.

## 4. Mapa de features (`state/features.json`)

Toda feature pedida em qualquer fonte ou já desenhada em qualquer geração:

```json
{"features": [
 {"id": "FT-031", "nome": "Loja de parceiros com carrinho", "origem": ["f21#Club", "f05"], "superficie": "app",
  "status": "v1", "telas": ["A-52", "A-64", "A-65"], "flows": ["F16"], "pranchas_antes": 14, "motivo_reducao": ""},
 {"id": "FT-044", "nome": "App do dono", "origem": ["f24"], "superficie": "app-admin", "status": "fase 2",
  "motivo": "Carlos, 04/12: fora do v1"}
]}
```

- `origem` cita o id da fonte (e a página ou o trecho). Feature sem origem não entra; origem sem feature é fonte que não foi lida de verdade.
- `v1` exige tela existente **e** flow. `fase 2` e `descontinuada` exigem `motivo` com a fonte.
- **Encolheu**: feature que tinha 6 ou mais pranchas e ficou com menos de um terço precisa de `motivo_reducao`. Uma prancha "Club" não cobre loja, cursos, comunidade e embaixadora.
- O mapa vira página do canvas Produto ("Mapa de features") e o resumo por status vai para a entrega.

## 5. Guardados: o que o usuário elogiou não some (`state/guardados.json`)

Quando o usuário elogia ou aprova algo específico ("gostei do design", "essa tela ficou boa", "essa foto"), registre **na hora**: `{"id": "g03", "arquivo": "build/imagens/luiz.webp", "sha": "…", "frase": "ele é imagem do produto", "data": "2026-12-05"}`. Um guardado só sai ou muda com `substituido_por` e `ok_do_usuario`. Rodada nova começa lendo os guardados.

### 5b. Ficou de fora: o que saiu de propósito continua registrado (`state/ficou-de-fora.json`)

É outro arquivo porque é outro sentido. O guardado **tem de continuar no pacote**; o que ficou de fora **saiu por decisão** (seção que não coube, tela adiada para outro canvas, conteúdo sem fonte) e tem de continuar **registrado**, para aparecer na entrega e voltar na próxima rodada: `{"itens": [{"id": "x04", "o_que": "Segundo depoimento na landing do celular", "motivo": "a prancha passava do limite de altura", "origem": "M-Landing", "para_onde": "página Depoimentos"}]}`. Cada item diz `o_que`, `motivo` e `origem`. Guardar um corte em `guardados.json` faz o gate acusar `guardado-sumiu` em tudo o que foi cortado.

## 6. Onde o build mora

O workspace da sessão some. No fim de cada rodada, guarde `build/`, `state/`, `contexto/` e `project/` num lugar que dure: o repositório dos produtos ou uma pasta do usuário (peça a pasta no pré-voo). A entrega diz onde ficou (`state/entrega.json`: `guardado_em`).

Ao trocar de workspace (rodada nova, sessão nova), `state/`, `contexto/` e os arquivos de `prova` **viajam juntos**: a `prova` de uma fonte é um caminho relativo ao workspace, e uma fonte lida numa rodada vira `fonte-sem-prova` na seguinte se a extração ficou para trás.

## 7. Pacote grande: um canvas por superfície

Passou de **150 pranchas**, divida: App, Plataforma (painel), Site e checkout, e Produto (doc, flows, pitch, mapa de features, paridade), mais o Design System e um índice com todos os links. Um canvas de 400 pranchas fica lento, difícil de revisar e esconde o que falta. Os títulos seguem `<Produto> · <superfície>` e os flows que cruzam superfícies moram no canvas Produto, com link para as telas.

**Ordem.** O canvas Produto abre o trabalho, não fecha: fontes, pesquisa, referências visuais dos concorrentes, brief de design, leis, mapa de features e a verdade única (`build/cenarios.py`) ficam prontos **antes do primeiro canvas de telas** (`entrega_check.py --fase inicio`). Os canvases de telas leem esses registros do workspace; nenhum repete a pesquisa. O doc, o pitch e os flows de ponta a ponta do canvas Produto fecham no fim, quando as telas existem. Tela que depende de um canvas que ainda não existe fica em `ficou-de-fora.json` com `para_onde`.

## 8. Gates

- Antes do build: `fontes_check.py --so-fontes` (lista completa, lida e confirmada).
- Antes de publicar: `fontes_check.py --state state --project <pastas> --uploads <envios>` (paridade, features, guardados e o que ficou de fora) e `entrega_check.py --historico`.
- Na etapa de um canvas, num pacote dividido: `fontes_check.py … --project <pasta do canvas> --superficie <nome>`. Só as features dessa superfície contam como FAIL; as das outras e as pranchas antigas ainda sem destino saem numa linha, como pendentes. O gate do pacote é a rodada final, sem `--superficie` e com todas as pastas.
- Na entrega: contagens por status (fontes lidas, pranchas antigas por destino, features por status, guardados) e a lista do que ficou `em aberto`.
