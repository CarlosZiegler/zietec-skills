# -*- coding: utf-8 -*-
"""Forja · gate tests. Generates the test product (tests/fixture.py), runs each script and checks two things:
every planted defect shows up, and the good artboards (Main, M-List, M-Detail, Badge) get no FAIL.
The v2.17 tests use the mini products of tests/fixture_v217.py (fonts, coherence, batches and the gate fixes).
The v3.1 ones use those of tests/fixture_v31.py (taste block, picker board, 1:1 comparison, third-party registry).

Usage: python3 tests/run.py [work folder]   (default /tmp/forja-tests; exits with code 1 if any test fails)
Run it after touching any script. Takes ~2 min (shift_check opens Chromium for each control).
"""
import os, re, shutil, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
S = os.path.join(HERE, "..", "scripts")
W = sys.argv[1] if len(sys.argv) > 1 else "/tmp/forja-tests"
GOOD = ("Main.dc.html", "M-List.dc.html", "M-Detail.dc.html", "Badge.dc.html")
ok_all = True
done = [0, 0]


def run(cmd):
    r = subprocess.run(cmd, shell=True, capture_output=True, text=True, cwd=W)
    return r.returncode, r.stdout + r.stderr


def test(name, cmd, code, must=(), must_not=()):
    global ok_all
    rc, out = run(cmd)
    errors = []
    if code is not None and rc != code:
        errors.append(f"code {rc}, expected {code}")
    for p in must:
        if not re.search(p, out, re.M):
            errors.append("missing: " + p)
    for p in must_not:
        m = re.search(p, out, re.M)
        if m:
            errors.append("should not be there: " + m.group(0)[:100])
    done[0] += 1; done[1] += bool(errors)
    print(("ok   " if not errors else "FAIL ") + " " + name)
    for e in errors:
        print("      " + e)
    if errors:
        print("      --- output ---\n" + "\n".join("      " + x for x in out.strip().splitlines()[-15:]))
        ok_all = False


shutil.rmtree(W, ignore_errors=True)
subprocess.run([sys.executable, os.path.join(HERE, "fixture.py"), W], check=True, capture_output=True)
v217 = subprocess.run([sys.executable, os.path.join(HERE, "fixture_v217.py"), W], check=True, capture_output=True, text=True).stdout
HAS_FONT = "good case: yes" in v217
subprocess.run([sys.executable, os.path.join(HERE, "fixture_v31.py"), W], check=True, capture_output=True)
P, B = "project", "build"
good = "|".join(re.escape(x) for x in GOOD)

test("preflight", f"python3 {S}/preflight.py --out state/preflight.json --agent mobbin=missing", 0,
     [r"essentials ok", r"mobbin=missing", r"^(ok|missing)\s+extract_taste_site", r"^(ok|missing)\s+ffmpeg_x264", r"^(ok|warning)\s+third_party\s+(\d+ sources watched|not checked)"], [r"^missing\s+third_party"])
test("preflight --no-third-party does not check the sources", f"python3 {S}/preflight.py --out state/pf2.json --no-third-party", 0, [r"essentials ok"], [r"third_party"])
test("prototype: broken link and runtime error", f"python3 {S}/prototype.py {P} --out out/prototype.html --title Test --check --clicks --json state/prototype.json", 1,
     [r"FAIL broken-link\s+M-Bad\.dc\.html → M-Missing\.dc\.html", r"FAIL runtime-error\s+M-Bad\.dc\.html: .*failure on purpose",
      r"INFO \d+ screen\(s\) the entry does not reach: .*M-Orphan", r"^2 FAIL"], [rf"FAIL \S+\s+({good})"])
test("prototype: --lang filters the language", f"python3 {S}/prototype.py {P} --out out/p-en.html --lang en --only Doc", 0, [r"· 1 screens"])
test("shift_check: planted shifts", f"python3 {S}/shift_check.py {P} --wait 1500 --only 'Main|M-'", 1,
     [r"FAIL control-resized\s+M-Bad\.dc\.html: “Copy”", r"FAIL control-moved\s+M-Bad\.dc\.html: “Send”",
      r"FAIL load-shift\s+M-Bad\.dc\.html: CLS"], [rf"FAIL \S+\s+({good})"])
test("slop_check: rules from the Contra benchmark", f"python3 {S}/slop_check.py {P} --radii 12,20,28,999", 1,
     [r"FAIL eyebrow\s+1\s+M-Bad", r"FAIL italic-in-title\s+1\s+M-Bad", r"FAIL arrow-in-link\s+1\s+M-Bad", r"WARN numbered-section\s+1\s+Pitch-01"],
     [rf"FAIL (eyebrow|italic-in-title|arrow-in-link)\s+\d+\s+({good})"])
