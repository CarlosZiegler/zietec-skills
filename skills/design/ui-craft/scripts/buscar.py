"""Busca no catálogo de dados (references/dados, MIT): paletas, fontes, regras de UX, estilos.

  python3 scripts/buscar.py paleta "fintech b2b"            # paleta pronta por tipo de produto
  python3 scripts/buscar.py fonte "editorial elegante"       # par de fontes com link do Google Fonts
  python3 scripts/buscar.py ux "formulário erro validação"   # regras com Faça / Não faça
  python3 scripts/buscar.py estilo "minimal dashboard"       # estilos visuais e quando não usar
  python3 scripts/buscar.py landing "saas trial"             # ordem de seções e CTA
  python3 scripts/buscar.py grafico "série temporal"         # tipo de gráfico
  python3 scripts/buscar.py produto "clínica agendamento"    # recomendação por tipo de produto
  python3 scripts/buscar.py motion "hover card"              # duração, curva, faça / não faça
  -n 3 para mais resultados; --json para saída estruturada.

A busca aceita português: termos comuns são traduzidos antes de comparar.
"""
import argparse, csv, json, os, re, sys, unicodedata

DADOS = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "dados")
DOMINIOS = {
    "paleta": (["colors.csv"], ["Product Type", "Notes"], ["Product Type", "Primary", "Secondary", "Accent", "Background", "Foreground", "Muted Foreground", "Border", "Destructive", "Notes"]),
    "fonte": (["typography.csv"], ["Font Pairing Name", "Category", "Mood/Style Keywords", "Best For"], ["Font Pairing Name", "Heading Font", "Body Font", "Mood/Style Keywords", "Best For", "Google Fonts URL", "Notes"]),
    "ux": (["ux-guidelines.csv", "app-interface.csv"], ["Category", "Issue", "Description", "Keywords"], ["Category", "Issue", "Description", "Do", "Don't", "Code Example Good", "Severity"]),
    "estilo": (["styles.csv"], ["Style Category", "Keywords", "Best For"], ["Style Category", "Keywords", "Primary Colors", "Effects & Animation", "Best For", "Do Not Use For", "Accessibility"]),
    "landing": (["landing.csv"], ["Pattern Name", "Keywords"], ["Pattern Name", "Section Order", "Primary CTA Placement", "Color Strategy", "Conversion Optimization"]),
    "grafico": (["charts.csv"], ["Data Type", "Keywords"], ["Data Type", "Best Chart Type", "Secondary Options", "When to Use", "When NOT to Use", "Color Guidance"]),
    "produto": (["products.csv", "ui-reasoning.csv"], ["Product Type", "Keywords", "UI_Category"], ["Product Type", "UI_Category", "Primary Style Recommendation", "Landing Page Pattern", "Dashboard Style (if applicable)", "Color Palette Focus", "Key Considerations", "Decision_Rules", "Anti_Patterns"]),
    "motion": (["motion.csv"], ["Category", "Keywords", "Trigger"], ["Category", "Trigger", "Duration", "Easing", "Do", "Don't", "Performance Notes"]),
}
PONTE = {
    "formulario": "form input", "erro": "error", "validacao": "validation", "botao": "button", "tabela": "table",
    "lista": "list", "busca": "search", "navegacao": "navigation", "menu": "navigation menu", "carregando": "loading",
    "vazio": "empty state", "modal": "modal dialog", "acessibilidade": "accessibility", "contraste": "contrast",
    "tipografia": "typography", "fonte": "font typography", "cor": "color", "escuro": "dark", "animacao": "animation",
    "clinica": "clinic healthcare medical", "saude": "healthcare health medical", "banco": "banking fintech finance",
    "financas": "finance fintech", "loja": "ecommerce shop store", "restaurante": "restaurant food", "agendamento": "booking appointment",
    "imobiliaria": "real estate property", "educacao": "education learning", "academia": "fitness gym", "viagem": "travel booking",
    "elegante": "elegant luxury", "moderno": "modern", "minimalista": "minimal minimalism", "divertido": "playful fun",
    "serio": "professional corporate", "tecnico": "technical developer", "painel": "dashboard", "serie": "time series trend",
    "temporal": "time trend", "comparacao": "comparison", "proporcao": "part-to-whole proportion",
}


def norm(s):
    s = unicodedata.normalize("NFKD", str(s).lower())
    return "".join(c for c in s if not unicodedata.combining(c))


def tokens(s):
    return [w for w in re.findall(r"[a-z0-9]+", norm(s)) if len(w) > 2]


def buscar(dominio, consulta, n=2):
    arquivos, campos_busca, campos_saida = DOMINIOS[dominio]
    q = tokens(consulta)
    q = set(q + tokens(" ".join(PONTE.get(w, "") for w in q)))
    res = []
    for arq in arquivos:
        with open(os.path.join(DADOS, arq), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                forte = set(tokens(" ".join(row.get(c, "") for c in campos_busca)))
                fraco = set(tokens(" ".join(str(v) for v in row.values())))
                score = 3 * len(q & forte) + len(q & fraco)
                if score:
                    res.append((score, {c: row[c] for c in campos_saida if row.get(c)}))
    res.sort(key=lambda x: -x[0])
    return [r for _, r in res[:n]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dominio", choices=list(DOMINIOS))
    ap.add_argument("consulta")
    ap.add_argument("-n", type=int, default=2)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = buscar(a.dominio, a.consulta, a.n)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    if not r:
        print("Nada encontrado. Tente palavras em inglês ou mais gerais.")
        sys.exit(1)
    for i, row in enumerate(r, 1):
        print(f"── {i}")
        for k, v in row.items():
            print(f"{k}: {v}")
        print()


if __name__ == "__main__":
    main()
