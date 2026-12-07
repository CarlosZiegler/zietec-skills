# A Forja fora do Claude: Codex, Antigravity (Gemini), Gemini CLI e outros (v3.2)

Vale quando o pré-voo marca `artifact_design=falta`: o agente não tem os tipos **Design** e **Design System** do Claude. O formato da skill é o mesmo em todos (uma pasta com `SKILL.md`, `references/` e `scripts/`), então o que muda não é a skill: é **onde o pacote aparece** e **com que ferramenta cada passo é feito**.

> **O que foi e o que não foi provado.** Tudo o que roda em Python aqui (gates, molde das opções, seletor, guia, `site.py`) foi testado. O que depende das ferramentas de cada agente foi escrito a partir da documentação pública de dezembro de 2026, sem rodar dentro do Codex nem do Antigravity. A primeira rodada em cada um registra no `state/forja-log.md` o que divergiu, e é com esse diário que este arquivo se corrige.

## 1. Instalar

A Forja mora num ramo (`forja-v3`), não no ramo padrão do repositório. Clone o ramo e aponte a pasta de skills do agente para ele:

```sh
git clone --depth 1 --branch forja-v3 https://github.com/CarlosZiegler/zietec-skills ~/zietec-skills
```

| Agente | Onde ele procura skills | Como chamar |
|---|---|---|
| **Codex** (CLI, app, extensão) | `.agents/skills/` do repositório (da pasta atual até a raiz) e a pasta de skills do usuário; segue link simbólico | `$forja` ou `/skills` |
| **Antigravity** (app, CLI, IDE; onde roda o Gemini 4 Neon) | `<workspace>/.agents/skills/` e `~/.gemini/config/skills/` | `/forja`, ou só mande a ideia |
| **Gemini CLI** | `.gemini/skills/` ou `.agents/skills/`; `gemini skills link <pasta>` | pelo pedido; `/skills` lista |
| outro (opencode, Cursor…) | a pasta de skills dele | leia o `SKILL.md` inteiro |

```sh
mkdir -p .agents/skills && ln -s ~/zietec-skills/skills/design/forja .agents/skills/forja
ln -s ~/zietec-skills/skills/product/right-word .agents/skills/right-word      # lentes das features
ln -s ~/zietec-skills/skills/design/ui-craft .agents/skills/ui-craft           # tokens e auditoria visual
```

Os caminhos mudam entre versões dos agentes: se a skill não aparecer na lista, confira a documentação do agente e diga ao usuário onde ela ficou.

## 2. O que troca

| No Claude | Fora do Claude |
|---|---|
| Publicar no canvas do Claude Design, em lotes | Gerar a pasta do site: `python3 scripts/site.py --ws . --title "<Produto>"` (seção 3) |
| Design System como artifact, instalado no canvas | As páginas do Design System que já fazem parte do canvas e o `project/ds/tokens.json`; o artifact à parte não existe |
| `batch.py` e `state/published.json` | `site.py` e `state/site.json`; a cada rodada o site é gerado de novo |
| Imagem como asset (`/_blob/<id>` depois do upload) | O arquivo fica em `build/img/`; nas pranchas use `/_blob/<md5 do arquivo>` e o mesmo id em `build/blob_files.json`. Os gates e o `site.py` leem dali |
| AskUserQuestion (a pergunta única, as 5 opções, o protótipo) | Uma pergunta em texto, com as opções numeradas e a recomendada primeiro. **Uma vez**, com tudo junto |
| SendUserFile (`out/options.html`, handoff, guia) | Diga o caminho do arquivo e, se o agente tem navegador ou painel, abra nele |
| SendUserMessage (overview, modo explicado) | Mensagem normal na conversa |
| Subagente para conferir afirmações e para a avaliação às cegas | O subagente do próprio agente, se houver (o Antigravity tem; no Codex, confira). Sem ele: uma sessão nova só com os prints e o pedido do `blind-evaluation.md`; se nem isso der, a entrega diz "avaliado por quem construiu" |
| Mobbin pelo Chrome do usuário | O navegador do agente, se o usuário estiver logado nele; senão Appllama, sites e lojas; ou pula, dito na entrega |
| Imagens pelo Codex CLI | **No Codex**: a geração de imagem do próprio Codex, direto. **No Antigravity e no Gemini**: o gerador de imagem que o agente tiver; sem um, `prompts.json` para o usuário rodar e SVG no padrão de `figures-and-images.md` |
| Memória e conversas antigas, no passo de fontes e história | Só o que está no workspace e o que o usuário apontar. Pergunte na pergunta única: "há pacotes ou conversas anteriores deste produto? mande os links ou os arquivos" |
| `CLAUDE.md` no handoff | O mesmo conteúdo também como `AGENTS.md` (Codex e os outros agentes que leem esse arquivo) e, para o Gemini CLI, `GEMINI.md` |

