# -*- coding: utf-8 -*-
"""Forja · preflight: what this machine has to run Forja, before starting (SKILL.md §0.0).

Checks what can be checked by script, on the machine where the build runs: Python and Playwright, a Chromium that opens,
Node, git, Pillow, the network to Google Fonts and GitHub, the local Codex CLI, what `extract-taste` and the product film
need (Node 18+ with Chromium; ffmpeg with libx264) and, as a warning, whether the third-party sources moved since the last
check (`third_party_check.py`; --no-third-party skips it). Writes state/preflight.json with the result, what each missing
item affects and the alternative. What only the agent sees (the artifacts tool and its types, the user's Chrome with
Mobbin logged in, the Appllama MCP, a connected computer with Codex, subagents) it adds to the same file with --agent
(see SKILL.md §0.0).

Usage: python3 scripts/preflight.py [--out state/preflight.json]
       python3 scripts/preflight.py --out state/preflight.json --agent mobbin=ok appllama=missing codex_remote=ok …
Exits with code 1 if something ESSENTIAL is missing (without it the package does not come out); the rest becomes a
question or an alternative.
"""
import argparse, importlib.util, json, os, shutil, subprocess, sys, urllib.request

ESSENTIAL, OPTIONAL, WARNING = "essential", "optional", "warning"   # warning: informs whoever maintains the skill; never becomes a question to the user


def sh(cmd, t=20):
    try:
        r = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=t)
        return r.returncode == 0, (r.stdout or r.stderr).strip().splitlines()[:1]
    except Exception as e:
        return False, [str(e)]


def net(url):
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0 (forja preflight)"})
        urllib.request.urlopen(req, timeout=8).read(64)
        return True, ""
    except Exception as e:
        return False, str(e)[:80]


def chromium():
    try:
        from playwright.sync_api import sync_playwright
    except Exception as e:
        return False, "playwright does not import: " + str(e)[:60]
    for exe in ("/usr/bin/google-chrome", None):
        if exe and not os.path.exists(exe):
            continue
        try:
            with sync_playwright() as p:
                b = p.chromium.launch(executable_path=exe, args=["--no-sandbox"]) if exe else p.chromium.launch()
                pg = b.new_page(); pg.set_content("<p>ok</p>"); ok = pg.inner_text("p") == "ok"; b.close()
                return ok, exe or "playwright's chromium"
        except Exception as e:
            last = str(e)[:80]
    return False, last


