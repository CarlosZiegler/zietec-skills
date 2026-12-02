# Padrões transversais

Assuntos que se repetem em muitos passos ficam escritos **uma vez** aqui. A ficha do passo aponta com `{"padrao": "<id>", "difere": "…"}` e diz só o que aquele passo tem de diferente. Os dez ids abaixo são os que o `ready_check` aceita; padrões próprios do produto vão em `spec/padroes/<id>.md`.

Os valores são o padrão do Gabarito. O produto pode trocar um valor, desde que a troca esteja escrita no padrão do produto ou no `difere`. Quando um valor depende do backend ou do plano e ninguém decidiu, vira pergunta em `perguntas.json`.

Fontes: catálogo de estados da craft (diego3g/craft, MIT), `harden` e `optimize` do Impeccable (pbakaus/impeccable, Apache-2.0), documentação do Skullet.

## 0. Carregando: skeleton (vale para todos)

- Primeiro carregamento usa **skeleton no layout final**, com a forma do conteúdo real. Nada de spinner de tela inteira.
- **Web (React, Vue, Svelte, web component): Skullet** (`npm i skullet`). `<Skeleton data={x} sample={AMOSTRA}>`: ele renderiza a amostra invisível, mede e desenha o skeleton nessa forma. A ficha nomeia a amostra de cada tela (ex.: "amostra de 6 pedidos").
- **App Expo / React Native: o Skullet não cobre.** O skeleton é desenhado à mão no layout final, com as mesmas alturas.
- Cuidados: imagem com largura e altura (ou `aspect-ratio`) declaradas; amostra com tamanhos realistas, senão o conteúdo pula; gráfico, logo e canvas com skeleton próprio; `forgetShapes()` ao sair da conta, porque as formas ficam no `localStorage`; fontes pré-carregadas.
- Atualização com dado já na tela **não** volta ao skeleton: a lista fica e aparece um aviso pequeno.
- Lento: depois de cerca de 2 s, um texto diz que ainda está trabalhando. Nunca tela parada.
- `prefers-reduced-motion`: skeleton sem animação.

## 1. `arquivos` (upload e download)

- **Antes**: formatos aceitos e tamanho máximo ditos na tela, antes de escolher. Validação no aparelho antes de enviar.
- **Durante**: progresso real (percentual e tamanho), Cancelar sempre visível. A tela continua respondendo; em mobile o trabalho segue em segundo plano quando o sistema permite.
- **Falha no meio**: o arquivo parcial é apagado ou retomado, nunca fica pela metade sem aviso. Mensagem diz o que falhou e oferece Tentar de novo. Tentativas automáticas com espera crescente, até um máximo declarado.
- **Rede**: sem conexão, a operação fica na fila e recomeça sozinha; em rede medida, pergunta antes de arquivo grande.
- **Duplicado**: mesmo arquivo de novo substitui ou ganha sufixo, por regra escrita.
- **Download**: nome de arquivo com sentido (`comprovante-1042.pdf`), pasta padrão do sistema, ação "Abrir" e "Compartilhar" no fim. Sem app para abrir o tipo, oferecer Compartilhar.
- **Upload**: prévia quando é imagem, remoção antes de enviar, vários arquivos com estado por arquivo (um falhar não derruba os outros).
- **Permissão do sistema** (fotos, câmera, arquivos): tela de pré-pedido explicando o porquê; negada, a tela mostra como liberar nos Ajustes.
- **Segurança**: tipo conferido no servidor, link de download com validade, nada sensível no nome do arquivo.
- A ficha declara: formatos, tamanho máximo, tempo máximo, número de tentativas, onde salva.

## 2. `listas-longas`

- Paginação ou rolagem infinita com tamanho de página declarado; total visível quando existe ("Mostrando 40 de 1.284").
- Virtualizar acima de algumas dezenas de linhas; altura de linha estável; imagem com tamanho declarado.
- Posição de rolagem preservada ao voltar do detalhe. Filtro e busca na URL (web) ou no estado da navegação (app).
- Vazio por filtro tem "Limpar filtro"; vazio de primeira vez tem a ação que cria o primeiro item.
- Pior caso desenhado: nome longo, 1 item (com plural certo) e número grande no formato do locale.
- Atualizar puxando (mobile) e revalidar ao voltar o foco.

## 3. `formularios`

- Rótulo sempre visível, nunca só placeholder. Teclado certo por campo (`inputmode`, `autocomplete`). Fonte de 16 px ou mais nos campos, senão o iOS dá zoom.
- Validar ao sair do campo e ao enviar; nunca enquanto a pessoa ainda digita o primeiro valor. Erro junto do campo, dizendo como corrigir. Foco no primeiro erro ao enviar.
- Botão de enviar mostra o estado (enviando, mantendo o tamanho) e não aceita segundo envio. Rascunho salvo ao sair no meio.
- Limites ditos antes: tamanho de texto com contador, formato de data, valores mínimo e máximo.
- Erro do servidor preserva o que foi digitado.