test("translation_check: German names in the EN and PT doc", f"python3 {S}/translation_check.py {P} --screen-base en --keep state/do_not_translate.txt", 1,
     [r"Kasualienverwaltung.*in the EN file", r"Dienstplanung für Ehrenamtliche.*in the PT file", r"^4 FAIL"],
     [r"ChurchDesk|DSGVO|Albuquerque|Service calendar|Agenda de cultos|Gottesdienstkalender"])
test("laws_check: example in disguise and rule without a law", f"python3 {S}/laws_check.py {B}/laws.py --min 2 --md {B}/handoff/LAWS.md --product Test", 1,
     [r"FAIL law-is-example\s+L-02", r"FAIL rule-without-law\s+RN-02", r"WARN unknown-term\s+L-02: Made-up Word", r"written"],
     [r"\S+\s+L-01:"])
test("laws_check: LAWS.md generated", f"grep -c '^## L-0' {B}/handoff/LAWS.md", 0, [r"^2"])
test("picker: 2 variants", f"python3 {S}/picker.py out/options.html out/prototype.html:One out/p-en.html:Two --recommended 1", 0, [r"2 variants"])
# the older gates keep running on the test artboards
test("images_check: landing without an image, with Codex ok", f"echo '{{\"agent\":{{\"codex\":\"ok\"}}}}' > state/pf_ok.json && python3 {S}/images_check.py {P} --preflight state/pf_ok.json", 1,
     [r"FAIL no-image\s+Main\.dc\.html: landing", r"FAIL no-image\s+Pitch-01\.dc\.html"])
test("images_check: without Codex, with the user's choice, it becomes a warning", f"echo '{{\"agent\":{{\"codex\":\"skipped\",\"codex_choice\":\"skip\"}}}}' > state/pf_no.json && python3 {S}/images_check.py {P} --preflight state/pf_no.json", 0,
     [r"WARN no-image\s+Main\.dc\.html", r"^0 FAIL"])
test("slop_check: automatic hyphen in a title", f"python3 {S}/slop_check.py {P} --radii 12,20,28,999", 1, [r"WARN hyphen-in-title\s+1\s+M-Bad"])
test("checklogic.js (fake event on the handlers)", f"node {S}/checklogic.js {P}", 1, [r"M-Bad\.dc\.html error running the handlers: failure on purpose", r"PROBLEMS 1$"], [rf"({good}) "])
test("holes_check", f"python3 {S}/holes_check.py {P}/*.dc.html", 0)
test("overlap_check", f"python3 {S}/overlap_check.py {P}/Main.dc.html {P}/M-List.dc.html", None, [r"FAIL|fail|ok|OK|0"])

test("bars_check", f"python3 {S}/bars_check.py {P} --only 'Main|M-'", 0, [r"failures: 0"])
test("trunc_check", f"python3 {S}/trunc_check.py {P} --only 'Main|M-'", 0, [r"clipped: 0"])
test("i18n_check", f"python3 {S}/i18n_check.py {B}/laws.py", 0, [r"fail: 0"])

# ---------------------------------------------------------------- v2.17
FP = "fonts/project"
# fonts: relative and absolute paths give the same result; a folder that does not exist, a missing file and a corrupted
# file stop the gate with a message (code 2) instead of measuring with the fallback font
if HAS_FONT:
    for g, end in (("bars", r"failures: 0"), ("trunc", r"clipped: 0")):
        test(f"fonts: {g}_check with a relative path", f"python3 {S}/{g}_check.py {FP} --fonts fonts/fonts-ok", 0, [r"^fonts   .*fonts-ok: loaded on the 1 artboards that use them", end])
        test(f"fonts: {g}_check with an absolute path", f"python3 {S}/{g}_check.py {FP} --fonts {W}/fonts/fonts-ok", 0, [r"^fonts   .*fonts-ok: loaded on the 1 artboards that use them", end])
    test("fonts: overlap_check with a relative FORJA_FONTS", f"FORJA_FONTS=fonts/fonts-ok python3 {S}/overlap_check.py {FP}/F-Font.dc.html", 0, [r"loaded on the 1 artboards", r"fail: 0"])
    test("fonts: shift_check with a relative path", f"python3 {S}/shift_check.py {FP} --fonts fonts/fonts-ok --wait 800", 0, [r"loaded on the 1 artboards", r"^0 FAIL"])
    test("fonts: screenshots with a relative path", f"python3 {S}/screenshots.py f={FP} --out out/screenshots-fonts --fonts fonts/fonts-ok", 0, [r"loaded on the 1 artboards", r"screenshots: 1"])
else:
    print("skipped fonts: good case (no .ttf font on the system to copy)")
for g in ("bars", "trunc"):
    test(f"fonts: {g}_check with a folder that does not exist", f"python3 {S}/{g}_check.py {FP} --fonts fonts/does-not-exist", 2, [r"FONTS   the fonts folder does not exist: .*/fonts/does-not-exist", r"gate stopped"], [r"artboards: \d"])
