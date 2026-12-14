# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Puts MITOMA's generated music onto Thrive's music paths (replaced in
# place, so music_tracks.json and Thrive's code stay untouched). Each track
# is loudness-matched (EBU R128) to the Thrive track it replaces, read from
# git master through Git LFS so re-runs never compound, then faded and
# encoded as 44.1 kHz stereo Vorbis.
#   python tools/mitoma/make_music.py [--only name]
# Raw takes come from tools/mitoma/gen_music_ace_step.py.
import json
import pathlib
import subprocess
import sys
import tempfile

ROOT = pathlib.Path(__file__).resolve().parents[2]
TAKES = pathlib.Path(r"C:\AI-Workbench\outputs\audio\mitoma_music")
LOG = ROOT / "assets/mitoma/source/music_takes.json"
MUSIC_DIR = "assets/sounds/"
FADE_IN, FADE_OUT = 2.0, 5.0
PEAK_DB = -1.0


def run(args, data=None):
    r = subprocess.run(args, input=data, capture_output=True)
    if r.returncode != 0:
        sys.exit(r.stderr.decode(errors="replace")[-1500:])
    return r


def thrive_original(rel):
    blob = run(["git", "-C", str(ROOT), "show", f"master:{rel}"]).stdout
    if blob.startswith(b"version https://git-lfs"):
        blob = subprocess.run(["git", "-C", str(ROOT), "lfs", "smudge"], input=blob,
                              capture_output=True, check=True).stdout
    return blob


def loudness(path):
    err = run(["ffmpeg", "-hide_banner", "-nostats", "-i", str(path), "-af",
               "loudnorm=print_format=json", "-f", "null", "-"]).stderr.decode()
    return json.loads(err[err.rindex("{"):err.rindex("}") + 1])


def build(name, tmp):
    rel = f"{MUSIC_DIR}{name}.ogg"
    ref = pathlib.Path(tmp) / "ref.ogg"
    ref.write_bytes(thrive_original(rel))
    target = float(loudness(ref)["input_i"])
    src = TAKES / f"{name}.wav"
    m = loudness(src)
    dur = float(run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of",
                     "csv=p=0", str(src)]).stdout)
    af = (f"loudnorm=I={target}:TP={PEAK_DB}:LRA=14:linear=true:measured_I={m['input_i']}:"
          f"measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:"
          f"measured_thresh={m['input_thresh']}:offset={m['target_offset']},"
          f"aresample=44100,afade=t=in:d={FADE_IN},afade=t=out:st={dur - FADE_OUT}:d={FADE_OUT}")
    run(["ffmpeg", "-y", "-hide_banner", "-i", str(src), "-af", af, "-ac", "2",
         "-c:a", "libvorbis", "-q:a", "5", str(ROOT / rel)])
    got = float(loudness(ROOT / rel)["input_i"])
    print(f"wrote {rel}  {dur:.0f}s  Thrive {target:.1f} LUFS -> new {got:.1f} LUFS")


def main():
    only = sys.argv[sys.argv.index("--only") + 1] if "--only" in sys.argv else None
    names = json.loads(LOG.read_text(encoding="utf-8"))
    with tempfile.TemporaryDirectory() as tmp:
        for name in names:
            if only and name != only:
                continue
            if not (TAKES / f"{name}.wav").exists():
                sys.exit(f"missing take: {TAKES / name}.wav (run gen_music_ace_step.py)")
            build(name, tmp)


if __name__ == "__main__":
    main()
