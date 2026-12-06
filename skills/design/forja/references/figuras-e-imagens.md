# Figuras e imagens: Codex por padrão, nada com cara de clipart (Forja v2.15.3)

Pedido do Carlos (04/12): "sempre que puder, usar o Codex para criar imagens; imagens, canvas e figuras devem ter ótima qualidade e ser bem modernas". O gatilho foi o Heimo, feito com a v2.15.2. O pacote saiu com **0 imagens** enviadas, e todas as figuras foram desenhadas em CSS:
- a casa da landing e da boas-vindas: telhado triangular, chaminé, janela de cor chapada e porta em arco;
- o prédio das unidades: os mesmos traços, com contorno grosso;
- a capa do pitch: só texto e um celular.
As telas tinham bom acabamento; as figuras pareciam desenho infantil e puxaram o pacote para baixo.

## 1. A regra

1. **Codex por padrão.** Se o pré-voo deu `codex=ok` (ou o usuário deu acesso), **toda figura grande é imagem gerada**: pessoas, lugares, produto em uso, o objeto central do produto (prédio, carro, corpo, peça), as ilustrações de boas-vindas e estado vazio, a capa do pitch e os fundos da loja. CSS e SVG ficam para interface, ícones, gráficos e dados.
2. **Sem Codex** (faltou e o usuário mandou seguir): a figura vira **SVG refinado** pelo padrão da seção 3, ou um espaço reservado bonito com o prompt pronto. **Nunca** o desenho simplório.
3. **Dado em cima de imagem = figura híbrida** (seção 2): a imagem do Codex é o fundo, e os estados (unidade alugada, chamado aberto, atraso) são HTML por cima, em pontos medidos. A imagem não leva texto nem status.

## 2. Figura híbrida (o caso do prédio das unidades)

- **Imagem**: o Codex gera o objeto no estilo da opção de design escolhida. Por exemplo: "render isométrico de um prédio residencial de Berlim, Altbau de 4 andares, fachada clara com detalhes de tijolo, luz de fim de tarde, fundo transparente, sem texto"; ou um corte/elevação arquitetônica em traço fino, se a opção for editorial.
- **Pontos**: em `build/imagens/pontos.json`, para cada id de unidade, `{x, y}` em % da imagem (centro da janela ou da porta). Meça olhando a imagem gerada (crop com zoom) e confira no print.
- **Camada HTML**: um contêiner com `position: relative` e `aspect-ratio` igual ao da imagem; cada ponto vira um `<button>` (pílula pequena com o número e o status, forma + cor, alvo ≥ 44 px) com `left/top` em %. Ao tocar, abre o sheet da unidade. A legenda fica fora da imagem, numa grade.
- **Estados**: os mesmos chips do design system; nada de pintar a imagem por estado.
- **Fallback**: sem imagem, a mesma camada sobre um SVG refinado (seção 3).

## 3. Padrão mínimo de qualidade para qualquer figura (imagem, SVG, CSS ou canvas)

| Critério | Passa | Não passa |
|---|---|---|
| Linguagem | render, foto editorial, isométrico, elevação arquitetônica, ilustração com estilo nomeado no `prompts.json` | clipart: casa de triângulo com chaminé, boneco de bolinha, nuvem de três círculos, sol com raios |
| Proporção | proporções do objeto real (andares, janelas, porta, varandas na escala) | formas genéricas fora de escala |
| Traço | 1–1,5 px, ou sem traço com volumes por tom | contorno grosso e escuro em formas simples |
| Volume e luz | sombra suave, luz de uma direção, 2–3 tons por superfície | cores chapadas sem profundidade |
| Detalhe | o suficiente para reconhecer o lugar (Altbau ≠ casa de subúrbio) | genérico, serve para qualquer produto |
| Cor | paleta da opção escolhida, acento só onde há significado | cor de marca jogada em janelas e portas |
| Texto | nenhum texto dentro da imagem; rótulos em HTML | números e letras pintados na figura |

O teste em uma frase, na auto-revisão e no avaliador às cegas: **"isto parece um app premium de 2026 ou um desenho de livro infantil?"** Se é desenho infantil, refaça. Ilustração lúdica só quando a opção escolhida é lúdica, e com estilo nomeado.

Três regras de uso, para qualquer imagem:

- **Abra toda imagem antes de usar, mesmo as que já estão no kit.** O nome do arquivo não diz o que ela mostra; uma foto usada pelo nome, desfocada atrás de um aviso, pode ser imprópria ali.
- **Imagem gerada não leva legenda que afirme autenticidade.** "Foto real de cliente", "sem edição", "resultado em 60 dias" ao lado de uma imagem gerada é uma afirmação falsa. A tela diz como o material real entra ("fotos publicadas com autorização por escrito") e a nota da prancha diz que a imagem é ilustrativa. Par de antes e depois gerado tem de diferir de verdade (roupa, luz, dia), ou parece a mesma foto duas vezes.
- **Mapa e globo**: imagem gerada não garante o ponto no lugar certo. O caminho é dado geográfico aberto projetado no build para um `<path>` SVG, com os pontos na latitude e longitude reais; a escolha da fonte do dado é do projeto, com o ok do usuário.

## 4. Onde o pacote precisa de imagem (mínimo com Codex ok)

| Superfície | Imagem |
|---|---|
| Landing (Main, D-Landing) | hero: o produto no contexto real (pessoa usando, o lugar, o objeto) |
| Boas-vindas e onboarding | 1 ilustração ou foto por passo que mostra o valor |
| Estado vazio (um componente só) | 1 ilustração no estilo da opção |
| Objeto central do produto (prédio, carro, corpo…) | figura híbrida (seção 2) |
| Pitch | capa (Pitch-01) e o slide de público; tese, se couber |
| Lançamento | fundo das 6 screenshots e a capa do teaser |

De 10 a 16 imagens por pacote. Todas vão como assets (`/_blob/<id>`), com `alt` nos 3 idiomas e `width`/`height` fixos. Os mesmos arquivos servem os 3 idiomas.

## 5. Gate

```sh
python3 <forja>/scripts/imagens_check.py project --preflight state/preflight.json
```

FAIL quando o Codex estava ok e uma superfície da tabela acima saiu sem `<img src="/_blob/…">` (ou com caminho local). WARN quando o Codex faltou: a entrega lista as figuras que ficaram em SVG ou como espaço reservado, com o comando para gerar depois. O gate não julga beleza: o teste da seção 3 é humano e entra na auto-revisão e no avaliador às cegas.