test("fonts: overlap_check with a folder that does not exist", f"FORJA_FONTS=fonts/does-not-exist python3 {S}/overlap_check.py {FP}/F-Font.dc.html", 2, [r"FONTS   the fonts folder does not exist"])
test("fonts: shift_check with a folder that does not exist", f"python3 {S}/shift_check.py {FP} --fonts fonts/does-not-exist", 2, [r"FONTS   the fonts folder does not exist"])
test("fonts: file declared in local.css does not exist", f"python3 {S}/bars_check.py {FP} --fonts fonts/fonts-missing", 2, [r"FONTS   1 font file\(s\) declared in .* do not exist: f0\.ttf"])
test("fonts: corrupted file does not load (document.fonts)", f"python3 {S}/trunc_check.py {FP} --fonts fonts/fonts-bad", 2,
     [r"FONTS   F-Font\.dc\.html: .*(did not load: forja test|none of its faces loaded)", r"1 of 1 artboards rendered without a font declared"])
test("fonts: without --fonts the gate warns and measures", f"python3 {S}/bars_check.py {FP}", 0, [r"WARNING no --fonts", r"failures: 0"])
# gate fixes
XP = "extras/project"
test("trunc_check: screen-reader-only text and a closed <details> are not clipping", f"python3 {S}/trunc_check.py {XP} --only X-Hidden", 0, [r"artboards: 1 clipped: 0"])
test("trunc_check: real clipping is still caught", f"python3 {S}/trunc_check.py {XP} --only X-Clip", 1, [r"CLIPPED X-Clip\.dc\.html \| .*Week 2 of 4"])
test("bars_check and overlap_check: a closed <details> does not count", f"python3 {S}/bars_check.py {XP} --only X-Hidden && python3 {S}/overlap_check.py {XP}/X-Hidden.dc.html", 0, [r"failures: 0", r"fail: 0"])
test("shift_check: data-shift=\"intentional\" also holds on load", f"python3 {S}/shift_check.py shift/project --wait 1500", 1,
     [r"FAIL load-shift\s+X-Shift\.dc\.html: CLS", r"INFO declared-shift\s+X-Shift-declared\.dc\.html", r"^1 FAIL"], [r"FAIL load-shift\s+X-Shift-declared"])
test("check_links: reserved prefix, one declared language and a switcher outside the convention", f"python3 {S}/check_links.py links/project --langs pt,en --screen-base pt", 1,
     [r"in the naming convention \(Main, M-, D-, Pitch-, Doc-\) 3 · outside the convention with a switcher 2 · single language \(links only\) 2 · problems 2",
      r"✗ D-Dark\.dc\.html no PT · EN switcher \(Main, M- and D- are names reserved", r"✗ EB-001-EN\.dc\.html switcher PT should lead to EB-001\.dc\.html"],
     [r"✗ D-Theme", r"✗ Main", r"✗ EB-002"])
test("slop_check: 4,000-row table in under 10 s", f"timeout 10 python3 {S}/slop_check.py slop/project --only PAR-", 0, [r"slop_check · 1 artboards"])
test("slop_check --base-css: screen class that repeats a kit name", f"python3 {S}/slop_check.py slop/project --only S- --base-css slop/kit_base.css", 0,
     [r"WARN class-collides-with-kit\s+1\s+S-Collide\.dc\.html: \.lnk"], [r"class-collides-with-kit.*S-Prefix"])
test("images_check: package inventory with a single canvas becomes one finding", f"python3 {S}/images_check.py figures/panel/project --preflight figures/state/preflight.json --figures figures/state/figures.json", 1,
     [r"FAIL figure-from-another-canvas .*8 of 10 artboards of the inventory are not in the folders passed", r"^1 FAIL"], [r"figure-without-artboard"])
test("images_check: with the folders of every canvas it passes", f"python3 {S}/images_check.py figures/panel/project figures/app/project --preflight figures/state/preflight.json --figures figures/state/figures.json", 0, [r"^0 FAIL"])
test("sources_check: keeper with two meanings and left-out without a reason", f"python3 {S}/sources_check.py --state fstate/state --project fstate/app/project", 1,
     [r"FAIL keeper-with-two-meanings\s+g2", r"FAIL left-out-without-reason\s+x2", r"FAIL feature-without-screen\s+F-02", r"left out: 2"], [r"left-out-without-reason\s+x1", r"keeper-gone\s+g1"])
test("sources_check --surface: the feature of another surface stays pending", f"python3 {S}/sources_check.py --state fstate/state --project fstate/app/project --surface app", 1,
     [r"pending outside app: 0 old artboards and 1 features"], [r"feature-without-screen"])
E = f"python3 {S}/delivery_check.py --ws delivery --project delivery/project"
test("delivery_check --phase start: what belongs to the first stage", f"python3 {S}/delivery_check.py --ws delivery --phase start", 1,
     [r"phase start", r"FAIL step-without-record\s+visual-references", r"FAIL step-without-record\s+taste: build/taste\.md is missing", r"FAIL step-without-record\s+single-source", r"FAIL step-without-record\s+progress"],
     [r"simplify", r"gridlines", r"no-evaluation", r"step-without-record\s+(preflight|log|laws):"])
