"""Search in the data catalog (references/data, MIT): palettes, fonts, UX rules, styles.

  python3 scripts/search.py palette "fintech b2b"           # ready-made palette per product type
  python3 scripts/search.py font "elegant editorial"        # font pair with the Google Fonts link
  python3 scripts/search.py ux "form error validation"      # rules with Do / Don't
  python3 scripts/search.py style "minimal dashboard"       # visual styles and when not to use them
  python3 scripts/search.py landing "saas trial"            # order of sections and CTA
  python3 scripts/search.py chart "time series"             # chart type
  python3 scripts/search.py product "clinic booking"        # recommendation per product type
  python3 scripts/search.py motion "hover card"             # duration, curve, do / don't
  -n 3 for more results; --json for structured output.

The catalog is in English. Queries in Portuguese also work: common terms are translated before comparing.
"""
import argparse, csv, json, os, re, sys, unicodedata

DATA = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "references", "data")
DOMAINS = {
    "palette": (["colors.csv"], ["Product Type", "Notes"], ["Product Type", "Primary", "Secondary", "Accent", "Background", "Foreground", "Muted Foreground", "Border", "Destructive", "Notes"]),
    "font": (["typography.csv"], ["Font Pairing Name", "Category", "Mood/Style Keywords", "Best For"], ["Font Pairing Name", "Heading Font", "Body Font", "Mood/Style Keywords", "Best For", "Google Fonts URL", "Notes"]),
    "ux": (["ux-guidelines.csv", "app-interface.csv"], ["Category", "Issue", "Description", "Keywords"], ["Category", "Issue", "Description", "Do", "Don't", "Code Example Good", "Severity"]),
    "style": (["styles.csv"], ["Style Category", "Keywords", "Best For"], ["Style Category", "Keywords", "Primary Colors", "Effects & Animation", "Best For", "Do Not Use For", "Accessibility"]),
    "landing": (["landing.csv"], ["Pattern Name", "Keywords"], ["Pattern Name", "Section Order", "Primary CTA Placement", "Color Strategy", "Conversion Optimization"]),
    "chart": (["charts.csv"], ["Data Type", "Keywords"], ["Data Type", "Best Chart Type", "Secondary Options", "When to Use", "When NOT to Use", "Color Guidance"]),
    "product": (["products.csv", "ui-reasoning.csv"], ["Product Type", "Keywords", "UI_Category"], ["Product Type", "UI_Category", "Primary Style Recommendation", "Landing Page Pattern", "Dashboard Style (if applicable)", "Color Palette Focus", "Key Considerations", "Decision_Rules", "Anti_Patterns"]),
    "motion": (["motion.csv"], ["Category", "Keywords", "Trigger"], ["Category", "Trigger", "Duration", "Easing", "Do", "Don't", "Performance Notes"]),
}
# Portuguese query words -> the English words of the catalog
BRIDGE = {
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


def search(domain, query, n=2):
    files, search_fields, output_fields = DOMAINS[domain]
    q = tokens(query)
    q = set(q + tokens(" ".join(BRIDGE.get(w, "") for w in q)))
    res = []
    for name in files:
        with open(os.path.join(DATA, name), encoding="utf-8") as f:
            for row in csv.DictReader(f):
                strong = set(tokens(" ".join(row.get(c, "") for c in search_fields)))
                weak = set(tokens(" ".join(str(v) for v in row.values())))
                score = 3 * len(q & strong) + len(q & weak)
                if score:
                    res.append((score, {c: row[c] for c in output_fields if row.get(c)}))
    res.sort(key=lambda x: -x[0])
    return [r for _, r in res[:n]]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("domain", choices=list(DOMAINS))
    ap.add_argument("query")
    ap.add_argument("-n", type=int, default=2)
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args()
    r = search(a.domain, a.query, a.n)
    if a.json:
        print(json.dumps(r, ensure_ascii=False, indent=1))
        return
    if not r:
        print("Nothing found. Try more general words.")
        sys.exit(1)
    for i, row in enumerate(r, 1):
        print(f"── {i}")
        for k, v in row.items():
            print(f"{k}: {v}")
        print()


if __name__ == "__main__":
    main()
