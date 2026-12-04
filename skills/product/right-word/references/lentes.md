# Lentes automáticas: traço da feature → lentes

Gerado de `scripts/termos.py` (GATILHOS). `scripts/lentes.py` detecta os traços no texto da feature e aplica
estas decisões padrão sem perguntar. Só o que está em **Em aberto** é decisão do dono, e já vem com o padrão.

## Sempre, em toda feature

- **Job to be done**: Uma frase: quando <situação>, quero <progresso>, para <resultado>; o que não serve ao job sai.
- **Kano model**: Classifica a feature: básica, desempenho ou encanto. Básicas antes de qualquer encanto.
- **Pit of success**: Quem só segue os padrões termina num estado correto e seguro.
- **Escape hatch**: Existe saída para o caso avançado (export, API, edição manual) sem pedir feature.

## Sempre, em toda revisão

- **Paper cuts**: Lista os pequenos atritos dos flows principais e corrige os de menos de 1 h.
- **Friction log**: Alguém usa de ponta a ponta como usuário real e anota cada tropeço por gravidade.
- **Let the layout explain**: Corta o texto de ajuda que só repete o que o agrupamento já mostra.
- **Dogfooding**: O time usa para trabalho real antes do lançamento.
- **Low floor, high ceiling**: Iniciante começa sem configurar; experiente vai longe sem outro produto.

## Pagamento, cobrança ou saldo (`dinheiro`)

Palavras que acionam: pagamento, pagar, cobranc, cobrar, checkout, assinatura, plano pago, pix, boleto, stripe, fatura, reembolso, estorno, saldo, carteira, payment, charge, invoice, refund, billing, subscription, rechnung.

- **Idempotency**: Idempotency-Key por tentativa de pagamento; repetir devolve o primeiro resultado.
- **Invariant**: Saldo e totais nunca divergem da soma das linhas; checado no domínio e no banco.
- **Backoff with jitter**: Retry só em falha de rede ou 5xx, com backoff e jitter; nunca em recusa do cartão.
- **Error prevention and recovery**: Recusa explica o motivo e oferece outro meio de pagamento sem perder o carrinho.
- **Response time limits**: Sem optimistic UI em dinheiro: estado pendente explícito até a confirmação, progresso acima de 1 s.
- **Peak-end rule**: O momento pago tem confirmação clara e um resumo do que a pessoa ganhou.

## Reserva, agenda ou estoque limitado (`estoque`)

Palavras que acionam: reserva, reservar, agenda, agendar, horario, vaga, estoque, lugar, assento, ingresso, booking, slot, inventory, stock, seat, termin.

- **Linearizability**: Reservar é uma atualização condicional única; dois pedidos pelo último item, só um vence.
- **Invariant**: Nunca mais reservas que capacidade; checado no banco (constraint), não só na tela.
- **Idempotency**: Reenviar a mesma reserva não cria duas.
- **Error prevention and recovery**: Quem perde a corrida vê o próximo horário livre, sem recomeçar.

## Formulário ou cadastro (`formulario`)

Palavras que acionam: formulario, cadastro, cadastrar, preencher, onboarding form, form, input, signup, sign up, registro.

- **Poka-yoke**: Escolha em vez de texto livre onde houver lista; limites no controle, não na validação.
- **Error prevention and recovery**: Valida ao sair do campo, mantém tudo o que foi digitado e foca o campo com erro.
- **Sensible defaults**: Preenche o que dá para inferir (país, moeda, fuso, dados já conhecidos).
- **Autosave**: Formulário longo salva rascunho; fechar e voltar não perde nada.
- **Verb-first labels**: Botão final diz o resultado: “Criar conta”, não “Enviar”.

## Lista, busca ou filtro (`lista`)

Palavras que acionam: lista, listagem, busca, buscar, pesquis, filtro, filtrar, tabela, feed, catalogo, search, filter, table, list.

