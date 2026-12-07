# Fonte

Cópia de `terms/` de https://github.com/Learnmore-smart/software-craft-glossary (MIT, © 2026 Learnmore-smart), commit `c2de6c2` (2026-12-05). A licença está em `LICENSE`.

O que entra: `ux/`, `logic-and-measurement/`, `product-and-evolution/`, `resilience/` e `systems/` (18 arquivos), sem alteração no texto dos termos.

O que fica de fora, porque a Forja não desenha jogos nem motores gráficos: `game-craft/`, `graphics/` e `systems/realtime-simulation-and-netcode.md`. No `README.md` saíram as linhas e as seções desses arquivos, e a contagem total de termos deu lugar a uma frase dizendo que esta cópia é parcial. Nada mais foi mudado.

Histórico: a primeira cópia foi do commit `271e8b3` (2026-12-03), com 13 arquivos. A de `c2de6c2` trouxe 4 arquivos novos (`ux/copy-and-content-clarity.md`, `ux/visual-consistency-and-density.md`, `logic-and-measurement/verification-and-quality.md`, `product-and-evolution/product-judgment-and-adoption.md`) e termos novos em 11 dos que já existiam.

Como a Forja usa: `../craft-glossary.md`. Para atualizar: `python3 <forja>/scripts/third_party_check.py --deep` diz se `terms/` andou; copie de novo as cinco pastas acima, retire do `README.md` o que aponta para as pastas de fora, troque o commit aqui e em `../third-party.json`.
