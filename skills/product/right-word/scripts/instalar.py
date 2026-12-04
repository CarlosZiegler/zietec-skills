"""Instala a right-word dentro do repositório de um produto, para os agentes de código.

Copia a skill para <repo>/.claude/skills/right-word (sem a página, o deck e os testes) e
coloca no <repo>/CLAUDE.md um bloco curto que diz quando usar as lentes. Rodar de novo
atualiza a cópia e o bloco no lugar (entre os marcadores), sem duplicar.

  python3 scripts/instalar.py ~/code/lunergi
  python3 scripts/instalar.py ~/code/vilonio --lentes docs/LENTES.md   # também cria o LENTES.md vazio, se não existir
"""
import argparse, os, shutil, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(AQUI)
INICIO, FIM = "<!-- right-word:start -->", "<!-- right-word:end -->"
FORA = {"tests", "pagina", "deck", "__pycache__"}

BLOCO = f"""{INICIO}
## Lentes (right-word)

Ao criar ou mudar uma feature, um fluxo ou uma decisão de arquitetura:

1. Rode `python3 .claude/skills/right-word/scripts/lentes.py -a <spec, ticket ou nota do flow>`. Aplique as decisões padrão sem perguntar; só o que sair em "Em aberto" é decisão do dono, e já vem com o padrão adotado.
2. Mudou algo que já existia? Acrescente `--antes <versão anterior>`: aplique as lentes que entram, revise as que saem e atualize o ADR e o `{{LENTES}}`.
3. Antes de dizer pronto, cada lente aplicada tem o Verify rodando: teste de propriedade, golden test, e2e ou medida.
4. Com a UI no ar: `python3 .claude/skills/right-word/scripts/auditar.py <url> [--mobile] [--busca <seletor>]`.
5. Ao escrever prompt, PR ou revisão, use o termo, o número e o Verify (`.claude/skills/right-word/SKILL.md`).
{FIM}
"""


def copiar(dst):
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    def ignorar(pasta, nomes):
        return [n for n in nomes if n in FORA or n.endswith(".pyc")]
    shutil.copytree(SKILL, dst, ignore=ignorar)


def bloco_claude(caminho, lentes_md):
    texto = open(caminho, encoding="utf-8").read() if os.path.exists(caminho) else "# CLAUDE.md\n"
    novo = BLOCO.replace("{LENTES}", lentes_md)
    if INICIO in texto and FIM in texto:
        a, b = texto.index(INICIO), texto.index(FIM) + len(FIM)
        texto = texto[:a] + novo.rstrip("\n") + texto[b:]
    else:
        texto = texto.rstrip("\n") + "\n\n" + novo
    open(caminho, "w", encoding="utf-8").write(texto)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("--lentes", default="LENTES.md", help="onde fica o registro das lentes por feature")
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    if not os.path.isdir(repo):
        sys.exit(f"não é uma pasta: {repo}")
    dst = os.path.join(repo, ".claude", "skills", "right-word")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    copiar(dst)
    bloco_claude(os.path.join(repo, "CLAUDE.md"), a.lentes)
    lm = os.path.join(repo, a.lentes)
    if not os.path.exists(lm):
        os.makedirs(os.path.dirname(lm) or repo, exist_ok=True)
        open(lm, "w", encoding="utf-8").write(
            "# Lentes por feature\n\nUma seção por feature, gerada com `lentes.py` e mantida quando a feature muda "
            "(data, o que mudou, lentes que entraram ou saíram).\n")
    print(f"right-word em {dst}\nbloco no {os.path.join(repo, 'CLAUDE.md')}\nregistro em {lm}")


if __name__ == "__main__":
    main()