- **Debounce vs throttle**: Busca com debounce de 250 ms e cancelamento do pedido anterior.
- **Empty state**: Três telas distintas: primeiro uso, filtro sem resultado e falha ao carregar.
- **Perceived latency**: Skeleton com a geometria final; resultados parciais quando houver streaming.
- **Prefetch on intent**: Detalhe do item começa a carregar no hover ou no toque.
- **Information density**: Densidade pelo uso: operador vê mais linhas; quem chega vê menos e maior.

## Ação rápida e frequente (`toggle`)

Palavras que acionam: curtir, like, favoritar, favorito, marcar, concluir, check, toggle, seguir, salvar item, estrela, pin, fixar, follow, complete task.

- **Optimistic UI**: Muda na hora; envia em segundo plano; se falhar, volta e avisa uma vez.
- **Idempotency**: Toque duplo não duplica: o estado final é o que vale.
- **Frequency-gated motion**: Sem animação longa: no máximo 150 ms.
- **Undo over confirm**: Desmarcar é o próprio desfazer; nada de diálogo.

## Excluir, arquivar ou cancelar (`destrutiva`)

Palavras que acionam: excluir, apagar, deletar, remover, arquivar, cancelar conta, cancelar a conta, cancelar assinatura, cancelar a assinatura, cancelar o plano, descartar, cancel subscription, delete, remove, archive, discard, loschen.

- **Undo over confirm**: Arquiva na hora com “Desfazer” por 6 s e lixeira de 30 dias; confirmação digitada só no irreversível.
- **Blast radius**: Excluir em massa mostra quantos itens e quem é afetado antes de agir.
- **Verb-first labels**: “Excluir projeto” e “Manter projeto”, nunca “Sim” e “Não”.
- **One verb per action**: Arquivar (volta) e Excluir (não volta) nunca são sinônimos.

## Uso em campo, offline ou rede ruim (`offline`)

Palavras que acionam: offline, sem internet, sem rede, em campo, de campo, obra, rural, sincroniz, sync, conexao ruim, low connectivity, field, baustelle.

- **Local-first**: Grava no aparelho primeiro e sincroniza depois; a tela nunca bloqueia esperando a rede.
- **Autosave**: Cada alteração vai para o armazenamento local na hora.
- **Idempotency**: Cada registro tem um id gerado no aparelho; reenviar a fila não duplica.
- **Backoff with jitter**: Fila de envio com backoff e jitter quando a rede volta.
- **Complete state coverage**: Estados Offline, Sincronizando, Conflito e Falhou, visíveis e discretos.

Em aberto: Conflito de edição no mesmo registro: last-write-wins por campo (padrão) ou revisão manual. Fica LWW por campo até alguém pedir o contrário.

## Várias pessoas no mesmo dado (`colaboracao`)

Palavras que acionam: equipe edita, time edita, mesmo registro, edicao simultanea, compartilhad, colaborativ, multiusuario, varios usuarios, tempo real, realtime, shared, collaborat, multiplayer.

- **Last-write-wins**: LWW só em campo de um dono; texto compartilhado usa merge ou aviso “editado por Ana há 2 min”.
- **Optimistic UI**: A própria edição aparece na hora; a dos outros chega com indicação de autor.
- **Stable identity**: Cada pessoa com a mesma cor e avatar em todo lugar.
- **Linearizability**: Contadores e estados únicos (responsável, status) mudam por operação condicional.

## Primeiro uso e ativação (`primeiro_uso`)

Palavras que acionam: onboarding, primeiro uso, primeiro acesso, boas-vindas, boas vindas, welcome, ativacao, activation, first run, trial.

- **Time to value**: Primeiro resultado real em menos de 60 s; cadastro só depois do valor.
- **Cold start**: Importar de onde a pessoa já tem os dados, ou exemplo marcado como exemplo.
- **Empty state**: Cada lista vazia ensina o primeiro passo com uma ação.
- **Sensible defaults**: Configuração inicial já pronta; ajustes depois.
- **Progressive disclosure**: Uma decisão por tela; o avançado aparece com o uso.

## Painel, relatório ou valores (`numeros`)

Palavras que acionam: dashboard, painel, relatorio, grafico, metrica, kpi, preco, valor, total, saldo, report, chart, price, metric.

