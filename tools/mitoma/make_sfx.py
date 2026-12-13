# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Replaces Thrive's sound effects *in place* (same paths, so no Thrive code
# changes) from licensed sources, each shaped toward MITOMA's wet, muffled,
# under-water sound and level-matched to the Thrive sound it replaces (same
# loudness of the audible part, same channel count, peak capped).
#   python tools/mitoma/make_sfx.py [--only thrive_name]
# Needs ffmpeg on PATH. Thrive's originals (for level matching) are read
# from git master through Git LFS, so re-runs never compound.
import io
import pathlib
import subprocess
import sys

import numpy as np

import dubfx

ROOT = pathlib.Path(__file__).resolve().parents[2]
LIB = pathlib.Path.home() / "OneDrive/Documents/Assets/audio"
UI_PACK = LIB / "ui/ui_soundpack/UI Soundpack/WAV"   # Nathan Gibson, CC-BY 4.0
GEN = ROOT / "assets/mitoma/source/audio"             # generated sources (kept)

SFX_DIR = "assets/sounds/soundeffects/"
PEAK_CAP_DB = -1.0
TRIM_DB = -1.5  # sit a touch under Thrive overall
MAX_LENGTH_RATIO = 1.4  # new sound may run at most 40% longer than Thrive's

# Thrive file -> (source, speed, lowpass Hz or 0, extra ffmpeg filter)
# speed < 1 = slower and lower, like slowing a tape.
SOUNDS = {
    # GUI: soft, dull ticks for a dark "specimen lab".
    "gui/button-hover-click.ogg": (UI_PACK / "Modern3.wav", 0.85, 5000, ""),
    "gui/click_place_success.ogg": (UI_PACK / "Modern4.wav", 0.8, 4500, ""),
    "gui/click_place_blocked.ogg": (UI_PACK / "Retro11.wav", 0.75, 2500, ""),
    "gui/achievementSound.ogg": (UI_PACK / "Modern16.wav", 0.7, 4000,
                                 "aecho=0.8:0.5:300:0.3"),
    # Creatures: generated with Stable Audio Open (gen_sfx_stable_audio.py).
    "binding.ogg": (GEN / "binding.wav", 1.0, 4500, ""),
    "engulfment.ogg": (GEN / "engulfment.wav", 1.0, 4000, ""),
    "microbe-atp-damage.ogg": (GEN / "microbe-atp-damage.wav", 1.0, 3500, ""),
    "microbe-collision.ogg": (GEN / "microbe-collision.wav", 1.0, 3500, ""),
    "microbe-death.ogg": (GEN / "microbe-death.wav", 1.0, 5000, ""),
    "microbe-death-2.ogg": (GEN / "microbe-death-2.wav", 1.0, 5000, ""),
    "microbe-ice-damage.ogg": (GEN / "microbe-ice-damage.wav", 1.0, 7000, ""),
    "microbe-movement-1.ogg": (GEN / "microbe-movement-1.wav", 1.0, 3000, ""),
    "microbe-movement-2.ogg": (GEN / "microbe-movement-2.wav", 1.0, 3000, ""),
    "microbe-movement-3.ogg": (GEN / "microbe-movement-3.wav", 1.0, 3000, ""),
    "microbe-movement-ambience.ogg": (GEN / "microbe-movement-ambience.wav", 1.0, 2500, ""),
    "microbe-pickup-organelle.ogg": (GEN / "microbe-pickup-organelle.wav", 1.0, 5000, ""),
    "microbe-release-toxin.ogg": (GEN / "microbe-release-toxin.wav", 1.0, 5000, ""),
    "microbe-release-toxin-low.ogg": (GEN / "microbe-release-toxin-low.wav", 1.0, 4000, ""),
    "microbe-slime-jet.ogg": (GEN / "microbe-slime-jet.wav", 1.0, 5000, ""),
    "microbe-toxin-damage.ogg": (GEN / "microbe-toxin-damage.wav", 1.0, 6000, ""),
    "pilus_puncture_stab.ogg": (GEN / "pilus_puncture_stab.wav", 1.0, 6000, ""),
    "reproduction.ogg": (GEN / "reproduction.wav", 1.0, 5000, ""),
}

# Dubstep layer, applied after shaping (see dubfx.py). Movement sounds play
# constantly, so they stay clean; the big moments get the drops and wobbles.
DUB = {
    "microbe-death.ogg": [("stutter", {"slice_s": 0.05, "repeats": 3}),
                          ("sub", {"start_hz": 120, "end_hz": 28, "seconds": 1.2, "level": 0.7}),
                          ("growl", {"drive": 3, "mix": 0.4})],
    "microbe-death-2.ogg": [("sub", {"start_hz": 100, "end_hz": 30, "seconds": 1.5, "level": 0.6}),
                            ("wobble", {"rate_hz": 6, "low": 150, "high": 3200})],
    "engulfment.ogg": [("wobble", {"rate_hz": 3, "low": 160, "high": 2400}),
                       ("sub", {"start_hz": 80, "end_hz": 35, "seconds": 1.5, "level": 0.45})],
    "binding.ogg": [("wobble", {"rate_hz": 2, "low": 200, "high": 2200})],
    "microbe-atp-damage.ogg": [("wobble", {"rate_hz": 8, "low": 150, "high": 1800}),
                               ("growl", {"drive": 4, "mix": 0.5})],
    "microbe-toxin-damage.ogg": [("growl", {"drive": 5, "mix": 0.5}),
                                 ("crush", {"bits": 6, "hold": 3, "mix": 0.4})],
    "microbe-ice-damage.ogg": [("crush", {"bits": 5, "hold": 4, "mix": 0.5})],
    "pilus_puncture_stab.ogg": [("sub", {"start_hz": 160, "end_hz": 50, "seconds": 0.25, "level": 0.5}),
                                ("growl", {"drive": 4, "mix": 0.5})],
    "reproduction.ogg": [("stutter", {"slice_s": 0.04, "repeats": 2})],
    "microbe-collision.ogg": [("sub", {"start_hz": 90, "end_hz": 40, "seconds": 0.3, "level": 0.6})],
    "microbe-pickup-organelle.ogg": [("sub", {"start_hz": 140, "end_hz": 60, "seconds": 0.2, "level": 0.4})],
    "microbe-release-toxin.ogg": [("crush", {"bits": 7, "hold": 2, "mix": 0.35})],
    "microbe-slime-jet.ogg": [("wobble", {"rate_hz": 10, "low": 300, "high": 3000, "depth": 0.7})],
    "gui/achievementSound.ogg": [("sub", {"start_hz": 70, "end_hz": 35, "seconds": 1.0, "level": 0.35})],
}


