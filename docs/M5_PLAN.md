# M5 — Multicellular reskin (+ light Macroscopic pass)

Brennan picked **Option C** (12/13/2026): full reskin of what's unique to
multicellular and its editor; on Macroscopic (a Thrive "prototype" stage)
only cheap, carry-over touches.

## What's already MITOMA

Multicellular runs inside the microbe stage (`MulticellularStageStarter` =
`MicrobeStage` + a multicellular species), so the M3 membranes, biome
grade, grain, caustics and M4 gore already apply. The editor panels already
carry the M2 palette.

## What still looks like Thrive (baseline shots `m5_base_*`)

| Piece | Where | Now |
|---|---|---|
| Editor hex tiles | `assets/textures/single_hex.png`, `single_hex_invalid.png` (used by `ValidHex/InvalidHex/OldHex/IslandHex.material`) | gray glow with a pale cyan rim |
| Editor "forward" arrow | `assets/models/EditorArrow.mesh` (embedded materials) | bright cyan, see-through |
| Cell-to-cell connections | `IntercellularConnection.tscn` + `assets/textures/IntercellularMatrix.png` / `…Normal.png` | clean gray capsule, tinted by species |
| Macroscopic stage | `MacroscopicStage.tscn` | no MITOMA filter at all; orange haze |
| Macroscopic HUD | `MacroscopicHUD.tscn` | blue editor-button ring |

The hex tiles and arrow are shared with the microbe editor, so fixing them
also finishes an M2/M3 leftover there.

## Planned changes

1. **Hex tiles** — redraw `single_hex.png` / `single_hex_invalid.png` in
   place (same size, same alpha shape): a wet tissue-slide cell with a thin
   bile-green rim; invalid = dark clotted red. Script:
   `tools/mitoma/make_editor_hexes.py`. Needs `.gitattributes` lines
   (Thrive paths).
2. **Editor arrow** — swap its two surface colors to bile / sickly green
   through `surface_material_override` lines in `EditorArrow.tscn`, using a
   new material in `assets/mitoma/materials/`. Applied by a re-runnable
   script.
3. **Cell connections** — new shader `shaders/mitoma/Sinew.gdshader`
   pointed at from `IntercellularConnection.tscn`: the joint looks like the
   cells' own membrane stretched and fused (MITOMA membrane tissue, rounded
   tube lighting, raw red core), still tinted by species. A first try (flat
   striped pink texture) looked cheap and was judged in a sandbox that
   spread cells apart; real colonies pack tight, so the joint is checked in
   the real stage (`tests/mitoma/StageColonyShot`, grows a colony with
   Thrive's own cheats).
4. **Macroscopic filter** — add the `MitomaPostFX` node to
   `MacroscopicStage.tscn` and let it read the biome from any creature stage
   (one small change in `MitomaPostFX.cs`, MITOMA's own file).
5. **Macroscopic HUD ring** — move the blue to the M2 palette (check whether
   `reskin_ui.py` just missed this scene; if so, add it there).

All Thrive-file edits go through one re-runnable script,
`tools/mitoma/apply_multicellular.py`.

## Not in M5

- Macroscopic creature skins, terrain, metaball editor (gray plane, white
  balls) — prototype stage, may be rewritten upstream.
- Gameplay, balance, cell-type rules.
- Audio (M6), controller (M7).

## Checks

- Sandbox: `tests/mitoma/MulticellularTest` — joined cells + hex tiles up
  close, without booting the game.
- Real build: stage, body-plan editor, Macroscopic stage via
  `ScreenshotRunner` (now takes a button to press, for editor tabs).
- Benchmark A/B against a run with Thrive's files, back to back.
- Screenshots to Brennan before M6.

## Status (12/13/2026)

Items 1–5 done on `m5-multicellular`. Checked in MulticellularTest
(sinew vs Thrive), real body-plan editor, microbe editor and Macroscopic
stage shots (`m5_*`), benchmark in `docs/PERF_BASELINE.md`.
