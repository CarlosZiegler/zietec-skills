"""Installs right-word inside the repository of a product, for the coding agents.

It copies the skill to <repo>/.claude/skills/right-word (without the page, the deck and the tests) and
puts in <repo>/CLAUDE.md a short block that says when to use the lenses. Running it again
updates the copy and the block in place (between the markers), without duplicating.

  python3 scripts/install.py ~/code/lunergi
  python3 scripts/install.py ~/code/vilonio --lenses docs/LENSES.md   # also creates the empty LENSES.md, if it does not exist
"""
import argparse, os, shutil, sys

HERE = os.path.dirname(os.path.abspath(__file__))
SKILL = os.path.dirname(HERE)
START, END = "<!-- right-word:start -->", "<!-- right-word:end -->"
LEFT_OUT = {"tests", "page", "deck", "__pycache__"}

BLOCK = f"""{START}
## Lenses (right-word)

When creating or changing a feature, a flow or an architecture decision:

1. Run `python3 .claude/skills/right-word/scripts/lenses.py -a <spec, ticket or flow note>`. Apply the default decisions without asking; only what comes out under "Open" is the owner's decision, and it already comes with the default adopted.
2. Changed something that already existed? Add `--before <previous version>`: apply the lenses that come in, review the ones that go out and update the ADR and `{{LENSES}}`.
3. Before saying done, each lens applied has its Verify running: property test, golden test, e2e or measurement.
4. With the UI live: `python3 .claude/skills/right-word/scripts/audit.py <url> [--mobile] [--search <selector>]`.
5. When writing a prompt, PR or review, use the term, the number and the Verify (`.claude/skills/right-word/SKILL.md`).
{END}
"""


def copy(dst):
    if os.path.isdir(dst):
        shutil.rmtree(dst)
    def ignore(folder, names):
        return [n for n in names if n in LEFT_OUT or n.endswith(".pyc")]
    shutil.copytree(SKILL, dst, ignore=ignore)


def claude_block(path, lenses_md):
    text = open(path, encoding="utf-8").read() if os.path.exists(path) else "# CLAUDE.md\n"
    new = BLOCK.replace("{LENSES}", lenses_md)
    if START in text and END in text:
        a, b = text.index(START), text.index(END) + len(END)
        text = text[:a] + new.rstrip("\n") + text[b:]
    else:
        text = text.rstrip("\n") + "\n\n" + new
    open(path, "w", encoding="utf-8").write(text)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("repo")
    ap.add_argument("--lenses", default="LENSES.md", help="where the record of the lenses per feature lives")
    a = ap.parse_args()
    repo = os.path.abspath(os.path.expanduser(a.repo))
    if not os.path.isdir(repo):
        sys.exit(f"not a folder: {repo}")
    dst = os.path.join(repo, ".claude", "skills", "right-word")
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    copy(dst)
    claude_block(os.path.join(repo, "CLAUDE.md"), a.lenses)
    lm = os.path.join(repo, a.lenses)
    if not os.path.exists(lm):
        os.makedirs(os.path.dirname(lm) or repo, exist_ok=True)
        open(lm, "w", encoding="utf-8").write(
            "# Lenses per feature\n\nOne section per feature, generated with `lenses.py` and maintained when the feature changes "
            "(date, what changed, lenses that came in or went out).\n")
    print(f"right-word in {dst}\nblock in {os.path.join(repo, 'CLAUDE.md')}\nrecord in {lm}")


if __name__ == "__main__":
    main()
