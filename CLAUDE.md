# MITOMA

Dark body-horror reskin of **Thrive 2.0.0** (Godot 4.7.2 .NET, C#, GPLv3 code,
CC-BY-SA 3.0 assets). Pass 1 changed look, sound, branding and controller
support only. **Pass 2 started 12/14/2026** (Brennan: "Start Pass 2 now"):
gameplay and balance changes are allowed, one feature branch at a time
(`p2-…`), each agreed with Brennan before building. Ideas live in
`docs/PASS2_IDEAS.md` (what's built is logged at its end; gameplay code is
in `src/mitoma/gameplay/`). Pass 1 is complete except Brennan's real-pad
playthrough (checklist in `docs/M8_PLAN.md`).

## Where things are

- `docs/SETUP.md` — build and run commands (Godot path, native libs).
- `docs/CODEMAP.md` — where visuals, UI, audio, input and branding live.
- `docs/PERF_BASELINE.md` — M0 frame rate; reskin must stay within ~10%.
- `docs/PASS2_IDEAS.md` — parked gameplay ideas for after Pass 1.
- `ASSET_LICENSES.md` — log every new or replaced asset here (CC0 / CC-BY /
  CC-BY-SA only).
- `AGENTS.md`, `doc/` — Thrive's own contributor docs and code style.

## Milestones

M0 fork & build — done. M1 rebrand — done. M2 UI reskin — done (open
follow-ups: Roboto Mono for number readouts, cyan "+" badges in the editor
report). M3 microbe visuals — done (follow-ups in `docs/M3_PLAN.md`). M4 gore FX — done
(`tools/mitoma/apply_gore.py`, `src/mitoma/gore/`, Gore toggle). M5 multicellular — done
(`apply_multicellular.py`, `shaders/mitoma/Sinew.gdshader`; Macroscopic got
filter only — it's a Thrive prototype). M6 audio — done (files replaced in place
by `make_ambience.py`, `make_sfx.py` + `dubfx.py`, `make_music.py`; Suno music swap
pending after 12/25/2026, see `docs/M6_PLAN.md`). M7 controller — done (`apply_pad_bindings.py`,
`src/mitoma/input/`; tests `PadInputTest`, `FocusSweepTest`; real-pad playtest
still to do). M7b HUD/onboarding — built (`src/mitoma/hud/`, `HudTidy` autoload;
tests `OnboardingCapture`, `TutorialSlotTest`, `GoalLineTest`, `EditorRoundTripTest`; see `docs/M7B_PLAN.md`). M8 verify — done 12/15/2026 except the real-pad
playthrough (`docs/M8_PLAN.md`; `BrandSweep` test; perf 159/148). Pass 1 loading-screen
art: `install_loading_art.py`, `MitomaBrand.LOADING_GALLERY`.
Show screenshots at the end of M2–M5 before moving on.

## Rules for changes

- Keep upstream merges easy: new files, swapped assets and data edits over
  edits inside Thrive's scripts. When a Thrive file must change, keep it to
  a line or two that calls into `src/mitoma/`.
- All branding switches are in `src/mitoma/MitomaBrand.cs`.
- English text is rebranded by `tools/mitoma/rebrand_text.py` (edits
  `locale/en.po`, safe to re-run). Add wording changes there, not by hand.
  Only English is loaded (`project.godot` → `locale/translations`).
- UI look is applied by re-runnable scripts in `tools/mitoma/`:
  `reskin_ui.py` (palette swap in theme, UI scenes, UI SVGs),
  `reskin_menu_bg.py` (menu backgrounds), `recolor_gui_images.py`
  (separator PNGs). After an upstream merge, take Thrive's version of a
  conflicting file and re-run them. Palette: `docs/M2_PLAN.md`.
- Logos and icons were replaced **in place** (same file names as Thrive's).
  `tools/mitoma/make_placeholder_logo.py` redraws the placeholders.
- Asset storage: **plain git, never LFS.** Thrive's LFS server is theirs —
  we can't and shouldn't upload to it. New assets go in `assets/mitoma/`
  (covered by one `.gitattributes` rule). An asset replaced in place at a
  Thrive path needs its own `-filter -diff -merge binary` line in
  `.gitattributes`, or the push fails. Keep each file under 100 MB.
- New code files get Brennan's two-line header. Never add it to, or remove
  notices from, Thrive's files.
- Anything MITOMA adds that a player reads uses imperial units. Thrive's
  existing scientific units stay as they are in Pass 1.
- Branch per milestone (`m2-ui-reskin`, …), merge to `main` when verified.
  `master` mirrors upstream Thrive — don't commit to it.

## Working without booting the whole game

- `tests/` is MITOMA's sandbox (Thrive's tests are in `test/`). It is
  excluded from exports.
- `tests/tools/ScreenshotRunner.tscn -- <scene> <seconds> <name>` opens one
  scene, saves a PNG to `tests/tools/shots/` and quits.
- `tests/perf/BenchmarkRunner.tscn -- <label>` runs the microbe benchmark
  unattended and saves the result.
- `src/stage_starters/*.tscn` jump straight into a stage or editor.
- After C# edits: `dotnet build Thrive.sln`. After replacing an asset:
  `godot --headless --import --path .`

## Gotchas

- Thrive's source files are UTF-8 with BOM and CRLF. Preserve both.
- User data is `%APPDATA%\MITOMA`. Never point it back at `Thrive`.
- The game never contacts Thrive's servers: news feed, social links, bug
  report and translation links are off via `MitomaBrand`. Keep it that way.
