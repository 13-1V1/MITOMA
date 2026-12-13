# M4 — Gore FX plan

Goal: deaths, eating and wounds feel visceral, like documentary footage of
something being torn open. Look only: no gameplay, balance or simulation
changes. Perf within 10% of `docs/PERF_BASELINE.md`.

## What Thrive does today

| Moment | Thrive visual | Where |
|---|---|---|
| Cell dies | 300 pale-blue "snowflake" sparkles burst out | `src/microbe_stage/particles/CellBurstEffect.tscn`, listed in `simulation_parameters/common/visual_resources.json` |
| Cell dies / is digested | membrane dissolves through a noise cutout, hard edge | `shaders/Membrane.gdshader` (`dissolveValue`) |
| Cell engulfs | cyan wavy ring around the eater | `src/microbe_stage/Membrane.tscn` engulf material `tint`, `shaders/EngulfEffect.gdshader` |
| Player hurt | flat red glow at the screen edges | `shaders/ScreenDamage.gdshader` |
| Cell hit | membrane flashes red | `MicrobeFlashingSystem.cs` (already red; leave) |

## What MITOMA changes

1. **Death burst** — new `src/mitoma/gore/CellBurstGore.tscn`, swapped in
   through `visual_resources.json` (data edit, one path). Three layers, all
   one-shot, no collisions:
   - a dark arterial-red cytoplasm cloud that blooms and slowly settles;
   - torn membrane shreds that tumble outward and slow in the water;
   - small droplets / flecks.
   A small `src/mitoma` script scales the child layers to the dead cell's
   radius (Thrive only scales the root). Same lifetime as Thrive's (5 s).
   Textures: Kenney Particle Pack + Smoke Particles (CC0, from Brennan's
   asset library), tinted in the material.
2. **Raw dissolve edge** — `Membrane.gdshader`: where the membrane is
   dissolving (death and digestion), the cut edge glows raw red tissue
   instead of a clean cut. A few lines, no new uniforms needed by Thrive.
3. **Eating** — engulf ring tint goes from cyan to bile / digestive acid
   (`Membrane.tscn`, one value), so swallowing reads as being dissolved.
4. **Wound screen** — `ScreenDamage.gdshader`: darker arterial red, with
   veiny / clotted edges instead of a smooth glow.
5. **Gore toggle** — "Gore effects" in Options → Graphics → MITOMA look
   (default on). Off = Thrive's original burst, clean dissolve edge, plain
   wound glow. For streaming or squeamish players.

## Not in M4

- Corpse chunks: they are gameplay objects (food); look stays.
- Compound cloud absorption: cloud colors identify compounds (gameplay
  readability). Revisit after M5 if it looks too clean.
- Damage flash color: already red.
- Sound: M6.

## Checks

- Sandbox `tests/mitoma/GoreTest.tscn`: spawns the burst at several cell
  sizes and a dissolving membrane; screenshots mid-burst, gore on and off.
- Real build: a death in `MicrobeStageStarter` (screenshot).
- Benchmark — the die-off part stresses exactly this. Within 10%.
- Show Brennan before M5.

## Status (12/13/2026)

Done on `m4-gore-fx`: items 1–5. Applied by `tools/mitoma/apply_gore.py`
(data paths and colors) plus marked edits in `shaders/Membrane.gdshader` and
`shaders/ScreenDamage.gdshader`. Checks: GoreTest, WoundTest, StageGoreShot
(real stage), benchmark A/B in `docs/PERF_BASELINE.md`.
