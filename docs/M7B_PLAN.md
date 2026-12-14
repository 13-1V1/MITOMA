# M7b — HUD and onboarding cleanup

Status: catalog done, plan waiting on Brennan's OK. Branch `m7b-hud-onboarding`.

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