- **Tabular numerals**: Todo número que muda ou se alinha usa tabular-nums; colunas alinhadas à direita.
- **Visual hierarchy**: Um número principal por tela; o resto em tamanho e cor secundários.
- **Information density**: Tabela densa para quem opera; resumo grande para quem só consulta.
- **Single source of truth**: Cada métrica tem uma definição só, usada no painel, no export e no e-mail.

## Navegação, menu ou configurações (`navegacao`)

Palavras que acionam: menu, navegacao, configurac, ajustes, settings, sidebar, abas, tabs, navigation, preferenc.

- **Information scent**: Rótulos com a palavra do usuário; cada item com uma linha que diz o que tem dentro.
- **Progressive disclosure**: As 4–5 opções mais usadas visíveis; o resto em “Avançado” com contagem.
- **Keyboard-first**: No desktop, ⌘K encontra qualquer tela ou ação.
- **Front-loading**: A palavra que diferencia vem primeiro em cada rótulo.

## Gesto, sheet ou transição (`gesto`)

Palavras que acionam: swipe, deslizar, arrastar, drag, sheet, gaveta, modal, popover, transicao, gesto, pull to refresh, carrossel.

- **Coyote time**: Aceita o gesto até 120 ms depois do limite se a velocidade ainda aponta para fora.
- **Interruptible animation**: Mola a partir da posição e velocidade atuais; inverter no meio não dá salto.
- **Ease-out vs ease-in**: Entrada ease-out 160–220 ms; saída mais curta.
- **Transform-origin**: Popover e menu nascem do controle que os abriu.

## Momento de sucesso ou meta (`sucesso`)

Palavras que acionam: sucesso, concluido, meta, conquista, parabens, streak, sequencia, celebr, success, achievement, goal.

- **Hitstop**: Pausa de 60 ms no toque final antes do check; nada de confete por padrão.
- **Impact frame**: Um quadro de destaque no instante da conclusão; estático com reduced motion.
- **Peak-end rule**: Fim do flow com resumo do que foi alcançado e o próximo passo.

## Processamento longo, upload ou IA (`espera_longa`)

Palavras que acionam: upload, importar, importacao, exportar, processando, gerar, geracao, ia ,  ai , llm, transcri, render, relatorio pdf, import, export, generate.

- **Response time limits**: Acima de 1 s, progresso com estimativa; acima de 10 s, a pessoa pode sair e é avisada.
- **Animate the result, not the wait**: Sem animação decorando a espera; o resultado entra com movimento.
- **Liveness**: Todo job termina em Concluído ou Falhou com motivo dentro de um prazo.
- **Graceful degradation**: Se o serviço de IA cai, o resto do app segue e a ação mostra “tente de novo”.

## Integração externa, webhook ou API de terceiros (`integracao`)

Palavras que acionam: webhook, integracao, api externa, terceiro, provedor, gateway, sincronizar com, oauth, import from, integration, third-party, provider.

- **Idempotency**: Webhook processado por id do evento; reentrega não repete efeito.
- **Backoff with jitter**: Chamadas de saída com backoff, jitter e limite de tentativas.
- **Graceful degradation**: Provedor fora do ar não derruba a tela; mostra o último dado conhecido.
- **Seam**: Provedor atrás de uma interface própria; teste usa um fake.
- **Deep module**: Uma função do domínio (ex.: cobrar(pedido)) esconde o SDK do provedor.

## Fila, tarefa agendada ou notificação (`jobs`)

Palavras que acionam: fila, job, agendad, cron, lembrete, notificac, e-mail automatico, email automatico, worker, queue, scheduled, reminder, notification.

- **Liveness**: Todo job tem prazo; um vigia move os travados para Falhou com motivo.
- **Idempotency**: Rodar o mesmo job duas vezes não manda duas notificações.
- **Deadlock freedom**: Locks em ordem fixa e com timeout; nada de lock durante chamada de rede.
- **Vacuously true**: Monitor que não processou nada alerta em vez de ficar verde.