def decode(data_or_path, channels):
    """Any audio -> float32 array (frames, channels) at 44.1 kHz."""
    args = ["ffmpeg", "-v", "error"]
    if isinstance(data_or_path, bytes):
        args += ["-i", "pipe:0"]
    else:
        args += ["-i", str(data_or_path)]
    args += ["-ac", str(channels), "-ar", "44100", "-f", "f32le", "-"]
    out = subprocess.run(args, input=data_or_path if isinstance(data_or_path, bytes) else None,
                         capture_output=True, check=True).stdout
    return np.frombuffer(out, np.float32).reshape(-1, channels)


def thrive_original(rel):
    blob = subprocess.run(["git", "show", f"master:{rel}"], cwd=ROOT,
                          capture_output=True, check=True).stdout
    if blob.startswith(b"version https://git-lfs"):
        blob = subprocess.run(["git", "lfs", "smudge"], cwd=ROOT, input=blob,
                              capture_output=True, check=True).stdout
    return blob


def channels_of(blob):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "stream=channels",
                          "-of", "csv=p=0", "-i", "pipe:0"], input=blob,
                         capture_output=True, check=True).stdout
    return int(out.decode().split()[0])


def energy(x, above_hz=150.0):
    """Total energy above above_hz (ears barely count deep sub-bass as loud,
    so a sub drop shouldn't push the rest of the sound down)."""
    spec = np.fft.rfft(x.astype(np.float64), axis=0)
    freqs = np.fft.rfftfreq(len(x), 1 / 44100)
    return float((np.abs(spec[freqs >= above_hz]) ** 2).sum() / len(x))


def build(rel, source, speed, lowpass, extra):
    thrive_rel = SFX_DIR + rel
    original = thrive_original(thrive_rel)
    ch = channels_of(original)
    ref = decode(original, ch)

    filters = [f"aresample=44100,asetrate={int(44100 * speed)},aresample=44100"]
    if lowpass:
        filters.append(f"lowpass=f={lowpass}")
    if extra:
        filters.append(extra)
    shaped = subprocess.run(["ffmpeg", "-v", "error", "-i", str(source), "-af", ",".join(filters),
                             "-ac", str(ch), "-ar", "44100", "-f", "f32le", "-"],
                            capture_output=True, check=True).stdout
    x = np.frombuffer(shaped, np.float32).reshape(-1, ch).copy()

    # Trim near-silence at both ends, cap length near Thrive's (the game's
    # timing was tuned to it), then match loudness and cap the peak.
    mono = np.abs(x).max(axis=1)
    keep = np.nonzero(mono > mono.max() * 0.002)[0]
    x = x[keep[0]: keep[-1] + 1] if len(keep) else x
    x = dubfx.apply(x, DUB.get(rel, []))
    max_len = max(int(len(ref) * MAX_LENGTH_RATIO), int(0.25 * 44100))
    if len(x) > max_len:
        x = x[:max_len].copy()
        fade = min(int(0.08 * 44100), max_len // 3)
        x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    # Same total energy as Thrive's sound (so a dense new sound isn't louder
    # than a sparse old one), never peaking above Thrive's peak.
    gain = np.sqrt(energy(ref) / max(energy(x), 1e-12)) * 10 ** (TRIM_DB / 20)
    gain = min(gain, np.abs(ref).max() / max(np.abs(x).max(), 1e-9))
    x *= gain
    cap = 10 ** (PEAK_CAP_DB / 20)
    if np.abs(x).max() > cap:
        x *= cap / np.abs(x).max()

    dst = ROOT / thrive_rel
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "f32le", "-ar", "44100", "-ac", str(ch),
                    "-i", "pipe:0", "-c:a", "libvorbis", "-q:a", "5", str(dst)],
                   input=x.astype(np.float32).tobytes(), check=True)
    print(f"wrote {thrive_rel}  ({len(x) / 44100:.2f}s, gain {20 * np.log10(gain):+.1f} dB)")


def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    for rel, (source, speed, lowpass, extra) in SOUNDS.items():
        if only and only not in rel:
            continue
        if not pathlib.Path(source).exists():
            sys.exit(f"missing source: {source}")
        build(rel, source, speed, lowpass, extra)


if __name__ == "__main__":
    main()
