# -*- coding: utf-8 -*-
# Gabarito · hub: gera o Hub do produto (um HTML só) a partir de state/manifest.json e da spec. O Hub é a única porta de
# entrada do produto: links por assunto, "onde está cada feature", histórico de rodadas, pendências e arquivo.
# Nunca edite o Hub à mão: mude o manifesto ou a spec e rode de novo.
#
# state/manifest.json:
#   {"produto": "Nome", "rodada": {"id": "R3", "data": "2026-12-02"},
#    "marca": {"primaria": "#2B2E33", "sobre_primaria": "#FFFFFF"},              (opcional)
#    "assuntos": ["CRM", "Apresentar", …],                                        (opcional: ordem dos assuntos)
#    "itens": [{"assunto": "App", "titulo": "App da aluna", "url": "https://claude.ai/artifact/…", "oque": "uma linha",
#               "estado": "vivo" | "edicao" | "arquivo", "atualizado": "2026-12-02", "superficie": "app"?, "tipo"?}],
#    "rodadas": [{"id": "R3", "data": "…", "titulo": "…", "entrou": [...], "mudou": [...], "saiu": [...]}]}
# state/provas.json (opcional, escrito por flow_replay.py): {"F-01": {"status": "provada|parcial|nao-verificada", "nota"}}
#
# Com --ui-sdk <pasta do fetch_ui_sdk.py> o Hub usa o UI SDK (campo de busca e acordeão do arquivo), com o web.css
# embutido e o script na versão fixa. Sem isso, usa <input> e <details> nativos.
#
# Uso: python3 scripts/hub.py --manifest state/manifest.json --spec spec --out hub/index.html [--provas state/provas.json]
#        [--ui-sdk build/ui-sdk]
import html, json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gab_spec as G

ASSUNTOS = ["Apresentar", "App", "Painel", "Site", "Documentos", "Design system", "Decisões"]
PROVA = {"provada": "Provada", "parcial": "Parcial", "nao-verificada": "Não verificada"}
e = lambda s: html.escape(str(s if s is not None else ""), quote=True)

CSS = """
:root{color-scheme:light dark;--bg:light-dark(#F6F6F4,#17181A);--sur:light-dark(#FFFFFF,#202225);--ink:light-dark(#17181A,#F1F1EF);
--mut:light-dark(#5C6066,#A7ABB1);--line:light-dark(#E2E2DE,#34373C);--pri:%(pri)s;--onpri:%(onpri)s;
--ui-background:var(--sur);--ui-foreground:var(--ink);--ui-muted-foreground:var(--mut);--ui-border:var(--line);--ui-primary:var(--pri);--ui-primary-foreground:var(--onpri);--ui-radius:12px}
*{box-sizing:border-box;min-width:0}
body{margin:0;background:var(--bg);color:var(--ink);font:16px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1080px;margin:0 auto;padding:32px 20px 72px}
h1{font-size:34px;line-height:1.1;letter-spacing:-.02em;margin:0 0 6px;text-wrap:balance}
h2{font-size:20px;line-height:1.2;margin:40px 0 12px}
p{margin:0}.mut{color:var(--mut)}.sm{font-size:14px}
.busca{margin:24px 0 0;display:block}
.busca input{width:100%%;height:48px;padding:0 14px;border:1px solid var(--line);border-radius:12px;background:var(--sur);color:var(--ink);font:inherit}
.grade{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%%,300px),1fr));gap:10px}
.item{display:block;padding:14px 16px;border:1px solid var(--line);border-radius:14px;background:var(--sur);color:inherit;text-decoration:none}
.item:hover{border-color:var(--mut)}.item b{display:block;font-weight:600}
.item span{display:block}
:focus-visible{outline:2px solid var(--pri);outline-offset:2px}
table{width:100%%;border-collapse:collapse;background:var(--sur);border:1px solid var(--line);border-radius:14px;overflow:hidden}
th,td{text-align:left;padding:10px 12px;border-top:1px solid var(--line);vertical-align:top;font-size:15px}
th{border-top:0;font-size:13px;color:var(--mut);font-weight:600}
td a{color:inherit}
.tag{display:inline-block;padding:1px 8px;border:1px solid var(--line);border-radius:999px;font-size:13px;white-space:nowrap}
.tag.ok{background:var(--pri);color:var(--onpri);border-color:var(--pri)}
ul{margin:6px 0 0;padding-left:20px}li{margin:2px 0}
.rod{padding:14px 16px;border:1px solid var(--line);border-radius:14px;background:var(--sur);margin-bottom:10px}
details{border:1px solid var(--line);border-radius:14px;background:var(--sur);padding:12px 16px}
summary{cursor:pointer;font-weight:600}
[hidden]{display:none!important}
ui-accordion{display:block;width:100%%;max-width:none}
.tabela{overflow-x:auto}
@media (max-width:640px){h1{font-size:28px}th:nth-child(3),td:nth-child(3){display:none}}
"""

