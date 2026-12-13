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

ROOT = pathlib.Path(__file__).resolve().parents[2]
LIB = pathlib.Path.home() / "OneDrive/Documents/Assets/audio"
UI_PACK = LIB / "ui/ui_soundpack/UI Soundpack/WAV"   # Nathan Gibson, CC-BY 4.0
GEN = ROOT / "assets/mitoma/source/audio"             # generated sources (kept)

SFX_DIR = "assets/sounds/soundeffects/"
PEAK_CAP_DB = -1.0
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


def active_rms(x):
    """RMS of the audible part only (ignores silence/tails)."""
    mono = np.abs(x).max(axis=1)
    loud = mono > mono.max() * 0.05
    return float(np.sqrt((x[loud] ** 2).mean())) if loud.any() else 0.0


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
    max_len = max(int(len(ref) * MAX_LENGTH_RATIO), int(0.25 * 44100))
    if len(x) > max_len:
        x = x[:max_len].copy()
        fade = min(int(0.08 * 44100), max_len // 3)
        x[-fade:] *= np.linspace(1, 0, fade)[:, None]
    gain = active_rms(ref) / max(active_rms(x), 1e-9)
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
