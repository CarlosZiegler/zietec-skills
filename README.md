# ZieTec Skills

Agent skills from [ZieTec](https://github.com/CarlosZiegler) for design, print, video, and coding-agent workflows. Compatible with [skills.sh](https://skills.sh).

[![skills.sh](https://skills.sh/b/CarlosZiegler/zietec-skills)](https://skills.sh/CarlosZiegler/zietec-skills)

Install into any project:

```sh
npx skills@latest add CarlosZiegler/zietec-skills
```

Pick the skills you want and which coding agents to install them on. List without installing:

```sh
npx skills@latest add CarlosZiegler/zietec-skills --list
```

Add `--global` to install for your user account instead of the current project.

This repository follows the folder layout supported by the [Skills CLI](https://github.com/vercel-labs/skills): `skills/<bucket>/<skill-name>/SKILL.md`. No npm publish is required.

`.claude-plugin/` is included so Claude Code can load the collection as a **local** plugin. It is not listed on Anthropic’s official Claude marketplace.

## At a glance

39 skills in five buckets. Each skill is self-contained: install only the ones you need.

| Bucket | Skills | What you need |
|---|---|---|
| [Product](#product) | produto, nome, right-word | Web search for evidence and name availability. |
| [Design](#design) | design-maestro, product-studio, forja (v4), forja-v1, tempera, simplify-design, ui-craft, 21 × apple-design-* | Nothing for the HIG skills. forja, forja-v1 and tempera produce their output in Claude Design (claude.ai). |
| [Print](#print) | blender-print-ready, fdm-print-preflight, bambu-h2c-slice-print, bambu-print-troubleshoot | Blender (with its MCP add-on for live work), Bambu Studio, a Bambu Lab H2C for printing. |
| [Video](#video) | tutorial-video, ads-video | ffmpeg, Chrome/Chromium, a voice provider. Details in [Requirements](#requirements-video-skills). |
| [Agents](#agents) | grok-first, opencode-first | Claude Code plus the Grok Build CLI or OpenCode CLI, signed in. |

## What's new

- **2026-12-07**: **forja v4.1.0**: a **fast mode** for the first pass of an idea ("Forja, fast"): about 15 screens in one language, 2 or 3 basic flows with lenses, 3 directions, a short doc and a 6-slide pitch, with one question at most; "Forja, complete this" turns it into the full package at the same link. Every run now records the time of each stage (`timing.py`), split into work and waiting for the user.
- **2026-12-07**: **forja v4.0.0**: the whole skill in English (docs, scripts, flags, file names, JSON keys, data attributes), with a [migration guide](./docs/forja/MIGRATION-v3-to-v4.md) from v3. You can still talk to it in any language and the packages come out in the languages you choose. The partner skills were renamed (`produto` → `product`, `nome` → `naming`, `simplificar-design` → `simplify-design`) and `ui-craft` and `right-word` are in English too.
- **2026-12-04**: new **ui-craft** skill: visual rules with numbers and checks, tokens from one brand color with contrast checked in light and dark, a browser audit that names the broken rule, and an MIT catalog of palettes, font pairings and UX rules. Forja uses it for art-direction tokens and the visual pass.
- **2026-12-04**: new **right-word** skill: feature lenses that pick the right engineering and UX decisions by themselves (payment → idempotency, frequent toggle → optimistic UI, delete → undo over confirm…) with a test for each, plus UI/performance audit and prompt sharpening. 69 terms from @poteto's 12 words, @chenchengpro's 57-word product list and @vineerpasam's dumb→smart cards (engineering and UI), on top of the software-craft glossary. It also generates Forja's `glossary/forja-extra.md`.
- **2026-12-06**: **forja v3.2.0**: each design option is shown as a sheet of real components (key screen, palette, type, buttons, fields, list, card, navigation, signature motion) and the picker compares them piece by piece; a generated guide (`GUIA.md`, `guia.html`) with a phases diagram and an explain mode; and a way to run outside Claude (Codex, Antigravity/Gemini) with the package as a static site.
- **2026-12-06**: **forja v3.1.0**: a taste block per design option (Feels / Rules / Swaps / Avoid, from ibelick's `extract-taste`) with its own gate, the 5 options side by side on a pan-and-zoom table, 1:1 print comparison in the parity check, a product film as an optional launch video (`filming-software`), a component canvas and an optional `taste/` folder in the code handoff, and a registry of third-party sources with a check that says which ones moved (glossary, anti-ui-slop v14 and Impeccable re-read).
- **2026-12-06**: **forja v3.0.0**: the v2.17.1 line under a new name and branch (`forja-v3`): cross-screen coherence as a gate, layout gates that stop when the product fonts do not load, blind-evaluation templates, publishing in recorded batches, and no client names inside the skill.
- **2026-12-04**: **forja v2.15.3**: a preflight that checks tools (Mobbin, Codex) and settles scope (mobile + web, web only, mobile only) in one question, 5 design options (2 vivid, 2 elegant, 1 house style), edits that never spawn a new product version, product laws for TanStack Oracles (`LEIS.md`), a vendored software-craft glossary, new gates (layout shift, untranslated text, laws), a blind evaluator, progress and resume, and a navigable HTML prototype as the optional last step. See [the changelog](./docs/forja/CHANGELOG.md).
- **2026-11-22**: **forja v2**: product verdict and name before the screens, 3 directions with a picker, a States page, onboarding and upgrade screens, quality passes (simplify, gridlines, worst case, self-review), a Launch page and handoff files for Claude Code. **forja-v1** stays frozen next to it (commit `64941bb`); see [the changelog](./docs/forja/CHANGELOG.md). New **produto**, **nome** and **simplificar-design** skills, and a [survey of saved skills and tools](./docs/referencias/2026-11-skills-salvas-no-x.md).
- **2026-11-02**: new **ads-video** skill: short app ads and store promo videos (9:16, 4:5, 1:1, 16:9) with cards, device frames, voice-over, music and sound effects from one JSON config.
- **2026-10-29**: **tutorial-video** synced with its source: ElevenLabs and Higgsfield voices, `avconvert` fix for simulator recordings, pixelated stills, new scripts.
- **2026-10-27**: iPhone Duo (foldable) guidance in **apple-design-ios**, navigation and layout skills.
- **2026-10-20**: new **forja** skill (product package in Claude Design, EN · PT · DE).
- **2026-10-19**: new **tempera** skill (forja plus a verification harness).
- **2026-10-15**: new **tutorial-video** skill.
- **2026-09-25**: collection created for skills.sh.

## Product

Deciding what to build and what to call it, before any design.

- **[product](./skills/product/product/SKILL.md)**: Decide whether an app or micro-SaaS idea is worth building and sharpen it before design: pain with evidence, ICP, value proposition, pricing, activation, retention, distribution and a Build / Adjust / Stop verdict. Also audits existing products.
- **[naming](./skills/product/naming/SKILL.md)**: Name apps, products and companies: strategy, wide generation, deal-breaker filter, a pairwise tournament, checks in Portuguese, German and English, and availability signals. Also evaluates names you bring.
- **[right-word](./skills/product/right-word/SKILL.md)**: Engineering and product lenses applied on their own. It reads a feature, flow or decision, detects what it involves (payment, offline, list, delete, collaboration, integration…) and applies the right decisions (idempotency, optimistic UI, undo over confirm, local-first, blast radius…) with the test that proves each, without interrogating you. Also writes ADRs and acceptance criteria, re-checks lenses when a flow changes (`--before`), audits live UI and performance with evidence, and installs itself into a product repo for coding agents. 69 terms, 22 feature traits, plus the software-craft glossary. The audit also counts font sizes (type scale) and off-grid spacing (8-point grid). (English; the feature text can be in English, Portuguese or German.)

## Design

Product and design orchestration, plus Apple Human Interface Guidelines skills.

- **[design-maestro](./skills/design/design-maestro/SKILL.md)**: Direct product, brand, website, landing-page, dashboard, and interface design work from brief to handoff.
- **[product-studio](./skills/design/product-studio/SKILL.md)**: Run a persistent product-and-design operating system for multi-session website, app, brand, and digital-product work.
- **[forja](./skills/design/forja/SKILL.md)** (v4, on the `forja-v4` branch; the Portuguese v3 stays on `forja-v3`): Turn an app or micro-SaaS idea into a complete product package in Claude Design (product verdict and name, research checked by a second agent, 3 directions, 9 mobile + 9 desktop screens with motion and every state, printable A4 product documentation, a 14-slide pitch, a launch page and handoff files for Claude Code) in EN · PT · DE, with its own art direction per product, delegated build, quality passes, pitch completeness gate and in-place updates.
- **[forja-v1](./skills/design/forja-v1/SKILL.md)**: The frozen first version of forja (October 2026), kept to compare or roll back. Use only when asked for it explicitly.
- **[ui-craft](./skills/design/ui-craft/SKILL.md)**: Make interfaces look designed, not AI-generated. 66 visual rules (hierarchy, spacing, type, color, depth, components, dark mode), each with a number and a check; a token generator from one brand color (OKLCH scales, tinted grays, type, spacing, radius, two-layer shadows, light and dark, DESIGN.md / Tailwind / CSS) that fails if any contrast pair fails; a browser audit that reports the broken rule id with evidence; and an MIT catalog of palettes by product type, font pairings, UX do/don't rules, styles and landing patterns.
- **[simplify-design](./skills/design/simplify-design/SKILL.md)**: Simplify screens, flows and interfaces by removing what does not earn its place: one primary action, fewer elements, colors, sizes and steps, without losing function, states or accessibility. Counts before and after.
- **[tempera](./skills/design/tempera/SKILL.md)**: Turn an app or micro-SaaS idea into a verified product package in Claude Design (research with an evidence registry, mobile and desktop screens with motion, printable docs, pitch, build handoff), with traceability, flow replay and a report of what remains unverified.
- **[apple-design-principles](./skills/design/apple-design-principles/SKILL.md)**: Apply Apple’s Human Interface Guidelines design principles to product concepts, design tradeoffs, or interface critiques for Apple platforms. Use for reasoning about experience quality rather than detailed component specifications.
- **[apple-design-ios](./skills/design/apple-design-ios/SKILL.md)**: Design, implement, or review iPhone interfaces using Apple’s iOS Human Interface Guidelines. Use for iOS screen structure, touch ergonomics, adaptive behavior including the foldable iPhone Duo, and integration with iPhone system experiences.
- **[apple-design-platforms](./skills/design/apple-design-platforms/SKILL.md)**: Adapt an Apple-platform product for iPadOS, macOS, watchOS, or tvOS, including Mac Catalyst. Use when platform conventions, windowing, viewing distance, and input models affect the design.
- **[apple-design-foundations](./skills/design/apple-design-foundations/SKILL.md)**: Design or review the visual foundations of an Apple-platform interface: layout, typography, color, appearance, materials, motion, icons, imagery, branding, and interface writing.
- **[apple-design-accessibility](./skills/design/apple-design-accessibility/SKILL.md)**: Design or audit accessible and inclusive Apple-platform interfaces, including VoiceOver, larger text, alternate inputs, motion accommodations, and right-to-left localization.
- **[apple-design-navigation](./skills/design/apple-design-navigation/SKILL.md)**: Choose or review navigation and search structures for Apple apps, including tabs, sidebars, split views, toolbars, hierarchical browsers, and search placement and scope.
- **[apple-design-controls](./skills/design/apple-design-controls/SKILL.md)**: Choose and specify Apple UI controls for actions, selection, values, text entry, and forms. Use for button semantics, pickers, toggles, fields, sliders, and keyboard behavior.
- **[apple-design-menus](./skills/design/apple-design-menus/SKILL.md)**: Design Apple app command menus, context and edit menus, menu bars, Dock menus, and Home Screen quick actions, with discoverable commands and platform-correct organization.
- **[apple-design-presentation](./skills/design/apple-design-presentation/SKILL.md)**: Choose and review Apple presentation containers: alerts, action sheets, sheets, popovers, panels, windows, and share sheets. Use when interruption, task scope, dismissal, or window behavior matters.
- **[apple-design-content](./skills/design/apple-design-content/SKILL.md)**: Design Apple app content presentation using lists, tables, collections, charts, images, scroll views, labels, gauges, and progress indicators. Use for information display and content interaction.
- **[apple-design-patterns](./skills/design/apple-design-patterns/SKILL.md)**: Design common Apple app flows such as onboarding, launching, loading, collaboration, file management, feedback, settings, multitasking, and undo. Use for task behavior across screens and states.
- **[apple-design-media](./skills/design/apple-design-media/SKILL.md)**: Design Apple audio, video, live-viewing, haptic, photo-editing, AirPlay, SharePlay, or audio-recognition experiences, including playback transitions and media-specific feedback.
- **[apple-design-inputs](./skills/design/apple-design-inputs/SKILL.md)**: Design and review Apple app input behavior for gestures, physical keyboards, pointers, Apple Pencil, focus, remotes, device motion, and hardware buttons.
- **[apple-design-spatial](./skills/design/apple-design-spatial/SKILL.md)**: Design visionOS, spatial, immersive, or augmented-reality interfaces using Apple HIG guidance for windows, depth, eye targeting, gestures, immersion, and physical comfort.
- **[apple-design-system-experiences](./skills/design/apple-design-system-experiences/SKILL.md)**: Design an Apple app’s experiences outside its main window: widgets, Live Activities, notifications, Control Center controls, Siri, App Shortcuts, App Clips, complications, and Top Shelf.
- **[apple-design-privacy-identity](./skills/design/apple-design-privacy-identity/SKILL.md)**: Design Apple app privacy and identity flows: contextual permissions, account creation and deletion, Sign in with Apple, and in-person ID verification. Focuses on user experience rather than backend security implementation.
- **[apple-design-commerce](./skills/design/apple-design-commerce/SKILL.md)**: Design Apple Pay checkout, in-app purchases and subscriptions, Wallet passes, or Tap to Pay on iPhone merchant experiences using Apple’s commerce HIG guidance.
- **[apple-design-health](./skills/design/apple-design-health/SKILL.md)**: Design Apple health and fitness experiences involving HealthKit, CareKit, ResearchKit, workouts, or Activity rings, with appropriate data-access UX and domain-specific presentation.
- **[apple-design-connected-technologies](./skills/design/apple-design-connected-technologies/SKILL.md)**: Design Apple HIG experiences for connected technologies such as CarPlay, HomeKit, maps, iCloud, NFC, and iMessage apps or stickers. Use when integration behavior changes the user experience.
- **[apple-design-ai](./skills/design/apple-design-ai/SKILL.md)**: Design or review generative AI, recommendations, predictions, and machine-learning features in Apple apps, including transparency, correction, feedback, and non-AI fallback behavior.
- **[apple-design-games](./skills/design/apple-design-games/SKILL.md)**: Design or adapt game interfaces for Apple platforms, including onboarding through play, input alternatives, platform-specific controls, accessibility, and Game Center integration.

## Print

Blender modeling through Bambu Lab H2C slicing and troubleshooting.

- **[blender-print-ready](./skills/print/blender-print-ready/SKILL.md)**: Use when creating, adjusting or exporting Blender models for FDM printing, especially separate assembly parts, supports, clearances and color-separated plates for a Bambu Lab H2C.
- **[fdm-print-preflight](./skills/print/fdm-print-preflight/SKILL.md)**: Use before delivering an FDM model or sliced project, or after changing geometry, orientation or supports, to check actual bed contact, elevated undersides, critical layers and the saved print artifact.
- **[bambu-h2c-slice-print](./skills/print/bambu-h2c-slice-print/SKILL.md)**: Use when preparing, slicing or validating a Bambu Studio project for the H2C, including per-object supports, color-separated plates and AMS/nozzle mapping, or operating a print the user has authorized.
- **[bambu-print-troubleshoot](./skills/print/bambu-print-troubleshoot/SKILL.md)**: Use when a Bambu H2C print fails, spaghetti or floating-cantilever warnings appear, an HMS code is reported, or a printed part has adhesion, extrusion, dimensional or support defects.

## Video

Narrated product tutorial videos and short app ads, produced automatically.

- **[tutorial-video](./skills/video/tutorial-video/SKILL.md)**: Produce narrated product tutorial videos automatically — script, voice-over in a native accent (ElevenLabs, OpenAI, Higgsfield or macOS say), a real recording driven by Playwright (web app, browser-extension popup) or the iOS simulator (mobile app, debug or release build), cursor and tap highlights, captions, pixelated personal data, ducked music, title and end cards, 1080p mp4; plus pixelated stills for docs.
- **[ads-video](./skills/video/ads-video/SKILL.md)**: Build short app ads and store promo videos (9:16, 4:5, 1:1, 16:9; 15–30 s) from screen recordings — bold title and claim cards, the app inside a drawn phone or open foldable, native voice-over, a music bed ducked under the voice (MusicGen or Lyria) and synthesized sound effects, all from one JSON config, with a timing check that every voice line fits its scene and a review checklist (loudness, safe areas, private data, store rules).

### Requirements (video skills)

**ads-video**

| Need | For | Notes |
|---|---|---|
| ffmpeg | cutting, mixing, loudness | Any recent build; `drawtext` is not needed. |
| Chrome or Chromium | rendering the title and claim cards (headless) | Found automatically on macOS; else set `CHROME=/path`. |
| Python 3 + Pillow | `build.py`, device frames | Or `uv run`, which reads the inline dependencies. `sfx.py` needs only the standard library. |
| Screen recordings | the app footage | iOS Simulator (`xcrun simctl io … recordVideo`) or a device; Maestro is handy to drive the app. On macOS, `avconvert` fixes simulator timestamps. |
| Voice (one of) | narration | **Higgsfield** connector in claude.ai (default, preset voice "Petra", no key in scripts), ElevenLabs, OpenAI, Kokoro via `npx hyperframes tts`, or macOS `say` for drafts (`--draft-voice say`). |
| Music (one of) | the bed under the voice | **Lyria** via `npx hyperframes bgm` when `GEMINI_API_KEY` or `GOOGLE_API_KEY` is set; else **MusicGen** locally (`transformers`, `torch`, `soundfile`). Or bring your own track. |
| Fonts | cards | Loaded from Google Fonts; offline, point the config at locally installed fonts. |

Optional: your own phone mockup PNG (`device.phone.mockup`); otherwise the frame is drawn in code.

**tutorial-video**

| Need | For |
|---|---|
| Node.js + Playwright | recording web apps and browser-extension popups |
| Xcode + iOS Simulator | recording mobile apps (release-type simulator build recommended) |
| ffmpeg, macOS `avconvert` | rendering; fixing simulator recording timestamps |
| Voice (one of) | `ELEVENLABS_API_KEY`, `OPENAI_API_KEY`, the Higgsfield connector, or macOS `say` for drafts |
| Python 3 + Pillow | contact sheets and pixelated stills |

## Agents

Delegation skills that keep Claude Code as coordinator.

- **[grok-first](./skills/agents/grok-first/SKILL.md)**: Use when Claude Code should delegate implementation, fixes, exploration, and approved git mechanics to Grok Build CLI while Claude specifies, decides, reviews, and verifies.
- **[opencode-first](./skills/agents/opencode-first/SKILL.md)**: Use when Claude Code should delegate a bounded implementation to OpenCode while retaining design and final verification.

## Sources

Skill bodies were **copied** into this monorepo. The original repositories remain the sources of truth and were not deleted, archived, renamed, or modified as part of this collection:

- [`CarlosZiegler/apple-hig-skills`](https://github.com/CarlosZiegler/apple-hig-skills) → `skills/design/apple-design-*`
- [`CarlosZiegler/bambu-h2c-skills`](https://github.com/CarlosZiegler/bambu-h2c-skills) → `skills/print/*`
- [`CarlosZiegler/grok-first`](https://github.com/CarlosZiegler/grok-first) → `skills/agents/grok-first`
- [`CarlosZiegler/opencode-first`](https://github.com/CarlosZiegler/opencode-first) → `skills/agents/opencode-first`
- [`CarlosZiegler/tutorial-video-skill`](https://github.com/CarlosZiegler/tutorial-video-skill) → `skills/video/tutorial-video` (templates here are generic examples)
- `design-maestro`, `product-studio`, `forja`, `forja-v1`, `simplify-design` and `tempera` are design skills written here under `skills/design/`
- `product` and `naming` were written here under `skills/product/`, drawing on the public skills listed in [docs/referencias](./docs/referencias/2026-11-skills-salvas-no-x.md)
- `ads-video` was written here under `skills/video/`

See [CONTEXT.md](./CONTEXT.md) for how the buckets are organized. Licensed under [MIT](./LICENSE).
