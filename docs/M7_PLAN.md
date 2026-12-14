# M7 — Controller support: report and plan

Status: **built on `m7-controller`; waiting on Brennan's controller playtest.** See "Built" at the end.
Branch: `m7-controller`.

## What Thrive already has

Thrive 2.0.0 has a real controller layer, so M7 is about filling gaps,
not building from zero.

- Auto-detects the pad type (Xbox / PlayStation) and swaps on-screen button
  prompts to match (`KeyPromptHelper`, CC0 Xelu prompt icons).
- Deadzone setup screen and rebinding screen in Options. Rebindable
  defaults come straight from the input map in `project.godot`.
- Menus have focus navigation (D-pad + A/B).
- Microbe stage: left stick moves, right stick aims, RT fires toxin.
  Movement auto-switches to screen-relative mode on a controller.
- Editors: A places, X opens the hex menu, B cancels, LB/RB rotate the part
  and switch the top tabs, LT/RT switch the sub-tabs.

## Gaps found

1. **Only 26 of 82 actions have a pad button.** Missing in the stages
   MITOMA covers: pause the game, engulf, sprint, slime, eject, mucocyst,
   siderophore, binding, reproduce, zoom. Missing in the editors: undo,
   redo, delete, camera pan, zoom, reset camera.
2. **The editors can't be used without a mouse.** Placing a part works off
   where the mouse is pointing on the hex grid. A controller has no way to
   move that point, so A has nothing to place on. This is the big one:
   it hits the cell editor and the multicellular body-plan editor.
3. **Start and Back do nothing.** The pause menu opens on B only.
4. **Old saved settings keep the old map.** Saved controls fully replace an
   action's buttons, so an install that saved settings before M7 won't
   see the new pad buttons until Options → Controls → Reset to defaults.
   New players are unaffected (fresh `%APPDATA%\MITOMA`).

## Proposed button map (Xbox names; PlayStation prompts swap automatically)

**Microbe and multicellular stage** (✱ = new)

| Button | Action |
|---|---|
| Left stick | Move (as now) |
| Right stick | Aim / look (as now) |
| RT | Fire toxin (as now) |
| ✱ LT | Engulf mode on/off |
| ✱ L3 (click left stick) | Sprint (hold) |
| ✱ X | Secrete slime (hold) |
| ✱ LB | Eject engulfed |
| RB | Pack commands (as now) |
| ✱ Y | Reproduce / go to editor (only when ready) |
| ✱ R3 (click right stick) | Binding mode on/off |
| ✱ D-pad up / down | Zoom in / out |
| ✱ D-pad left / right | Mucocyst / siderophore |
| ✱ Start | Pause menu (B still works) |
| ✱ Back | Pause the game (freeze time, no menu) |

**Cell editor and multicellular editor**

| Button | Action |
|---|---|
| ✱ Left stick | Moves an on-screen cursor (see below) |
| ✱ Right stick | Pan the camera |
| A | Place part / click what the cursor is on |
| X | Hex menu (as now) |
| B | Cancel / back (as now) |
| ✱ Y | Delete the part under the cursor |
| LB / RB | Rotate part, switch top tabs (as now) |
| LT / RT | Switch sub-tabs (as now) |
| ✱ D-pad up / down | Zoom in / out |
| ✱ D-pad left / right | Undo / redo |
| ✱ R3 | Reset camera |
| ✱ Start | Pause menu |

## How it gets built

1. **Input map (data only).** Add the new pad buttons to the `[input]`
   section of `project.godot`. That makes them the defaults and shows them
   in the rebind screen. No Thrive scripts change.
2. **Pad cursor for the editors (search, then fork).** Fork *Godot Gamepad
   Mouse* by mbMayer (MIT, Asset Library #4095, GDScript; MIT is fine
   inside our GPLv3 code). Put it in `src/mitoma/input/` as one small
   autoload:
   - on only in the editors, and only while the controller is the active
     input (the real mouse takes over the moment it moves);
   - it moves the real mouse pointer, so Thrive's hex placement, hover
     previews, tooltips and buttons all work unchanged;
   - it slows down over the hex grid for precise placement and uses
     Thrive's existing deadzone setting.
   It's registered with one autoload line in `project.godot`.
