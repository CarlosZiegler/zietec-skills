# UI SDK e Skullet

Duas bibliotecas que o Gabarito adota para parar de reescrever componente e skeleton a cada produto.

## 1. UI SDK (`@ui-sdk/web`, Vercel, em beta)

Web components com comportamento pronto (foco, teclado, ARIA, formulário) e visual por tokens. Guia seguido: https://ui-sdk.dev/docs/guides/claude-artifacts. Como está em beta, a API pode mudar: fixe a versão e leia a documentação daquela versão.

### Onde usar

| Lugar | Usa? |
|---|---|
| Hub e qualquer artifact em HTML (protótipo navegável, ferramenta, página) | Sim |
| Pranchas do tipo Design (`.dc.html`) | **Testar antes.** A Forja registra que o tipo Design não carrega biblioteca de CDN. Publique uma prancha de teste com o script; se os componentes não aparecerem, as pranchas continuam em HTML/CSS próprio e o protótipo com UI SDK vive num artifact HTML ao lado |
| Código do painel web (React) | Sim, pelo pacote do framework, com a skill oficial: `npx skills@latest add vercel-labs/ui --skill ui-sdk` |
| App Expo / React Native | Não: são web components. O app segue com Expo UI |

### Como usar num artifact

```sh
python3 scripts/fetch_ui_sdk.py build/ui-sdk
```

O script faz o que o guia manda:

1. Resolve a versão mais recente **na hora do build** e fixa essa versão exata.
2. Baixa o `web.css` para dentro do build. O CSS vai **embutido** no artifact (`<style>` ou arquivo próprio do artifact), porque a página bloqueia folha de estilo de fora.
3. Baixa o `components.md` da versão. **Leia a composição de cada componente antes de usar** (`docs/components/<nome>.md` para os exemplos). Não escreva a marcação de memória.
4. Devolve a tag do script, com a versão fixa: `<script type="module" src="https://cdn.jsdelivr.net/npm/@ui-sdk/web@<versão>/browser/web.js"></script>`.

Regras:

- **Só UI SDK** para componentes num artifact, a não ser que o usuário peça outra biblioteca.
- **Estilo por tokens e `data-slot`**, não por tokens inventados: `--ui-background`, `--ui-foreground`, `--ui-muted`, `--ui-muted-foreground`, `--ui-border`, `--ui-input`, `--ui-primary`, `--ui-primary-foreground`, `--ui-destructive`, `--ui-ring`, `--ui-radius`, `--ui-spacing`, `--ui-font-size`, `--ui-font-sans`. Os tokens do produto (`tokens.json`) mapeiam para esses.
- Cada cor é um par `light-dark()`: o tema segue o `color-scheme` da página.
- O elemento nativo (`button`, `input`) é seu e vai dentro da parte: `<ui-dialog-trigger><button>Abrir</button></ui-dialog-trigger>`.
- Eventos não sobem: escute no elemento (`valuechange`, `openchange`) ou no contêiner com `{capture: true}`.
- Popups abrem na camada de cima: fora de cartão e link clicável.
- Tooltip não leva conteúdo interativo; hover card pode ficar inalcançável no toque.

Teste mínimo de todo artifact com UI SDK: abrir o diálogo pelo teclado, apertar Escape, e conferir que fechou e o foco voltou ao botão que abriu.

### O que resolve no Gabarito

O kit de componentes do produto passa a ser **uma camada de tema sobre o UI SDK** onde ele roda: os 55 componentes da versão atual (diálogo, drawer, toast, select, OTP, upload de arquivo, tabs, date picker…) não são reescritos por produto. O `hub.py` já usa (campo de busca e acordeão do arquivo) quando recebe `--ui-sdk`.

## 2. Skullet (`npm i skullet`, v0.0.3)

Skeleton derivado do componente real: renderiza uma amostra invisível, mede cada elemento e desenha o skeleton nessa forma. O conteúdo não pula ao chegar.

- **Onde**: React (com Next e Server Components), Vue, Svelte e web component (`skullet/element`). **Não cobre React Native.**
- **Uso**: `<Skeleton data={user} sample={AMOSTRA}>{(user) => <Card user={user} />}</Skeleton>`; `SkeletonSuspense` para componentes assíncronos do servidor; tema por `SkulletProvider` (animação, velocidade, raio, modo).
- **Acessibilidade**: `aria-busy` no que carrega, skeleton fora do leitor de tela com um rótulo, sem animação em `prefers-reduced-motion`.
- **Cuidados**: imagem com tamanho ou `aspect-ratio`; amostra realista; gráfico, logo e canvas com skeleton próprio; `forgetShapes()` ao sair da conta; fontes pré-carregadas; em teste (jsdom) não há layout.
- A versão é 0.0.3: fixe a versão e confira a documentação (https://skullet.lochie.me/docs) antes de usar.

**No Gabarito**: o padrão "Carregando" (`padroes-transversais.md` §0) manda Skullet no web e skeleton desenhado no app Expo. A ficha de cada passo nomeia a amostra da tela, e o pacote do agente leva as amostras como fixtures.
