# Retomada depois de queda e publicação em lotes (v2.17)

Um build de pacote leva horas e a sessão cai: o servidor reinicia, a conta bate no limite, o contexto enche. Não dá para evitar; dá para fazer a queda custar minutos. Com o estado em disco, retoma-se sem refazer nada; depois de muito tempo sem escrever uma linha, nem quem coordena sabe dizer o que já está no ar. A regra é uma só: **o disco diz, a qualquer momento, o que está feito, o que está publicado e o que falta**, sem depender da memória da conversa.

## 1. Os quatro registros

| Registro | Quando escrever | O que tem |
|---|---|---|
| `state/progresso.md` | **antes** de começar cada etapa, e ao fechar cada passo dela | uma seção por etapa: o que entra, **Feito** (em disco), **Falta**, o próximo passo exato, como retomar |
| changelog do projeto (`CHANGELOG.md` na raiz do workspace) | logo depois de cada publicação e a cada passo que levou mais de alguns minutos | uma linha com a hora: o que foi feito, canvas, versão publicada, gates que passaram |
| `state/publicado.json` | pelo `lote.py --marcar`, na mesma hora em que a publicação volta | por canvas: versão no ar e o sha de cada arquivo; por lote: canvas, lote, versão, hora, arquivos, sha |
| `state/forja-log.md` | quando um passo desvia do esperado | o diário do processo (seção 0.0 do `SKILL.md`) |

A seção da etapa no `progresso.md` nasce **vazia de "Feito"**. É ela que diz a quem retoma que a etapa começou e o que ela pretendia:

```markdown
## Etapa 3 · Painel (canvas novo) · começou 12/03 14:02
Entra: 30 telas do plano, 2 idiomas nas telas-chave, 4 fluxos.
### Feito (em disco)
- [x] kit e imagens (build/painel_kit.py, build/imagens/)
- [x] lote 1: fila e ficha · publicado v<versão devolvida>
### Falta
- [ ] lotes 2 a 4 (relatórios, ajustes, estados)
- [ ] gates completos e coerência com os outros canvases
### Próximo passo exato
python3 scripts/lote.py painel l2 --n 15
### Como retomar
Ler esta seção e `python3 scripts/lote.py --estado`. Nada do lote 1 precisa ser refeito.
```

## 2. Publicar em lotes com o `lote.py`

```sh
python3 scripts/lote.py app l1 --n 15              # monta: imprime a lista `files` e grava tmp/pub/app-l1/
#   … publique com a ferramenta de artifacts, em patch, com a base_version que o lote diz …
python3 scripts/lote.py app l1 --marcar <versão>   # grava state/publicado.json e diz a linha do changelog
```

- **Lotes pequenos.** 15 pranchas por lote é o padrão; até cerca de 45 quando a ferramenta aceita. A lista de arquivos é digitada na chamada: lote grande erra no meio e não se sabe o que subiu.
- **O `canvas.json` nunca aponta para prancha que ainda não subiu.** O `canvas.json` que o build gera lista o canvas inteiro; publicá-lo com o primeiro lote deixa dezenas de pranchas quebradas no ar. O script grava um `canvas.json` do lote só com as pranchas já publicadas mais as do lote, com as notas e as páginas delas.
- **Marque na hora.** `--marcar` roda antes de montar o próximo lote, não depois dos três. Uma queda entre a publicação e o registro é a única que obriga a conferir o artifact.
- **Lotes de construção sobem só o que é novo** (`--so-novos`). Cada lote novo muda os links das pranchas antigas; republicar tudo a cada lote passa de cem arquivos por chamada. As já publicadas que mudaram sobem juntas, num lote só, no fim da etapa.
- **Comandos longos, separados.** Um comando de dez minutos que junta quatro gates perde tudo se cair no nono. Um gate por comando, saída em arquivo (`> tmp/<gate>.log`), e a linha no changelog quando termina.
- **Nome do lote** diz o que ele é (`l3`, `fix-ficha`, `regra-prazo`). `--motivo` guarda o porquê de uma correção.

## 3. Retomar

Nesta ordem, sem pressa de reconstruir:

1. `state/progresso.md`, a seção da etapa em curso; depois as últimas linhas do changelog do projeto.
2. `python3 scripts/lote.py --estado`: por canvas, a versão no ar, quantas pranchas, e o que há no disco que não subiu.
3. `python3 scripts/lote.py <canvas> --conferir`: o disco é igual ao publicado? O que mudou?
4. Só se o registro e o disco discordarem (queda entre publicar e marcar): leia a versão do artifact (`get_artifact`, que devolve só a versão e o título) e compare com a do `publicado.json`. **Não liste os arquivos do canvas** para isso.
5. Logs dos gates que estavam rodando (`tmp/*.log`): o que terminou vale; o que não terminou roda de novo, sozinho.
6. Escreva uma linha de retomada no changelog ("retomada às 9:20 pelo progresso.md; nada refeito") e siga do "Próximo passo exato".

Nunca recomece do zero com arquivos no disco, e nunca conclua "nada foi publicado" porque a conversa não lembra: o `publicado.json` responde.

## 4. Corrigir uma prancha num canvas já publicado

1. Copie `project/` antes (`cp -r app/project tmp/antes-app`).
2. Corrija na fonte (verdade única, kit, gerador) e **reconstrua só a prancha** (o build aceita uma lista de pranchas).
3. `python3 scripts/lote.py app --conferir --copia tmp/antes-app`: a diferença tem de ser a prancha que você mexeu, e só ela (é a resposta de um `diff -rq`). Se apareceram outras, o build não é estável: ids gerados com `hash()` mudam a cada execução (use `zlib.crc32`), e uma peça compartilhada mudou mais telas do que parecia.
4. `python3 scripts/lote.py app fix-<o quê> --ids M-Checkout --motivo "…"`: o lote traz a prancha com o caminho do registro (`project/M-Checkout.dc.html`); o `canvas.json` só entra se mudou.
5. Publique em patch, com a `base_version` do registro, e `--marcar`.

Não se chama `list_files` num canvas grande para trocar um arquivo: a lista inteira entra no contexto e o caminho é sempre `project/<arquivo>`. Variantes da mesma tela (tema escuro, outro idioma) são pranchas à parte: a correção de uma não corrige as outras, e o `--conferir` de todo canvas ao fim de cada etapa mostra a que ficou para trás.

## 5. Fim de cada etapa

- `lote.py <canvas> --conferir` em **todos** os canvases, não só no da etapa (uma regra de coerência nova costuma mexer em canvas já publicado).
- Seção da etapa fechada no `progresso.md`: versões no ar, gates com as contagens, o que ficou em aberto e para quem.
- O que saiu do pacote de propósito (seção cortada, tela adiada) em `state/ficou-de-fora.json`, com o motivo e a origem; o que o usuário aprovou continua em `state/guardados.json`.
