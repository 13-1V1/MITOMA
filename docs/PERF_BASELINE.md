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
