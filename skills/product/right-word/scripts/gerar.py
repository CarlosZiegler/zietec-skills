"""Gera tudo a partir de termos.py (fonte única).

  python3 scripts/gerar.py            # refs da skill + JSON
  python3 scripts/gerar.py --forja    # também o glossario/forja-extra.md da Forja
"""
import json, os, sys

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, AQUI)
from termos import TERMOS, GRUPOS, FONTES, REFERENCIAS, DESTAQUES, MAPA_57, GATILHOS, SEMPRE_FEATURE, SEMPRE_REVISAO, por_grupo  # noqa: E402

SKILL = os.path.dirname(AQUI)
FORJA = os.path.join(SKILL, "..", "..", "design", "forja", "references", "glossario", "forja-extra.md")
ROTULO = {"poteto": "@poteto", "57": "@chenchengpro (57 words)", "cards": "@vineerpasam (dumb→smart cards)", "ui": "@vineerpasam (ugly UIs cards)"}


def entrada_skill(t):
    fontes = ", ".join(ROTULO[s] for s in t["src"])
    linhas = [
        f"### {t['term']}",
        "",
        f"*{t['pt']}*",
        "",
        f"**Meaning.** {t['meaning']}",
        "",
        f"**Ask.** {t['ask']}",
        "",
        f"**You've met it.** {t['met']}",
        "",
        f"**Dumb prompt.** “{t['dumb']}”",
        "",
        f"**Smart prompt.** “{t['smart']}”",
        "",
        f"**Verify.** {t['verify']}",
        "",
        f"**Adjacent.** {t['adj']}",
        "",
        f"**Source.** {fontes}." + (f" Deeper: `glossario/{t['gl']}`." if t["gl"] else ""),
        "",
    ]
    return "\n".join(linhas)


def ler_glossario():
    """Índice do software-craft-glossary vendorizado: arquivo, seção, termo, Meaning e Verify."""
    import glob, re
    base = os.path.join(SKILL, "references", "glossario")
    out = []
    for f in sorted(glob.glob(os.path.join(base, "**", "*.md"), recursive=True)):
        rel = os.path.relpath(f, base)
        if rel == "README.md":
            continue
        txt = open(f, encoding="utf-8").read()
        sec = re.search(r"^# (.+)$", txt, re.M)
        for bloco in re.split(r"^### ", txt, flags=re.M)[1:]:
            nome = bloco.splitlines()[0].strip()
            m = re.search(r"\*\*Meaning\.\*\* (.+)", bloco)
            v = re.search(r"\*\*Verify\.\*\* (.+)", bloco)
            out.append({"term": nome, "file": rel, "sec": sec.group(1) if sec else rel,
                        "meaning": m.group(1).strip() if m else "", "verify": v.group(1).strip() if v else ""})
    return out


def gerar_mapa_lentes():
    L = ["# Lentes automáticas: traço da feature → lentes", "",
         "Gerado de `scripts/termos.py` (GATILHOS). `scripts/lentes.py` detecta os traços no texto da feature e aplica",
         "estas decisões padrão sem perguntar. Só o que está em **Em aberto** é decisão do dono, e já vem com o padrão.", "",
         "## Sempre, em toda feature", ""]
    L += [f"- **{t}**: {d}" for t, d in SEMPRE_FEATURE]
    L += ["", "## Sempre, em toda revisão", ""] + [f"- **{t}**: {d}" for t, d in SEMPRE_REVISAO] + [""]
    for g in GATILHOS:
        L += [f"## {g['nome']} (`{g['id']}`)", "", "Palavras que acionam: " + ", ".join(g["chaves"]) + ".", ""]
        L += [f"- **{t}**: {d}" for t, d in g["lentes"]]
        if g.get("aberto"):
            L += ["", f"Em aberto: {g['aberto']}"]
        L.append("")
    open(os.path.join(SKILL, "references", "lentes.md"), "w").write("\n".join(L))


