# -*- coding: utf-8 -*-
# Gabarito · drift_check: acha desvio de design entre pranchas. A tela é montada com o kit; valor avulso é desvio.
# Lê o CSS (<style> e style="…") de cada .dc.html e compara com a escala do produto.
#
# Falha (saída 1): tamanho de fonte ou raio fora da escala; mais sombras diferentes que o máximo.
# Avisa: espaçamento fora da grade de 4 px; valor que só aparece em 1 prancha do projeto (avulso); hex fora dos tokens.
#
# escala.json (gerado do tokens.json do Design System do produto):
#   {"fonte": [12, 13, 15, 17, 20, 28, 34], "raio": [8, 12, 16, 24, 999], "sombras_max": 2, "grade": 4,
#    "cores": ["#17181A", "#FFFFFF", …]}        ("cores" é opcional)
#
# Uso: python3 scripts/drift_check.py <project…> --escala build/escala.json [--ignore "Pitch-|Doc-"]
import json, os, re, sys


def css_de(raw):
    blocos = re.findall(r"<style[^>]*>(.*?)</style>", raw, re.S)
    inline = re.findall(r'style="([^"]*)"', raw)
    return "\n".join(blocos) + "\n" + ";".join(inline)


def px(v):
    return [float(x) for x in re.findall(r"(-?\d+(?:\.\d+)?)px", v)]


def main():
    a = sys.argv[1:]
    def take(flag, d=None):
        if flag in a:
            i = a.index(flag); v = a[i + 1]; del a[i:i + 2]; return v
        return d
    esc_f, ignore = take("--escala"), take("--ignore", r"^$")
    if not a or not esc_f:
        print("uso: drift_check.py <project…> --escala build/escala.json [--ignore regex]"); sys.exit(2)
    E = json.load(open(esc_f, encoding="utf-8"))
    fontes, raios, grade = set(E.get("fonte", [])), set(E.get("raio", [])), E.get("grade", 4)
    cores = {c.lower() for c in E.get("cores", [])}
    files = []
    for d in a:
        files += sorted(os.path.join(d, n) for n in os.listdir(d) if n.endswith(".dc.html") and not re.search(ignore, n))
    erros, avisos = [], []
    uso = {}          # (tipo, valor) -> pranchas onde aparece
    sombras = set()
    for f in files:
        nome = os.path.basename(f)
        css = css_de(open(f, encoding="utf-8").read())
        for m in re.finditer(r"font-size\s*:\s*([^;}]+)", css):
            for v in px(m.group(1)):
                uso.setdefault(("fonte", v), set()).add(nome)
                if fontes and v not in fontes:
                    erros.append("%s: fonte %gpx fora da escala" % (nome, v))
        for m in re.finditer(r"border-radius\s*:\s*([^;}]+)", css):
            for v in px(m.group(1)):
                uso.setdefault(("raio", v), set()).add(nome)
                if raios and v not in raios and v != 0:
                    erros.append("%s: raio %gpx fora da escala" % (nome, v))
        for m in re.finditer(r"(?<![-\w])(?:padding|margin|gap)(?:-[a-z]+)?\s*:\s*([^;}]+)", css):
            for v in px(m.group(1)):
                if v > 0 and v % grade and v not in (1, 2, 6, 10, 14):
                    avisos.append("%s: espaçamento %gpx fora da grade de %d" % (nome, v, grade))
        for m in re.finditer(r"box-shadow\s*:\s*([^;}]+)", css):
            v = re.sub(r"\s+", " ", m.group(1).strip())
            if v not in ("none", "inherit") and "var(" not in v:
                sombras.add(v)
        if cores:
            for hexa in set(re.findall(r"#[0-9a-fA-F]{6}\b", css)):
                if hexa.lower() not in cores:
                    avisos.append("%s: cor %s fora dos tokens" % (nome, hexa))
    if len(sombras) > E.get("sombras_max", 2):
        erros.append("%d sombras diferentes no projeto (máximo %d)" % (len(sombras), E.get("sombras_max", 2)))
    if len(files) > 3:
        for (tipo, v), onde in sorted(uso.items()):
            if len(onde) == 1:
                avisos.append("%s %gpx só aparece em %s (avulso)" % (tipo, v, next(iter(onde))))
    def resumo(lista, n=40):
        vistos = {}
        for x in lista:
            vistos[x] = vistos.get(x, 0) + 1
        return ["%s%s" % (k, " (×%d)" % c if c > 1 else "") for k, c in list(vistos.items())[:n]]
    for x in resumo(avisos):
        print("AVISO", x)
    for x in resumo(erros, 80):
        print("FALHA", x)
    print("pranchas: %d · falhas: %d · avisos: %d" % (len(files), len(set(erros)), len(set(avisos))))
    sys.exit(1 if erros else 0)


if __name__ == "__main__":
    main()
