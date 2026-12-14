# M6 — Audio swap

Goal: everything a player hears in the menus, microbe + multicellular stages
and both editors sounds like MITOMA — "deep-sea documentary footage of things
that shouldn't exist." Slow, dark, wet, organic; a documentary score that has
gone wrong. Gameplay audio *triggers* don't change (Pass 1): only the files.

## What Thrive plays (`assets/sounds`, 184 MB)

**Music** — `simulation_parameters/common/music_tracks.json`

| Category | Tracks now | MITOMA target |
|---|---|---|
| Menu | main-menu-theme-1, 2 | 2 new |
| MicrobeStage | microbe-theme-1, 3–10 (9) | 6 new |
| MicrobeEditor | microbe-editor-theme-1–5 | 3 new |
| MulticellularStage | 3 microbe + multicellular-theme-1–4, 6 | 4 new + reuse 3 microbe (as Thrive does) |
| MulticellularEditor | 1 own + 2 microbe-editor | 1 new + reuse 2 |
| Extinction | extinct2 (one-shot) | 1 new sting |
| Credits | main-menu-theme-jazz | 1 new |
| Ambience bus (microbe + multicellular) | 5 loops | 5 new beds |
| Macroscopic and later | own tracks | left as Thrive (prototype stages) |

**Sound effects** — `assets/sounds/soundeffects` (24) + `gui/` (4): death ×2,
engulfment, binding, reproduction, collision, movement ×3 + bed, organelle
pickup, toxin release ×2, toxin / ATP / ice / radiation damage, slime jet,
pilus stab, ambiences; GUI hover-click, place ok / blocked, achievement.

## Sources (brief's order: library → free CC → generated → local AI)

| Source | License | Use |
|---|---|---|
| Library: NOX Essentials (1,644 files: caves, drips, flows, water) | **CC0** ✓ | ambience beds, wet textures |
| Library: Universal UI Soundpack (Nathan Gibson) | **CC-BY 4.0** ✓ (credit) | GUI sounds |
| Library: horror SFX pack (150 wav: Liquids, Monsters, Stingers, Ambient) | **unknown** — no license file | ideal for death/engulf/stings — **needs Brennan's OK** |
| Library: AlkaKrab sci-fi music | ✗ no redistribution; open-source use needs the author's permission | not used |
| Library: general_sfx, interface_bleeps | unknown, retro style | not used |
| Local AI: ACE-Step 1.5 (music), Stable Audio Open 1.0 (SFX) | code MIT; model terms to check before public release (Stable Audio: Stability Community License) | music, gap-filling SFX |

## How it's wired (merge-friendly)

- Thrive loads most sounds by hard-coded path in its C# files, so files are
  **replaced in place** (same paths, like the logos): no Thrive code or
  data changes. Each replaced file gets a `-filter -diff -merge binary`
  line in `.gitattributes` (plain git, never LFS).
- Re-runnable builders: `tools/mitoma/make_ambience.py` (beds),
  `tools/mitoma/make_sfx.py` (effects, level-matched to Thrive's
  originals read from git master), a music builder to come.
- Horror SFX pack: Brennan OK'd it, but its source couldn't be traced, so
  it's **not used** — MITOMA's repo is public and GPL; unknown-license audio
  is a risk the brief's CC-only rule exists to avoid.
- Every file logged in `ASSET_LICENSES.md`.

## Checks

- Sandbox `tests/mitoma/AudioTest` — plays each category / SFX in turn and
  renders a level report (peak / loudness) so nothing clips or is silent.
- Real build: menu → microbe → editor → multicellular, log which tracks play.
- No frame-rate check needed (same number of streams), but benchmark once.
- Brennan listens to a short sample reel before merge (brief: show M2–M5;
  audio needs ears).

## Music: Suno swap pending (after 12/25/2026)

Brennan wants the final music from **Suno** (Pro plan — commercial rights).
All 24 tracks were generated in the Suno workspace "Mitoma" (2 takes each);
his liked takes are listed in `assets/mitoma/source/suno_picks.json`. The
account had 1 download left, so the ACE-Step music stays in the game until
downloads refresh on 12/25/2026. Then:

1. Brennan likes his picks for the 4 still-open tracks.
2. Download each pick as WAV into `C:\AI-Workbench\outputs\audio\mitoma_music\<name>.wav`
   (same folder `make_music.py` reads).
3. `python tools/mitoma/make_music.py` — levels each onto Thrive's path.
4. Update the ASSET_LICENSES music row (Suno, Pro plan, owned by Brennan).
