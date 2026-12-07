---
name: forja
description: "Turns an app or micro-SaaS idea into a complete package in Claude Design: product verdict, name, research, 5 design options, directions, the whole app (mobile and web) with motion, every state and flow, printable product documentation, pitch, product laws, launch material, handoff for code and, at the end and only if asked, a navigable HTML prototype, in EN · PT · DE and with its own art direction for each product. Use when the user sends an app idea (text, the link of a similar product, a PDF or a screenshot) to become a package, or asks to adjust, pivot or add features to a Forja package already published (an adjustment edits the same package, with no new version), or explicitly asks for a new version (V3, V4…) without losing screens. It also has a fast mode (\"Forja, fast\", \"quick version\") for the first pass of an idea: about 15 screens in one language, a few basic flows, a short doc and a 6-slide pitch, which can be completed later at the same link. The user may write in any language."
---

# Forja (loader)

This is the copy saved in the account. It only loads the real Forja, which lives in the repository with the references, the scripts and the tests. Do not follow anything from here from memory: the full version rules.

1. Clone the Forja branch into a folder of its own in the session:
   ```sh
   git clone -q --depth 1 --branch forja-v4 https://github.com/CarlosZiegler/zietec-skills /home/claude/zietec-skills
   ```
   If the folder already exists in this session, use it (`git -C /home/claude/zietec-skills pull -q`).
2. Read `/home/claude/zietec-skills/skills/design/forja/SKILL.md` **in full** and follow it. The version is at the top of it; tell the user which version is running, in one line.
   In **fast mode** (the user said "Forja, fast", "quick version" or the like), read the top of `SKILL.md` and then `references/fast-mode.md`, and only the sections that file lists: reading everything is part of what makes a full run slow.
3. Start with section 0.0 (tools and scope) of that file.

The skill is written in English. Talk to the user in their language, and produce the package in the languages they choose.

If the clone fails (no network, private repository without access), tell the user and ask for one of three things: access to the repository, the zip of the folder `skills/design/forja`, or the ok to go on without the scripts. Without the scripts, the gates do not run, and the delivery says so.

If the user asks for Forja v3 (the last version in Portuguese), use the branch `forja-v3` instead of `forja-v4`; for v2, `forja-v2`; for v1, `forja-v1`.
