# Gabarito: changelog

## 3.0.0-alpha.2 (2026-12-02)

Vem do primeiro uso real, a rodada R2 do Salles Club CRM.

- `flow_replay.py` e `spec_check.py`: `sem_link` aceita `{"R1": "<motivo>"}`, para marcar só a saída que não é um toque (falha de rede, por exemplo). As outras saídas do passo continuam sendo percorridas. Antes, um `sem_link` deixava o passo inteiro sem verificação.
- Repositório padrão dos produtos passa a ser `zietec/gabarito-produtos` (privado).

## 3.0.0-alpha.1 (2026-12-02)

O Gabarito nasce como evolução da Forja 2.15.2: a pasta inteira da Forja foi copiada (SKILL.md, 14 referências, 18 scripts) e as mudanças abaixo entraram por cima. Nada da Forja foi removido. A Forja continua em `skills/design/forja` para comparar.

Origem: a auditoria do Salles Club em 02/12. Em 10 dias foram 5 rodadas, 21 canvases, 2.783 pranchas, 4 design systems e pelo menos 35 artifacts soltos. Os flows passo a passo (25 páginas, 335 passos) viraram 61 diagramas, e a paridade passou com 592 pranchas marcadas "equivalente". Plano completo: https://claude.ai/artifact/PCmGfinpM4tnbbnK2fEy2V

**Regras novas (seção "Antes de tudo" do SKILL.md)**

- Uma fonte por produto: a spec (`references/spec.md`).
- Mudança no lugar, com orçamento de conteúdo aprovado antes de construir; versão nova deixa de ser padrão; edição congelada por cópia (`references/mudancas-e-edicoes.md`).
- Fluxos completos com ficha do desenvolvedor de 12 campos por passo e pacote do agente (`references/fluxos-e-ficha.md`).
- Dez padrões transversais escritos uma vez: arquivos, listas longas, formulários, pagamento, busca, sessão, offline, notificações, tempo real, IA; mais skeleton e orçamentos de performance (`references/padroes-transversais.md`).
- Prova por feature: réplica do flow, avaliador às cegas, diferença visual, evidência, ponte para o código (`references/prova.md`). O harness da Têmpera entra aqui.
- Hub por produto, gerado do manifesto, com pasta e gate (`references/hub.md`).
- UI SDK nos artifacts em HTML e no código web; Skullet para skeleton no web (`references/ui-sdk-e-skullet.md`).
- Build no repositório dos produtos; toda sessão começa por retomar; modo degradado declarado.

**Scripts novos** (todos testados no exemplo `examples/mini`, no caso certo e num caso quebrado de propósito)

| Script | O que faz |
|---|---|
| `doctor.py` | Versão da skill, ambiente e presença do build; primeiro comando de todo run |
| `gab_spec.py` | Leitor da spec, catálogo de estados, campos da ficha, contagens |
| `spec_check.py` | Ids, cobertura feature → história → aceite → flow → tela, catálogo de estados, grafo dos flows, arquivos e links de protótipo |
| `ready_check.py` | Fichas completas, sem pendência em feature must, sem pergunta aberta: "pronto para o agente" |
| `budget.py` | Orçamento de conteúdo antes → depois; remoção por id só com aprovação; pranchas por página do canvas |
| `flow_replay.py` | Percorre cada flow no protótipo, print por passo, toca nos links, grava `state/provas.json` |
| `drift_check.py` | Fonte e raio fora da escala, sombras demais, valor avulso, cor fora dos tokens |
| `hub.py` | Gera o Hub (com UI SDK quando recebe `--ui-sdk`) |
| `hub_check.py` | Manifesto contra a lista de artifacts: link espalhado e link morto |
| `fetch_ui_sdk.py` | Resolve e fixa a versão do UI SDK, baixa `web.css` e `components.md` |
| `check_claims.py` | Da Têmpera: valores do conteúdo contra o registro de fontes |

**Referências da Forja ajustadas**: `versoes-e-paridade.md` (seções 1 a 3 e 10 substituídas), `atualizar-produto.md` (build vem do repositório; nada de reconstruir a partir do publicado), `flows.md` e `fluxo-de-trabalho.md` (apontam para as novas).

**Skills de origem conferidas em 02/12**

- craft 0.8.0 (23/11): só adaptadores de Penpot. Trazido agora: numeração estável das pranchas, prancha "Como ler esta página", comparação em três vias do craft-sync.
- Impeccable (skill v4.13.0, 288 commits desde 22/11): `harden` e `optimize` viraram a base da ficha e dos padrões.
- emilkowalski/skills (29/11): plugin do Claude Code, drawer pelo Base UI, `pick-ui-library` citada no pacote do agente.
- uizze anti-ui-slop v14 (02/12): ainda **não** revisado contra o `slop_check.py`.
- gridlines, Stageshow, Vercel agent-skills, Appllama, taste-skill, revenue-centric-design: sem mudança de conteúdo.

**O que ainda falta para a 3.0**

- Rodar num produto real (piloto: Salles) e ajustar o que o piloto mostrar.
- Motor fixo: os geradores (`build_screens`, `build_doc`, `build_canvas`) ainda são copiados por produto, como na Forja; falta virarem pacote que lê a spec.
- Gerador do pacote do agente (`flows/FL-xx.md`, `TAREFAS.md`, `tests/aceite/`, `verify-<app>`) a partir da spec: hoje é descrito em `fluxos-e-ficha.md` e escrito pelo agente.
- Diferença visual entre rodadas como script (hoje: `prints.py` e comparação descrita em `prova.md`).
- Teste do UI SDK dentro de pranchas do tipo Design.
- `slop_check.py` contra o anti-ui-slop v14; `lint` e `diff` do DESIGN.md do Google no fluxo.
- Três casos fixos de avaliação da skill a cada release.
