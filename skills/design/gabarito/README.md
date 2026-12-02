# Gabarito

Da ideia ao pacote de produto **pronto para um agente de código implementar sozinho**. Evolução da [Forja](../forja/): tem tudo o que a Forja 2.15.2 tem, mais cinco regras.

| Regra | O que muda | Onde |
|---|---|---|
| Uma fonte por produto | Features, telas, estados, flows e aceite numa spec; o resto é gerado | `references/spec.md` |
| Mudança no lugar | Pedido novo não cria versão; nada some sem aprovação; edição congelada por cópia | `references/mudancas-e-edicoes.md` |
| Fluxos completos com ficha | Cada passo com 12 campos para o desenvolvedor; dez padrões transversais | `references/fluxos-e-ficha.md`, `references/padroes-transversais.md` |
| Nada pronto sem prova | Flow percorrido, avaliador às cegas, evidência por feature | `references/prova.md` |
| Uma porta de entrada | Hub por produto, gerado, em pasta própria | `references/hub.md` |

**Versão 3.0.0-alpha.1.** Os gates novos passam no exemplo; a skill ainda não rodou num produto real. O que falta está no [changelog](../../../docs/gabarito/CHANGELOG.md).

## Experimentar em 1 minuto

```sh
cd skills/design/gabarito
python3 scripts/doctor.py
python3 examples/mini/gerar.py /tmp/balcao
python3 scripts/spec_check.py  /tmp/balcao/spec --root /tmp/balcao/app/project
python3 scripts/ready_check.py /tmp/balcao/spec
python3 scripts/flow_replay.py /tmp/balcao/spec --root /tmp/balcao/app/project --out /tmp/balcao/verify/flows --provas /tmp/balcao/state/provas.json
python3 scripts/fetch_ui_sdk.py /tmp/balcao/build/ui-sdk
python3 scripts/hub.py --manifest /tmp/balcao/state/manifest.json --spec /tmp/balcao/spec --provas /tmp/balcao/state/provas.json --ui-sdk /tmp/balcao/build/ui-sdk --out /tmp/balcao/hub/index.html
```

## Scripts do Gabarito

| Script | Gate |
|---|---|
| `doctor.py` | Versão, ambiente e build presentes |
| `spec_check.py` | Spec inteira e coerente; grafo dos flows; links de protótipo |
| `ready_check.py` | Pronto para o agente: fichas completas, sem pendência, sem pergunta aberta |
| `budget.py` | Orçamento de conteúdo antes → depois; remoção só com aprovação |
| `flow_replay.py` | Cada flow percorrido no protótipo; estado de prova por feature |
| `drift_check.py` | Desvio de design entre pranchas |
| `hub.py`, `hub_check.py` | Hub gerado; nenhum link espalhado ou morto |
| `fetch_ui_sdk.py` | UI SDK na versão fixa para artifacts em HTML |
| `check_claims.py` | Números do conteúdo contra as fontes |

Os 18 scripts da Forja (preview, overlap, bars, trunc, slop, prints, deck, links, i18n…) continuam aqui, iguais. Veja o [README da Forja](../forja/README.md).

## Requisitos

Os da Forja (ferramenta Artifact com os tipos Design, Design System e Slides; Playwright; Node) e um repositório privado para os builds dos produtos.
