# Navigable prototype faithful to the screens (last step)

Detail of section 12 of `SKILL.md`. It is a single HTML, published as its own artifact, in which the screens of the package run with their logic and the links lead from one screen to the next. It lets the user (and whoever they show it to) **walk through the app** and lets Forja **check the navigation** as a whole in one go.

## 1. When

- **Only at the end**, after delivery and **only if the user asks**. Right after delivery, ask with AskUserQuestion: **After the adjustments (recommended)** · **Now** · **Not needed**. The reason fits in one line: "there may still be adjustments, and building and checking the prototype takes time".
- If they choose "after the adjustments", do not ask again at every round; wait for them to ask ("build the prototype").
- An adjustment after the prototype is ready: redo the prototype at the end of the round, in the **same** artifact (same link).

## 2. Building

The sources are the artboards already in `project/` (the prototype redraws nothing):

```sh
python3 <forja>/scripts/prototype.py <surface>/project [<other>/project …] --out out/prototype.html \
        --title "<Product> · navigable prototype" --fonts build/fonts --blobs build/blob_files.json \
        [--lang <base language>] [--only "^(Main|M-|D-|F\d)"] --check --clicks --json state/prototype_check.json
```

- `--blobs`: map `{"<blob id>": "build/images/<file>"}` (the inverse of `img_blobs.json`); without it the images show up empty.
- One language per prototype (`--lang`), usually the base language. The others only if the user asks: the EN · PT · DE switcher leads to artboards of another language, which only exist in a prototype without `--lang`.
- Above 16 MB it does not publish: split by surface (app, panel) or by language.
- What goes in: the sample screens, the full app and the flow pages. Pitch, doc, Directions and States stay out (`--only`), unless the user asks.

What works: taps, sheets, filters, toggles, fields (the runtime `forja_runtime.js` runs `renderVals()`, `setState`, `sc-for`, `sc-if`, `<dc-import>` and the events). Links `href="X.dc.html"` navigate; back, forward, the address `#/<screen>`, search and "leads to / comes from" are in the side panel. State does not cross screens (as on the canvas: each artboard has its own).

## 3. Checking (gate)

`--check --clicks` opens each screen in Chromium, taps each control that has a handler and fails with:
- **broken-link**: a link to an artboard that does not exist;
- **runtime-error**: logic that throws an error on open or on tap.

And it lists, for you to look at:
- **screens the entry does not reach**: a screen with no path from `Main` (sometimes that is right: a flow page, a state screen; sometimes it is an orphan screen);
- **screens with no exit**: end of a flow or a dead end;
- how many controls each screen has: 0 controls on a screen that should be interactive is a finding.

Done = 0 FAIL, unreachable screens and screens with no exit explained one by one. Then open the prototype and walk through the activation flow and the main flows (Playwright: `window.__forja.go('<screen>')` navigates; `window.__forja.errors` lists errors).

## 4. Publishing and delivering

- Its **own** artifact, hand-built (it is not of the Design type): `publish_files` with `out/prototype.html` as `index.html`, title "<Product> · navigable prototype". Always republish at the same slug.
- On the product canvas, a sticky on the Mobile page with the link of the prototype.
- At delivery: the link, the counts (screens, links, controls tapped), the unreachable ones explained and what the prototype does not do (backend, real payment, push, state across screens).
