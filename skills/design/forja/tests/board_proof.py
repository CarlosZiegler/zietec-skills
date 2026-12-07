# -*- coding: utf-8 -*-
"""Forja · abre um HTML do picker.py no Chromium e imprime o que a mesa faz (usado por tests/run.py).
Uso: python3 tests/board_proof.py <options.html>"""
import os, sys
from playwright.sync_api import sync_playwright

erros = []
with sync_playwright() as p:
    exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
    b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("console", lambda m: erros.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.goto("file://" + os.path.abspath(sys.argv[1])); pg.wait_for_timeout(900)
    st = lambda: pg.evaluate("({v: __seletor.vista(), z: __seletor.cam.z, x: __seletor.cam.x, n: __seletor.pecas.length})")
    if "--pieces" in sys.argv:
        pg.wait_for_timeout(1500)
        L = pg.evaluate("__seletor.lista().map(d => d.nome.split(' · ')[0])"); print("peças na pílula:", len(L), "· primeira:", L[0])
        cheio = pg.evaluate("__seletor.pecas.map(p => p.vh)")
        pg.locator("#pecas button", has_text="Botões").click(); pg.wait_for_timeout(600)
        d = pg.evaluate("__seletor.pecas.map(p => [p.vw, p.vh, p.falta])")
        print("Botões:", len(d), "recortes, todos menores que a opção inteira:", all(x[1] < c and x[0] < 800 for x, c in zip(d, cheio)), "· nenhuma faltando:", not any(x[2] for x in d))
        pg.keyboard.press("]"); pg.wait_for_timeout(300); print("] passa para:", pg.evaluate("__seletor.peca()"))
        q = pg.evaluate("[...document.querySelectorAll('.peca')].map(e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })")[2]
        pg.mouse.dblclick((q[0] + q[2]) / 2, (q[1] + q[3]) / 2); pg.wait_for_timeout(1200)
        print("duplo clique na 3, numa peça:", st()["v"] + ", rolada até a peça:", pg.evaluate("document.getElementById('f').contentWindow.scrollY > 100"))
        pg.keyboard.press("Escape"); pg.wait_for_timeout(400); pg.locator("#pecas button", has_text="Tudo").click(); pg.wait_for_timeout(500)
        print("Tudo volta à opção inteira:", pg.evaluate("__seletor.pecas.map(p => p.vh)") == cheio)
        b.close(); print("erros de console:", len(erros), *erros[:3]); sys.exit(0)
    if "--missing" in sys.argv:
        pid = sys.argv[sys.argv.index("--missing") + 1]; pg.wait_for_timeout(800)
        pg.evaluate("id => __seletor.escolhe(id)", pid); pg.wait_for_timeout(300)
        print("sem a peça " + pid + ":", pg.evaluate("__seletor.pecas.map(p => p.falta)")); b.close(); sys.exit(0)
    s = st(); print("abre em:", s["v"], "· peças:", s["n"])
    cx = pg.evaluate("[...document.querySelectorAll('.peca')].map(e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })")
    sobre = [(i, j) for i in range(len(cx)) for j in range(i + 1, len(cx))
             if not (cx[i][2] <= cx[j][0] or cx[j][2] <= cx[i][0] or cx[i][3] <= cx[j][1] or cx[j][3] <= cx[i][1])]
    print("sobreposições:", len(sobre), "· tudo na janela:", all(c[0] >= 0 and c[1] >= 0 and c[2] <= 1440 and c[3] <= 900 for c in cx))
    alturas = pg.evaluate("__seletor.pecas.map(p => p.h)"); print("altura cresce até o conteúdo:", max(alturas) > min(alturas))
    pg.keyboard.press("2"); pg.wait_for_timeout(200); print("tecla 2:", st()["v"], "·", pg.evaluate("document.querySelector('#pill button[aria-pressed=true]').textContent"))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200); print("Esc:", st()["v"])
    q = cx[3]; pg.mouse.dblclick((q[0] + q[2]) / 2, (q[1] + q[3]) / 2); pg.wait_for_timeout(300)
    print("duplo clique na 4:", st()["v"], "·", pg.evaluate("document.querySelector('#pill button[aria-pressed=true]').textContent"))
    pg.keyboard.press("m"); pg.wait_for_timeout(200); z0 = st()["z"]
    pg.mouse.move(700, 400); pg.keyboard.down("Control"); pg.mouse.wheel(0, -100); pg.keyboard.up("Control"); pg.wait_for_timeout(100)
    print("zoom com Ctrl + rolagem:", st()["z"] > z0)
    x0 = st()["x"]; pg.mouse.move(40, 40); pg.mouse.down(); pg.mouse.move(240, 140, steps=4); pg.mouse.up(); print("arrastar move:", round(st()["x"] - x0))
    pg.keyboard.press("0"); pg.wait_for_timeout(100); print("0 enquadra:", abs(st()["z"] - z0) < 1e-6)
    pg.locator(".peca .nome").nth(1).click(); pg.wait_for_timeout(150); print("clique no nome fica na mesa:", st()["v"])
    b.close()
print("erros de console:", len(erros), *erros[:3])
