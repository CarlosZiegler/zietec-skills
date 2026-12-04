---
name: ui-craft
description: "Faz interfaces parecerem feitas por um bom designer de produto, não por IA: regras de hierarquia, espaço, tipografia, cor, profundidade, componentes e modo escuro, cada uma com número e verificação; gera os tokens a partir da cor da marca (escalas OKLCH, cinzas tingidos, tipo, espaço, raio, sombras, claro e escuro, DESIGN.md) e audita a página no navegador com o id da regra que quebrou. Traz um catálogo MIT de paletas por tipo de produto, pares de fonte, regras de UX, estilos e padrões de landing. Use ao criar ou refinar telas, landing, painel ou formulário, ao montar um design system ou DESIGN.md, ao revisar uma UI, e quando algo “parece feio”, “amador”, “genérico” ou “de IA”."
---

# ui-craft

Interface bonita é, na maior parte, disciplina: poucas escolhas feitas antes e repetidas sempre. Esta skill tem quatro partes:

- **Regras** (`references/regras.md`): 66 regras em 10 blocos, mais a tabela de erros típicos de IA (bloco K), cada uma com id, número e checagem.
- **Tokens** (`scripts/tokens.py`): gera da cor da marca tudo o que se escolhe uma vez só (escalas de cor, cinzas, tipo, espaço, raio, sombras, claro e escuro) e checa o contraste.
- **Auditoria** (`scripts/auditar.py`): abre a página, mede as regras mensuráveis e devolve o id da regra que quebrou, a evidência e a correção.
- **Catálogo** (`scripts/buscar.py`, `references/dados/`, MIT): paletas por tipo de produto, pares de fonte, regras de UX com Faça / Não faça, estilos, landing, gráficos e motion.

## Arquivos

| Arquivo | Quando ler |
|---|---|
| `references/regras.md` | só o bloco da tarefa: A antes de desenhar, B hierarquia, C espaço, D texto, E cor, F profundidade, G acabamento, H imagens, I componentes, J escuro, K erros de IA |
| `references/sintomas.md` | quando alguém diz “está estranho”, “amador”, “apertado”, “sem graça”, “parece IA”: sintoma → regras |
| `references/tokens.md` | ao montar ou revisar tokens: o que o gerador faz e como ajustar |
| `references/dados/README.md` | antes de usar o catálogo: o que tem em cada CSV |
| `assets/exemplos/banco.js` | antes e depois de cada regra num app de banco fictício, com o que mudou em número; use para explicar uma correção |
| `references/guia-web/regras.md` | detalhes de engenharia de interface web (foco, formulários, URL, performance); MIT |

## Modo 1: criar (tela, landing, app)

1. **Tokens primeiro.** Rode:

   ```sh
   python3 scripts/tokens.py --marca "<hex>" --personalidade formal|neutra|amigavel
   ```

   Se não houver marca, busque uma paleta pelo tipo de produto com `python3 scripts/buscar.py paleta "<tipo de produto>"` e use a cor primária dela. Para o par de fontes, `buscar.py fonte "<tom>"`.
2. **Feature antes da casca** (A1). Comece pela tela que faz o trabalho principal.
3. **Primeiro em cinza** (A2). Resolva a hierarquia só com tamanho, peso, espaço e contraste. A cor entra depois.
4. **Componha só com os tokens.** Nada de valor solto (A5), espaço da escala (C2), 5–6 tamanhos de fonte (D1) e um primário por área de ação (I1).
5. **Estados e escuro.** Desenhe vazio, carregando, erro e desabilitado (G5, I8), e confira o tema escuro (J).
6. **Audite antes de mostrar.** Rode `python3 scripts/auditar.py <url ou arquivo> [--mobile] [--tema dark]` até zerar os FAIL. Revise os WARN que fizerem sentido.

## Modo 2: refinar o que existe

1. **Audite** nos três cenários: desktop, `--mobile` e `--tema dark`.
2. **Corrija pela ordem de impacto:**
   - contraste (E6) e rótulos (I3);
   - hierarquia (B1–B8);
   - espaço (C);
   - tipografia (D);
   - cor (E);
   - profundidade e acabamento (F, G).
3. **Troque valores soltos pelos tokens.** Se o projeto não tem tokens, gere com `tokens.py` a partir da cor dominante da tela.
4. **Mostre antes e depois** com o id das regras aplicadas (ex.: “D1: 9 → 5 tamanhos; C2: 56 espaços fora da escala → 0”).

## Modo 3: diagnosticar “está feio”

Leia `references/sintomas.md`, ache o sintoma e aplique as regras listadas. Diga a regra pelo id e mostre a mudança em número: “D4: line-height 1,1 → 1,5”. Não responda só “ajustei o espaçamento”.

## Modo 4: design system e DESIGN.md

`tokens.py --formato designmd --nome "<Produto>"` gera um DESIGN.md com os tokens em YAML no topo e as seções Overview, Colors, Typography, Layout, Elevation & Depth, Shapes, Components e Do's and Don'ts. Agentes de código leem esse formato direto. Complete o Overview (personalidade) e os Do's and Don'ts do produto.

Outros formatos de saída:

- `--formato tailwind`: bloco `@theme` do Tailwind v4;
- `--formato css`: variáveis com os temas claro e escuro;
- `--html preview.html`: página com as amostras e a tabela de contraste.

## Regras desta skill

- **Número, não adjetivo.** “Mais espaço” vira “gap 16 → 32 entre seções (C1)”.
- **Toda escolha visual sai de um token.** Se o token não existe, crie no `tokens.py` ou nos tokens do projeto. Nunca no componente.
- **A auditoria não substitui o olho.** Ela mede contraste, escala, espaço, tracking, alvos e repetição. Hierarquia, personalidade e sobreposição (B1, A4, F5) são de julgamento: revise com o bloco da regra aberto.
- **O catálogo é ponto de partida.** A paleta e o par de fontes sugeridos passam pelo `tokens.py` e pela auditoria como qualquer outra escolha.
- **Escuro e celular sempre.** Uma tela só está pronta quando passa nos três cenários da auditoria.

## Junto com outras skills

- **Forja:** o `estilo-base.md` e o `anti-slop.md` da Forja apontam para estas regras. O `brand.py` pode partir do `tokens.py`. A revisão visual (§9) usa o `auditar.py`.
- **right-word:** o traço “layout” dela puxa visual hierarchy, whitespace, 8-point grid e type scale, que aqui viram as regras B, C e D com número. O `auditar.py` da right-word mede comportamento e performance (CLS, LCP, debounce). O desta skill mede a aparência. Use os dois.
