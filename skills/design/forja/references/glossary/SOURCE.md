# Source

Copy of `terms/` from https://github.com/Learnmore-smart/software-craft-glossary (MIT, © 2026 Learnmore-smart), commit `c2de6c2` (2026-12-05). The license is in `LICENSE`.

What goes in: `ux/`, `logic-and-measurement/`, `product-and-evolution/`, `resilience/` and `systems/` (18 files), with no change to the text of the terms.

What is left out, because Forja does not design games or graphics engines: `game-craft/`, `graphics/` and `systems/realtime-simulation-and-netcode.md`. In `README.md` the rows and the sections of those files were removed, and the total count of terms gave way to a sentence saying that this copy is partial.

History: the first copy was from commit `271e8b3` (2026-12-03), with 13 files. The one from `c2de6c2` brought 4 new files (`ux/copy-and-content-clarity.md`, `ux/visual-consistency-and-density.md`, `logic-and-measurement/verification-and-quality.md`, `product-and-evolution/product-judgment-and-adoption.md`) and new terms in 11 of the existing ones.

How Forja uses it: `../craft-glossary.md`. To update: `python3 <forja>/scripts/third_party_check.py --deep` says whether `terms/` moved; copy the five folders above again, remove from `README.md` what points to the folders left out, and change the commit here and in `../third-party.json`.
