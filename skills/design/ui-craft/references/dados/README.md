# Catálogo de dados (MIT)

CSVs prontos para consulta com `scripts/buscar.py <domínio> "<consulta>"`. Vêm de um projeto aberto de dados de design para agentes, sob licença MIT (texto em `LICENSE` nesta pasta, que deve continuar junto dos arquivos).

| Arquivo | Linhas | Domínio no `buscar.py` | O que tem |
|---|---|---|---|
| `colors.csv` | ~190 | `paleta` | Paleta completa por tipo de produto: primary, secondary, accent, background, foreground, muted, border, destructive, ring, com as cores “on” de contraste |
| `typography.csv` | ~75 | `fonte` | Pares de fonte (título + corpo) com humor, uso indicado e link do Google Fonts |
| `ux-guidelines.csv` | ~140 | `ux` | Regras de UX por categoria com Faça / Não faça, exemplo de código e gravidade |
| `app-interface.csv` | ~30 | `ux` | O mesmo, para apps (toque, navegação, gestos) |
| `styles.csv` | ~90 | `estilo` | Estilos visuais com cores, efeitos, quando usar e quando não usar |
| `products.csv` | ~190 | `produto` | Recomendação por tipo de produto: estilo, padrão de landing, painel, foco de cor |
| `ui-reasoning.csv` | ~190 | `produto` | Regras de decisão e antipadrões por categoria de UI |
| `landing.csv` | ~35 | `landing` | Ordem de seções, posição do CTA e estratégia de cor por padrão de landing |
| `charts.csv` | ~25 | `grafico` | Melhor gráfico por tipo de dado, quando não usar e cuidado com cor |
| `motion.csv` | ~20 | `motion` | Duração, curva, faça / não faça por tipo de animação |

O catálogo sugere e as regras decidem. Uma paleta daqui entra como `--marca` no `tokens.py`, que refaz as escalas e checa o contraste. Os estilos marcados como “glassmorphism” ou “neumorphism” passam pelas regras E6 e F antes de virar produto.
