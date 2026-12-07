# -*- coding: utf-8 -*-
# Forja · downloads fonts from Google Fonts for local use (measuring and screenshots in Chromium with no network).
# usage: python3 fetch_fonts.py "family=Space+Grotesk:wght@400..700&family=Martian+Mono:wght@400..600" build/fonts
# Writes <folder>/g.css (original), the woff2 files (f0.woff2, f1.woff2, …) and <folder>/local.css with relative url().
# Uses the user-agent of a current Chrome to receive woff2. Never turns TLS off (respects the environment's proxy/CA).
import os, re, sys, urllib.request

UA = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126.0 Safari/537.36"


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA})
    with urllib.request.urlopen(req, timeout=60) as r:
        return r.read()


def main():
    if len(sys.argv) < 3:
        sys.exit(__doc__ or "usage: fetch_fonts.py <css2 query> <folder>")
    query, out = sys.argv[1], sys.argv[2]
    os.makedirs(out, exist_ok=True)
    css = get("https://fonts.googleapis.com/css2?" + query.lstrip("?") + ("" if "display=" in query else "&display=swap")).decode()
    open(os.path.join(out, "g.css"), "w").write(css)
    urls, n = {}, 0
    for u in re.findall(r"url\((https://[^)]+\.woff2)\)", css):
        if u not in urls:
            name = f"f{n}.woff2"; n += 1
            open(os.path.join(out, name), "wb").write(get(u))
            urls[u] = name
    local = re.sub(r"url\((https://[^)]+\.woff2)\)", lambda m: "url(" + urls[m.group(1)] + ")", css)
    open(os.path.join(out, "local.css"), "w").write(local)
    print("fonts:", n, "files in", out)


if __name__ == "__main__":
    main()
