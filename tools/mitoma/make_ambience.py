# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Builds MITOMA's background ambience beds (the "Ambiance" music bus in the
# microbe and multicellular stages) from CC0 NOX Essentials loops in
# Brennan's asset library. Everything is pitched down and muffled so it
# sounds heard *from under water*, then layered at different speeds so the
# 30-second source loops don't audibly repeat.
#   python tools/mitoma/make_ambience.py [--only name]
# Needs ffmpeg on PATH. Replaces Thrive's five ambience files *in place*
# (same paths, so no Thrive code or data changes): stereo 44.1 kHz Vorbis,
# ~3 min, loudness-matched to Thrive's beds.
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
NOX = pathlib.Path.home() / "OneDrive/Documents/Assets/audio/nox_essentials"
OUT = ROOT / "assets/sounds/soundeffects"

SECONDS = 180
TARGET_LUFS = -27  # Thrive's beds measure -25.5 to -29

NATURE = "Nature_Essentials_NOX_SOUND/"
FLOWS = "S╞o_Miguel_Flows_NOX_SOUND/"
ICE = "Iceland_Packs_NOX_SOUND/Iceland_Flows_NOX_SOUND/"

# Each bed: list of layers (source, speed, lowpass Hz, gain dB, extra filter).
# speed < 1 = slower and lower (0.5 = an octave down, twice as long).
# Slow swells use a volume expression (ffmpeg tremolo stops at 0.1 Hz).
# Bed name -> the Thrive ambience file it replaces.
REPLACES = {
    "abyss": "microbe-ambience",
    "drips": "microbe-ambience2",
    "currents": "microbe-ambience-3",
    "vents": "ice-groans-ambience",
    "distant": "underwater-explosions-ambience",
}

BEDS = {
    "abyss": [
        (NATURE + "Ambiance_Cave_Deep_Loop_Stereo.wav", 0.5, 500, 0, ""),
        (NATURE + "Ambiance_Wind_Calm_Loop_Stereo.wav", 0.45, 260, -4, "volume='0.6+0.4*sin(2*PI*t*0.05)':eval=frame"),
    ],
    "drips": [
        (NATURE + "Ambiance_Cave_Drips_Loop_Stereo.wav", 0.7, 1500, 0, "aecho=0.8:0.6:180|420:0.35|0.2"),
        # Same drips at another speed, panned, so the pattern never lines up.
        (NATURE + "Ambiance_Cave_Drips_Loop_Stereo.wav", 0.83, 1200, -5, "aecho=0.8:0.5:260:0.3,stereotools=balance_out=-0.6"),
        (NATURE + "Ambiance_Cave_Deep_Loop_Stereo.wav", 0.55, 400, -8, ""),
    ],
    "currents": [
        (NATURE + "Ambiance_Waterfall_Calm_Loop_Stereo.wav", 0.6, 420, 0, "volume='0.55+0.45*sin(2*PI*t*0.035)':eval=frame"),
        (NATURE + "Ambiance_Cave_Dark_Loop_Stereo.wav", 0.5, 350, -5, ""),
    ],
    "vents": [
        (FLOWS + "Ambiance_Hot_Spring_Furnas_Caldeiras_Loop_Stereo_01.wav", 0.6, 1100, 0, ""),
        (NATURE + "Ambiance_Cave_Deep_Loop_Stereo.wav", 0.45, 300, -6, ""),
    ],
    "distant": [
        (ICE + "Ambiance_Sea_Strong_Reynisdrangar_Loop_Stereo.wav", 0.35, 220, 0, ""),
        (NATURE + "Ambiance_Cave_Dark_Loop_Stereo.wav", 0.5, 300, -7, ""),
    ],
}


def run(args):
    result = subprocess.run(args, capture_output=True, text=True)
    if result.returncode != 0:
        sys.exit(result.stderr[-2000:])
    return result.stderr


def build(name, layers):
    inputs, chains = [], []
    for i, (src, speed, lowpass, gain, extra) in enumerate(layers):
        path = NOX / src
        if not path.exists():
            sys.exit(f"missing source: {path}")
        inputs += ["-stream_loop", "-1", "-i", str(path)]
        # asetrate changes speed and pitch together, like slowing a tape.
        chain = (f"[{i}:a]aresample=44100,asetrate={int(44100 * speed)},aresample=44100,"
                 f"lowpass=f={lowpass},lowpass=f={lowpass},volume={gain}dB")
        if extra:
            chain += "," + extra
        chains.append(chain + f"[l{i}]")
    mix = "".join(f"[l{i}]" for i in range(len(layers)))
    graph = ";".join(chains) + f";{mix}amix=inputs={len(layers)}:normalize=0," \
        f"atrim=0:{SECONDS},afade=t=in:d=4,afade=t=out:st={SECONDS - 6}:d=6[out]"

    OUT.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        raw = pathlib.Path(tmp) / "raw.wav"
        run(["ffmpeg", "-y", "-hide_banner", *inputs, "-filter_complex", graph,
             "-map", "[out]", "-t", str(SECONDS), "-ac", "2", str(raw)])
        dst = OUT / f"{REPLACES[name]}.ogg"
        loudnorm(raw, dst, TARGET_LUFS)
    print(f"wrote {name} -> {dst.relative_to(ROOT)}")


def loudnorm(src, dst, lufs):
    """Two-pass EBU R128 loudness match, then Vorbis."""
    import json
    stats = run(["ffmpeg", "-hide_banner", "-i", str(src), "-af",
                 f"loudnorm=I={lufs}:TP=-3:LRA=11:print_format=json", "-f", "null", "-"])
    m = json.loads(stats[stats.rindex("{"):stats.rindex("}") + 1])
    run(["ffmpeg", "-y", "-hide_banner", "-i", str(src), "-af",
         f"loudnorm=I={lufs}:TP=-3:LRA=11:linear=true:measured_I={m['input_i']}:"
         f"measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
         f"measured_thresh={m['input_thresh']}:offset={m['target_offset']}",
         "-ar", "44100", "-c:a", "libvorbis", "-q:a", "4", str(dst)])


def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    for name, layers in BEDS.items():
        if only and name != only:
            continue
        build(name, layers)


if __name__ == "__main__":
    main()
