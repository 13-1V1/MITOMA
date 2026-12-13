# MITOMA — Setup (Windows)

How this PC was set up to build and run the fork. Based on Thrive's own
`doc/setup_instructions.md` at tag `v2.0.0` — read that for the long version.

## What's needed

| Tool | Version | Notes |
|---|---|---|
| Git + Git LFS | LFS 2.8.0 or newer | `git lfs install` once. `core.autocrlf` must be `true`. |
| .NET SDK | 10.0 (`global.json` pins 10.0.0, roll-forward minor) | Runtime 8.0 is also needed to run Thrive's tests. |
| Godot | **4.7.2 .NET** (the regular build will not work) | Self-contained, no installer. |
| CMake + Visual Studio | only if compiling the native C++ libraries | Not needed — prebuilt ones are downloaded. |

On this PC, Godot 4.7.2 .NET is at
`C:\Users\brenn\DigiPet\tools\godot\Godot_v4.7.2-stable_mono_win64\`.
It is not on PATH; commands below use the full path. If that folder moves,
update the path here.

## Repo layout

- `origin` = https://github.com/13-1V1/MITOMA (the fork)
- `upstream` = https://github.com/Revolutionary-Games/Thrive
- `main` was created from the `v2.0.0` tag. The fork's `master` still tracks
  Thrive's `master` and is left alone for Pass 2 merges.

## Steps (from a fresh clone)

```powershell
git clone https://github.com/13-1V1/MITOMA.git Mitoma
cd Mitoma
git remote add upstream https://github.com/Revolutionary-Games/Thrive.git
git fetch upstream --tags
git checkout main
git submodule update --init --recursive
```

The clone must print "Filtering content" — that is LFS pulling about 920 MiB
of assets. If it doesn't, LFS isn't working.

Download the prebuilt native libraries (no compiler needed), then build the C#:

```powershell
dotnet run --project Scripts -- native Fetch Install
dotnet build Thrive.sln
```

Import the assets once (takes a few minutes the first time):

```powershell
& 'C:\Users\brenn\DigiPet\tools\godot\Godot_v4.7.2-stable_mono_win64\Godot_v4.7.2-stable_mono_win64_console.exe' --headless --import --path .
```

The import ends with a stream of `Font::_invalidate_rids` errors. They are
shutdown noise from headless mode and can be ignored.

## Run the game

```powershell
& 'C:\Users\brenn\DigiPet\tools\godot\Godot_v4.7.2-stable_mono_win64\Godot_v4.7.2-stable_mono_win64.exe' --path .
```

Add `--thrive-disable-videos` to skip the intro. To open it in the editor
instead, add `-e`.

Rebuild after changing C#: `dotnet build Thrive.sln`.

## Frame-rate check

```powershell
& 'C:\Users\brenn\DigiPet\tools\godot\Godot_v4.7.2-stable_mono_win64\Godot_v4.7.2-stable_mono_win64_console.exe' --path . res://tests/perf/BenchmarkRunner.tscn --thrive-disable-videos -- some-label
```

Runs Thrive's built-in microbe benchmark unattended, writes the result to
`tests/perf/results/some-label_<time>.txt` and quits. The M0 baseline is in
`docs/PERF_BASELINE.md`.

## Known notes

- Until M1 changes the user-data folder name, the game reads and writes
  `%APPDATA%\Thrive` — the same folder a real Thrive install uses.
- The prebuilt native library that loads from the editor is the "distributable
  debug" one. Thrive logs "this is not optimal but likely works". Fine for
  development.
- `tests/` is MITOMA's sandbox folder. Thrive's own tests live in `test/`.
  `tests/` still has to be added to the export exclude list (M1).