## Migração, refatoração ou lançamento arriscado (`mudanca`)

Palavras que acionam: migracao, migrar, refator, reescrever, lancamento, deploy, rollout, versao nova, mudar decisao, trocar provedor, migration, refactor, rewrite, release.

- **Tracer bullet**: Primeiro uma fatia fina de ponta a ponta em staging, depois o resto.
- **Feature flag**: Liga por grupo (equipe → 5 % → 100 %) com botão de desligar sem deploy.
- **Blast radius**: Plano diz quem é afetado em cada passo e o comando de volta.
- **Golden test**: Saídas aprovadas (PDF, e-mail, export) comparadas antes e depois.
- **Seam**: A troca acontece atrás de uma interface; o resto do código não muda.

## Regra de negócio, cálculo ou preço (`regra`)

Palavras que acionam: regra, calculo, calcular, imposto, desconto, comissao, juros, divisao, rateio, tarifa, pricing, tax, discount, rule, formula.

- **Invariant**: A regra escrita como invariante no domínio, com nome e teste.
- **Property-based test**: Teste gera milhares de entradas e checa a regra (ex.: rateio soma o total).
- **Single source of truth**: Tabelas de preço e alíquotas num lugar só, lidas pelo app, site e docs.
- **Guard clause**: Entradas inválidas rejeitadas no topo, antes do cálculo.

## Texto da interface, e-mail ou aviso (`texto`)

Palavras que acionam: texto, mensagem, botao, rotulo, copy, e-mail, email, aviso, toast, label, message, button.

- **Microcopy**: No ponto de decisão, o texto diz o resultado e tira o medo principal.
- **Verb-first labels**: Botões com verbo + objeto; nada de OK, Enviar ou Sim.
- **One verb per action**: Glossário de verbos do produto, igual na UI, nos e-mails e nos docs.
- **Front-loading**: Assunto e título começam pelo que aconteceu.

## Lentidão ou desempenho (`lento`)

Palavras que acionam: lento, lentidao, demora, travando, desempenho, performance, rapido, carregamento, slow, latency, fast.

- **Perceived latency**: Resposta visível em até 100 ms em toda ação.
- **Doherty threshold**: Navegação abaixo de 400 ms no p75 de um celular médio.
- **Prefetch on intent**: Rotas prováveis carregam no hover ou no toque.
- **Debounce vs throttle**: Nenhum evento contínuo dispara trabalho sem debounce ou throttle.

## Tela, layout ou landing (`layout`)

Palavras que acionam: layout, landing, pagina inicial, hero, redesign, bonito, bonita, limpo, moderno, feio, feia, apertad, polir, espacamento, tipografia, fonte, polish, clean, modern, ugly, spacing, typography.

- **Visual hierarchy**: Um título, um botão principal; todo o resto mais quieto (ui-craft B1–B8).
- **Whitespace**: O dobro de espaço entre seções do que dentro dos cards; nada encostado (ui-craft C1, C3).
- **8-point grid**: Margens, paddings e gaps só da escala 4/8/12/16/24/32/48/64 (ui-craft C2).
- **Type scale**: No máximo 5–6 tamanhos por tela; ênfase por peso e cor, não por tamanho novo (ui-craft D1).
- **Design tokens**: Tokens gerados da cor da marca com contraste checado: ui-craft tokens.py; auditoria visual: ui-craft auditar.py.

## Sistema visual e consistência (`visual`)

Palavras que acionam: design system, tema, tokens, dark mode, modo escuro, consistencia, componentes, theme, style guide.

- **Design tokens**: Nenhum valor solto fora dos tokens; componentes leem tokens semânticos.
- **Type scale**: A escala tipográfica é token: 5 tamanhos no máximo, razão fixa.
- **8-point grid**: A escala de espaço é token: 4, 8, 16, 24, 32, 48, 64.
- **Concentric radius**: Raio interno = externo − espaçamento em todo aninhamento.
- **Optical alignment**: Ícones assimétricos compensados no olho.
- **Stable identity**: Cada entidade com o mesmo ícone, cor e nome em todo o app.