3. **Menu sweep.** Walk every MITOMA screen with only a pad, and fix any
   screen where focus gets lost or a button can't be reached:
   - main menu, new game, options (incl. rebind), credits;
   - pause, save/load, help;
   - editor report, patch map, cell editor, multicellular editor;
   - extinction / death screens.
   Fixes go in scenes (focus settings) or small `src/mitoma/` helpers,
   not inside Thrive's scripts.
4. **Prompts.** Check that the Xbox/PS button icons read clearly against
   the MITOMA palette, and that tutorial text shows the controller wording.
   Tint them only if they clash.
5. **Old saved settings.** Handled automatically instead of a README note
   (see "Built").

## Checks

- **Sandbox test** `tests/mitoma/PadInputTest`: feeds fake controller
   presses into the game and checks that every new button fires its
   action, and that the pad cursor moves the pointer and places a part in
   the cell editor. It saves screenshots and needs no real controller.
- **Real build:** `dotnet build`, then load each stage starter and both
   editors with the pad active. Look for input errors in the log.
- **Perf:** benchmark against the M0 baseline. It should be unchanged,
   since the cursor is idle outside editors.
- **Your playtest** with a real controller: one microbe life, one trip to
   the editor, and one multicellular editor visit.

## Not in M7

- Pass 2 ideas, like rumble on damage. That counts as new feedback and is
  parked in `docs/PASS2_IDEAS.md`.
- Aware / awakening / industrial stages (out of scope for Pass 1).
- Macroscopic gets nothing beyond the shared map. It's a Thrive prototype.

## Thrive files touched

`project.godot` only: the input map plus one autoload line. Possibly a few
`.tscn` focus settings from the menu sweep, each logged in the commit.

## Built

| Piece | File |
|---|---|
| Input map (20 new pad events, re-runnable) | `tools/mitoma/apply_pad_bindings.py` → `project.godot` |
| Editor pad cursor (autoload, last in the list so it sees input first) | `src/mitoma/input/PadCursor.cs`, MIT notice in `LICENSE-GamepadMouse.txt` |
| Old saved controls get the new buttons, once | `src/mitoma/input/MitomaPadDefaults.cs` (flag `PadDefaultsVersion` in `mitoma_settings.json`) |
| Controller + cursor test (30 checks; `-- multicellular` for that editor) | `tests/mitoma/PadInputTest.tscn` |
| Menu focus sweep (20 checks) | `tests/mitoma/FocusSweepTest.tscn` |

How the cursor behaves:
- It wakes on left-stick movement in an editor. It sleeps on real mouse
  movement, any key, any D-pad press, or the pause menu opening.
- While awake, A becomes a mouse click; asleep, A does what Thrive defines.
- It moves at half speed over the hex grid for precise placing.
- It drops GUI focus after each click so the D-pad stays zoom/undo/redo.

Found while building:
- Saved controls replace the input map per action, so without
  `MitomaPadDefaults` an existing install (including Brennan's) got none
  of the new buttons.
- Every main-menu screen, the pause menu and the stage tutorial popup
  already take D-pad focus. No scene fixes were needed.
- The HUD already shows the new prompts (LT on engulf, L3 on sprint).
  The Xelu icons read fine on the MITOMA palette, so they're untinted.
- Thrive's editor tutorial still says "Click the undo button". It's left
  as is; D-pad left also works there.

Perf (floor = M0 minus 10%: stationary 133, AI 131):
- first run with cursor: 125.5 / 121, below the floor;
- control run without cursor: 144 / 132.8;
- rerun with cursor: 145.6 / 150.2.
The first run was noise (run right after the windowed tests). Outside the
editors the cursor only does a per-frame scene-type check.

Thrive files touched: `project.godot` only (input map + one autoload line).