test("delivery_check --sections with no value uses the default list", f"{E} --sections", 1, [r"FAIL landing-incomplete\s+Main\.dc\.html: missing the section how-it-works, differentiator, faq, final-cta"], [r"expected one argument"])
test("delivery_check --sections with a list and empty", f"{E} --sections hero,plans; {E} --sections ''", 1, [r"items measured"], [r"landing-incomplete"])
test("delivery_check: artboard over the limit, backstage sentence and first-stage step", f"{E}", 1,
     [r"FAIL artboard-too-tall\s+X-Tall\.dc\.html: 9000 px \(limit 8000\): split it in two", r"FAIL draft-on-screen\s+X-Backstage\.dc\.html: backstage sentence",
      r"visual-references: .* belongs to the first stage", r"FAIL step-without-record\s+coherence: state/coherence\.json is missing"])
# coherence across screens
CK = f"python3 {S}/coherence_check.py"
test("coherence_check: coherent mini product passes and measures", f"{CK} --ws coh-ok --json coh-ok/state/coherence.json && grep -c '\"fail\": 0' coh-ok/state/coherence.json", 0,
     [r"coherence_check · 7 artboards in 2 folder\(s\) · 3 people · 2 flows \(6 steps\) · \d{2,} facts measured", r"^0 FAIL, 0 WARN", r"product rules"], [r"^(FAIL|WARN) "])
BAD = [r"flow-missing-artboard\s+A-Receipt", r"flow-person\s+A-Paid: 01-buy, step 3: the flow follows “ana” and the artboard belongs to “bia”", r"flow-role\s+P-Replied",
       r"flow-state\s+P-Replied: .*“Responder” could not be here yet", r"flow-state\s+P-Record: .*“Pago em 10 mar” is missing", r"flow-click\s+A-Paid: .*there is no “Pagar R\$ 1\.200”",
       r"flow-device\s+02-front-desk: the flow mixes widths \[390, 1440\]", r"flow-no-after\s+03-no-after",
       r"value-outside-facts\s+A-Pay: R\$ 1\.300", r"date-outside-facts\s+P-Record: 11 mar", r"installment-x-total\s+A-Plans: 6x of 215\.00 = 1290\.00",
       r"percent-x-base\s+A-Pay: 10% of 1200\.00 = 120\.00", r"weekday\s+A-Paid: “ter, 15 mar”", r"counters\s+P-Queue: “queue” shows different numbers on the same screen",
       r"counters\s+P-Queue: .*and the screen lists 2 item", r"sum\s+P-Queue: “day”: the 2 parts add up to 1980\.00 and the total on the screen is 2080\.00",
       r"indiscreet-notice\s+N-Notice: notice with the name “Ana Souza” next to sensitive data \(health", r"role-x-data\s+P-Record: the role “Recepção” does not see “health”",
       r"role-x-data\s+P-Record: the role “Recepção” only sees “documents” on a condition", r"unknown-scenario\s+A-Extra", r"rate-without-period\s+(app/)?A-Plans"]
test("coherence_check: one planted error of each family is caught", f"{CK} --ws coh-bad --json coh-bad/state/coherence.json", 1, [r"^FAIL " + x for x in BAD],
     [r"role-x-data\s+P-Queue", r"indiscreet-notice\s+P-"])
test("coherence_check: no scenarios.py is a failure, not 0 FAIL", f"{CK} --ws delivery", 1, [r"FAIL no-single-source"])
test("delivery_check reads state/coherence.json", f"mkdir -p delivery/state && cp coh-bad/state/coherence.json delivery/state/ && {E}", 1, [r"FAIL coherence-open\s+state/coherence\.json with \d+ FAIL"])
# the evaluation screenshots come from the same list of flows, and the evaluator's report is not erased
AV = "coh-ok/out/evaluation-app"
test("screenshots --flows: one folder per flow, every step, TASK.md and README.md",
     f"mkdir -p {AV}/01-buy && echo report > {AV}/EVALUATION.md && echo old > {AV}/01-buy/09.png && python3 {S}/screenshots.py app=coh-ok/app/project --flows coh-ok/build/scenarios.py --out {AV} "
     f"&& ls {AV} {AV}/01-buy && cat {AV}/EVALUATION.md {AV}/01-buy/TASK.md && grep -c '01-buy' {AV}/README.md", 0,
     [r"01-buy · 3 screenshots", r"flows: 1 · screenshots: 3", r"^01\.png$", r"^03\.png$", r"^report$", r"Você quer o pacote de 4 consultas", r"^TASK\.md$"], [r"^09\.png$", r"02-front-desk"])
