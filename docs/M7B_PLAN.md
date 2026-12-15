# M7b — HUD and onboarding cleanup

Status: built on `m7b-hud-onboarding` (Brennan OK'd A–G 12/14/2026); see "Built" at the end.

## Why

Brennan's playtest: lost, couldn't find food, HUD boxes stacked on each other,
screens went unread.

## How it was measured

`tests/mitoma/OnboardingCapture.tscn -- <seconds>` starts a new microbe game,
dismisses the welcome with A, wanders with the left stick and logs every visible
HUD panel and tutorial box every 2 s. It screenshots each time the set changes.
Run with `tutorials.json.gz` moved aside (restored after) so it plays as a
brand-new player. 4-minute run: 19 screenshots, in `tests/tools/shots/m7b_*.png`.

## What a new player sees (first 4 minutes)

| Time | On screen |
|---|---|
| 0 s | Welcome box (modal, centered). Fine. |
| 2 s | Movement tutorial, right column. |
| 24 s | Glucose tutorial ("follow the line to a white cloud"), right column. |
| 24–240 s | Glucose tutorial never clears: the wandering cell found too little glucose. |
| 112–154 s | Staying-alive tutorial opens **on top of** the glucose one. |
| always | "At Cursor" panel top right, usually "Nothing here". |

## Problems found

1. **Tutorials stack.** Two tutorial boxes sit in the same right-hand slot;
   the newer one covers the older (m7b_07–14, about 40 s).
2. **Tutorial covers the At Cursor panel.** The staying-alive box hides the
   bottom of At Cursor (m7b_08), and the right column is crammed: At Cursor,
   tutorial, population, health/ATP all stacked down one edge.
3. **HUD messages land under At Cursor.** Pop-up messages (top right) overlap
   the At Cursor panel half the time (66 of 121 samples).
4. **The guide line to food is hard to see.** It's a thin gray-brown line on a
   near-black background; with the MITOMA color grade on it goes browner
   still (m7b_03 graded vs. ungraded). That's the one thing the glucose
   tutorial tells you to follow.
5. **At Cursor is always open**, even when it says "Nothing here". Constant
   clutter for a new player.
6. **Patch-name banner** crosses the middle of the screen on arrival.
7. Old follow-up: the bright cyan **C** button stands out against the palette.

## Proposed fixes (Pass 1: look and layout only)

All scene/theme edits or a line or two calling into `src/mitoma/`.

- **A. One tutorial slot, out of the way.** Move the tutorial boxes to the
  upper middle-left, clear of At Cursor and the bars. Scene edit.
- **B. One tutorial at a time.** When a new box opens, hide the older one
  until the new one closes. Small `src/mitoma/` helper hooked from the
  tutorial GUI — touches Thrive tutorial code by one line. *Needs your OK
  (borderline logic).*
- **C. Move HUD messages** below the At Cursor panel. Scene edit.
- **D. Brighter guide line.** Bright bone-white/pale-red line, thicker,
  so it reads through the grade. Check glucose clouds also read "white"
  through the grade.
- **E. Hide At Cursor when empty.** Collapse to its title bar on
  "Nothing here". Small hook. *Needs your OK.*
- **F. Smaller, higher patch banner.** Scene/theme edit.
- **G. Recolor the cyan C button** to the palette.

Check: rerun OnboardingCapture, expect zero tutorial overlaps, screenshots,
benchmark within 10%.

## Out of scope (Pass 2 or your call)

- Food scarcity and hostility — balance. Thrive's new-game screen already
  has an Easy preset and compound-density settings. Changing the default
  difficulty is your decision.
- New tutorial steps or hand-holding logic (e.g., pointing at specific food,
  holding off predators early).

## Built

All in `src/mitoma/hud/`, loaded by the `HudTidy` autoload (one line in
`project.godot`). No Thrive scene or script edited: `HudTidy` watches
`SceneTree.NodeAdded` and adjusts Thrive's nodes as they appear.

- **A/B** `TutorialSlot.cs` — two lanes, each drawing one box at a time:
  - *Goal lane*, top left (16, 44): next-step boxes (movement, glucose,
    ammonia/phosphate, leave colony, open process panel, engulfed, unbind).
  - *Info lane*, Thrive's right-edge spot: background facts (staying alive,
    member died, environment, pausing...). "Press this button" boxes
    (editor button, become multicellular) stay here next to their button and
    outrank info boxes.
  Each frame the drawn box takes the first spot clear of open HUD panels
  (At Cursor, environment, compounds, process panel, the other lane's box):
  goal lane top left → top center; info lane Thrive's spot → left of At
  Cursor → top center.
  Hidden boxes are tucked away with zero scale and alpha (still `Visible`, so
  Thrive's tutorial state is untouched) and return when the covering box
  closes. First version was newest-wins in one slot; Brennan's playtest showed
  "member died" hiding "press the editor button", hence the lanes.
- **C** No change needed: messages are centered text in a full-width strip;
  the capture's overlap was the strip's rectangle, not the text.
- **D** `HudLooks.cs` + `shaders/mitoma/GuideLine.gdshader` — guide lines get
  a material that undoes Thrive's 94% darkening, tinted bone, wedge base
  half-width 0.3 → 0.45. It fades in from 1.6× the player's cell radius over
  4 units, so it no longer runs into the cell (Brennan: "looks messy").
- **E** `HudLooks.cs` — the "Nothing here" label is hidden, so At Cursor
  shrinks to its title bar when empty.
- **F** `HudLooks.cs` — patch banner moved from mid-screen to 13% down,
  font 55 → 34 px, narrowed to clear the tutorial slot and At Cursor.
- **G** `tools/mitoma/recolor_gui_images.py` — all 16 `bevel/*Active.png`
  pressed-button images recolored cyan → bile yellow (logged in
  ASSET_LICENSES.md, plain-git lines in .gitattributes).

Checks:
- `tests/mitoma/TutorialSlotTest.tscn` — 17/17 pass, twice (incl. goal box
  moves clear of an open environment panel) (lanes, goal box
  never hidden by info, editor-button box wins the info lane, restore,
  At Cursor, banner).
- `tests/mitoma/EditorTutorialProbe.tscn` (microbe and multicellular
  editors, new player) — one tutorial at a time, no overlaps; Thrive runs
  editor tutorials in sequence, so no lane change there.
- OnboardingCapture, 4 minutes as a new player: no tutorial-on-tutorial or
  tutorial-on-bars overlaps. The bot cleared the glucose tutorial in ~50 s
  (before: never in 4 minutes) and reached the reproduction and editor
  tutorials.
- Multicellular stage tutorials are not moved (separate tutorial scene).

Perf (stationary / AI; floor 133 / 131), all on 12/14/2026, plugged in:
- m7b-hud-tidy 124.5 / 135.4
- m7b-hud-tidy-rerun 109.4 / 104.2
- m7b-control-no-tidy (HudTidy removed) 80.6 / 33.8

The control without MITOMA's HUD script scored worst, so the machine was
slowing down (likely heat), not the code. HudTidy's per-frame cost is a loop over
about 20 tutorial boxes. **Rerun the benchmark on a cool machine before merging.**

### Goal line (added 12/14/2026, Brennan: "Yes, add it")

`src/mitoma/hud/GoalLine.cs` — one line at the top centre of the microbe HUD,
for players who closed or already saw the tutorials. Reads only what the game
already shows; changes nothing:

- editor button lit → "Ready to evolve. Press [Y / M]" (gamete wording for
  sexual reproduction), using Thrive's KeyPrompt so the icon follows pad/keyboard
- ATP under 25% → "Low on energy. Find food."
- otherwise → "Eat ammonia and phosphate to fill the ring (N%)", N read from
  the editor button's ring bars

Hidden while a next-step tutorial box is drawn. Text keys `MITOMA_GOAL_*` are
added by `rebrand_text.py` (NEW_ENTRIES, idempotent). Patch banner moved to
anchor 0.145 to clear it. Test: `tests/mitoma/GoalLineTest.tscn` — 11/11.

### Playtest fix 12/14/2026 — info box landed on the goal line

Brennan's playtest: "member died" box covered the goal line and its Y icon.
Cause: At Cursor grew tall, the info box fell back to a top spot that didn't
know about the goal line. Now the info box slides along the right edge
between At Cursor and the health/ATP/population pieces; only if there's no
room does it go beside At Cursor, below the goal line and the message strip.
Goal line, message text, bottom-right pieces and the screen edge all count as
blocked. GoalLineTest recreates that screen with At Cursor 0/300/520 px tall
and checks every pair — 59/59. TutorialSlotTest 17/17.

### Playtest fix 12/14/2026 — error popup on entering the editor

The stage leaves the scene tree while the editor is open; GoalLine and
TutorialSlot kept measuring the screen every frame → "!is_inside_tree()"
(9,716 times in Brennan's log) → Thrive's unhandled-error popup. All HUD
measuring now checks the node is in the tree first. Test:
`tests/mitoma/EditorRoundTripTest.tscn` (real editor entry) and `-- detach`
(stage out and back, goal line returns) — both 0 errors.

### Grok bot test fixes 12/14/2026

- Controller tutorial: "controller input is experimental" line removed
  (`rebrand_text.py` REMOVALS).
- Goal line while dead: "Your cell died. A new one is on its way." (hidden if
  a blocking window such as extinction is up). Boxes under the line keep a
  reserved 12 px gap even while it's briefly hidden.
- "Saving succeeded" moved to a band below the cell (56–72% height), clear of
  the message lines (`OverlayPlacement`).
- "No longer eligible for achievements" (cheats only): original made
  see-through, a twin label shows above the hotbar (`OverlayPlacement`).
- Fossil buttons: their layer is drawn first so HUD panels sit on top.
- Editor tutorial boxes slide off Cell Statistics, keep clear of the cell at
  screen centre and the parts list; if the gap is narrow the box gets
  narrower and taller instead of scrolling (`EditorTutorialDodge`).
  EditorTutorialProbe now forces the stats panel on: no overlaps.
- Not visually checked yet: save overlay, achievements twin, fossil layer,
  respawn line. Still to do: rotate glyph size, Confirm hint, loading screen.
- Starvation at the vent start → `docs/PASS2_IDEAS.md` (balance).
