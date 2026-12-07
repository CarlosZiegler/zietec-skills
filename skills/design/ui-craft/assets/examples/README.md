# Examples: before and after of each rule

`bank.js` has one pair per rule (66) in a fictional banking app ("Banco Exemplo", a Brazilian bank; its interface text is in Portuguese):

- `a`: the before, which breaks the rule;
- `d`: the after, with the tokens of `tokens.py --brand "#0f766e" --personality friendly` (radii 12/16/24) and components of a current banking app: large value with smaller cents, pill buttons, squircle icons, store logos, sparkline, card with a sheen, floating tab bar, bottom sheet, segmented control and dark mode with a glow;
- `mud`: what changed, in numbers.

The styles are in `BANK_CSS`, scoped to `.bk`. The page of the skill (`assets/page/template.html`) shows each pair inside the card of the rule.

Use the pairs as a reference when explaining a fix: "as in pair B4, gray on the color becomes tone 100 of the hue". The contrast numbers in the captions were measured.
