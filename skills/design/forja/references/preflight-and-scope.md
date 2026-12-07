# Before starting: tools and scope (since Forja v2.15.3)

> **Before the preflight of the tools comes step 0** (since v2.16): sources and history of the product, in `sources-and-legacy.md`. A product with a history only starts being built after the user confirms the list of sources. And the Codex route in the cloud (`codex_cloud` in `preflight.py`) comes before switching to ChatGPT in Chrome.

Detail of section 0.0 of `SKILL.md`. It runs **before** the research and before any artifact, in every new session, even when the idea arrives with plenty of context. Two reasons:

- Forja is used by other people (friends of Carlos), who may not have Mobbin, Codex or the Claude app on their computer. Finding that out in the middle of the build costs a whole round;
- the wrong scope (web only when it was an app, or only the 9 screens when it was the whole app) is the most expensive mistake to redo.

## 1. Check what exists and whether it is LOGGED IN

**Installed is not ready.** In Heimo, Codex was installed, but not logged in; that only showed up at the end of the build, with a 15-minute code requested when the package was already done, and the figures came out in CSS. Each service only counts as `ok` when it is **logged in and responding**:
- **Codex**: `codex login status` says it is logged in (on the build machine or on the user's computer via `device_bash`);
- **Mobbin**: the app discovery page opens with the account menu in the header, not the "Log in" button or the paywall;
- **The user's Chrome**: the extension responds (`tabs_context`), it does not just show up in the list of tools;
- **Appllama**: a simple call to the MCP responds.

Two parts. The build machine, by script:

```sh
python3 <forja>/scripts/preflight.py --out <WS>/state/preflight.json
```

And what only the agent sees, by looking at its own tools (without asking anything yet):

| Key | How to check | If missing, it affects | Alternative |
|---|---|---|---|
| `artifact_design` | `list_types` shows the **Design** and **Design System** types | where the package shows up | **outside-Claude mode** (`outside-claude.md`): the package comes out as a static site (`scripts/site.py`), stated in the single question; record `artifact_design=alternative:site` and `agent=<claude-code|codex|antigravity|…>` |
| `subagents` | the Agent tool is in the list | building in parallel and the blind evaluator | build on the main thread, in batches; the evaluator becomes "done by whoever built it" and that goes in the delivery |
| `chrome` | `mcp__claude-in-chrome__*` tools loaded or deferred | Mobbin (research of flows and of screens) | the app's browser (`Claude_Browser`), if the user is logged in to Mobbin on it |
| `mobbin` | open `https://mobbin.com/discover/apps/ios/latest` in a new tab and read the page: the header shows the account menu (e.g. "Invite & earn"), not "Log in" or the paywall | structure of the flows (`flows.md` §1b) and the references of the 5 options | Appllama (MCP), public screens of the competitors (sites, App Store, review videos), or the patterns of `base-style.md` §6 |
| `appllama` | tools of the Appllama MCP in the list | states that Mobbin shows little of | the patterns of `ui-patterns.md` |
| `computer` | `mcp__remote-devices__*` tools and a `device_bash` that answers (`uname -s`) | images with the user's Codex, keeping the build in a folder of theirs | cloud route of `codex-images.md` |
| `codex` | `device_bash`: `which codex && codex login status`; or `codex_local` from the script. **No login = missing** | generated images (4.6), which are the default for the large figures | login now (section 1b); ChatGPT in the user's Chrome (`codex-images.md` §2); another generator with their OK; or refined SVG + `prompts.json` |
| `net_github` (the script checks) | `git ls-remote` of the skill's repository | updated references and scripts | the local copy of the skill |
| `extract_taste` | the `extract-taste` skill (ibelick/skills) is in the list of skills; the script says in `extract_taste_site` whether the machine has Node 18+ and Chromium for site mode | measuring the competitors with numbers (4.2) | ask for the ok to install it (`npx skills add ibelick/skills --skill extract-taste`); without it, screenshots read as images and public CSS, with `≈` |
| `ffmpeg_x264` (the script checks) | `ffmpeg -encoders` lists `libx264` | the product film and the video teaser, **only if the user asks for the video** | storyboard `L-07` + `teaser.json`; the video comes later |
| `third_party` (warning; the script checks) | one `git ls-remote` per source of `references/third-party.json` | nothing in the package: it tells whoever maintains the skill that a source moved | go on with what is in the skill |

### 1b. Login at the start, never at the end

If a service is installed but logged out, **the login happens in the preflight, with the user present**:
- **Codex in the cloud**: run `codex login --device-auth` right in the preflight and send the link and the code **along with the single question** (SendUserMessage before AskUserQuestion), saying that the code is valid for 15 minutes and that this is a login step, not an error. Go on with the research while they sign in; before the first image, check `codex login status`. If the code expires without a login, generate a new one **once**, with the user present; otherwise, follow the alternative and say so in the overview.
- **Mobbin or Chrome**: ask them to open it and sign in now ("open Mobbin in Chrome and sign in; let me know"), and check again when they do.
- **Generate the images early**: right after the design option is chosen, not at the end. The login window and the user's presence are at the start of the session.

Record what you saw in the same file:

```sh
python3 <forja>/scripts/preflight.py --out <WS>/state/preflight.json --agent artifact_design=ok subagents=ok mobbin=missing codex=ok
```

Values: `ok` (logged in and responding), `no-login`, `missing`, `skipped` (the user asked to skip) or `alternative:<which>`. `images_check.py` treats only `ok` as Codex available.

**A `warning` never becomes a question.** The `third_party` line informs whoever maintains the skill (the outside sources moved since the last check). Whoever uses Forja on a product can do nothing about that and is not asked: at most one line in the overview, if the person maintains the skill. `--no-third-party` skips the check. `extract_taste` and `ffmpeg_x264` only go into the single question when they change the result: the first when there is a competitor with a site to measure, the second when the user has already asked for the video.

Do not open or download anything the user did not ask for in order to check a tool. Opening the Mobbin page in a new tab is reading and is enough. Do not try to log in for them or type a password.

## 2. A single question, with everything together

Put it all in a **single** AskUserQuestion (up to 4 questions, the recommended one first in each):

1. **Surfaces**, whenever the request does not say:
   - **Full app: mobile + web** (recommended default): 390 px app, 1440 px panel/site and all the flows;
   - **Web only**: responsive site and panel (drawn at 1440 and at 390, but as web, not a native app; TanStack Start stack);
   - **Mobile app only**: 390 px app (Expo), with the minimum web landing for the pitch;
   - another combination, in their words.
   "The whole app" is the default: the package covers **all** the v1 screens and flows (`flows.md`), not only the 9 sample screens. Only reduce it if they ask.
2. **Extra roles and surfaces**, when the product has more than one side (client, team, admin, partner) and the idea does not say which ones go in.
3. **Missing tools**, one question per tool that changes the result (at most two; if more are missing, join them in one with multiple choice):
   - "Mobbin did not open logged in on your Chrome. How do we go on?" → **I sign in now and let you know** · **Use another source** (say which: Appllama, competitors' sites) · **Skip the flow research**;
   - "Codex is not reachable from here." → **I connect the computer/folder now** (recommended: the large figures of the package are generated images) · **Generate through ChatGPT in my Chrome** · **Skip: figures in refined SVG and the prompts ready**.
4. Any other point that changes what gets built (market, languages and base language, pitch audience), if the text does not say.

What the request already answered does not become a question. A tool that is `ok` does not show up in the question.

**Nobody to answer** (scheduled, batch, the user left): go on with the default (full app mobile + web) and with the alternative for each missing tool. Say so at the top of the overview and at delivery.

**After the answer**: update `state/preflight.json` (`--agent mobbin=skipped …`), record the scope in `design_brief.py` (Decisions) and do not ask again in this session. If the user gives access midway ("I signed in to Mobbin"), check only that tool again.

## 3. What the scope changes

| Scope | Sample screens (§5) | Full app and flows (`flows.md`) | Pitch and doc | Stack in the ARD |
|---|---|---|---|---|
| Full app mobile + web | 9 mobile + 9 desktop | 390 app + 1440 panel/site, all the flows | phones and panel screens | Expo + TanStack Start, same backend |
| Web only | 9 at 1440 + the same 9 at 390 (responsive web, with no native-app tab bar) | site/panel at 1440 with the key screens at 390 | browser screens | TanStack Start |
| Mobile app only | 9 mobile + web landing | the whole 390 app | phones | Expo + Expo UI |

The inventory (`flows.md` §1) and the coverage checklist follow the chosen scope; a surface out of scope is "does not apply, by the user's choice" in the inventory, never an oversight.

## 4. At delivery

One line per tool that was missing or skipped, with what that took away from the package. Example: "Mobbin skipped: the flows follow the patterns of the base, with no comparison against real apps."
