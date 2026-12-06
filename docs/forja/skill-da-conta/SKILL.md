---
name: forja
description: "Transforma uma ideia de app ou micro-SaaS num pacote completo no Claude Design: veredito de produto, nome, pesquisa, 5 opções de design, direções, o app inteiro (mobile e web) com motion, todos os estados e flows, documentação de produto imprimível, pitch, leis do produto, material de lançamento, handoff para código e, no fim e só se pedido, um protótipo HTML navegável, em EN · PT · DE e com direção de arte própria para cada produto. Use quando o usuário mandar uma ideia de app (texto, link de um produto parecido, PDF ou print) para virar pacote, ou pedir para ajustar, pivotar ou acrescentar features num pacote Forja já publicado (ajuste edita o mesmo pacote, sem versão nova), ou pedir explicitamente uma versão nova (V3, V4…) sem perder telas."
---

# Forja (carregador)

Esta é a cópia salva na conta. Ela só carrega a Forja de verdade, que mora no repositório com as referências, os scripts e os testes. Não siga nada daqui de memória: a versão completa manda.

1. Clone o ramo da Forja numa pasta própria da sessão:
   ```sh
   git clone -q --depth 1 --branch forja-v3 https://github.com/CarlosZiegler/zietec-skills /home/claude/zietec-skills
   ```
   Se a pasta já existir nesta sessão, use-a (`git -C /home/claude/zietec-skills pull -q`).
2. Leia `/home/claude/zietec-skills/skills/design/forja/SKILL.md` **inteiro** e siga-o. A versão fica no topo dele; diga ao usuário qual versão está rodando, numa linha.
3. Comece pela seção 0.0 (ferramentas e escopo) desse arquivo.

Se o clone falhar (sem rede, repositório privado sem acesso), diga isso ao usuário e peça uma de três coisas: acesso ao repositório, o zip da pasta `skills/design/forja`, ou o ok para seguir sem os scripts. Sem os scripts, os gates não rodam, e a entrega diz isso.

Se o usuário pedir a Forja v2, use o ramo `forja-v2` no lugar de `forja-v3`; se pedir a v1, o ramo `forja-v1`.
