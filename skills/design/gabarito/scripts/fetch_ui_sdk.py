# -*- coding: utf-8 -*-
# Gabarito · fetch_ui_sdk: baixa o UI SDK (@ui-sdk/web) numa versão EXATA para usar em artifacts HTML (Hub, protótipo).
# Segue o guia https://ui-sdk.dev/docs/guides/claude-artifacts:
#   - resolve a versão mais recente na hora do build e fixa essa versão;
#   - baixa browser/web.css (a página do artifact bloqueia folha de estilo externa: o CSS vai DENTRO do artifact);
#   - baixa docs/components.md (ou docs/llms.txt) para ler a composição de cada componente antes de usar;
#   - o script continua vindo do jsDelivr, com a versão fixa.
# Grava em <destino>/<versão>/{web.css,components.md} e <destino>/ui-sdk.json com {"version","script","css","docs"}.
#
# Uso: python3 scripts/fetch_ui_sdk.py build/ui-sdk [--version 0.1.0-beta.23]
import json, os, sys, urllib.request

PKG = "@ui-sdk/web"
RESOLVE = "https://data.jsdelivr.com/v1/packages/npm/" + PKG + "/resolved?specifier=latest"
CDN = "https://cdn.jsdelivr.net/npm/" + PKG + "@{v}/"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "gabarito-fetch-ui-sdk"})
    with urllib.request.urlopen(req, timeout=30) as r:
        return r.read().decode("utf-8")


def main():
    a = sys.argv[1:]
    version = None
    if "--version" in a:
        i = a.index("--version"); version = a[i + 1]; del a[i:i + 2]
    dest = a[0] if a else "build/ui-sdk"
    if not version:
        version = json.loads(get(RESOLVE))["version"]
    base = CDN.format(v=version)
    out = os.path.join(dest, version)
    os.makedirs(out, exist_ok=True)
    css = get(base + "browser/web.css")
    open(os.path.join(out, "web.css"), "w").write(css)
    docs = None
    for name in ("docs/components.md", "docs/llms.txt"):
        try:
            txt = get(base + name)
            docs = os.path.join(out, os.path.basename(name))
            open(docs, "w").write(txt)
            break
        except Exception:
            continue
    info = {
        "package": PKG, "version": version,
        "script": '<script type="module" src="' + base + 'browser/web.js"></script>',
        "css": os.path.join(out, "web.css"), "docs": docs,
        "docs_por_componente": base + "docs/components/<nome>.md",
    }
    json.dump(info, open(os.path.join(dest, "ui-sdk.json"), "w"), ensure_ascii=False, indent=1)
    print("UI SDK", version, "· web.css", len(css), "bytes · docs:", docs or "não encontrado")
    print("script:", info["script"])
    if not docs:
        sys.exit(1)


if __name__ == "__main__":
    main()