test("screenshots --flows --before keeps the previous screenshots", f"python3 {S}/screenshots.py app=coh-ok/app/project --flows coh-ok/build/scenarios.py --out {AV} --before && ls {AV}/before/01-buy", 0, [r"^01\.png$", r"^03\.png$"])
# publishing in batches
L = f"python3 {S}/batch.py --ws batch app"
test("batch: the batch's canvas.json only points to what goes up in it", f"{L} l1 --n 2 > batch/l1.json && python3 -c \"import json; c=json.load(open('batch/tmp/pub/app-l1/canvas.json')); f=json.load(open('batch/l1.json')); print('boards', sorted(c['boards'])); print('order', c['order']); print('pages', [p['id'] for p in c['pages']]); print('notes', sorted(c['notes'])); print('files', [x['as'] for x in f])\"", 0,
     [r"boards \['L-1\.dc\.html', 'L-2\.dc\.html'\]", r"pages \['mobile'\]", r"notes \['n1'\]", r"files \['project/L-1\.dc\.html', 'project/L-2\.dc\.html', 'project/ds/tokens\.json', 'project/canvas\.json'\]"])
test("batch: --mark writes version, sha and batch to state/published.json", f"{L} l1 --mark 1111-aaaa && python3 -c \"import json; d=json.load(open('batch/state/published.json')); print(d['canvases']['app']['version'], len(d['canvases']['app']['files']), d['batches'][0]['batch'], len(d['batches'][0]['sha']))\"", 0,
     [r"marked · app · batch l1 · version 1111-aaaa · 4 files · live: 2 artboards · left to upload: 4", r"^1111-aaaa 4 l1 4$", r"note it now in the project changelog"])
test("batch: the second batch takes the rest and the whole canvas", f"{L} l2 --n 10 > batch/l2.json && {L} l2 --mark 2222-bbbb && {L} --verify", 0,
     [r"live: 6 artboards · left to upload: 0", r"the disk matches what was published"])
test("batch: fixing one artboard uploads only it, without canvas.json", f"cp -r batch/app/project batch/copy && sed -i 's/Screen 3/Screen 3 fixed/' batch/app/project/L-3.dc.html && {L} --verify --copy batch/copy; {L} fix --ids L-3 && {L} fix --mark 3333-cccc && {L} --verify && python3 {S}/batch.py --ws batch --status", 0,
     [r"changed since publishing \(1\): L-3\.dc\.html", r"against the copy batch/copy: 1 file\(s\) differ: L-3\.dc\.html", r'^\[\{"as": "project/L-3\.dc\.html", "path": "[^"]+"\}\]$',
      r"marked · app · batch fix · version 3333-cccc · 1 files", r"app: version 3333-cccc · 6 artboards live · last batch fix"])

# ---------- v3.1: taste block, picker board, 1:1 comparison and third-party registry
G = f"python3 {S}/taste_check.py"
test("taste_check: 5 good blocks pass", f"{G} taste/good.md --min 5 --json state/taste.json && python3 -c \"import json; d=json.load(open('state/taste.json')); print('json', d['blocks'], d['fail'])\"", 0,
     [r"5 block\(s\): 1 · Coral and ink", r"^0 FAIL, 0 WARN · items measured: 35$", r"^json 5 0$"])
test("taste_check: one defect of each kind", f"{G} taste/bad.md --min 5", 1,
     [r"FAIL missing-blocks\s+taste/bad\.md: 3 taste block", r"FAIL rules-count\s+1 · Vague: 2 rule", r"FAIL rule-without-number\s+1 · Vague: “Heavy titles",
      r"FAIL rule-with-coordinate\s+1 · Vague: “Button at x = 752", r"FAIL empty-avoid\s+1 · Vague", r"FAIL missing-swaps\s+2 · Copy:", r"FAIL same-options\s+3 · Copy again: same rules as “2 · Copy”", r"^7 FAIL"],
     [r"FAIL \S+\s+3 · Copy again: (?!same)"])
test("taste_check: block inside a string of options.py, with the field name", f"{G} taste/options.py", 0, [r"1 block\(s\): Coral and ink", r"^0 FAIL"])
test("taste_check: DESIGN.md without a block is a failure, not 0 FAIL", f"{G} taste/no-block.md --min 1", 1, [r"FAIL missing-blocks", r"items measured: 0"])
M = " ".join(f"board/{i}.html:Option-{i}" for i in range(1, 6))
test("picker: opens on the board and the markers inside a variant do not break the page", f"python3 {S}/picker.py out/board.html {M} --recommended 3 && python3 {HERE}/board_proof.py out/board.html", 0,
     [r"5 variants · opens in: board", r"^opens in: board · frames: 5$", r"^overlaps: 0 · everything in the window: True$", r"^height grows to the content: True$", r"^key 2: single · 2 · Option-2",
      r"^Esc: board$", r"^double click on 4: single · 4 · Option-4", r"^zoom with Ctrl \+ scroll: True$", r"^drag moves: 200$", r"^0 fits: True$", r"^click on the name stays on the board: board$", r"^console errors: 0"])
