# Antes de começar: ferramentas e escopo (Forja v2.15.3)

> **Antes do pré-voo das ferramentas vem o passo 0** (v2.16): fontes e história do produto, em `sources-and-legacy.md`. Produto com história só começa a ser construído depois que o usuário confirma a lista de fontes. E a rota do Codex na nuvem (`codex_nuvem` no `preflight.py`) vem antes de trocar para o ChatGPT no Chrome.

Detalhe da seção 0.0 do `SKILL.md`. Roda **antes** da pesquisa e de qualquer artifact, em toda sessão nova, mesmo quando a ideia chega com contexto de sobra. Dois motivos:

- a Forja é usada por outras pessoas (amigos do Carlos), que podem não ter Mobbin, Codex ou o app do Claude no computador. Descobrir isso no meio do build custa uma rodada inteira;
- escopo errado (só web quando era app, ou só as 9 telas quando era o app inteiro) é o erro mais caro de refazer.

## 1. Checar o que existe e se está LOGADO

**Instalado não é pronto.** No Heimo, o Codex estava instalado, mas sem login; isso só apareceu no fim do build, com um código de 15 minutos pedido quando o pacote já estava pronto, e as figuras saíram em CSS. Cada serviço só vale `ok` quando está **logado e respondendo**:
- **Codex**: `codex login status` diz que está logado (na máquina do build ou no computador do usuário via `device_bash`);
- **Mobbin**: a busca de flows abre com resultados, não a tela de login nem o paywall;
- **Chrome do usuário**: a extensão responde (`tabs_context`), não só aparece na lista de ferramentas;
- **Appllama**: uma chamada simples do MCP responde.

Duas partes. A máquina do build, por script:

```sh
python3 <forja>/scripts/preflight.py --out <WS>/state/preflight.json
```

E o que só o agente vê, olhando as próprias ferramentas (sem perguntar nada ainda):

| Chave | Como checar | Se faltar, afeta | Alternativa |
|---|---|---|---|
| `artifact_design` | `list_types` mostra os tipos **Design** e **Design System** | onde o pacote aparece | **modo fora do Claude** (`outside-claude.md`): o pacote sai como site estático (`scripts/site.py`), dito na pergunta única; grave `artifact_design=alternativa:site` e `agente=<codex|antigravity|…>` |
| `subagentes` | a ferramenta Agent está na lista | construção em paralelo e o avaliador às cegas | construir no fio principal, em lotes; o avaliador vira "feito por quem construiu" e isso vai na entrega |
| `chrome` | ferramentas `mcp__claude-in-chrome__*` carregadas ou adiadas | Mobbin (pesquisa de flows e de telas) | o navegador do app (`Claude_Browser`), se o usuário estiver logado no Mobbin nele |
| `mobbin` | abrir `https://mobbin.com/search/apps/ios?content_type=flows` numa aba nova e ler a página: aparece a busca de flows, não a tela de login nem o paywall | estrutura dos flows (`flows.md` §1b) e as referências das 5 opções | Appllama (MCP), telas públicas dos concorrentes (sites, App Store, vídeos de review), ou os padrões do `base-style.md` §6 |
| `appllama` | ferramentas do MCP do Appllama na lista | estados que o Mobbin mostra pouco | os padrões do `ui-patterns.md` |
| `computador` | ferramentas `mcp__remote-devices__*` e um `device_bash` que responde (`uname -s`) | imagens com o Codex do usuário, guardar o build numa pasta dele | rota da nuvem do `codex-images.md` |
| `codex` | `device_bash`: `which codex && codex login status`; ou `codex_local` do script. **Sem login = falta** | imagens geradas (4.6), que são o padrão das figuras grandes | login agora (seção 1b); ChatGPT no Chrome do usuário (`codex-images.md` §2); outro gerador com OK dele; ou SVG refinado + `prompts.json` |
| `repo_skill` | `git ls-remote` do repositório da skill (o script checa) | referências e scripts atualizados | a cópia local da skill |
| `extract_taste` | a skill `extract-taste` (ibelick/skills) está na lista de skills; o script diz em `extract_taste_site` se a máquina tem Node 18+ e Chromium para o modo site | medir os concorrentes com número (4.2) | pedir o ok para instalar (`npx skills add ibelick/skills --skill extract-taste`); sem ela, prints lidos como imagem e CSS público, com `≈` |
| `ffmpeg_x264` (o script checa) | `ffmpeg -encoders` lista `libx264` | o filme do produto e o teaser em vídeo, **só se o usuário pedir o vídeo** | storyboard `L-07` + `teaser.json`; o vídeo sai depois |
| `terceiros` (aviso; o script checa) | um `git ls-remote` por origem de `references/third-party.json` | nada no pacote: diz a quem mantém a skill que uma origem andou | seguir com o que está na skill |

### 1b. Login no começo, nunca no fim

