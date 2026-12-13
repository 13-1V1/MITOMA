# MITOMA — Asset licenses

Every asset added or changed for MITOMA is logged here. Thrive's own assets
(everything not listed) are by Revolutionary Games Studio and contributors
under CC-BY-SA 3.0 — see `assets/LICENSE.txt` and `assets/README.txt`.

Allowed licenses for new assets: **CC0, CC-BY, CC-BY-SA**. No NC, no ND.

| File | What it is | Source | Author | License |
|---|---|---|---|---|
| `assets/misc/thrive_logo_big.png` | MITOMA logo (placeholder). Replaces Thrive's logo at the same path. | Drawn by `tools/mitoma/make_placeholder_logo.py` | Brennan Meyer | CC-BY-SA 3.0 |
| `assets/textures/gui/logo_small.png` | Small MITOMA logo (placeholder). Replaces Thrive's at the same path. | same script | Brennan Meyer | CC-BY-SA 3.0 |
| `assets/misc/icon.png` | Window / taskbar icon (placeholder). Replaces Thrive's at the same path. | same script | Brennan Meyer | CC-BY-SA 3.0 |
| `assets/misc/icon.ico` | Windows .exe icon (placeholder). Replaces Thrive's at the same path. | same script | Brennan Meyer | CC-BY-SA 3.0 |
| `assets/textures/gui/bevel/hSeparatorCentered.png`, `vSeparatorUp.png` | Thrive's separator lines, recolored to murky teal. | Thrive asset, tinted by `tools/mitoma/recolor_gui_images.py` | Revolutionary Games Studio; recolor Brennan Meyer | CC-BY-SA 3.0 |
| `assets/textures/gui/bevel/*.svg` (UI controls; not `Patch*.svg`) | Thrive's checkbox, radio, slider, button icons, recolored to the MITOMA palette. | Thrive assets, recolored by `tools/mitoma/reskin_ui.py` | Revolutionary Games Studio; recolor Brennan Meyer | CC-BY-SA 3.0 |
| `assets/models/menu_backgrounds/MainMenuScene2.tscn`, `MainMenuScene3.tscn` | Thrive's vent scenes, relit darker (lighting values only). | `tools/mitoma/reskin_menu_bg.py` | Revolutionary Games Studio; changes Brennan Meyer | CC-BY-SA 3.0 |

Notes:
- The logo text uses the Jura font already shipped with Thrive
  (`assets/fonts/Jura-Variable.ttf`, SIL Open Font License).
- The four files above keep Thrive's file names so no scene has to be edited.
  The content is new and contains nothing from Thrive's logo.
- New MITOMA assets live in `assets/mitoma/` and are stored in plain git
  (not LFS). See `.gitattributes`.

## Before any public release

- Check the Suno, Gemini and Tripo terms for the plan in use, to confirm
  their output can ship in an open-source, CC-BY-SA game.
