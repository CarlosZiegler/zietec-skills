# Tokens: what `tokens.py` generates and how to adjust

The generator chooses once what cannot be chosen again at every screen. It starts from one color (the brand's) and returns a complete system with contrast checked.

## Color

- **Scales 50…950 in OKLCH** for the brand and for four states: success (hue 150), warning (75), danger (25) and info (245). The lightness is fixed per step (0.975 → 0.255), so two "600" tones of different colors have the same visual weight. The chroma tapers at the ends and is cut only as much as needed to fit in sRGB.
- **Hue shift in the dark tones:** from 600 on, the hue shifts up to 6° (cool ones toward violet, warm ones toward red). The dark tone comes out rich, not dirty. Adjust with `--hue-shift`.
- **Tinted grays:** the same lightness scale, with chroma ~0.012 in the hue of the brand. Force another temperature with `--gray-hue` (e.g. 60 for warm, 250 for cool).
- **Themes:** semantic roles (background, surface, surface-2, border, text, text-2, text-3, action, action-text, action-soft, action-soft-text, brand-text, focus) with values for light and dark. Components use roles, never the scale directly (except in illustration).
- **Check:**
  - text/background and text/surface ≥ 7:1;
  - text-2 ≥ 4.5:1;
  - text-3 ≥ 3:1;
  - button ≥ 4.5:1;
  - brand-text/background ≥ 4.5:1;
  - 900 on 50 of each scale ≥ 7:1.

  If something fails, the script exits with 1 and says which pair.

## Type

Sizes 12, 14, 16, 18, 20, 24, 30, 36, 48, 60. Use at most 6 per screen. The line height drops with the size: 1.6 up to 14 px, 1.5 up to 18, 1.35 up to 24, 1.2 up to 36 and 1.1 above. So does the tracking: 0 up to 23 px, −0.01em up to 35, −0.02em up to 59 and −0.03em in display.

## Spacing, radius, shadow

- **Spacing:** 0, 4, 8, 12, 16, 24, 32, 48, 64, 96, 128.
- **Radius by personality** (sm/md/lg + full): formal 2/4/6, neutral 6/8/12, friendly 12/16/24.
- **Shadows:** 5 levels in two layers (ambient + contact), tinted by the brand, with offset only downward. In dark, they become a light 1 px outline, because the elevation comes from the lighter surface.

## Adjusting without breaking

- Changed a tone by eye? Change it in the token and run the audit again. Never change it in the component.
- Need one more font size? First, try weight or color (B2). If you still need it, swap a size of the scale, do not add one.
- Very light brand (yellow, lime)? The button uses `action` (600) with white or dark text according to the contrast. Check the row `action-text / action` in the check.
