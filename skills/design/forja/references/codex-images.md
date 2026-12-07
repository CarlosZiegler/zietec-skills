# Images generated with the Codex CLI

Detail of section 4.6 of `SKILL.md`. The interface is still HTML/CSS/SVG; a generated image comes in where a CSS drawing looks poor: people, the product in context, environments, objects and realistic 3D models.

## 1. When to generate (and when not to)

| Generate | Do not generate |
|---|---|
| Photo of a fictional person in the hero, in the onboarding and on the audience slides | Interface, icons, charts and numbers (they are HTML/SVG) |
| Product or service in use, in the real environment (gym, home, workshop) | An identifiable real person (the client, the founder, celebrities) |
| Realistic 3D model of a body, object or part, when CSS 3D is not enough | Third-party logos, brands, packaging or screens |
| Background of the App Store screenshots and the doc cover | Before/after of a body as a promise of results |
| Empty-state illustration, when the art direction asks for illustration | Text inside the image (the text stays in the HTML, translatable) |

Golden rule: if the stick figure, the silhouette or the "placeholder" would leave the screen looking like a draft, generate the image. Since v2.15.3, **with Codex reachable, generating is the default** for all the surfaces of `figures-and-images.md` §4, including the central object of the product (hybrid figure). Draw the figure in CSS only when Codex was missing, and even then by the minimum standard of that file.

## 2. Routes to run Codex

The route comes from the preflight (`preflight-and-scope.md`): if Codex is not reachable, the user has already chosen between giving access, using something else or skipping. Choose the first one that works:

1. **Shell on the user's computer**: Claude Code or local Cowork, or the bridge's `device_bash` when it answers on their computer. Check with `uname -s` (Darwin = their Mac) and `which codex && codex login status`. Carlos has the Codex CLI installed and logged in and authorized using it always; someone else may not. Run `scripts/gen_images.py` in a connected folder (ask for the folder early, with `device_request_folder_access`) and bring the `.webp` files with `device_stage_files`. In some sessions, `device_bash` is a Linux VM without that Codex; if `uname` does not give Darwin, or `codex` does not exist there, use route 1b or 2.
1b. **ChatGPT in the user's Chrome** (them logged in; used in HomeFolio and Avista): generate each image in a tab and gather them all on the client side (draw on a canvas, `toDataURL`, accumulate in an object of the page). At the end, download **one** JSON with all of them: Chrome blocks several downloads in a row from the same origin. Bring the file from `~/Downloads` with `device_request_folder_access` + `device_stage_files` and convert to WebP.
2. **Session in the cloud** (no access to the Mac): install and log in with the user's account:
   ```sh
   npm i -g @openai/codex@latest
   codex login --device-auth   # shows a link and a code; the user signs in and types the code
   codex login status
   ```
   The login waits for the code: run the command **truly in the background** (the background option of the shell tool). With `nohup … &` inside a command that ends, the process dies, the user types the code and the login is not saved. This route comes **before** 1b when the bridge does not reach their computer.
   This happens **in the preflight**, never at the end of the build: the code is valid for 15 minutes and the user has to be present (in Heimo the code was requested after the package was ready and the figures stayed in CSS). Send the link and the code with `SendUserMessage` along with the preflight question, saying plainly that it is a login step and not an error, and go on with the research while they sign in. Before the first image, `codex login status`. The login holds for the session.
3. **Without Codex, or the user said to skip**: build with reserved spaces (section 5) and leave `prompts.json` ready. Say at delivery which images are missing and the command to generate them. Another paid generator (e.g. Higgsfield) only with the user's OK.

The Mac terminal does not accept typing through computer use; do not try that way.

## 3. Prompts

Record them in `build/images/prompts.json` (format in the header of `scripts/gen_images.py`):

- **`style`**: the common prefix that ties all the images to the art direction (kind of photo or render, light, palette, lens, grain). E.g. "editorial photography, natural late-afternoon side light, warm brick tones and graphite gray, 50 mm lens, fine film grain".
- **`avoid`**: "no text, no logos, no watermarks, no distortion of hands and face".
- **Per image**: who or what, action, framing, background, format (`1:1`, `4:5`, `9:16`, `16:9`…) and the `alt` in each language of the package.
- **People**: fictional, adult, diverse in age, body and skin tone, with clothes suited to the context and a natural pose. Nothing sexualized. For an app with a defined audience (e.g. women), show ordinary women, not only models.
- **Consistency**: if the same person appears on more than one screen, always describe them the same way (age, hair, clothes) and use the first image as a reference (`codex exec -i hero.png …`).
- **3D**: state material, studio lighting, neutral or transparent background and angle; for a human body, a stylized and neutral anatomical model, not a real person.
- **Central object with data on top** (building with units, car with parts): ask for an angle that shows each part that will get a point (isometric or front elevation), transparent background or the color of the surface, no text. Then measure the points (`build/images/points.json`) and build the hybrid figure (`figures-and-images.md` §2).
- **Modern and premium**: name the style and the quality reference in `style` ("clean isometric render, matte materials, soft studio light, like Apple's product illustrations"; "editorial photo, natural light"). Flat stock illustration, flat primary colors and a childish stroke go in `avoid`.

Budget: from 10 to 16 images per package (the mandatory surfaces first). The 3 languages reuse the same images; only the `alt` changes.

## 4. Generating, optimizing and using

```sh
python3 <forja>/scripts/gen_images.py build/images/prompts.json build/images
```

- Output: `<id>.webp` (up to 1600 px wide, quality 82) and `manifest.json` with prompt, format and alt.
- In the local build, use `./img/<id>.webp` (the preview resolves it). To publish, upload the `.webp` files as assets of the canvas (`upload_asset`, up to 10 per call) and swap each `./img/<id>.webp` for the `/_blob/<id>` url returned. The Design type does not serve a loose image in `project/`. Keep the map in `build/img_blobs.json` and apply it as the last step of `build_all.sh`. Use `alt` in the language of the file and fixed `width`/`height` so there is no layout shift.
- **Look at each image** (Read on the file) before using it: hands, face, invented text, watermark, anatomy. Regenerate only the one that fails (`--only hero`).
- On a dark background or with text on top, guarantee contrast with a veil (local gradient) and measure.
- On the slides and the store screenshots, use the same images at a larger size; do not generate again.

## 5. Reserved space (when the image does not exist yet)

- A block with the right proportion, the product's surface color and a discreet caption "image: <id>".
- Never a stick figure, a generic silhouette or a stock photo with a watermark.
- When the image arrives, swap only the `src`; the layout does not change.

## Known limits of Codex

- A female anatomical render **from the front** is usually blocked or times out. Prefer the back, a 3/4 view or a stylized neutral figure without details; if it fails twice, reuse an earlier image with the color adjusted and record it under known problems.