JS = """
const q=document.getElementById('q');const alvo=[...document.querySelectorAll('[data-busca]')];
const norm=s=>s.toLowerCase().normalize('NFD').replace(/[\\u0300-\\u036f]/g,'');
q.addEventListener('input',()=>{const t=norm(q.value.trim());let n=0;
alvo.forEach(x=>{const ok=!t||norm(x.dataset.busca).includes(t);x.hidden=!ok;if(ok)n++;});
document.querySelectorAll('section[data-grupo]').forEach(s=>{s.hidden=!s.querySelector('[data-busca]:not([hidden])');});
document.getElementById('nada').hidden=n>0;});
"""


def link(i):
    b = " ".join(str(i.get(k, "")) for k in ("assunto", "titulo", "oque", "tipo"))
    meta = " · ".join(x for x in [i.get("tipo"), ("atualizado em " + i["atualizado"]) if i.get("atualizado") else ""] if x)
    return ('<a class="item" data-busca="%s" href="%s"><b>%s</b><span class="sm">%s</span><span class="sm mut">%s</span></a>'
            % (e(b), e(i.get("url")), e(i.get("titulo")), e(i.get("oque")), e(meta)))


def main():
    a = sys.argv[1:]
    def take(flag, d=None):
        if flag in a:
            i = a.index(flag); v = a[i + 1]; del a[i:i + 2]; return v
        return d
    man_f, spec_d, out = take("--manifest"), take("--spec"), take("--out", "hub/index.html")
    provas_f, ui = take("--provas"), take("--ui-sdk")
    if not man_f:
        print("uso: hub.py --manifest state/manifest.json --spec spec --out hub/index.html [--provas …] [--ui-sdk …]"); sys.exit(2)
    m = json.load(open(man_f, encoding="utf-8"))
    s = G.load(spec_d) if spec_d else {"features": [], "telas": [], "perguntas": [], "produto": {}, "flows": []}
    provas = json.load(open(provas_f, encoding="utf-8")) if provas_f and os.path.exists(provas_f) else {}
    sdk = json.load(open(os.path.join(ui, "ui-sdk.json"), encoding="utf-8")) if ui else None
    marca = m.get("marca", {})
    css = CSS % {"pri": marca.get("primaria", "light-dark(#17181A,#F1F1EF)"),
                 "onpri": marca.get("sobre_primaria", "light-dark(#FFFFFF,#17181A)")}
    if sdk:
        css = open(sdk["css"], encoding="utf-8").read() + "\n" + css

    itens = m.get("itens", [])
    itens = [i for i in itens if i.get("tipo") != "hub"]   # o Hub está no manifesto, mas não aponta para si mesmo
    vivos = [i for i in itens if i.get("estado", "vivo") == "vivo"]
    velhos = [i for i in itens if i.get("estado", "vivo") != "vivo"]
    ordem = m.get("assuntos") or ASSUNTOS   # o manifesto pode trazer a ordem dos assuntos do produto
    assuntos = ordem + sorted({i.get("assunto", "Outros") for i in vivos} - set(ordem))
    por_sup = {}
    for i in vivos:
        if i.get("superficie"):
            por_sup.setdefault(i["superficie"], i.get("url"))
    for sp in s["produto"].get("superficies", []):
        if sp.get("artifact"):
            por_sup.setdefault(sp["id"], sp["artifact"])
    telas = {t.get("id"): t for t in s["telas"]}

    rod = m.get("rodada", {})
    feats = s["features"]
    n_prov = sum(1 for f in feats if provas.get(f.get("id"), {}).get("status") == "provada")
    h = ['<!doctype html><html lang="pt-BR"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">',
         "<title>%s · Hub</title><style>%s</style>" % (e(m.get("produto")), css)]
    if sdk:
        h.append(sdk["script"])
    h.append("</head><body><main>")
    h.append('<p class="sm mut">Hub do produto</p><h1>%s</h1>' % e(m.get("produto")))
    h.append('<p class="mut">Rodada %s · %s · %d links vivos · %d de %d features provadas</p>'
             % (e(rod.get("id", "—")), e(rod.get("data", "")), len(vivos), n_prov, len(feats)))
    campo = '<input id="q" type="search" placeholder="Buscar link, feature ou tela" aria-label="Buscar no Hub" autocomplete="off">'
    h.append('<label class="busca">%s</label>' % ("<ui-input>%s</ui-input>" % campo if sdk else campo))
    h.append('<p id="nada" class="mut" hidden style="margin-top:16px">Nada encontrado. Limpe a busca para ver tudo.</p>')

    for assunto in assuntos:
        grupo = [i for i in vivos if i.get("assunto", "Outros") == assunto]
        if grupo:
            h.append('<section data-grupo="1"><h2>%s</h2><div class="grade">%s</div></section>' % (e(assunto), "".join(link(i) for i in grupo)))

    if feats:
        h.append('<section data-grupo="1"><h2>Onde está cada feature</h2><div class="tabela"><table><thead><tr><th>Feature</th><th>Telas</th><th>Origem</th><th>Prova</th></tr></thead><tbody>')
        for f in feats:
            cel = []
            for tid in f.get("telas", []):
                t = telas.get(tid, {})
                rotulo = "%s · %s" % (tid, t.get("nome", ""))
                url = por_sup.get(t.get("superficie"))
                cel.append('<a href="%s">%s</a>' % (e(url), e(rotulo)) if url else e(rotulo))
            st = provas.get(f.get("id"), {}).get("status", "nao-verificada")
            busca = " ".join([str(f.get("id")), f.get("nome", ""), f.get("origem", "")] + [telas.get(t, {}).get("nome", "") for t in f.get("telas", [])])
            h.append('<tr data-busca="%s"><td><b>%s</b> %s<br><span class="sm mut">%s</span></td><td>%s</td><td class="sm">%s</td><td><span class="tag%s">%s</span></td></tr>'
                     % (e(busca), e(f.get("id")), e(f.get("nome")), e(f.get("prioridade", "")), "<br>".join(cel) or "—",
                        e(f.get("origem", "")), " ok" if st == "provada" else "", e(PROVA.get(st, st))))
        h.append("</tbody></table></div></section>")

    abertas = [q for q in s["perguntas"] if q.get("status") != "resolvida"]
    if abertas:
        h.append("<section><h2>Perguntas e bloqueios</h2><ul>")
        for q in abertas:
            dono = (" · com " + q["dono"]) if q.get("dono") else ""
            h.append("<li><b>%s</b> %s <span class=\"mut sm\">(%s%s)</span></li>" % (e(q.get("id")), e(q.get("texto")), e(q.get("status")), e(dono)))
        h.append("</ul></section>")

    if m.get("rodadas"):
        h.append("<section><h2>Histórico de rodadas</h2>")
        for r in sorted(m["rodadas"], key=lambda r: r.get("data", ""), reverse=True):
            h.append('<div class="rod"><b>%s · %s</b> <span class="mut">%s</span>' % (e(r.get("id")), e(r.get("data")), e(r.get("titulo", ""))))
            for k, nome in (("entrou", "Entrou"), ("mudou", "Mudou"), ("saiu", "Saiu")):
                if r.get(k):
                    h.append('<p class="sm" style="margin-top:8px"><b>%s</b></p><ul class="sm">%s</ul>' % (nome, "".join("<li>%s</li>" % e(x) for x in r[k])))
            h.append("</div>")
        h.append("</section>")

    if velhos:
        lista = '<div class="grade" style="margin-top:12px">%s</div>' % "".join(link(i) for i in sorted(velhos, key=lambda i: i.get("atualizado", ""), reverse=True))
        titulo = "Edições congeladas e arquivo (%d)" % len(velhos)
        h.append("<section><h2>Arquivo</h2>")
        if sdk:
            h.append('<ui-accordion><ui-accordion-item value="arquivo"><ui-accordion-header><h3 style="margin:0;font-size:16px"><ui-accordion-trigger><button type="button">%s</button></ui-accordion-trigger></h3></ui-accordion-header><ui-accordion-panel>%s</ui-accordion-panel></ui-accordion-item></ui-accordion>' % (e(titulo), lista))
        else:
            h.append("<details><summary>%s</summary>%s</details>" % (e(titulo), lista))
        h.append("</section>")
    h.append('<p class="sm mut" style="margin-top:40px">Gerado pelo Gabarito a partir do manifesto e da spec. Não edite à mão.</p>')
    h.append("</main><script>%s</script></body></html>" % JS)
    os.makedirs(os.path.dirname(out) or ".", exist_ok=True)
    open(out, "w", encoding="utf-8").write("\n".join(h))
    print("hub:", out, "· vivos %d · arquivo %d · features %d (provadas %d)%s" % (len(vivos), len(velhos), len(feats), n_prov, " · UI SDK " + sdk["version"] if sdk else ""))


if __name__ == "__main__":
    main()
