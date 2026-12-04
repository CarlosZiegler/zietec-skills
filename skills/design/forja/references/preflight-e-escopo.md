# Antes de começar: ferramentas e escopo (Forja v2.15.3)

Detalhe da seção 0.0 do `SKILL.md`. Roda **antes** da pesquisa e de qualquer artifact, em toda sessão nova, mesmo quando a ideia chega com contexto de sobra. Dois motivos:

- a Forja é usada por outras pessoas (amigos do Carlos), que podem não ter Mobbin, Codex ou o app do Claude no computador. Descobrir isso no meio do build custa uma rodada inteira;
- escopo errado (só web quando era app, ou só as 9 telas quando era o app inteiro) é o erro mais caro de refazer.

## 1. Checar o que existe

Duas partes. A máquina do build, por script:

```sh
python3 <forja>/scripts/preflight.py --out <WS>/state/preflight.json
```

E o que só o agente vê, olhando as próprias ferramentas (sem perguntar nada ainda):

| Chave | Como checar | Se faltar, afeta | Alternativa |
|---|---|---|---|
| `artifact_design` (essencial) | `list_types` mostra os tipos **Design** e **Design System** | todo o pacote | parar e dizer: sem ele a Forja não publica (no máximo arquivos HTML locais, se o usuário aceitar) |
| `subagentes` | a ferramenta Agent está na lista | construção em paralelo e o avaliador às cegas | construir no fio principal, em lotes; o avaliador vira "feito por quem construiu" e isso vai na entrega |
| `chrome` | ferramentas `mcp__claude-in-chrome__*` carregadas ou adiadas | Mobbin (pesquisa de flows e de telas) | o navegador do app (`Claude_Browser`), se o usuário estiver logado no Mobbin nele |
| `mobbin` | abrir `https://mobbin.com/search/apps/ios?content_type=flows` numa aba nova e ler a página: aparece a busca de flows, não a tela de login nem o paywall | estrutura dos flows (`flows.md` §1b) e as referências das 5 opções | Appllama (MCP), telas públicas dos concorrentes (sites, App Store, vídeos de review), ou os padrões do `estilo-base.md` §6 |
| `appllama` | ferramentas do MCP do Appllama na lista | estados que o Mobbin mostra pouco | os padrões do `padroes-ui.md` |
| `computador` | ferramentas `mcp__remote-devices__*` e um `device_bash` que responde (`uname -s`) | imagens com o Codex do usuário, guardar o build numa pasta dele | rota da nuvem do `imagens-codex.md` |
| `codex` | `device_bash`: `which codex && codex login status`; ou `codex_local` do script | imagens geradas (4.6) | ChatGPT no Chrome do usuário (`imagens-codex.md` §2), outro gerador com OK dele, ou espaço reservado + `prompts.json` |
| `repo_skill` | `git ls-remote` do repositório da skill (o script checa) | referências e scripts atualizados | a cópia local da skill |

Grave o que viu no mesmo arquivo:

```sh
python3 <forja>/scripts/preflight.py --out <WS>/state/preflight.json --agente artifact_design=ok subagentes=ok mobbin=falta codex=ok
```

Valores: `ok`, `falta`, `pulado` (o usuário pediu para pular) ou `alternativa:<qual>`.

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
   - "O Codex não está acessível daqui." → **Eu conecto o computador/pasta agora** · **Gerar pelo ChatGPT no meu Chrome** · **Pular: espaço reservado com os prompts prontos**.
4. Qualquer outro ponto que muda o que se constrói (mercado, idioma-base, público do pitch), se o texto não disser.

O que o pedido já respondeu não vira pergunta. Ferramenta `ok` não aparece na pergunta.

**Ninguém para responder** (agendado, lote, o usuário saiu): siga com o padrão (app completo mobile + web) e com a alternativa de cada ferramenta que falta. Diga isso no topo do overview e na entrega.

**Depois da resposta**: atualize `state/preflight.json` (`--agente mobbin=pulado …`), registre o escopo no `design_brief.py` (Decisões) e não pergunte de novo nesta sessão. Se o usuário der acesso no meio ("entrei no Mobbin"), cheque de novo só aquela ferramenta.

## 3. O que o escopo muda

| Escopo | Telas-amostra (§5) | App completo e flows (`flows.md`) | Pitch e doc | Stack no ARD |
|---|---|---|---|---|
| App completo mobile + web | 9 mobile + 9 desktop | app 390 + painel/site 1440, todos os flows | celulares e telas do painel | Expo + TanStack Start, mesmo backend |
| Só web | 9 em 1440 + as mesmas 9 em 390 (web responsiva, sem tab bar de app nativo) | site/painel em 1440 com as telas-chave em 390 | telas do navegador | TanStack Start |
| Só app mobile | 9 mobile + landing web | app 390 inteiro | celulares | Expo + Expo UI |

O inventário (`flows.md` §1) e o checklist de cobertura seguem o escopo escolhido; superfície fora do escopo é "não se aplica, por escolha do usuário" no inventário, nunca esquecimento.

## 4. Na entrega

Uma linha por ferramenta que faltou ou foi pulada, com o que isso tirou do pacote. Exemplo: "Mobbin pulado: os flows seguem os padrões da base, sem comparação com apps reais."
