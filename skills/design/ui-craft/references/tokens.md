# Tokens: o que o `tokens.py` gera e como ajustar

O gerador escolhe uma vez o que não pode ser escolhido de novo a cada tela. Ele parte de uma cor (a da marca) e devolve um sistema completo e com contraste checado.

## Cor

- **Escalas 50…950 em OKLCH** para a marca e para quatro estados: sucesso (matiz 150), aviso (75), erro (25) e info (245). A luminosidade é fixa por passo (0,975 → 0,255), então dois tons “600” de cores diferentes têm o mesmo peso visual. O croma afina nas pontas e é cortado só o necessário para caber no sRGB.
- **Giro de matiz nos escuros:** do 600 em diante, a matiz gira até 6° (frios para o violeta, quentes para o vermelho). O tom escuro fica rico, não sujo. Ajuste com `--giro`.
- **Cinzas tingidos:** a mesma escala de luz, com croma ~0,012 na matiz da marca. Força outra temperatura com `--cinza-matiz` (ex.: 60 para quente, 250 para frio).
- **Temas:** papéis semânticos (fundo, superficie, superficie-2, borda, texto, texto-2, texto-3, acao, acao-texto, acao-suave, acao-suave-texto, marca-texto, foco) com valores para claro e escuro. Componentes usam papéis, nunca a escala direto (exceto em ilustração).
- **Checagem:**
  - texto/fundo e texto/superfície ≥ 7:1;
  - texto-2 ≥ 4,5:1;
  - texto-3 ≥ 3:1;
  - botão ≥ 4,5:1;
  - marca-texto/fundo ≥ 4,5:1;
  - 900 sobre 50 de cada escala ≥ 7:1.

  Se algo falha, o script sai com 1 e diz qual par.

## Tipo

Tamanhos 12, 14, 16, 18, 20, 24, 30, 36, 48, 60. Use no máximo 6 por tela. A altura de linha cai com o tamanho: 1,6 até 14 px, 1,5 até 18, 1,35 até 24, 1,2 até 36 e 1,1 acima. O tracking também: 0 até 23 px, −0,01 em até 35, −0,02 em até 59 e −0,03 em em display.

## Espaço, raio, sombra

- **Espaço:** 0, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128.
- **Raio por personalidade** (sm/md/lg + full): formal 2/4/6, neutra 6/8/12, amigável 12/16/24.
- **Sombras:** 5 níveis em duas camadas (ambiente + contato), tingidas pela marca, com offset só para baixo. No escuro, viram um contorno claro de 1 px, porque a elevação vem da superfície mais clara.

## Ajustar sem quebrar

- Mudou um tom no olho? Mude no token e rode a auditoria de novo. Nunca mude no componente.
- Precisa de mais um tamanho de fonte? Antes, tente peso ou cor (B2). Se mesmo assim precisar, troque um tamanho da escala, não acrescente.
- Marca muito clara (amarelo, lima)? O botão usa `acao` (600) com texto branco ou escuro conforme o contraste. Confira a linha `acao-texto / acao` na checagem.
