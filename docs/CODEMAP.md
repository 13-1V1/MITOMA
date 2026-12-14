# MITOMA — Code map (Thrive v2.0.0)

Where the things Pass 1 touches live. Paths are from the repo root. Line
numbers are from `v2.0.0` and will drift.

## Big picture

- Godot 4.7.2 .NET, C# game code in `src/`, C++ native library in
  `src/native/` (prebuilt, see `docs/SETUP.md`).
- Game data is JSON in `simulation_parameters/` — which texture a membrane
  uses, which model an organelle uses, biome colors, music lists.
- Main scene: `src/general/MainMenu.tscn`.
- The Multicellular Stage is **not** a separate scene. It runs inside
  `MicrobeStage` (`src/stage_starters/MulticellularStageStarter.cs`).
- `src/stage_starters/*.tscn` jump straight into a stage or editor — good
  starting points for sandbox scenes.

## Visuals

| What | Where |
|---|---|
| All shaders | `shaders/` (`Membrane`, `MembraneWaterRipple`, `Organelle{Opaque,Transparent,Emissive}`, `MicrobeBackground`, `Chromatic`, `ScreenDamage`, `EngulfEffect`, `CompoundCloudPlane`, `IntercellularConnection`, `Metaball`, …) |
| Membrane scene + code | `src/microbe_stage/Membrane.tscn`, `Membrane.cs`, `MembraneShapeGenerator.cs` |
| Membrane textures per type | `simulation_parameters/microbe_stage/membranes.json` → `assets/textures/*Membrane*.png` |
| Membrane shader values (dissolve etc.) | `src/microbe_stage/components/MicrobeShaderParameters.cs` |
| Organelle models | `simulation_parameters/microbe_stage/organelles.json` (`Graphics.ScenePath`) → `assets/models/organelles/*.tscn` |
| Organelle visuals code | `src/microbe_stage/systems/MicrobeVisualsSystem.cs`, `TintColourApplyingSystem.cs`, `OrganelleModelPresentation.cs` |
| Biome light and color | `simulation_parameters/microbe_stage/biomes.json` (`Background`, `Sunlight.Colour`, `EnvironmentColour`, `CompoundCloudBrightness`) |
| Background layers + particles | `simulation_parameters/microbe_stage/backgrounds.json` → `assets/textures/background/`, `src/microbe_stage/particles/background/` |
| Background rendering | `src/microbe_stage/BackgroundPlane.tscn`, `MicrobeCamera.cs`, `MicrobeStage.cs` (`UpdateBackground`) |
| World environment (glow, bloom) | `src/microbe_stage/MicrobeWorldEnvironment.tscn` / `.cs` |
| Chromatic aberration | `src/engine/ChromaticFilter.tscn` / `.cs` |
| Screen filters / overlays | `src/engine/ScreenOverlays.tscn` (autoload), `ScreenFilter.tscn`, `simulation_parameters/common/screen_effects.json` |
| Death burst | `src/microbe_stage/systems/MicrobeDeathSystem.cs`, `CellBurstEffectSystem.cs`, `particles/CellBurstEffect.tscn` |
| Engulfing / digestion | `src/microbe_stage/systems/EngulfingSystem.cs`, `EngulfedDigestionSystem.cs`, `EngulfedHandlingSystem.cs`, `Endosome.tscn` |
| Multicellular extras | `src/multicellular_stage/IntercellularConnection.tscn`, `CellBillboard.tscn` |
| Macroscopic prototype (leave alone) | `src/macroscopic_stage/` |

## UI

| What | Where |
|---|---|
| Theme | `src/gui_common/thrive_theme.tres` — referenced directly by ~100 scenes, no global project theme |
| Font variations / raw fonts | `src/gui_common/fonts/*.tres`, `assets/fonts/` |
| Main menu | `src/general/MainMenu.tscn` / `.cs`; backgrounds `assets/textures/gui/BG_Menu0{1,2,3}.png` |
| Microbe + multicellular HUD | `src/microbe_stage/MicrobeHUD.tscn`, `HUDBottomBar.tscn`, base in `src/general/base_stage/` |
| Cell editor | `src/microbe_stage/editor/MicrobeEditor.tscn`, `CellEditorComponent.tscn` |
| Multicellular editor | `src/multicellular_stage/editor/MulticellularEditor.tscn`, `CellBodyPlanEditorComponent.tscn` |
| Options menu | `src/gui_common/menus/OptionsMenu.tscn` / `.cs`; values in `src/engine/Settings.cs`; presets in `GraphicsPresets.cs` |
| Credits | `src/gui_common/CreditsScroll.tscn`, data `simulation_parameters/common/credits.json`; licenses `dialogs/LicensesDisplay.cs` |
| Encyclopedia | `src/thriveopedia/`, wiki content `simulation_parameters/common/wiki.json` |
| Tutorials | `src/tutorial/`; text is translation keys in `locale/en.po`; `simulation_parameters/common/help_texts.json` |

