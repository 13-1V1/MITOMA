# M3 — Microbe stage visuals plan

Goal: "deep-sea documentary footage of things that shouldn't exist." Dark by
default, wet, realistic. Look only — no gameplay, balance or simulation
changes. Perf within 10% of `docs/PERF_BASELINE.md`.

## What Thrive already gives us (reuse, don't rebuild)

- **Shallow depth of field:** Thrive blurs the background plane
  (Options → Graphics → background blur). Kept on by default.
- **Chromatic aberration:** `src/engine/ChromaticFilter` with its own
  on/off and strength setting. Kept, default stays "slight".
- **Particulate:** each biome already has a background particle effect.

## What MITOMA adds

1. **Post-process filter** — `src/mitoma/MitomaPostFX.tscn` with one
   screen shader (`shaders/mitoma/MitomaPost.gdshader`), placed next to
   Thrive's ChromaticFilter in `MicrobeStage.tscn` (one node added; the HUD
   draws above it). One pass, cheap:
   - color grade: crush blacks, pull saturation down, tint toward the
     palette (murky teal, deep green, bile, bruise);
   - vignette: darkness at the edges, like a submersible light;
   - film grain;
   - faint caustic light that drifts slowly.
2. **Per-biome grading** — `simulation_parameters/mitoma/biome_grades.json`
   (tint, brightness, saturation per biome background name). The filter
   reads the current patch from the stage itself, so no Thrive code
   changes.
3. **Graphics toggles** — `MitomaSettings` saved in
   `user://mitoma_settings.json`, separate from Thrive's settings: film grain,
   vignette, color grade, caustics. They show up in Options → Graphics as a
   "MITOMA" block, added at runtime by `src/mitoma` code (a one-line hook in
   `OptionsMenu.cs`). Gamepad-focusable.
4. **Wetter membranes** — new albedo / damaged textures for the 6 membrane
   types (Gemini via Chrome, tileable), normal maps baked from them by a
   script, replaced in place at Thrive's paths. In `Membrane.gdshader` only
   the surface values change (lower roughness = wet sheen).

## Not in M3

- New background layer art (44 textures). The grade covers all biomes;
  revisit if screenshots say otherwise.
- Organelle models and textures: the grade unifies them. Gore and death
  effects are M4.

## Checks

- Sandbox: `MicrobeStageStarter.tscn` screenshots, before and after, in at
  least 3 biomes.
- Every toggle works and saves.
- Benchmark within 10% of baseline.
- Show Brennan before M4.