def gerar_skill():
    pasta = os.path.join(SKILL, "references", "termos")
    os.makedirs(pasta, exist_ok=True)
    indice = ["# Termos por grupo", "",
              "Gerado por `scripts/gerar.py` a partir de `scripts/termos.py`. Não edite à mão.", "",
              "| Arquivo | Grupo | Termos |", "|---|---|---|"]
    for gid, nome, sub, ts in por_grupo():
        corpo = [f"# {nome}", "", sub, ""] + [entrada_skill(t) for t in ts]
        open(os.path.join(pasta, f"{gid}.md"), "w").write("\n".join(corpo))
        indice.append(f"| [`{gid}.md`]({gid}.md) | {nome} | {', '.join(t['term'] for t in ts)} |")
    open(os.path.join(pasta, "README.md"), "w").write("\n".join(indice) + "\n")

    f = ["# Fontes", "", "Gerado a partir de `scripts/termos.py`.", ""]
    for k, v in FONTES.items():
        f.append(f"## {v['nome']}")
        f.append("")
        if v.get("url"):
            f.append(v["url"])
            f.append("")
        for h, u in v.get("links", []):
            f.append(f"- {h}: {u}")
        if v.get("links"):
            f.append("")
        f.append(v["nota"])
        f.append("")
    f += ["## Lista de 57: o que está no glossário", "",
          "Os termos da lista do @chenchengpro que já existiam no software-craft-glossary ficam lá:", ""]
    f += [f"- {a}: {b}" for a, b in MAPA_57] + [""]
    f += ["## Referências por termo", ""] + [f"- [{n}]({u})" for n, u in REFERENCIAS] + [""]
    f += ["## Licença", "",
          "As definições, os exemplos e os prompts foram escritos para esta skill; não são cópia dos posts.",
          "A pasta `glossario/` é o software-craft-glossary (MIT), com a licença em `glossario/LICENSE`.", ""]
    open(os.path.join(SKILL, "references", "fontes.md"), "w").write("\n".join(f))

    os.makedirs(os.path.join(SKILL, "assets"), exist_ok=True)
    gerar_mapa_lentes()
    json.dump({"gatilhos": GATILHOS, "sempre_feature": SEMPRE_FEATURE, "sempre_revisao": SEMPRE_REVISAO,
               "glossario": ler_glossario(), "grupos": GRUPOS, "fontes": FONTES, "referencias": REFERENCIAS,
               "destaques": DESTAQUES, "termos": TERMOS},
              open(os.path.join(SKILL, "assets", "termos.json"), "w"), ensure_ascii=False, indent=1)


def gerar_forja():
    novos = [t for t in TERMOS if not t["gl"]]
    out = ["# Forja extra: termos que faltavam no glossário",
           "",
           "Gerado pela skill `right-word` (`skills/product/right-word/scripts/gerar.py --forja`). Não edite à mão: mude `termos.py` lá e gere de novo.",
           "",
           "Completa o software-craft-glossary com a lista de 57 palavras do @chenchengpro (resposta ao post do @poteto) e os 12 cards dumb→smart de engenharia do @vineerpasam. Os termos que o glossário já tinha (coyote time, optimistic UI, feature flag, backoff with jitter…) ficam no arquivo original.",
           "",
           "Formato curto: **Meaning · Ask · Prompt · Verify · Adjacent · Na Forja**. O **Prompt** é o pedido já com o termo e o critério; copie o padrão para notas de flow, leis e `CLAUDE.md`.",
           ""]
    for gid, nome, sub, ts in por_grupo():
        ts = [t for t in ts if not t["gl"]]
        if not ts:
            continue
        out += [f"## {nome}", ""]
        for t in ts:
            out += [f"### {t['term']}", "",
                    f"**Meaning.** {t['meaning']}", "",
                    f"**Ask.** {t['ask']}", "",
                    f"**Prompt.** {t['smart']}", "",
                    f"**Verify.** {t['verify']}", "",
                    f"**Adjacent.** {t['adj']}", "",
                    f"**Na Forja.** {t['forja']}", ""]
    open(os.path.abspath(FORJA), "w").write("\n".join(out))
    return len(novos)


if __name__ == "__main__":
    gerar_skill()
    print("skill: ok,", len(TERMOS), "termos")
    if "--forja" in sys.argv:
        print("forja-extra:", gerar_forja(), "termos ->", os.path.abspath(FORJA))
