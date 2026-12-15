# M8 — Verify (started 12/15/2026, branch `m8-verify`)

Last Pass 1 milestone: prove the reskin is complete, clean and fast enough.

## 1. Branding and servers — done 12/15/2026

`tests/mitoma/BrandSweep.tscn` opens the main menu, every main menu page and
the Museum (home page and a wiki page) and lists every visible mention of
Thrive and every web link.

Fixed:
- Museum home page linked to Thrive's website, development wiki and fandom
  wiki. Paragraph removed (`rebrand_text.py` override
  `THRIVEOPEDIA_HOME_INFO`).
- Museum wiki pages had a "View online" button to Thrive's wiki. Hidden
  behind `MitomaBrand.SHOW_THRIVE_COMMUNITY_LINKS` (one line in
  `Thriveopedia.cs`).

Left on purpose (credit to Thrive, required by the license and our rules):
Credits page "Based on Thrive by Revolutionary Games Studio", "Thrive
Developers", "Thrive development supported by …"; the Patreon/pull-request
lines and fun-fact tip that say MITOMA is based on Thrive.

Also seen, fine: a `thrive://` link (in-game link to the options menu), a
Wikipedia link on a science page, and old saves named `Primum_thrivium`
from before the starting species was renamed.

Servers: nothing contacts Thrive on its own. The news feed and intro video
are off in `MitomaBrand`; Steam only loads in a Steam build; every other
Thrive link only opens when a player clicks it, and those buttons are
hidden (main menu social/forum/wiki/bug links, pause menu bug report,
options translation link, suggestions site, Museum "View online"). Mod
manager Workshop button hides itself when Steam isn't loaded.

## 2. Test suite rerun on main + M8 fixes

See the results table at the end.

## 3. Frame rate

Re-run `tests/perf/BenchmarkRunner.tscn` on a cool, plugged-in laptop
(Windows power mode: Best performance). Compare with the floors in
`docs/PERF_BASELINE.md` (stationary 133, AI microbes 131).

## 4. Controller playthrough (Brennan, real pad)

Keyboard and mouse put away. Tick each one; note anything that's hard to
reach, unreadable, or needs the mouse.

Menus
- [ ] Main menu: every button reachable with the D-pad / left stick; A opens, B backs out.
- [ ] Options: change a setting, apply, back out. Gore toggle works.
- [ ] New Game settings: start a game without touching the mouse.
- [ ] Load Game: load a save.

Microbe stage
- [ ] Welcome box closes with A; tutorial boxes show pad button pictures (A, LB, RB readable).
- [ ] Move, turn, engulf, toggle engulf, fire toxin, release a gamete/split.
- [ ] Goal line at the top makes sense; starving guide line appears when low on sugar.
- [ ] Rumble: taking damage, engulfing something, being engulfed, dying.
- [ ] Pause with Start; fossilize a species; Museum opens and scrolls.
- [ ] Import specimen button works from the Museum fossils page.

Editor
- [ ] Place a part with A, rotate with LB/RB, remove one, Confirm when unlocked.
- [ ] Switch editor tabs (report, patch map, cell editor) with the shoulder/trigger buttons.
- [ ] Loading screens between stage and editor show MITOMA art.

Multicellular
- [ ] Become multicellular (Lineage Record appears; A closes it).
- [ ] Bind/unbind cells; colony editor works on the pad.

Results go here (date, what failed, what felt bad):

## Results

### Test suite, 12/15/2026 (m8-verify, includes all of main)

| Test | Result |
|---|---|
| GoalLineTest | 59/59 |
| TutorialSlotTest | 17/17 |
| EditorRoundTripTest / -- detach | 3/3, 4/4, 0 errors |
| FocusSweepTest | 20/20 |
| PadInputTest / -- multicellular | 30/30, 24/24 |
| OptionsToggleTest | pass |
| BrandSweep | only expected credits left |

PadInputTest failed 2 checks (stick doesn't move pointer) in the first,
back-to-back run and passed when re-run alone: the pad cursor moves the
real Windows mouse, which Windows refuses while the game window isn't in
front. Run it with nothing else using the mouse.

### Frame rate, 12/15/2026

Stationary 159.04, AI microbes 147.55 (floors 133 / 131; Thrive baseline
147.82 / 145.61). Details in `docs/PERF_BASELINE.md`. Passed.
