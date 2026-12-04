# palavra-certa

Troca um pedido vago pela palavra técnica certa e pelo critério que prova que ficou pronto.

Junta quatro fontes num só lugar:

- as 12 palavras do [@poteto](https://x.com/poteto/status/2128224903812006072);
- a lista de 57 palavras de produto;
- os 12 cards dumb→smart prompt de engenharia;
- o [software-craft-glossary](https://github.com/Learnmore-smart/software-craft-glossary) (MIT).

Veja `references/fontes.md` para a origem de cada parte.

```
python3 scripts/buscar.py "não deixa cobrar duas vezes"   # acha o termo
python3 scripts/gerar.py --forja                          # regenera refs, JSON e o forja-extra.md da Forja
```

A fonte única é `scripts/termos.py`. Os arquivos em `references/termos/`, o `assets/termos.json` e o `forja-extra.md` da Forja são gerados a partir dele.
