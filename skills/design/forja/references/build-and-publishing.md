# Motor local, verificação e publicação

## Estrutura de um build

```
<WS>/forja/<slug>/
├── build/
│   ├── brand.py            # tokens próprios do produto (paleta, fontes, raios, sombras, logo SVG)
│   ├── i18n.py             # T(pt, en, de), set_lang, fname/pitch_file/doc_file, formatos  (scripts/i18n.py)
│   ├── ui.py / icons.py    # componentes e ícones na direção de arte do produto
│   ├── data.py             # dados fictícios compartilhados (personas, domínios .example, números)
│   ├── content_a/b/c.py    # doc: 01–02, 03–04, 05–06, com assert nas contagens
│   ├── screens_m.py / screens_d.py   # 9 + 9 telas, com class Component extends DCLogic
│   ├── pitch.py            # 14 slides por idioma
│   ├── doc_blocks.py / paginate.py   # átomos, medição no Chromium, paginação A4 e moldura
│   ├── build_screens.py / build_pitch.py / build_doc.py / build_canvas.py
│   ├── preview.py / verify_pages.py / checklogic.js / check_links.py / contrast.py   (scripts/)
│   └── fonts/              # woff2 + local.css  (scripts/fetch_fonts.py)
└── project/                # o que é publicado: canvas.json + *.dc.html
```

O motor de um produto serve de ponto de partida para o próximo: copie **a mecânica**, troque `brand.py`, componentes, conteúdo e layouts. Nunca reaproveite o visual.

## Contagens que os asserts devem garantir

