# MITOMA — Frame-rate baseline (M0)

Unmodified Thrive `v2.0.0`, measured 12/12/2026 with Thrive's built-in
microbe benchmark, run through `tests/perf/BenchmarkRunner.tscn`.
Raw output: `tests/perf/results/baseline-v2.0.0_2026-12-12T22-02-21.txt`.

**Setup:** default settings (nothing changed in the options menu), exclusive
fullscreen at the laptop's native resolution, vsync off (the benchmark turns
it off), 360 FPS cap, run from the Godot editor build with the prebuilt
debug native library.

- CPU: Intel Core Ultra 9 275HX
- GPU: NVIDIA GeForce RTX 5070 Ti Laptop GPU

| Measure | Baseline | Pass 1 floor (−10%) |
|---|---|---|
| Stationary microbes (average FPS) | 147.82 | 133.0 |
| AI microbes (average FPS) | 145.61 | 131.0 |
| Stress test average FPS | 81.67 | 73.5 |
| Stress test minimum FPS | 19 | — |
| Microbes spawned before dropping under 60 FPS | 2052 | 1847 |
| Lowest FPS during mass die-off | 80 | 72 |

The first two rows are the headline numbers. Re-run the same command (see
`docs/SETUP.md`) after M3, M4 and M5 and compare.

Notes:
- One run only. Expect a few percent of run-to-run noise; laptop power mode
  and whether it's plugged in will move these numbers.
- This is an editor build, not an exported release build. Compare like with
  like.

## M2 check (12/13/2026, UI reskin)

Stationary 155.24, AI microbes 149.98, spawns 2465, stress avg 90.12, stress min 50, die-off min 67 (baseline 80; this number varies run to run). Above both floors. Result: `tests/perf/results/m2-ui-reskin_2026-12-13T07-42-49.txt`.

## M3 check (12/13/2026, microbe visuals)

Three runs on the same day (results in `tests/perf/results/m3-*`):

| Run | Stationary | AI microbes | Spawns | Stress avg | Stress min | Die-off min |
|---|---|---|---|---|---|---|
| Filter + membrane clearcoat | 146.29 | 129.65 | 2295 | 83.79 | 44 | 58 |
| Filter, clearcoat removed (shipped) | 145.22 | 134.00 | 1772 | 79.24 | 6 | 12 |
| Filter hidden (A/B control) | 144.00 | 134.29 | 715 | 92.72 | 7 | 30 |

Clearcoat cost the AI-microbe score and was dropped. With it gone, the
steady measures (stationary, AI microbes) match the filter-off control and
clear both floors. Spawns and the minimums swung hard even with the filter
off (715 spawns), so they were machine noise on this run, not MITOMA.
Re-check them in M8 on a cool, plugged-in laptop.

## M4 gore FX (12/13/2026)

Back-to-back runs, same session (first gore run, AI 52, was machine noise:
a re-run right after matched the control).

| Run | Stationary | AI | Spawns | Stress avg | Stress min | Deaths min |
|---|---|---|---|---|---|---|
| m4-control-thrive-burst | 142.49 | 140 | 256 | 123.99 | 14 | 33 |
| m4-gore-rerun | 139.35 | 136.59 | 2168 | 81.64 | 40 | 78 |

Stationary and AI are within ~3% of Thrive's burst and above the floors.
Spawns/stress swing wildly run to run on this machine in both builds.

## M5 multicellular (12/13/2026)

| Run | Stationary | AI | Spawns | Stress avg | Stress min | Deaths min |
|---|---|---|---|---|---|---|
| m5-multicellular | 159.02 | 142.92 | 2357 | 83.54 | 45 | 66 |

All above the floors except deaths min (66 vs 72), which swings 12–78 run
to run in every build so far; M5 doesn't touch death visuals.

## M7b + Pass 2 merge (12/15/2026)

Hot machine, all runs below the floors, including main without the new work:
main control 103.06 / 116.04; branch 113.02 / 134.18 and 97.73 / 85.63
(stationary / AI microbes). Branch matches main, so no regression shown, but
not proven within 10% of baseline. Merged on Brennan's OK. Rerun on a cool,
plugged-in machine.

## M8 verify (12/15/2026, plugged in, cool)

Branch `m8-verify` = all of main (M7b, Pass 2, Pass 1 leftovers) + M8 fixes.

| Run | Stationary | AI | Spawns | Stress avg | Stress min | Deaths min |
|---|---|---|---|---|---|---|
| m8-verify | 159.04 | 147.55 | 2440 | 87.27 | 54 | 68 |

Stationary and AI are above Thrive's own baseline (147.82 / 145.61), so
the 12/15 hot-machine numbers were heat, not MITOMA. Spawns and stress avg
clear their floors. Deaths min (68 vs 72) is the usual noisy number
(12–80 in every build so far). Result:
`tests/perf/results/m8-verify_2026-12-15T12-04-15.txt`.
