# Data catalog (MIT)

CSVs ready to query with `scripts/search.py <domain> "<query>"`. They come from an open project of design data for agents, under the MIT license (text in `LICENSE` in this folder, which must stay next to the files).

| File | Rows | Domain in `search.py` | What it has |
|---|---|---|---|
| `colors.csv` | ~190 | `palette` | Full palette per product type: primary, secondary, accent, background, foreground, muted, border, destructive, ring, with the "on" contrast colors |
| `typography.csv` | ~75 | `font` | Font pairs (title + body) with mood, recommended use and Google Fonts link |
| `ux-guidelines.csv` | ~140 | `ux` | UX rules per category with Do / Don't, code example and severity |
| `app-interface.csv` | ~30 | `ux` | The same, for apps (touch, navigation, gestures) |
| `styles.csv` | ~90 | `style` | Visual styles with colors, effects, when to use and when not to use |
| `products.csv` | ~190 | `product` | Recommendation per product type: style, landing pattern, dashboard, color focus |
| `ui-reasoning.csv` | ~190 | `product` | Decision rules and anti-patterns per UI category |
| `landing.csv` | ~35 | `landing` | Order of sections, CTA position and color strategy per landing pattern |
| `charts.csv` | ~25 | `chart` | Best chart per data type, when not to use it and care with color |
| `motion.csv` | ~20 | `motion` | Duration, curve, do / don't per type of animation |

The catalog suggests and the rules decide. A palette from here goes in as `--brand` in `tokens.py`, which redoes the scales and checks the contrast. The styles marked as "glassmorphism" or "neumorphism" go through rules E6 and F before becoming a product.