test("picker --open single and a single variant", f"python3 {S}/picker.py out/s2.html board/1.html:One board/2.html:Two --open single; python3 {S}/picker.py out/s1.html board/1.html:One", 0,
     [r"2 variants · opens in: single", r"1 variants · opens in: single"])
PC = f"python3 {S}/parity_check.py --old par31/v1/project --new par31/v2/project"
test("parity_check without --compared stays as it was", f"{PC} --map par31/state/none.json", 0, [r"kept: 4", r"problems: 0"], [r"compared"])
test("parity_check --compared: kept artboard without a comparison", f"{PC} --map par31/state/none.json --compared", 1, [r"FAIL no-comparison: v1/A", r"compared 1:1: 0 of 4", r"problems: 4"])
test("parity_check --compared: loss without an owner", f"{PC} --map par31/state/bad.json --compared", 1, [r"FAIL comparison-without-owner: v1/C with compared='loss'", r"compared 1:1: 2 of 4 · outside the sample: 1", r"problems: 1"])
test("parity_check --compared: everything with an owner passes", f"{PC} --map par31/state/good.json --compared", 0, [r"compared 1:1: 3 of 4 · outside the sample: 1", r"problems: 0"])
TC = f"python3 {S}/third_party_check.py --registry third-party/reg.json"
test("third_party_check: who moved, who does not answer and who is not watched", f"{TC} --strict", 1,
     [r"^moved\s+outside\s+local/outside\s+[0-9a-f]{7} → [0-9a-f]{7}", r"^no-answer\s+gone", r"^up-to-date\s+uptodate", r"3 sources watched · 1 up to date · 1 need a re-read · 1 no answer · run with --deep"], [r"muted"])
test("third_party_check --deep: commit outside the paths does not ask for a re-read", f"{TC} --deep --strict", 0, [r"^moved-outside\s+outside\s+local/outside\s+1 commit\(s\), none in the watched paths", r"0 need a re-read · 1 moved outside the paths"])
test("third_party_check --deep: commit in the watched path asks for a re-read and says where Forja uses it", f"sh third-party/inside.sh && {TC} --deep --strict", 1,
     [r"^moved-in-paths\s+outside\s+local/outside\s+1 commit\(s\) in skills/x \(of 2 in total\)", r"x: new rule", r"used in: a\.md", r"2 need a re-read"])
test("third_party_check --mark writes the checked commit", f"{TC} --mark outside && {TC} && {TC} --table", 0,
     [r"^marked · outside · [0-9a-f]{7} → [0-9a-f]{7} · checked on \d{4}-\d\d-\d\d", r"^up-to-date\s+outside", r"\| \[local/outside\]\(.*\) \| MIT \| distilled \|"])
test("third_party_check: the skill's registry is valid JSON, with no repeated id and 40-digit commits",
     f"python3 -c \"import json,re; d=json.load(open('{S}/../references/third-party.json')); o=d['sources']; ids=[x['id'] for x in o]; print('sources', len(o), 'unique ids', len(set(ids))==len(ids), 'commits', all(re.fullmatch('[0-9a-f]{{40}}', x['commit']) for x in o), 'fields', all(all(k in x for k in ('repo','license','use','paths','what','where','reviewed')) for x in o))\"", 0,
     [r"^sources \d+ unique ids True commits True fields True$"])

# ---------- v3.2: options in real pieces, comparison by piece, guide and static site
PK = f"python3 {S}/pieces_check.py"
test("options_template generates the 5 options and pieces_check passes", f"python3 {S}/options_template.py pieces/ok && {PK} pieces/ok/*.html --json state/pieces.json && python3 -c \"import json; d=json.load(open('state/pieces.json')); print('json', len(d['options']), d['fail'], d['measured'] > 0)\"", 0,
     [r"written pieces/ok/5-house\.html · 13 pieces", r"pieces_check · 5 option\(s\) · pieces per option: 13, 13, 13, 13, 13", r"^0 FAIL, 0 WARN", r"^json 5 0 True$"])
test("pieces_check: one defect of each kind", f"{PK} pieces/bad/*.html", 1,
     [r"FAIL missing-options\s+-: 2 option", r"FAIL missing-piece\s+1-a\.html: without the piece `signature`", r"FAIL different-set\s+2-b\.html: only in 1-a\.html: navigation", r"FAIL piece-without-name\s+1-a\.html · palette",
      r"FAIL empty-piece\s+1-a\.html · type", r"FAIL missing-states\s+1-a\.html · actions: 1 state", r"FAIL no-real-control\s+1-a\.html · fields", r"FAIL generic-text\s+1-a\.html · actions: “Button”",
      r"FAIL placeholder-image\s+1-a\.html · card", r"FAIL motion-without-reduction\s+1-a\.html", r"WARN different-data\s+2-b\.html · list"])
