# Fluxos completos e a ficha do desenvolvedor

O alvo do Gabarito: **um agente de código implementa o produto sem perguntar nada**. Para isso cada flow é desenhado passo a passo, com todos os ramos, e cada passo leva uma ficha que responde o que o desenvolvedor perguntaria.

Este arquivo estende `flows.md` (inventário, pesquisa no Mobbin, layout da página de flow, tamanho do canvas), que continua valendo. O que muda: o flow mora na spec, o passo tem ficha, e a profundidade não pode cair sem aprovação.

Por quê: no Salles, a rodada "v1" tinha 25 páginas de flow com 335 passos. Na V5 os fluxos viraram 61 diagramas e os passos entraram na paridade como "equivalente". O detalhe que o agente precisa foi o primeiro a sumir.

## 1. O flow na spec

`spec/flows/FL-01.json`:

```json
{"id": "FL-01", "nome": "Abrir um pedido e baixar o comprovante", "papel": "atendente",
 "gatilho": "abre o app no começo do turno", "resultado": "comprovante em PDF salvo no aparelho", "inicio": "P1",
 "passos": [
  {"id": "P3", "linha": "principal", "tela": "1.3", "estado": "em andamento", "titulo": "Baixando",
   "arquivo": "FL01-P3", "proximos": ["P4", "R1"], "ficha": { … }},
  {"id": "R1", "linha": "ramo", "tela": "1.3", "estado": "falhou", "titulo": "Download falhou",
   "arquivo": "FL01-R1", "proximos": ["P3", "P2"], "ficha": { … }}
 ]}
```

- `linha`: `principal` (caminho feliz), `ramo` (erro, vazio, offline, limite, permissão negada, confiança baixa da IA) ou `alternativo` (outra entrada, desfazer, editar depois, outro papel).
- `proximos`: para onde se vai a partir daqui. Passo final leva `"terminal": true`.
- `arquivo`: a prancha do passo. A prancha tem **link de protótipo** (`<a href="FL01-P4.dc.html">`) no elemento tocado para cada próximo. Transição que não é link (um sheet que abre por estado, teclado do sistema) leva `"sem_link": "<motivo>"` e fica "não verificada" na prova. Quando só uma das saídas não é um toque (uma falha de rede, por exemplo), use `"sem_link": {"R1": "<motivo>"}`: as outras saídas do passo continuam sendo percorridas.
- Sheet, teclado, permissão do sistema e toast são passos próprios, não notas.
- Todo flow tem pelo menos um ramo. Flow só com caminho feliz gera aviso no `spec_check`.

**Regras de grafo** (o `spec_check` confere): todo passo é alcançável a partir do início; nenhum passo não terminal fica sem próximo; de todo passo se chega a um fim; todo erro tem saída (o que fazer e quem faz).

## 2. A ficha: 12 campos por passo

Cada campo aceita três formas:

- texto, curto e específico;
- `{"na": "<motivo>"}` quando não se aplica (o motivo é obrigatório);
- `{"padrao": "<id>", "difere": "<o que este passo tem de diferente>"}` quando o assunto já está escrito em `padroes-transversais.md` (ou em `spec/padroes/`).

Campo em branco reprova no `ready_check`. "Não se aplica" pensado vale mais que um parágrafo genérico.

| Campo | O que responde | Exemplo |
|---|---|---|
| `acao` | O que a pessoa faz e o que passa a ser verdade | "Toca em Baixar comprovante → começa o download." |
| `dados` | O que lê e grava, de onde, cache, atualização otimista ou não | "GET /pedidos/:id; usa o item da lista enquanto carrega." |
| `estados` | Carregando (skeleton e **qual amostra**), vazio, erro, offline, lento depois de 2 s, falha parcial | "Skeleton com amostra de 1 pedido com 4 itens; lento mostra 'Ainda baixando'." |
| `limites` | Tamanho e formato de arquivo, quantidade, plano, tentativas, tempo máximo, paginação | "PDF de até 2 MB; 30 s; 3 tentativas automáticas." |
| `arquivos` | Upload e download: progresso, cancelar, retomar, falha no meio, duplicado, onde salva, permissão do sistema | `{"padrao": "arquivos", "difere": "nome: comprovante-<nº>.pdf"}` |
| `erros` | Regra de validação e mensagem; sessão expirada, sem permissão, conflito, limite de chamadas | "404: 'Este pedido não existe mais' + Voltar." |
| `concorrencia` | Toque duplo, repetição segura, "já feito por outra pessoa", mudou enquanto via | "Segundo toque enquanto baixa não inicia outro download." |
| `performance` | Orçamento da tela, lista virtualizada, imagem com tamanho declarado, o que pré-carregar | "Abre em até 300 ms com o dado da lista." |
| `acessibilidade` | Para onde vai o foco ao abrir e fechar, rótulos, o que o leitor de tela anuncia | "Progresso anunciado a cada 25%." |
| `evento` | Nome e propriedades do evento de analytics | "comprovante_download_concluido {pedido_id, bytes, ms}" |
| `privacidade` | Dado sensível, consentimento, o que entra no log | "O PDF tem nome e telefone: não vai para log." |
| `aceite` | Lista dos critérios que este passo prova | `["AC-02"]` |

