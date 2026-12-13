# Main menu backgrounds (2D fallback)

**Status:** generated in Gemini (web, via Chrome) on 12/13/2026 and
installed. Prompts below plus "widescreen 16:9 landscape, highest
resolution" and the layout rule were what was sent.

- **Purpose:** still images behind the main menu when the 3D menu
  background is off (Options → Graphics, or low-end PCs). They replace
  Thrive's `assets/textures/gui/BG_Menu01.png`, `BG_Menu02.png` and
  `BG_Menu03.png` at the same file names.
- **Target resolution:** 3840 x 2160 px (16:9), PNG. 1920 x 1080 is OK if
  that's the largest Gemini offers.
- **Tileable:** no
- **Drop results in:** `incoming/images/menu_bg_1.png`, `menu_bg_2.png`,
  `menu_bg_3.png`
- **Layout rule for all three:** the menu buttons sit in the center column,
  from the middle of the screen down. Keep that area dark and calm, and put
  the interesting detail toward the left and right thirds and the top.

## Shared style (paste after each prompt)

Shot like deep-sea documentary footage from a submersible camera: shallow
depth of field, drifting marine snow particles, faint film grain, soft
falloff into total darkness at the edges. Murky teal, deep green and black,
with small accents of bile yellow, bruise purple or arterial red. Realistic,
wet, organic, unsettling. No text, no people, no fish, no logos, no cartoon
style, no bright saturated colors.

## Prompt 1 — cold vent field

A field of black hydrothermal vent chimneys on the deep ocean floor, seen
from low and far away. Thin columns of dark smoke rise into murky
blue-green water. A faint shaft of cold light comes from far above.
Pale, translucent mats of bacterial slime coat the base of the chimneys.

## Prompt 2 — microscope slide

Extreme macro view through a microscope of a drop of dark water swarming
with single-celled organisms. A few large translucent cells with visible
nuclei and organelles drift out of focus at the left and right edges; one
in the upper right is torn open and leaking its contents in a slow cloud.
Murky green-teal backlight, mostly dark in the center.

## Prompt 3 — hot vents

Close view of hot hydrothermal vents at night-dark depth. Molten red-orange
glow inside cracked black rock, like open wounds. Shimmering heat haze and
dark mineral smoke. Red light fading quickly into black water above.

## Notes

- Check each image has a calm dark center before using it.
- Log each one in `ASSET_LICENSES.md` (author Brennan Meyer, made with
  Gemini) and check Gemini's terms before any public release.
