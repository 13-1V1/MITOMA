# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Builds a music sampler: a 20-second slice from the middle of every MITOMA
# track, in game order, with short fades.
#   python tests/mitoma/audio_reel/make_music_reel.py
# Writes m6_music_reel.mp3 (+ .txt track list) next to this script.
import json
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
SLICE = 20


def main():
    names = list(json.loads((ROOT / "assets/mitoma/source/music_takes.json")
                            .read_text(encoding="utf-8")))
    order = sorted(names, key=lambda n: ["main-menu-theme-1", "main-menu-theme-2"].count(n) * -1)
    args, chains = [], []
    for i, name in enumerate(order):
        start = 10 if name == "extinct2" else 60
        args += ["-ss", str(start), "-t", str(SLICE), "-i",
                 str(ROOT / f"assets/sounds/{name}.ogg")]
        chains.append(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
                      f"loudnorm=I=-16:TP=-1.5,afade=t=in:d=1,"
                      f"afade=t=out:st={SLICE - 2}:d=2,apad=pad_dur=0.7[a{i}]")
    n = len(order)
    graph = ";".join(chains) + ";" + "".join(f"[a{k}]" for k in range(n)) + \
        f"concat=n={n}:v=0:a=1[out]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args, "-filter_complex", graph, "-map",
                    "[out]", "-ar", "44100", "-c:a", "libmp3lame", "-q:a", "3",
                    str(HERE / "m6_music_reel.mp3")], check=True)
    lines = [f"{k + 1}. {name}  (at {k * (SLICE + 0.7) // 60:.0f}:{k * (SLICE + 0.7) % 60:04.1f})"
             for k, name in enumerate(order)]
    (HERE / "m6_music_reel.txt").write_text(
        f"{SLICE} s from each track, all set to the same loudness for listening.\n"
        + "\n".join(lines) + "\n", encoding="utf-8")
    print("wrote", HERE / "m6_music_reel.mp3")


if __name__ == "__main__":
    main()