O que **não** troca: a ordem das etapas, a verdade única, os gates, o bloco de gosto, as peças das opções, a avaliação, o handoff e a regra de que 0 FAIL só vale se mediu algo.

## 3. O pacote como site

Construa as pranchas exatamente como no Claude (`<superfície>/project/*.dc.html` + `canvas.json`). Depois de cada lote com os gates em 0 FAIL:

```sh
python3 <forja>/scripts/site.py --ws . --title "<Produto>" --fonts build/fonts --blobs build/blob_files.json --check
```

Sai `site/`:
- `index.html`: o índice do pacote;
- um `<canvas>.html` por superfície, com todas as pranchas rodando a lógica delas, a lateral por página (Mobile, Desktop, Estados, Flows, Doc, Pitch), busca, voltar e avançar;
- `options.html` (a mesa das 5 opções), `handoff/` e `guide.html`.

`--check` falha com link quebrado ou erro de lógica ao abrir uma tela. O `state/site.json` diz o que foi gerado; a entrega aponta para `site/index.html`.

O que se perde sem o canvas: comentar numa prancha, editar à mão e o Export PDF por página (o documento e o pitch se exportam imprimindo a página do visualizador ou com o `screenshots.py`).

## 4. Dar um link

Publicar é decisão do usuário: pergunte antes, diga para onde vai e quem vai poder abrir.

- **Codex**: o Sites publica uma pasta ou um projeto e devolve um link, com a escolha de quem pode visitar. Peça: "publique a pasta `site/` com o Sites, só para quem eu convidar". O Sites pode ter cota de uso: confira antes de publicar a cada rodada.
- **Antigravity**: abra `site/index.html` no navegador embutido para o usuário revisar. Os artifacts do Antigravity (plano, walkthrough, gravação do navegador) são material de revisão do trabalho, não uma página hospedada: use o walkthrough para mostrar o que foi feito e aponte para a pasta.
- **Qualquer um**: uma hospedagem estática que o usuário já usa (Vercel, Firebase Hosting, Netlify, GitHub Pages): `site/` sobe como está.

Nada de dado pessoal real nas pranchas (regra da skill), o que vale em dobro para um link público.

## 5. Pré-voo fora do Claude

```sh
python3 <forja>/scripts/preflight.py --out state/preflight.json --agent artifact_design=alternativa:site agente=<codex|antigravity|gemini-cli|outro> subagentes=<ok|falta> navegador=<ok|falta> imagens=<ok|falta>
```

Na pergunta única, diga em uma linha: "aqui o pacote sai como site (pasta HTML), não como canvas do Claude Design".

## 6. Um agente constrói, outro confere

A Forja ganha quando a avaliação às cegas é de **outro modelo**. Quem tem mais de um agente pode construir num e avaliar no outro: o segundo recebe só `out/evaluation-<canvas>/` (os prints por fluxo e o `TASK.md`) e devolve o `EVALUATION.md`. O mesmo vale para a checagem das afirmações da pesquisa.
