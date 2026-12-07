# -*- coding: utf-8 -*-
"""Forja · opens an HTML made by picker.py in Chromium and prints what the board does (used by tests/run.py).
Usage: python3 tests/board_proof.py <options.html> [--pieces | --missing <piece id>]"""
import os, sys
from playwright.sync_api import sync_playwright

errors = []
with sync_playwright() as p:
    exe = "/usr/bin/google-chrome" if os.path.exists("/usr/bin/google-chrome") else None
    b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()
    pg = b.new_page(viewport={"width": 1440, "height": 900})
    pg.on("console", lambda m: errors.append(m.text) if m.type == "error" else None)
    pg.on("pageerror", lambda e: errors.append(str(e)))
    pg.goto("file://" + os.path.abspath(sys.argv[1])); pg.wait_for_timeout(900)
    st = lambda: pg.evaluate("({v: __picker.view(), z: __picker.cam.z, x: __picker.cam.x, n: __picker.frames.length})")
    RECTS = "[...document.querySelectorAll('.frame')].map(e => { const r = e.getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; })"
    if "--pieces" in sys.argv:
        pg.wait_for_timeout(1500)
        L = pg.evaluate("__picker.list().map(d => d.name.split(' · ')[0])"); print("pieces in the pill:", len(L), "· first:", L[0])
        full = pg.evaluate("__picker.frames.map(p => p.vh)")
        pg.locator("#pieces button", has_text="Buttons").click(); pg.wait_for_timeout(600)
        d = pg.evaluate("__picker.frames.map(p => [p.vw, p.vh, p.missing])")
        print("Buttons:", len(d), "crops, all smaller than the whole option:", all(x[1] < c and x[0] < 800 for x, c in zip(d, full)), "· none missing:", not any(x[2] for x in d))
        pg.keyboard.press("]"); pg.wait_for_timeout(300); print("] moves to:", pg.evaluate("__picker.piece()"))
        q = pg.evaluate(RECTS)[2]
        pg.mouse.dblclick((q[0] + q[2]) / 2, (q[1] + q[3]) / 2); pg.wait_for_timeout(1200)
        print("double click on 3, on a piece:", st()["v"] + ", scrolled to the piece:", pg.evaluate("document.getElementById('f').contentWindow.scrollY > 100"))
        pg.keyboard.press("Escape"); pg.wait_for_timeout(400); pg.locator("#pieces button", has_text="All").click(); pg.wait_for_timeout(500)
        print("All goes back to the whole option:", pg.evaluate("__picker.frames.map(p => p.vh)") == full)
        b.close(); print("console errors:", len(errors), *errors[:3]); sys.exit(0)
    if "--missing" in sys.argv:
        pid = sys.argv[sys.argv.index("--missing") + 1]; pg.wait_for_timeout(800)
        pg.evaluate("id => __picker.choose(id)", pid); pg.wait_for_timeout(300)
        print("without the piece " + pid + ":", pg.evaluate("__picker.frames.map(p => p.missing)")); b.close(); sys.exit(0)
    s = st(); print("opens in:", s["v"], "· frames:", s["n"])
    cx = pg.evaluate(RECTS)
    overlaps = [(i, j) for i in range(len(cx)) for j in range(i + 1, len(cx))
                if not (cx[i][2] <= cx[j][0] or cx[j][2] <= cx[i][0] or cx[i][3] <= cx[j][1] or cx[j][3] <= cx[i][1])]
    print("overlaps:", len(overlaps), "· everything in the window:", all(c[0] >= 0 and c[1] >= 0 and c[2] <= 1440 and c[3] <= 900 for c in cx))
    heights = pg.evaluate("__picker.frames.map(p => p.h)"); print("height grows to the content:", max(heights) > min(heights))
    pressed = "document.querySelector('#pill button[aria-pressed=true]').textContent"
    pg.keyboard.press("2"); pg.wait_for_timeout(200); print("key 2:", st()["v"], "·", pg.evaluate(pressed))
    pg.keyboard.press("Escape"); pg.wait_for_timeout(200); print("Esc:", st()["v"])
    q = cx[3]; pg.mouse.dblclick((q[0] + q[2]) / 2, (q[1] + q[3]) / 2); pg.wait_for_timeout(300)
    print("double click on 4:", st()["v"], "·", pg.evaluate(pressed))
    pg.keyboard.press("m"); pg.wait_for_timeout(200); z0 = st()["z"]
    pg.mouse.move(700, 400); pg.keyboard.down("Control"); pg.mouse.wheel(0, -100); pg.keyboard.up("Control"); pg.wait_for_timeout(100)
    print("zoom with Ctrl + scroll:", st()["z"] > z0)
    x0 = st()["x"]; pg.mouse.move(40, 40); pg.mouse.down(); pg.mouse.move(240, 140, steps=4); pg.mouse.up(); print("drag moves:", round(st()["x"] - x0))
    pg.keyboard.press("0"); pg.wait_for_timeout(100); print("0 fits:", abs(st()["z"] - z0) < 1e-6)
    pg.locator(".frame .name").nth(1).click(); pg.wait_for_timeout(150); print("click on the name stays on the board:", st()["v"])
    b.close()
print("console errors:", len(errors), *errors[:3])