test("pieces_check --web requires the screen at 1440", f"{PK} pieces/ok/*.html --web", 1, [r"FAIL missing-piece\s+1-leaf-and-ink\.html: without the piece `web`", r"scope with web"])
MO = " ".join(f"pieces/ok/{n}:Option-{n[0]}" for n in ("1-leaf-and-ink.html", "2-tangerine-and-petrol.html", "3-greenhouse-editorial.html", "4-humid-night.html", "5-house.html"))
test("picker: comparison by piece crops each option to the chosen piece", f"python3 {S}/picker.py out/pieces.html {MO} --width 1380 && python3 {HERE}/board_proof.py out/pieces.html --pieces", 0,
     [r"^pieces in the pill: 13 · first: Key screen$", r"^Buttons: 5 crops, all smaller than the whole option: True · none missing: True$", r"^\] moves to: fields$",
      r"^double click on 3, on a piece: single, scrolled to the piece: True$", r"^All goes back to the whole option: True$", r"^console errors: 0"])
test("picker: option without the chosen piece shows the notice", f"python3 {S}/picker.py out/pieces2.html pieces/ok/1-leaf-and-ink.html:One pieces/bad/1-a.html:Two && python3 {HERE}/board_proof.py out/pieces2.html --missing signature", 0,
     [r"^without the piece signature: \[False, True\]$"])
test("delivery_check reads state/pieces.json", f"mkdir -p delivery/state && echo '{{\"fail\": 2, \"measured\": 9}}' > delivery/state/pieces.json && python3 {S}/delivery_check.py --ws delivery --phase start; "
     f"echo '{{\"waived\": \"product started on v3.0\"}}' > delivery/state/pieces.json && python3 {S}/delivery_check.py --ws delivery --phase start", 1,
     [r"FAIL pieces-open\s+state/pieces\.json with 2 FAIL", r"WARN pieces-waived\s+state/pieces\.json waives"], [r"step-without-record\s+pieces"])
test("guide: generates the HTML and the markdown from the data, and the one written in the skill is up to date", f"python3 {S}/guide.py --out guide --diagrams guide/d && python3 {S}/guide.py --check && grep -o 'data-role=\"rail\"' guide/d/stages.html | wc -l && grep -o 'class=\"spoke\"' guide/d/cycle.html | wc -l && grep -c '^### 0' guide/GUIDE.md", 0,
     [r"written guide/guide\.html and GUIDE\.md · Forja v[\d.]+ · 7 stages · \d+ sources · \d+ scripts", r"^guide up to date$", r"^7\n6\n7$"])
test("guide: every source of the registry shows up with license and use, and every script with its sentence",
     f"python3 -c \"import json,re; t=json.load(open('{S}/../references/third-party.json')); h=open('guide/guide.html').read(); m=open('guide/GUIDE.md').read(); import os; sc=[f for f in os.listdir('{S}') if f.endswith(('.py','.js')) and not f.startswith('_')]; print('sources', all(o['repo'] in h and o['repo'] in m for o in t['sources']), 'scripts', all('<code>'+f+'</code>' in h for f in sc), 'no empty sentence', '<td></td>' not in h)\"", 0,
     [r"^sources True scripts True no empty sentence True$"])
test("site: the package as a static site, with index, one viewer per canvas, handoff and guide",
     f"mkdir -p build/handoff out && echo '# DESIGN' > build/handoff/DESIGN.md && echo '# AGENTS' > build/handoff/AGENTS.md && cp out/pieces.html out/options.html && python3 {S}/site.py --ws . --canvas app=project --title Test --out site && ls site site/handoff && python3 -c \"import json; d=json.load(open('state/site.json')); print('site', d['canvases'][0]['name'], d['canvases'][0]['artboards'] > 5, d['extras'], sorted(set(d['handoff']) & set(['AGENTS.md', 'DESIGN.md'])))\" && grep -c 'href=\"app.html\"' site/index.html", 0,
     [r"^app\s+\d+ artboards · written", r"site in site/index\.html · 1 canvas", r"^index\.html$", r"^app\.html$", r"^options\.html$", r"^guide\.html$", r"^AGENTS\.md$",
      r"^site app True \['options\.html', 'guide\.html'\] \['AGENTS\.md', 'DESIGN\.md'\]$", r"^1$"])
test("site --check repeats the navigation check and fails on a broken link", f"python3 {S}/site.py --ws . --canvas app=project --title Test --out site2 --check", 1, [r"FAILED", r"broken-link"])

