# right-word

Lentes de engenharia e produto aplicadas sozinhas: a feature diz o que envolve (pagamento, offline, lista, exclusão…) e a skill aplica as decisões certas, cada uma com o teste que prova. Também audita UI e performance e troca pedidos vagos pelo termo certo.

Junta quatro fontes num só lugar:

- as 12 palavras do [@poteto](https://x.com/poteto/status/2128224903812006072);
- a lista de 57 palavras de produto do [@chenchengpro](https://x.com/chenchengpro/status/2128692083011789077);
- os 12 cards dumb→smart prompt de engenharia do [@vineerpasam](https://x.com/vineerpasam/status/2128536866387636702);
- o [software-craft-glossary](https://github.com/Learnmore-smart/software-craft-glossary) (MIT), divulgado como skill por [@noah_z_zhang](https://x.com/noah_z_zhang/status/2128679297741095391).

Veja `references/fontes.md` para a origem de cada parte.

```
python3 scripts/lentes.py -a feature.md                    # lentes da feature: decisão padrão + Verify
python3 scripts/lentes.py -a nova.md --antes antiga.md     # mudou: o que entra e o que sai
python3 scripts/lentes.py "checkout com pix" --formato adr # também: nota, criterios, json
python3 scripts/auditar.py http://localhost:3000 --mobile  # UI e performance com evidência
python3 scripts/buscar.py "não deixa cobrar duas vezes"    # acha o termo de um pedido vago
python3 scripts/instalar.py ~/code/produto                 # leva a skill para o repo do produto
python3 scripts/gerar.py --forja                           # regenera refs, JSON e o forja-extra.md da Forja
python3 tests/rodar.py                                     # testes
```

A fonte única é `scripts/termos.py`. Os arquivos em `references/termos/`, o `assets/termos.json` e o `forja-extra.md` da Forja são gerados a partir dele.

Material para compartilhar (gerado a partir da mesma fonte):

- `assets/pagina/modelo.html`: a página explicativa (anatomia, modos, os 66 termos e o índice do glossário). Para gerá-la, troque `__DATA__` pelo `assets/termos.json`.
- `assets/deck/project/`: o deck de 12 slides no formato do Claude Slides (deck.json, deck.css e um HTML por slide).