Adding a graphics toggle: copy the `DisplayBackgroundParticles` pattern —
property in `Settings.cs`, `CheckButton` in `OptionsMenu.tscn`, field +
apply + `On…Toggled` handler in `OptionsMenu.cs`.

## Audio

| What | Where |
|---|---|
| Music player | `src/general/Jukebox.cs` (autoload) |
| Track lists per category | `simulation_parameters/common/music_tracks.json` (Menu, MicrobeStage, MicrobeEditor, MulticellularStage, MulticellularEditor, Extinction, …; lists can be limited to a biome via `ExclusiveToContexts`) |
| Music files | `assets/sounds/*.ogg` |
| SFX files | `assets/sounds/soundeffects/`, `…/soundeffects/gui/` |
| SFX references | hard-coded `res://` strings in C# (`MicrobeDeathSystem`, `DamageSoundSystem`, `MicrobeMovementSoundSystem`, `EngulfedHandlingSystem`, `GUICommon`, `Constants.cs`, …). Swapping a file in place needs no code change. |
| Buses | `default_bus_layout.tres` — Master, Music, Ambiance, SFX, GUI |

## Input

| What | Where |
|---|---|
| Input system | `src/engine/input/InputManager.cs` + `RunOn…` attributes; docs `doc/input_system.md` |
| Input map | `project.godot` `[input]` (already has 26 joypad events); rebind list `simulation_parameters/common/input_options.json` |
| Controller detection | `ControllerTypeDetection.cs`, `ActiveInputMethod.cs` |
| Prompt icon swap | `src/gui_common/KeyPromptHelper.cs`, icons `assets/textures/gui/xelu_prompts/` |
| Deadzones, sensitivity | `Settings.cs`, `InputManager.LoadControllerDeadzones()` |
| Focus navigation | `src/engine/GUIFocusSetter.cs`, `src/gui_common/FocusGrabber.tscn` |
| Rebind UI | `src/engine/input/key_mapping/` |

Thrive already had controller support in gameplay and menus. M7 adds:
the pad map (`tools/mitoma/apply_pad_bindings.py`), the editor pad cursor
(`src/mitoma/input/PadCursor.cs`) and the one-time saved-controls merge
(`src/mitoma/input/MitomaPadDefaults.cs`). See `docs/M7_PLAN.md`.

## Branding and network (M1 targets)

| What | Where |
|---|---|
| Game name, description, icon, splash | `project.godot` (`config/name`, `config/description`, `config/icon`, `boot_splash/image`) |
| **Save folder** | `project.godot` `config/custom_user_dir_name="Thrive"` |
| Window title | `src/engine/PostStartupActions.cs` (`"Thrive - " + version`) |
| Logos / icons | `assets/misc/thrive_logo_big.png`, `icon.png`, `icon.ico`, `assets/textures/gui/logo_small.png` |
| Intro videos | `assets/videos/intro.ogv`, `microbe_intro2.ogv` |
| Export names | `export_presets.cfg` (product name, company, bundle id, Steam presets) |
| News feed (only automatic network call) | `src/general/ThriveNewsFeed.cs` → `Constants.MainSiteFeedURL`; on by default via `Settings.ThriveNewsFeedEnabled` |
| Launcher hooks | `src/engine/LaunchOptions.cs`, `SafeModeStartupHandler.cs`, "exit to launcher" in `MainMenu.cs` |
| Steam | `src/steam/SteamHandler.cs` — only active in the `_steam` export presets; app id 1779200 |
| Links that open a browser | `MainMenu.cs` / `.tscn` (site, store, GitHub, socials), `PauseMenu.cs` (bug report), `OptionsMenu.cs` (Weblate), `Thriveopedia.cs` (wiki) |
| Patch notes | local files only, `simulation_parameters/common/patch_notes.yml` |

No in-game crash upload or update check was found; Thrive's separate
launcher does those.

## Language

52 translations in `locale/*.po`, listed in `project.godot`
`[internationalization]`. Choice is `Settings.SelectedLanguage` (empty =
system language). English text is `locale/en.po` — about 90 lines mention
"Thrive".

## Performance tools

- Built-in benchmarks: `src/benchmark/microbe/MicrobeBenchmark.tscn`,
  `CloudBenchmark.tscn` (Main menu → Benchmarks).
- Unattended runner: `tests/perf/BenchmarkRunner.tscn` (MITOMA addition).
- In game: F3 = FPS counter, Shift+F3 = metrics, Ctrl+F3 = debug panel.
- Launch flags: `--thrive-disable-videos`, `--disable-mods`,
  `--skip-cpu-check`, `--disable-avx` (`src/engine/LaunchOptions.cs`).