# ---------- v4.1: fast mode and timing
def fast_ws(name, screens=3, records=("preflight.json", "forja-log.md", "progress.md", "timing.json"), mode="fast"):
    """A minimal fast workspace: the mode, the records fast mode asks for and a few screens telling one story."""
    ws = os.path.join(W, name)
    shutil.rmtree(ws, ignore_errors=True)
    for d in ("state", "build", "project"):
        os.makedirs(os.path.join(ws, d))
    wr = lambda rel, txt: open(os.path.join(ws, rel), "w", encoding="utf-8").write(txt)
    wr("state/mode.json", '{"mode": "%s"}' % mode)
    for r in records:
        wr("state/" + r, "{}" if r.endswith(".json") else "# record\n")
    wr("build/visual_references.py", 'REFS = ["https://a.example", "https://b.example", "https://c.example"]\n')
    wr("build/design_brief.py", "DECISIONS = {}\n")
    wr("build/lenses.md", "# Lenses: checkout\n")
    wr("project/Main.dc.html", '<x-dc><div data-index-page data-one-language>Index</div></x-dc>')
    for i in range(screens):
        wr(f"project/M-S{i:02d}.dc.html", '<x-dc><div data-scenario="ana" data-one-language><h1>Orders</h1><button>Create order</button></div></x-dc>')
    return ws

fast_ws("fast-open", records=("preflight.json", "forja-log.md", "progress.md"))
test("fast mode --phase start: asks for timing and not for what fast mode does not run", f"rm fast-open/build/lenses.md; python3 {S}/delivery_check.py --ws fast-open --phase start", 1,
     [r"phase start · fast mode", r"FAIL step-without-record\s+timing: state/timing\.json is missing", r"FAIL step-without-record\s+lenses"],
     [r"step-without-record\s+(pieces|taste|laws|single-source|preflight|visual-references)"])
fast_ws("fast-ok")
FD = '{"mode_stated": true, "time_stated": true, "promote_offer": true, "sources_listed": true, "saved_at": "repo"}'
test("fast mode: a complete fast package passes the three phases without evaluation, laws or handoff",
     f"python3 {S}/delivery_check.py --ws fast-ok --phase start && python3 {S}/delivery_check.py --ws fast-ok --project fast-ok/project && "
     f"echo '{FD}' > fast-ok/state/delivery.json && python3 {S}/delivery_check.py --ws fast-ok --project fast-ok/project --phase final", 0,
     [r"phase final · fast mode · \d+ items measured · 4 artboards", r"^0 FAIL"], [r"no-evaluation", r"handoff-missing", r"step-without-record"])
test("fast mode --phase final: the delivery has to say it is fast, the time and the offer to complete",
     f"echo '{{\"sources_listed\": true, \"saved_at\": \"repo\", \"handoff_sent\": true}}' > fast-ok/state/delivery.json && python3 {S}/delivery_check.py --ws fast-ok --project fast-ok/project --phase final", 1,
     [r"FAIL delivery-incomplete\s+mode_stated", r"FAIL delivery-incomplete\s+time_stated", r"FAIL delivery-incomplete\s+promote_offer"], [r"handoff_sent", r"prototype_question"])
fast_ws("fast-big", screens=21)
test("fast mode: a package past 20 screens is told to promote", f"python3 {S}/delivery_check.py --ws fast-big --project fast-big/project", 0,
     [r"WARN fast-over-size\s+21 screens in a fast package"])
test("promoting to full (state/mode.json) brings the full list back; --mode wins over the file",
     f"echo '{{\"mode\": \"full\", \"promoted_from\": \"fast\"}}' > fast-big/state/mode.json && python3 {S}/delivery_check.py --ws fast-big --project fast-big/project; "
     f"python3 {S}/delivery_check.py --ws fast-big --project fast-big/project --mode fast | head -1", None,
     [r"· full mode ·", r"FAIL step-without-record\s+taste", r"FAIL step-without-record\s+single-source", r"FAIL no-evaluation", r"phase pre · fast mode ·"])
TM = f"python3 {S}/timing.py --ws timing"
test("timing: a report with nothing recorded is a failure", f"mkdir -p timing/state && echo '{{\"mode\": \"fast\"}}' > timing/state/mode.json && rm -f timing/state/timing.json && {TM} report", 1, [r"nothing recorded"])
test("timing: work and waiting for the user are counted apart, per stage",
     f"{TM} --at 2026-12-07T10:00:00Z start prepare && {TM} --at 2026-12-07T10:04:00Z start research && {TM} --at 2026-12-07T10:12:00Z start directions && "
     f"{TM} --at 2026-12-07T10:20:00Z wait 'choice of direction' && {TM} --at 2026-12-07T10:31:00Z start screens && {TM} --at 2026-12-07T10:50:00Z end && {TM} report --md", 0,
     [r"choice of direction \(wait\) closed after 11 min · screens \(work\) started", r"fast mode · 4 stages · work 39 min · waiting for the user 11 min · total 50 min$",
      r"^\| directions \| 8 min \| 11 min \|$", r"^\| screens \| 19 min \| — \|$"], [r"still running"])

print(f"\n{done[0]} tests, {done[1]} failing")
print("ALL OK" if ok_all else "THERE ARE FAILING TESTS")
sys.exit(0 if ok_all else 1)
