# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Builds a numbered listening reel of MITOMA's sound effects and ambience
# beds: python tests/mitoma/audio_reel/make_reel.py
# Writes m6_sfx_reel.mp3 (+ .txt track list) next to this script.
import pathlib
import subprocess

ROOT = pathlib.Path(__file__).resolve().parents[3]
HERE = pathlib.Path(__file__).resolve().parent
SFX = ["gui/button-hover-click", "gui/click_place_success", "gui/click_place_blocked",
       "gui/achievementSound", "microbe-collision", "microbe-movement-1", "microbe-movement-2",
       "microbe-movement-3", "microbe-movement-ambience", "microbe-pickup-organelle", "binding",
       "engulfment", "reproduction", "microbe-release-toxin", "microbe-release-toxin-low",
       "microbe-slime-jet", "pilus_puncture_stab", "microbe-toxin-damage", "microbe-ice-damage",
       "microbe-atp-damage", "microbe-death", "microbe-death-2"]
AMBIENCE = ["microbe-ambience", "microbe-ambience2", "microbe-ambience-3",
            "ice-groans-ambience", "underwater-explosions-ambience"]
BOOST_DB = 6  # whole reel, so quiet game sounds are easy to hear


def main():
    args, chains = [], []
    for i, name in enumerate(SFX):
        extra = 12 if name == "microbe-movement-ambience" else 0
        args += ["-i", str(ROOT / f"assets/sounds/soundeffects/{name}.ogg")]
        chains.append(f"[{i}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
                      f"volume={BOOST_DB + extra}dB,apad=pad_dur=1.0[a{i}]")
    for j, name in enumerate(AMBIENCE, start=len(SFX)):
        args += ["-t", "20", "-i", str(ROOT / f"assets/sounds/soundeffects/{name}.ogg")]
        chains.append(f"[{j}:a]aformat=sample_rates=44100:channel_layouts=stereo,"
                      f"volume={BOOST_DB + 2}dB,afade=t=in:d=1,afade=t=out:st=18:d=2,"
                      f"apad=pad_dur=1.0[a{j}]")
    n = len(SFX) + len(AMBIENCE)
    graph = ";".join(chains) + ";" + "".join(f"[a{k}]" for k in range(n)) + \
        f"concat=n={n}:v=0:a=1[out]"
    subprocess.run(["ffmpeg", "-y", "-v", "error", *args, "-filter_complex", graph,
                    "-map", "[out]", "-c:a", "libmp3lame", "-q:a", "3",
                    str(HERE / "m6_sfx_reel.mp3")], check=True)
    lines = [f"{k + 1}. {name}" for k, name in enumerate(SFX)]
    lines += [f"{len(SFX) + k + 1}. ambience: {name} (20 s)" for k, name in enumerate(AMBIENCE)]
    (HERE / "m6_sfx_reel.txt").write_text(
        "1 s gap between sounds; whole reel boosted for listening.\n" + "\n".join(lines) + "\n",
        encoding="utf-8")
    print("wrote", HERE / "m6_sfx_reel.mp3")


if __name__ == "__main__":
    main()