Se um serviço está instalado mas sem login, **o login acontece no pré-voo, com o usuário presente**:
- **Codex na nuvem**: rode `codex login --device-auth` já no pré-voo e mande o link e o código **junto da pergunta única** (SendUserMessage antes do AskUserQuestion), dizendo que o código vale 15 minutos. Siga com a pesquisa enquanto ele entra; antes da primeira imagem, confira `codex login status`. Se o código vencer sem login, gere um novo **uma vez**, com o usuário presente; senão, siga a alternativa e diga isso no overview.
- **Mobbin ou Chrome**: peça para ele abrir e entrar agora ("abra o Mobbin no Chrome e entre; me avise"), e cheque de novo quando ele avisar.
- **Gere as imagens cedo**: logo depois da opção de design escolhida, não no fim. A janela do login e a presença do usuário estão no começo da sessão.

Grave o que viu no mesmo arquivo:

```sh
python3 <forja>/scripts/preflight.py --out <WS>/state/preflight.json --agent artifact_design=ok subagentes=ok mobbin=falta codex=ok
```

Valores: `ok` (logado e respondendo), `sem-login`, `falta`, `pulado` (o usuário pediu para pular) ou `alternativa:<qual>`. O `images_check.py` trata só `ok` como Codex disponível.

**`aviso` nunca vira pergunta.** A linha `terceiros` informa quem mantém a skill (as origens de fora andaram desde a última conferência). Quem usa a Forja num produto não pode fazer nada com isso e não é perguntado: no máximo uma linha no overview, se a pessoa mantém a skill. `--no-third-party` pula a checagem. `extract_taste` e `ffmpeg_x264` só entram na pergunta única quando mudam o resultado: a primeira quando há concorrente com site para medir, a segunda quando o usuário já pediu o vídeo.

Não abra nem baixe nada que o usuário não pediu para checar uma ferramenta. Abrir a busca do Mobbin numa aba nova é leitura e basta. Não tente logar por ele nem digitar senha.

## 2. Uma pergunta só, com tudo junto

Junte num **único** AskUserQuestion (até 4 perguntas, a recomendada primeiro em cada uma):

1. **Superfícies**, sempre que o pedido não disser:
   - **App completo: mobile + web** (padrão recomendado): app de 390 px, painel/site de 1440 px e todos os flows;
   - **Só web**: site e painel responsivos (desenhados em 1440 e em 390, mas como web, não app nativo; stack TanStack Start);
   - **Só app mobile**: app de 390 px (Expo), com a landing web mínima para o pitch;
   - outra combinação, nas palavras dele.
   "Todo o app" é o padrão: o pacote cobre **todas** as telas e flows do v1 (`flows.md`), não só as 9 telas-amostra. Só reduza se ele pedir.
2. **Papéis e superfícies extras**, quando o produto tem mais de um lado (cliente, equipe, admin, parceiro) e a ideia não diz quais entram.
3. **Ferramentas que faltam**, uma pergunta por ferramenta que muda o resultado (no máximo duas; se faltarem mais, junte numa só com múltipla escolha):
   - "O Mobbin não abriu logado no seu Chrome. Como seguimos?" → **Eu entro agora e te aviso** · **Usar outra fonte** (diga qual: Appllama, sites dos concorrentes) · **Pular a pesquisa de flows**;
   - "O Codex não está acessível daqui." → **Eu conecto o computador/pasta agora** (recomendado: as figuras grandes do pacote são imagens geradas) · **Gerar pelo ChatGPT no meu Chrome** · **Pular: figuras em SVG refinado e os prompts prontos**.
4. Qualquer outro ponto que muda o que se constrói (mercado, idioma-base, público do pitch), se o texto não disser.

O que o pedido já respondeu não vira pergunta. Ferramenta `ok` não aparece na pergunta.

**Ninguém para responder** (agendado, lote, o usuário saiu): siga com o padrão (app completo mobile + web) e com a alternativa de cada ferramenta que falta. Diga isso no topo do overview e na entrega.

**Depois da resposta**: atualize `state/preflight.json` (`--agent mobbin=pulado …`), registre o escopo no `design_brief.py` (Decisões) e não pergunte de novo nesta sessão. Se o usuário der acesso no meio ("entrei no Mobbin"), cheque de novo só aquela ferramenta.

## 3. O que o escopo muda

| Escopo | Telas-amostra (§5) | App completo e flows (`flows.md`) | Pitch e doc | Stack no ARD |
|---|---|---|---|---|
| App completo mobile + web | 9 mobile + 9 desktop | app 390 + painel/site 1440, todos os flows | celulares e telas do painel | Expo + TanStack Start, mesmo backend |
| Só web | 9 em 1440 + as mesmas 9 em 390 (web responsiva, sem tab bar de app nativo) | site/painel em 1440 com as telas-chave em 390 | telas do navegador | TanStack Start |
| Só app mobile | 9 mobile + landing web | app 390 inteiro | celulares | Expo + Expo UI |

O inventário (`flows.md` §1) e o checklist de cobertura seguem o escopo escolhido; superfície fora do escopo é "não se aplica, por escolha do usuário" no inventário, nunca esquecimento.

## 4. Na entrega

Uma linha por ferramenta que faltou ou foi pulada, com o que isso tirou do pacote. Exemplo: "Mobbin pulado: os flows seguem os padrões da base, sem comparação com apps reais."