def third_party():
    """One `git ls-remote` per source of references/third-party.json. Returns (all up to date?, one-line summary)."""
    try:
        sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
        import third_party_check as T
        reg = json.load(open(T.REGISTRY, encoding="utf-8"))
        res = T.check(reg, argparse.Namespace(timeout=10, deep=False))
        c = T.summary(res)
        who = ", ".join(o["id"] for o, r in res if r["state"] == "moved")
        return not c.get("moved"), T.summary_line(res, True) + ((": " + who) if who else "")
    except Exception as e:
        return True, "not checked: " + str(e)[:60]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default="state/preflight.json")
    ap.add_argument("--no-third-party", action="store_true", help="does not check the third-party sources (some network calls, a few seconds)")
    ap.add_argument("--agent", nargs="*", default=[], help="key=ok|missing|no-login|skipped|alternative:<which> coming from the agent")
    a = ap.parse_args()
    items = []

    def add(key, ok, level, affects, alternative, detail=""):
        items.append(dict(key=key, ok=bool(ok), level=level, affects=affects, alternative=alternative, detail=detail))

    add("python", sys.version_info >= (3, 9), ESSENTIAL, "the whole engine", "install Python 3.9+", sys.version.split()[0])
    ok, det = chromium()
    add("chromium", ok, ESSENTIAL, "measuring the doc, the per-artboard gates, screenshots, the prototype",
        "pip install playwright --break-system-packages && python3 -m playwright install chromium", det)
    ok, det = sh("node --version")
    add("node", ok, ESSENTIAL, "checklogic.js and the context of the gates", "install Node 18+", det[0] if det else "")
    ok, det = sh("git --version")
    add("git", ok, OPTIONAL, "cloning the skill and saving the build", "download the files by hand", det[0] if det else "")
    add("pillow", importlib.util.find_spec("PIL") is not None, OPTIONAL, "contact sheets and WebP of the images",
        "pip install pillow --break-system-packages")
    ok, det = net("https://fonts.googleapis.com/css2?family=Inter")
    add("net_fonts", ok, OPTIONAL, "local fonts to measure with (fetch_fonts.py)", "system fonts when measuring; say so at delivery", det)
    ok, det = sh("git ls-remote https://github.com/CarlosZiegler/zietec-skills HEAD", 25)
    add("net_github", ok, OPTIONAL, "cloning the skill and reference skills", "use the local copy of the skill", (det[0][:12] if ok and det else (det[0] if det else "")))
    # installed is not enough: without a login, the images only fail at the end of the build (real case: a 15-minute code asked for at the end)
    if shutil.which("codex"):
        ok, det = sh("codex login status 2>&1", 20)
        logged = ok and det and not any(w in det[0].lower() for w in ("not logged", "no credentials", "unauth", "login required"))
        add("codex_local", logged, OPTIONAL, "generated images (4.6) on this machine",
            "installed but NOT LOGGED IN: `codex login --device-auth` now, in the preflight, with the link and the code sent to the user along with the question",
            "logged in" if logged else ("no login: " + (det[0] if det else "")))
    else:
        add("codex_local", False, OPTIONAL, "generated images (4.6) on this machine",
            "Codex on the user's computer (device_bash), `npm i -g @openai/codex` + login here, ChatGPT in their Chrome, or refined SVG + prompts.json",
            "not installed")
        # the bridge not reaching the user's computer is NOT "Codex unreachable": if the OpenAI hosts answer from here,
        # route 2 (install on this machine + login by code) works and comes BEFORE ChatGPT in Chrome (real case:
        # the route was skipped and 24 images were made by hand through Chrome)
        ok_a, _ = net("https://auth.openai.com")
        ok_n, det = sh("npm view @openai/codex version", 25)
        possible = ok_a and ok_n
        add("codex_cloud", False, OPTIONAL, "generated images (4.6) on this machine, with the user's account",
            ("POSSIBLE NOW: `npm i -g @openai/codex@latest` and `codex login --device-auth` truly in the background "
             "(the process has to stay alive until the user types the code); send the link and the code right away") if possible
            else "the OpenAI hosts or npm do not answer from here: ChatGPT in the user's Chrome, or prompts.json for them to run",
            "route 2 available: install and log in during the preflight" if possible else "route 2 unavailable")

    # measuring competitors by URL (extract-taste, site mode): Node 18+ and a Chromium on this machine
    okn, det = sh("node -p \"process.versions.node.split('.')[0]\"")
    major = int(det[0]) if okn and det and det[0].isdigit() else 0
    has_chrome = next((i["ok"] for i in items if i["key"] == "chromium"), False)
    add("extract_taste_site", major >= 18 and has_chrome, OPTIONAL, "measuring the competitors by URL with extract-taste (4.2), if the user approves installing the skill",
        "screenshots read as images + public CSS through WebFetch, with the eyeballed values marked with ≈; or run it on the user's computer",
        f"node {major or '?'}, chromium {'ok' if has_chrome else 'missing'} · in the cloud the shell may not reach the sites")
    # product film (filming-software) and video teaser: ffmpeg with libx264
    okf, det = sh("ffmpeg -hide_banner -encoders 2>/dev/null | grep -c libx264")
    add("ffmpeg_x264", okf and det and det[0].strip() not in ("", "0"), OPTIONAL, "product film and video teaser (10), only if the user asks for the video",
        "the storyboard (L-07) and teaser.json stay; the video comes later, on a machine with ffmpeg", "libx264 ok" if okf else "ffmpeg without libx264 or not installed")
    if not a.no_third_party:
        okt, det = third_party()
        add("third_party", okt, WARNING, "rules distilled from outside skills may be behind their source",
            "carry on with what is in the skill; whoever maintains Forja runs `third_party_check.py --deep`, re-reads and marks", det)

    agent = {}
    for kv in a.agent:
        if "=" in kv:
            k, v = kv.split("=", 1); agent[k.strip()] = v.strip()
    prev = {}
    if os.path.exists(a.out):
        try:
            prev = json.load(open(a.out)).get("agent", {})
        except Exception:
            prev = {}
    prev.update(agent)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    json.dump(dict(local=items, agent=prev), open(a.out, "w"), ensure_ascii=False, indent=1)

    print("preflight · build machine")
    for i in items:
        mark = "ok" if i["ok"] else ("MISSING" if i["level"] == ESSENTIAL else "warning" if i["level"] == WARNING else "missing")
        print(f"{mark:7} {i['key']:18} {i['detail'][:70]:70} " + ("" if i["ok"] else f"→ affects: {i['affects']}; alternative: {i['alternative']}"))
    if prev:
        print("from the agent: " + ", ".join(f"{k}={v}" for k, v in prev.items()))
    missing = [i["key"] for i in items if not i["ok"] and i["level"] == ESSENTIAL]
    print(("\nESSENTIAL missing: " + ", ".join(missing)) if missing else "\nessentials ok")
    sys.exit(1 if missing else 0)


if __name__ == "__main__":
    main()