| Seção | Itens |
|---|---|
| Vision Board | 4 grupos de público, 5–6 capacidades, 4 objetivos, matriz com 5 alternativas |
| PRD | 7 objetivos, 3 personas, 32 RF (~20 Must / 9 Should / 2 Could / 1 Won't), 12 RNF, 12 regras, 8 riscos |
| Flows | 7 fluxos com passos pessoa/sistema e exceções |
| Stories | 8 épicos, 38 histórias, Fibonacci, sprints de ~40 pts coerentes com 60 dias, cada história em exatamente 1 sprint |
| ARD | 4 princípios, 6 camadas, 22 entidades, ~30 endpoints, 12 eventos, 7 ADRs (+1 quando um ajuste pede) |
| Cronograma | Gantt, critério da v1 em 1 frase, 8 condições rastreadas a US/RNF |

Quando um ajuste muda uma contagem, atualize o assert **e** todos os textos que a citam, nos 3 idiomas, no doc e no pitch.

## Ordem de build

1. `python3 scripts/fetch_fonts.py "<css2 query>" build/fonts`, uma vez por produto.
2. Gere as telas nos 3 idiomas e meça a altura natural das mobile (`preview.natural_height`). Grave `sizes.json`.
3. Gere o pitch nos 3 idiomas.
4. Gere o doc: átomos → medição → paginação → 2ª passada do sumário, por idioma. Grave `doc_pages.json` com o início de cada seção por idioma (o seletor do doc usa).
5. Gere o `canvas.json`.
6. Rode as verificações:

```sh
node scripts/checklogic.js project [build/logic_tests.js]   # lógica + holes + testes de interação do produto
python3 scripts/check_links.py project --screen-base en      # links, seletor EN·PT·DE, <html lang>, sobras de idioma
python3 scripts/verify_pages.py project "Doc-*"              # overflow do doc (main ≤ 948)
python3 scripts/verify_pages.py project "Pitch-*" all        # overflow + screenshots de todos os slides
python3 scripts/contrast.py build                            # pares de cor do brand.py
python3 scripts/shift_check.py project --fonts build/fonts   # saltos ao carregar e depois de cada toque
python3 scripts/coherence_check.py --ws . --project project --json state/coherence.json   # as telas contam a mesma história (coherence.md)
python3 scripts/translation_check.py project --screen-base en --doc-base pt --keep state/do_not_translate.txt
python3 scripts/laws_check.py build/laws.py --ids state/ids.json --md build/handoff/LAWS.md --lang pt --product "<Nome>"
```

7. Monte uma contact sheet dos slides e das páginas (Pillow ou screenshot de uma grade HTML) e **olhe** com Read, idioma por idioma. A folha em escala reduzida mostra o conjunto; o que mudou (e o índice do canvas) é aberto em tamanho de leitura.

Os gates de layout (`bars_check`, `trunc_check`, `overlap_check`, `shift_check`, `prints`) medem com as fontes de `--fonts` ou `FORJA_FONTS`, com caminho relativo ou absoluto. Se a pasta não existe, falta um arquivo ou uma fonte declarada não carrega, eles param com as linhas `FONTES` (código 2) em vez de medir com a fonte de reserva; confira a linha `fontes  …: carregadas nas N pranchas` em cada resultado.

## Nomes, classes e scripts do projeto

- **Prefixos de arquivo reservados**: `Main`, `M-` e `D-` são telas que existem em todos os idiomas do pacote e levam o seletor (o `check_links.py` cobra o seletor nelas); `Pitch-NN` e `Doc-NN` são os slides e as páginas; `N-` é aviso fora do app (notificação, tela de bloqueio, widget), que o `coherence_check.py` lê com a regra do aviso discreto. Uma prancha de um idioma só usa outro prefixo (tema escuro: `E-Escuro-…`, não `D-…`); se o nome reservado for inevitável, `data-single-language` na raiz.
- **Classe de tela leva o prefixo do canvas** (`sk-`, `pl-`, `dn-`). O CSS-base do kit usa nomes curtos (`.sub`, `.ph`, `.bar`, a raiz do tema); uma classe nova com o mesmo nome herda o estilo da peça do kit sem ninguém pedir, e o defeito só aparece na folha. Grave o CSS-base do kit num arquivo (`build/kit_base.css`) e rode `slop_check.py … --base-css build/kit_base.css`: o reuso sai como `classe-colide-com-o-kit`.
- **CSS novo entra no fim do bloco**, nunca por substituição de um trecho que "deve existir": a substituição que não acha o trecho não avisa.
- **Ids gerados são estáveis**: `hash()` do Python muda a cada execução e marca toda prancha como alterada; use `zlib.crc32` do conteúdo.
- **Script do projeto que importa um script da skill** acrescenta a pasta da skill no **fim** do caminho (`sys.path.append`), nunca na frente: a pasta tem moldes com nomes comuns (`i18n.py`) que sombreiam os módulos do projeto. Os scripts da skill já se põem no fim sozinhos.
- **Rode os scripts da skill, não cópias.** Uma cópia de um gate em `build/` envelhece em silêncio e volta a dar o ruído que a skill já corrigiu. Quando um gate da skill precisar de contorno, registre no diário com o trecho e proponha a correção na skill.
- **Altura da prancha**: até 8.000 px (limite do tipo Design; o `delivery_check.py` reprova acima). Página que passa disso vira **duas pranchas** (parte 1 e parte 2, lado a lado, com "continua em…" na nota); encolher em rodadas de corte tira conteúdo que o usuário pediu. O que sair mesmo assim vai para `state/left-out.json`.

## Progresso e publicação em lotes

Detalhe, modelo do `progress.md` e a retomada em `resuming-and-publishing.md`.

- A seção da etapa em `state/progress.md` é escrita **antes** de começar (o que entra, Feito, Falta, próximo passo exato) e atualizada a cada passo.
- Publique cada bloco logo que ficar pronto, na ordem: Design System → `canvas.json` + `Main` → Direções → Mobile (idioma-base) → outros idiomas → Desktop → Estados → doc → pitch → app e flows → Lançamento.
- Cada lote é montado por `python3 scripts/batch.py <canvas> <lote> [--n 15]`, que grava um `canvas.json` só com o que já subiu mais o lote (o canvas nunca aponta para prancha que ainda não está no ar) e imprime a lista de arquivos da publicação.
- Logo depois de cada publicação: `python3 scripts/batch.py <canvas> <lote> --mark <versão>` (grava `state/published.json`: canvas, lote, versão, arquivos, sha) e uma linha com a hora no changelog do projeto.
- Retomada depois de uma queda: `progress.md`, changelog, `batch.py --status` e `batch.py <canvas> --verify`; continue do primeiro bloco não publicado.
- Correção de uma prancha já publicada: `batch.py <canvas> --verify --copy <cópia anterior>` e `batch.py <canvas> <lote> --ids <prancha>`; patch com o caminho do registro, sem listar o canvas.

## Publicação no tipo Design

1. `Artifact action=quickstart intent=design design_systems=false` devolve o `type_url`.
2. Publish com `type_url`, `title` = "<Nome> · <descrição curta>", `auto_open: "after_first_write"`, sem arquivos. Leia as instruções do tipo: elas mandam no formato do `canvas.json`.
3. Publish com `url`, `root` = `<WS>/forja/<slug>` (a **pasta-mãe** de `project/`) e `files` = `{"project/canvas.json": "project/canvas.json", "project/Main.dc.html": "project/Main.dc.html", …}`.
4. `Artifact action=list scope=files url=<url>`: tudo sob `project/`, nada solto na raiz (se houver, remova com `null`). Num canvas grande, ou quando o tipo pede para não reler depois de publicar, a contagem de arquivos que a publicação devolve e o `state/published.json` valem como conferência.
5. Não verifique visualmente depois de publicar, a não ser que o usuário peça.

## Notas aprendidas

- **Publicação na raiz errada**: com `root` = `project/`, o `canvas.json` foi parar na raiz do artifact. Use a pasta-mãe e chaves `project/...`.
- **Stickies**: o tipo não aceita `fill: "yellow"`; omita `fill` (o padrão já é amarelo).
- **Falsos positivos do verify**: carrossel horizontal, conteúdo cortado dentro dos celulares do pitch, animação de entrada medida no meio, nomes próprios que são palavras comuns ("Zugang" = acesso).
- **Pitch incompleto** (reclamação real): os riscos mostravam 5 de 8, a matriz estava cheia de "?" e havia slides com o meio vazio. Portão obrigatório: olhar os 42 slides.
- **Overflow de pílula de status** no desktop: rótulos curtos, ícone em coluna própria e `text-overflow: ellipsis`.
- **Render de 42 slides** pode passar do limite de 2 min de um comando: rode em segundo plano ou divida por idioma.
- **Tradução por hash**: tabelas `tr_*.py` chaveadas pelo hash do texto PT; mudar o PT exige entrada EN+DE nova. Mantenha um `verify_i18n`/`check_links` que acuse chave faltando.
- **Doc em alemão** fica ~5–10% mais longo em páginas; normal.
- **Datas**: o próximo passo do pitch tem data real, posterior ao dia da entrega.
- **Contato**: nunca o e-mail de trabalho do usuário; no pitch, só o nome.
- **Ferramentas de artifact com outros nomes** (servidor `claude-artifacts`): `quickstart` + publish com `type_url` viram `create_from_type` (slug do tipo Design, uma vez, com o título). Publish com `root`/`files` vira `publish_files` em modo `patch`, um de cada vez, com o `base_version` do resultado anterior. `null` vira `remove`. Imagens vão por `upload_asset`.
- **Imagens soltas em `project/img/`** não aparecem no canvas. Suba como asset e use `/_blob/<id>` (§4.6). Já aconteceu num produto real.
- **Tabela estreita no mobile**: célula com `.num` (`white-space: nowrap`) numa coluna fixa invade a coluna vizinha ("A cada 15 dias" por cima do texto). Em tabelas de 390 px, dê `white-space: normal` nos rótulos e meça a altura de novo no alemão, porque a tela cresce.