## 4. `pagamento`

- Preço, período, renovação e cancelamento ditos antes do botão. Total com impostos e moeda no formato do locale.
- Estados: processando (sem segundo toque), aprovado, recusado (com o motivo que o gateway permite mostrar e a próxima ação), pendente (Pix e boleto têm espera e expiração), expirado, estornado.
- Idempotência: a mesma tentativa repetida não cobra duas vezes. Fechar o app no meio não perde a compra: a tela de retorno consulta o estado.
- Nunca guardar dado de cartão; usar o componente do gateway. Comprovante acessível depois.
- Loja de apps: o que é digital passa pelas regras de compra dentro do app; confirmar por mercado antes de desenhar.
- A ficha declara: gateway, métodos, tempo de expiração, o que acontece em cada resposta.

## 5. `busca`

- Espera curta depois de parar de digitar antes de buscar; cancelar a busca anterior quando chega a nova.
- Estados: antes de digitar (recentes ou sugestões), buscando, resultados, nada encontrado (com sugestão de correção e "Limpar"), erro.
- Termo destacado no resultado; total de resultados; busca preservada ao voltar.
- Mínimo de caracteres declarado. Ignorar acento e caixa.

## 6. `sessao-e-permissao`

- Sessão expirada: guardar o que a pessoa estava fazendo, pedir entrada de novo e voltar ao mesmo ponto. Nunca perder um formulário preenchido.
- Sem permissão (papel): a ação não aparece ou aparece desabilitada com o porquê; a regra é conferida no servidor, a interface só reflete.
- Conflito (já feito por outra pessoa, mudou enquanto via): mostrar quem e quando, e oferecer ver a versão atual.
- Limite de chamadas: mensagem com quando tentar de novo.
- Papéis como conjuntos de permissão; uma pessoa pode ter vários (`padroes-ui.md` §9).

## 7. `offline-e-sync`

- Dizer o que funciona sem conexão. Leitura: mostrar o último dado com "Sem conexão desde 10:31". Escrita: fila local com estado por item (na fila, enviando, falhou).
- Ao voltar a conexão, enviar a fila em ordem; conflito resolvido por regra escrita (última escrita vence, ou perguntar).
- Banner de problema do app inteiro no topo; problema de um item, no item.
- Nada de perda silenciosa: o que não pôde ser enviado continua visível até a pessoa decidir.

## 8. `notificacoes`

- Pré-pedido antes do pedido do sistema, no momento em que a notificação faz sentido, nunca na abertura do app.
- Cada tipo de notificação liga e desliga separado. Toque na notificação abre a tela certa, com o dado carregado.
- Negada: o produto continua funcionando, e a tela de ajustes explica como ligar.
- Limite de frequência e horário de silêncio declarados. Texto sem dado sensível na tela bloqueada.

## 9. `tempo-real`

- Conversa, fila e presença: indicar conectado, reconectando e offline. Reconectar com espera crescente.
- Mensagem enviada aparece na hora (otimista) com estado: enviando, enviada, falhou com Tentar de novo.
- Ordem estável; item novo não desloca o que a pessoa está lendo ("3 novas" no topo).
- "Outra pessoa está atendendo" quando dois abrem o mesmo item.

## 10. `ia`

- A resposta aparece em fluxo; dá para parar. Tempo máximo declarado, com saída quando estoura.
- Toda saída de IA é marcada como estimativa quando é estimativa, é editável, e nunca prescreve (saúde, jurídico, financeiro) sem aprovação humana.
- Queda ou limite do provedor: a feature degrada para o caminho manual, com aviso. O provedor é trocável.
- Custo: orçamento por usuário e por dia declarado; o que acontece ao estourar.
- Confiança baixa vira ramo do flow (pedir confirmação, mostrar a origem).
- Privacidade: o que sai do aparelho, o que é anonimizado antes, o que fica em log. Consentimento quando o dado é sensível.
- Uma página "IA no app, uma linha por feature" continua obrigatória (`padroes-ui.md` §10).

## Performance: orçamentos padrão

| Onde | Alvo |
|---|---|
| Web, carregamento | LCP abaixo de 2,5 s; CLS abaixo de 0,1 |
| Web, interação | INP abaixo de 200 ms |
| Toque em qualquer plataforma | resposta visual imediata no toque; resultado ou estado de espera em até 300 ms |
| Lista | rolagem sem engasgo com o pior caso do produto (declarar quantos itens) |
| Imagem | tamanho declarado, formato moderno, carregada sob demanda fora da primeira dobra |
| Animação | só `transform` e `opacity`; nada de animar layout |

Testar em aparelho modesto e em rede lenta, não só no melhor iPhone. O que só um aparelho real confirma vai listado no pacote do agente.