Regras de escrita da ficha:

- **Valores, não intenções.** "Timeout de 30 s", não "tratar timeout". "Até 2 MB", não "limitar o tamanho".
- **Mensagem de erro literal**, no idioma-base, e a saída que ela oferece.
- **Falha se escreve como falha** ("Não foi possível baixar"), nunca como pausa.
- O que você não sabe vira **pergunta** em `perguntas.json`, não um valor inventado. Número inventado na ficha é pior que campo aberto: o agente implementa.
- Passo de ramo descreve em `erros` como se sai dele.

## 3. A página do flow no canvas

Como em `flows.md` §3 (linhas principal, ramos e alternativos; uma tela inteira por passo; alvo marcado com anel e selo), com duas mudanças:

- O título do board segue a numeração estável: `FL-01·P3 · 1.3 Comprovante · em andamento`.
- O sticky embaixo de cada tela é **gerado da ficha**: ação → resultado; dados; estados; limites; erros. Os outros campos ficam no pacote do agente, para a nota não virar parede de texto. Frases curtas.
- No topo da página, a prancha **"Como ler esta página"** (craft): o que a página é, a ordem de leitura, as decisões com o porquê, e as perguntas abertas do flow.

Nada de diagrama no lugar dos passos. O diagrama (Mapa de flows) é o índice; os passos são o conteúdo.

## 4. O pacote do agente

Gerado da spec em `handoff/`, enviado com SendUserFile e gravado no repositório do produto:

| Arquivo | Conteúdo |
|---|---|
| `AGENTS.md` (ou `CLAUDE.md`) | Stack, comandos, regras de execução, ordem de leitura, como verificar o próprio trabalho |
| `flows/FL-xx.md` | Um por flow: gatilho, resultado, passos em ordem com a ficha inteira, ramos, link de cada prancha |
| `spec/` | A spec, igual |
| `DESIGN.md`, `tokens.json` | Brief, tokens, componentes e matriz de estados |
| `padroes/` | Os padrões transversais citados pelas fichas |
| `TAREFAS.md` | Tarefas em ordem, com dependência, referências (feature, flow, telas) e "pronto quando" testável |
| `tests/aceite/` | Um cenário por critério de aceite, em Dado / Quando / Então, com o id |
| `verify-<app>/` | A skill de verificação do produto (ver `prova.md` §7) |

`TAREFAS.md` segue a ordem dos flows: fundação (tokens, kit, navegação, sessão), depois flow por flow. Cada tarefa é pronta quando os cenários de aceite dos passos dela passam no app de verdade.

## 5. Gate: pronto para o agente

```sh
python3 scripts/ready_check.py <produto>/spec --json state/ready.json
```

Reprova: ficha com campo em branco; padrão citado que não existe; marcador de pendência (`[A DEFINIR]`, `TODO`, `???`) em feature must ou nos flows dela; pergunta aberta; bloqueio sem dono; tela que carrega dados sem a ficha dizer como.

Só com `pronto para o agente: SIM` a entrega usa essa frase. Com `NÃO`, a entrega diz quantas fichas faltam e lista as perguntas, e o pacote sai marcado como rascunho.

## 6. Feature nova num pacote existente

É uma mudança (`mudancas-e-edicoes.md`): a feature entra na spec com origem e aceite, o flow ganha arquivo próprio em `spec/flows/`, a página do flow nasce com o nome terminando em "(aprovar)", e as telas existentes que mudam aparecem no flow com "· muda". Depois do ok, a mudança é arquivada e o "(aprovar)" sai do nome.
