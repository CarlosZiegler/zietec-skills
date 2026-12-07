# Figures and images: Codex by default, nothing that looks like clipart (since Forja v2.15.3)

Carlos's request (Dec 4): "whenever possible, use Codex to create images; images, canvases and figures should be of great quality and very modern". The trigger was Heimo, made with v2.15.2. The package came out with **0 images** uploaded, and every figure was drawn in CSS:
- the house of the landing and of the welcome: triangular roof, chimney, flat-colored window and arched door;
- the building of the units: the same strokes, with a thick outline;
- the pitch cover: only text and a phone.
The screens had a good finish; the figures looked like a children's drawing and dragged the package down.

## 1. The rule

1. **Codex by default.** If the preflight gave `codex=ok` (or the user gave access), **every large figure is a generated image**: people, places, the product in use, the central object of the product (building, car, body, part), the welcome and empty-state illustrations, the pitch cover and the store backgrounds. CSS and SVG are for interface, icons, charts and data.
2. **Without Codex** (it was missing and the user said to go on): the figure becomes **refined SVG** by the standard of section 3, or a good-looking reserved space with the prompt ready. **Never** the simplistic drawing.
3. **Data on top of an image = hybrid figure** (section 2): the Codex image is the background, and the states (unit rented, ticket open, late) are HTML on top, at measured points. The image carries no text or status.

## 2. Hybrid figure (the case of the building of the units)

- **Image**: Codex generates the object in the style of the chosen design option. For example: "isometric render of a residential building in Berlin, 4-story Altbau, light facade with brick details, late-afternoon light, transparent background, no text"; or an architectural section/elevation in a fine line, if the option is editorial.
- **Points**: in `build/images/points.json`, for each unit id, `{x, y}` in % of the image (center of the window or of the door). Measure by looking at the generated image (crop with zoom) and check on the screenshot.
- **HTML layer**: a container with `position: relative` and an `aspect-ratio` equal to that of the image; each point becomes a `<button>` (small pill with the number and the status, shape + color, target ≥ 44 px) with `left/top` in %. On tap, it opens the sheet of the unit. The legend sits outside the image, in a grid.
- **States**: the same chips of the design system; no painting the image per state.
- **Fallback**: without an image, the same layer over a refined SVG (section 3).

## 3. Minimum quality standard for any figure (image, SVG, CSS or canvas)

| Criterion | Passes | Does not pass |
|---|---|---|
| Language | render, editorial photo, isometric, architectural elevation, illustration with a style named in `prompts.json` | clipart: triangle house with a chimney, stick figure with a ball head, three-circle cloud, sun with rays |
| Proportion | proportions of the real object (floors, windows, door, balconies to scale) | generic shapes out of scale |
| Stroke | 1–1.5 px, or no stroke with volumes by tone | thick dark outline on simple shapes |
| Volume and light | soft shadow, light from one direction, 2–3 tones per surface | flat colors with no depth |
| Detail | enough to recognize the place (Altbau ≠ suburban house) | generic, fits any product |
| Color | palette of the chosen option, accent only where there is meaning | brand color thrown on windows and doors |
| Text | no text inside the image; labels in HTML | numbers and letters painted on the figure |

The test in one sentence, in the self-review and with the blind evaluator: **"does this look like a premium 2026 app or a drawing from a children's book?"** If it is a children's drawing, redo it. A playful illustration only when the chosen option is playful, and with a named style.

Three rules of use, for any image:

- **Open every image before using it, even the ones already in the kit.** The file name does not say what it shows; a photo used by its name, blurred behind a notice, may be inappropriate there.
- **A generated image carries no caption that claims authenticity.** "Real customer photo", "unedited", "result in 60 days" next to a generated image is a false claim. The screen says how the real material comes in ("photos published with written authorization") and the note of the artboard says the image is illustrative. A generated before-and-after pair has to really differ (clothes, light, day), or it looks like the same photo twice.
- **Map and globe**: a generated image does not guarantee the point in the right place. The way is open geographic data projected in the build to an SVG `<path>`, with the points at the real latitude and longitude; the choice of the data source belongs to the project, with the user's ok.

## 4. Where the package needs an image (minimum with Codex ok)

| Surface | Image |
|---|---|
| Landing (Main, D-Landing) | hero: the product in its real context (person using it, the place, the object) |
| Welcome and onboarding | 1 illustration or photo per step that shows the value |
| Empty state (a single component) | 1 illustration in the style of the option |
| Central object of the product (building, car, body…) | hybrid figure (section 2) |
| Pitch | cover (Pitch-01) and the audience slide; thesis, if it fits |
| Launch | background of the 6 screenshots and the teaser cover |

From 10 to 16 images per package. All of them go as assets (`/_blob/<id>`), with `alt` in the 3 languages and fixed `width`/`height`. The same files serve the 3 languages.

## 5. Gate

```sh
python3 <forja>/scripts/images_check.py project --preflight state/preflight.json
```

FAIL when Codex was ok and a surface of the table above came out without `<img src="/_blob/…">` (or with a local path). WARN when Codex was missing: the delivery lists the figures that stayed in SVG or as reserved space, with the command to generate them later. The gate does not judge beauty: the test of section 3 is human and goes into the self-review and the blind evaluator.
