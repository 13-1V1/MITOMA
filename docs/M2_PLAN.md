# M2 — UI reskin plan

Goal: dark "specimen lab" look. Thin lines, near-black panels, monospace
readouts, readable from a couch on a TV. Look only — no gameplay changes.

## How (merge-friendly)

Thrive styles its UI in one theme, `src/gui_common/thrive_theme.tres`, but
37 scenes also hard-code its cyan, and 50 have their own style boxes. So the
reskin is a **re-runnable script**, `tools/mitoma/reskin_ui.py`, the same
pattern as `rebrand_text.py`:

1. Swap Thrive's UI colors for the MITOMA palette (exact color matches only,
   alpha kept) in the theme and in UI scenes under `src/`.
2. In the theme only: square off rounded corners (7 px → 2 px), and turn
   white text into bone.
3. Safe to re-run. After an upstream merge: take Thrive's version of a
   conflicting file, re-run the script.

Main menu: Thrive's default 3D background is a space scene (planet,
comets), which is off-brief. Keep only the two deep-sea vent scenes and
regrade them darker and murkier. The 2D fallback images get Gemini prompts in
`prompts/images/`.

## Palette

| Role | Color | Hex |
|---|---|---|
| Panel / button fill | near-black green | `#0E1513` |
| Deep panel | void | `#090D0C` |
| Disabled fill | wet slate | `#1F2120` |
| Line (normal border) | murky teal | `#2F5A52` |
| Line (dim) | dead teal | `#455F55` |
| Hover fill | deep green | `#1E3A33` |
| Accent (focus, pressed, highlights) | bile yellow | `#C2B85A` |
| Accent bright | bile bright | `#D9D173` |
| Links / selection | bruise purple | `#6B4579` / `#80548C` |
| Selection glow | sickly pink, 40% | `#C7738C` |
| Text | bone | `#DCD5C6` |
| Danger (later, M4) | arterial red | `#8E1B1B` |

Bile yellow is the focus color because it reads clearly on a dark screen and
from across a room, which matters for gamepad focus.

Fonts: buttons and headings stay Jura (already a lab look). Body stays Lato
for readability. Roboto Mono (already in Thrive, Apache 2.0) for number
readouts — HUD bars, editor stats — done per scene after the theme pass.

## Checks

- Screenshots: main menu, options, new-game setup, pause, microbe HUD,
  microbe editor, multicellular editor.
- Gamepad focus visible on every one of those.
- Perf: benchmark stays within 10% of `docs/PERF_BASELINE.md`.
- Show Brennan before M3.
