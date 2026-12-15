# Pass 2 ideas (parked)

Gameplay ideas for after Pass 1 (look and feel only). Nothing here is
planned or scheduled — each needs its own design and Brennan's OK.

## 1. Your history shapes the creature (12/13/2026)

**Brennan's wish:** the creature phase should be influenced by how you
grew, what you are, and what you ate in the micro stage.

### What Thrive already does

- One continuous species. `GameWorld.ChangeSpeciesToMulticellular` turns
  your microbe into the first multicellular cell type (same organelles,
  membrane, feeding method).
- `GameWorld.ChangeSpeciesToMacroscopic` copies every cell type into the
  3D species and builds the starting body (metaballs) from the cell
  layout.
- So **what you are** (editor choices) already carries forward.

### What's missing

- **What you did** doesn't count. Eating, hunting, hiding, scavenging,
  which biomes you lived in — none of it is remembered.
- Macroscopic (the creature stage) is a Thrive *prototype*; little real
  gameplay uses the carried-over cell types yet.

### Idea sketch

- **Track a play history** during microbe/multicellular: share of energy
  from engulfing other cells vs. toxins vs. chemosynthesis vs. sunlight;
  kills; time spent in each biome; deaths by cause.
- **Turn it into "heritage" traits** at each stage change, e.g.:
  - mostly engulfing → starts with a bigger mouth / predator senses
  - mostly toxins → venom glands
  - mostly vents → heat tolerance, dark-adapted eyes
  - died often to predators → armour or speed bias
- **Show it** in MITOMA's voice: a "specimen file" card on stage change —
  "Lineage record: carrion feeder, vent-born, 41 kills."
- Keep it a nudge (starting traits, small cost discounts), not a lock, so
  the editor stays the main way to shape your creature.

### Open questions

- Does it apply only to the player, or to AI species too (auto-evo)?
- Starting traits vs. cheaper mutations vs. both?
- How much depends on Macroscopic, which upstream may rewrite? A safer
  first step could be multicellular only (e.g. history biases your first
  cell types).
- Save-file changes: the history has to be stored with the species.

### Where it would live

New code in `src/mitoma/` (history tracker + trait mapping), with a
one-line hook at each stage change in `GameWorld.cs`, per the
merge-friendly rule in `CLAUDE.md`.

## Controller rumble

Rumble on damage, engulf and death. New feedback, so not Pass 1 (parked from M7).

## Early-game hand-holding and food (from M7b playtest)

New player couldn't find enough food and felt the world was too hostile.
Ideas: gentler default difficulty or more glucose near spawn, extra tutorial
steps that point at food, fewer predators in the first minutes. Balance and
tutorial logic, so not Pass 1. See docs/M7B_PLAN.md.

## Vent start is too harsh for a first-time player

Grok bot test 12/14/2026: a first-time player at the vent start starved in
about 3 minutes. Brennan hit the same wall ("couldn't find enough to grow").
Pass 1 can't touch balance. Options for Pass 2: more glucose near the
spawn for generation 1, slower ATP drain while tutorials are on, or a
"gentle start" difficulty preset as the default for new players.

### Built 12/14/2026 — first five minutes (branch `p2-first-five-minutes`)

- Starter sugar: until the first evolution, each spawn drops Thrive's free
  glucose cloud next to the player (off on Hard, like Thrive's option).
- Starving guide: when stored sugar falls below 30% (or ATP below 25%), a
  guide line points to the nearest sugar and the goal line says so. Low ATP
  alone was too late: ATP sits near 90% until sugar runs out, then crashes
  in ~15 s.
- `src/mitoma/gameplay/StarterHelp.cs`; `MITOMA_STARTER_HELP=0` turns it off.
- `tests/mitoma/SurvivalTest` (bot follows any guide line, else wanders),
  5 min: before = starved at 130 s and 282 s; after = no starvation deaths
  (the one death at 226 s had full sugar and energy — killed by damage).

### Built 12/14/2026 — rest of the Pass 2 list (same branch)

- **Shorter first-time path:** welcome, movement (pad and keyboard), sugar,
  health, reproduce, editor-button, help, environment, member-died and
  pause boxes rewritten short in MITOMA's voice (`rebrand_text.py`
  OVERRIDES); welcome box shrinks to fit (`HudLooks`).
- **Poison warning:** vent cells die to hydrogen sulfide with full energy
  (Thrive: 2 HP per 0.75 s above 0.05 stored, unless the cell has
  chemosynthesis proteins). The goal line now says "The yellow clouds are
  poisoning you. Swim clear of them." while it's happening (`StarterHelp`).
- **Controller rumble:** damage (scaled; slow drain ignored), swallowing,
  being swallowed, death. Only if a pad was used in the last minute
  (`src/mitoma/input/PadRumble.cs`). No on/off setting yet.
- **Species sharing:** built on Thrive's fossils (`.thrivefossil` in the
  fossils folder; Museum page lists them and can open one in free build).
  MITOMA adds a "<name> card.png" specimen card next to each fossil and an
  "Import specimen" button on the Museum page (`ShareSpecimen.cs`).
- **Heritage (first step):** at the move to multicellular, Thrive's saved
  play stats pick a lineage (hunter / vent-born / survivor / grazer), one
  matching part is unlocked through Thrive's unlock system, and a Lineage
  Record window shows it in the editor (`Heritage.cs`, one-line hook in
  `MicrobeStage.MoveToMulticellular`). Player only. Decisions taken without
  a playtest: thresholds (10 digested / 20 engulfed / 5 deaths) and the
  part lists in `Heritage.HeritageParts`.
- Starting species renamed "Primum mitomae" (`MitomaBrand`, one-line hook
  in `GameWorld.CreatePlayerSpecies`).
- Test hooks: `MITOMA_TEST_SHARE=1`, `MITOMA_TEST_HERITAGE=1`
  (`tests/mitoma/HeritageShot`), `MITOMA_STARTER_HELP=0`.
