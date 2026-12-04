# ui-craft

Interface com cara de produto bem desenhado, não de IA. Tem quatro partes:

- **66 regras visuais**, cada uma com número e checagem.
- **Gerador de tokens** a partir de uma cor, com contraste checado nos temas claro e escuro.
- **Auditoria no navegador**, que aponta a regra quebrada.
- **Catálogo MIT** de paletas, pares de fonte e regras de UX.

```
python3 scripts/tokens.py --marca "#2563eb"                          # CSS com escalas, temas, tipo, espaço, raio, sombras
python3 scripts/tokens.py --marca "#2563eb" --formato designmd --nome "App" > DESIGN.md
python3 scripts/tokens.py --marca "#2563eb" --formato tailwind       # @theme do Tailwind v4
python3 scripts/tokens.py --marca "#2563eb" --html preview.html      # amostras + tabela de contraste
python3 scripts/auditar.py http://localhost:3000 --mobile --tema dark
python3 scripts/buscar.py paleta "fintech"                           # também: fonte, ux, estilo, landing, grafico, produto, motion
python3 tests/rodar.py
```

`references/dados/` e `references/guia-web/` são material de terceiros sob licença MIT. As licenças ficam junto dos arquivos.

`assets/pagina/modelo.html` é a página da skill (antes e depois, tokens ao vivo, regras, sintomas). Para gerar, troque `__DATA__` pelo JSON extraído de `references/regras.md` e `references/sintomas.md`.
