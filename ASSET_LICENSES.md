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
| `assets/textures/gui/bevel/*Active.png` (16 files) | Thrive's pressed/toggled button images, recolored from cyan to bile yellow. | Thrive asset, tinted by `tools/mitoma/recolor_gui_images.py` | Revolutionary Games Studio; recolor Brennan Meyer | CC-BY-SA 3.0 |
| `assets/textures/gui/bevel/*.svg` (UI controls; not `Patch*.svg`) | Thrive's checkbox, radio, slider, button icons, recolored to the MITOMA palette. | Thrive assets, recolored by `tools/mitoma/reskin_ui.py` | Revolutionary Games Studio; recolor Brennan Meyer | CC-BY-SA 3.0 |
| `assets/models/menu_backgrounds/MainMenuScene2.tscn`, `MainMenuScene3.tscn` | Thrive's vent scenes, relit darker (lighting values only). | `tools/mitoma/reskin_menu_bg.py` | Revolutionary Games Studio; changes Brennan Meyer | CC-BY-SA 3.0 |
| `assets/textures/gui/BG_Menu01.png`, `BG_Menu02.png`, `BG_Menu03.png` | Main menu 2D backgrounds (vent field, microscope slide, hot vents), 2720x1530. Replace Thrive's at the same paths. | Generated with Google Gemini (gemini.google.com) from `prompts/images/menu_backgrounds.md`, 12/13/2026 | Brennan Meyer (AI-generated) | CC-BY-SA 3.0 — pending Gemini terms check |
| `assets/mitoma/textures/loading/*.jpg` (8), originals in `assets/mitoma/source/loading/` | Loading-screen art (microbe, multicellular, creature stage), 1920x1080; listed as the "MitomaArt" gallery in `simulation_parameters/common/gallery.json` by `tools/mitoma/install_loading_art.py`. | Generated with Google Gemini (gemini.google.com) from `prompts/images/loading_screens.md`, 12/15/2026 | Brennan Meyer (AI-generated) | CC-BY-SA 3.0 — pending Gemini terms check |
| `assets/mitoma/source/membranes/*.jpg` (12) | Source art for the six membrane types, healthy and damaged, 2048x2048 grayscale discs. | Generated with Google Gemini (gemini.google.com), 12/13/2026 | Brennan Meyer (AI-generated) | CC-BY-SA 3.0 — pending Gemini terms check |
| `assets/mitoma/textures/membranes/*.png` (18) | Membrane albedo, damaged and normal maps (1024x1024) used in game instead of Thrive's. | Built from the sources above by `tools/mitoma/make_membranes.py` (normals baked from the art; silica and cellulose damage borrow chitin/single crack lines) | Brennan Meyer | CC-BY-SA 3.0 — pending Gemini terms check |
| `assets/mitoma/textures/gore/kenney_smoke_04.png`, `kenney_dirt_02.png`, `kenney_circle_05.png` | Death-burst particles (blood cloud, torn tissue, droplets), tinted in the material. | Kenney Particle Pack 1.1 (kenney.nl), from Brennan's asset library; license copy in the same folder | Kenney Vleugels | CC0 |
| `assets/textures/single_hex.png`, `single_hex_invalid.png` (replaced in place) | Editor hex tiles (valid / blocked), recolored with tissue grain. | Thrive's originals, reworked by `tools/mitoma/make_editor_hexes.py` | Revolutionary Games Studio; changes by MITOMA | CC-BY-SA 3.0 |
| `assets/mitoma/materials/EditorArrow_0.tres`, `_1.tres` | Bile-green editor direction arrow. | Copies of Thrive's arrow materials, recolored | Revolutionary Games Studio; changes by MITOMA | CC-BY-SA 3.0 |
| `assets/sounds/soundeffects/microbe-ambience.ogg`, `microbe-ambience2.ogg`, `microbe-ambience-3.ogg`, `ice-groans-ambience.ogg`, `underwater-explosions-ambience.ogg` (replaced in place) | Under-water ambience beds. | NOX Essentials (Nature, São Miguel Flows, Iceland Flows), from Brennan's asset library; layered/pitched by `tools/mitoma/make_ambience.py` | Nox Sound | CC0 |
| `assets/sounds/soundeffects/gui/button-hover-click.ogg`, `click_place_success.ogg`, `click_place_blocked.ogg`, `achievementSound.ogg` (replaced in place) | Menu / editor clicks. | Universal UI Soundpack (Modern3, Modern4, Retro11, Modern16), from Brennan's asset library; shaped by `tools/mitoma/make_sfx.py` | Nathan Gibson (https://nathangibson.myportfolio.com) | CC-BY 4.0 — credit required |
| `assets/sounds/soundeffects/` creature sounds: binding, engulfment, microbe-atp-damage, -collision, -death, -death-2, -ice-damage, -movement-1/2/3, -movement-ambience, -pickup-organelle, -release-toxin(-low), -slime-jet, -toxin-damage, pilus_puncture_stab, reproduction (replaced in place); raw takes in `assets/mitoma/source/audio/` | Creature sound effects. | Generated locally with Stable Audio Open 1.0 (`tools/mitoma/gen_sfx_stable_audio.py`, prompts + seeds in `takes.json`), shaped by `tools/mitoma/make_sfx.py` | MITOMA (AI-generated) | Output owned by user under the Stability AI Community License (free under US$1M annual revenue) — **re-check before public release**; released here under CC-BY-SA 3.0 |
| `assets/sounds/` music: main-menu-theme-1/2, main-menu-theme-jazz, microbe-theme-1, 3–10, microbe-editor-theme-1–5, multicellular-theme-1–4, 6, multicellular-editor-theme-1, extinct2 (replaced in place) | Menu, stage, editor, extinction and credits music. | Generated locally with ACE-Step 1.5 (`tools/mitoma/gen_music_ace_step.py`, prompts + seeds in `assets/mitoma/source/music_takes.json`), levelled by `tools/mitoma/make_music.py` | MITOMA (AI-generated) | ACE-Step 1.5 model and code: MIT; output released here under CC-BY-SA 3.0 |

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
