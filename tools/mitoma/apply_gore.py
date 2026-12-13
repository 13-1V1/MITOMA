# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# M4 gore: points Thrive's data at MITOMA's gore look. Safe to re-run; re-run
# after an upstream merge if Thrive's version of a file wins a conflict.
#   python tools/mitoma/apply_gore.py [--dry-run]
#
# - visual_resources.json: death burst -> src/mitoma/gore/CellBurstGore.tscn
# - Membrane.tscn: engulf ring tint cyan -> bile / digestive acid
# - DamageEffect.tscn: wound screen color -> darker arterial red
# (Shader changes live in shaders/Membrane.gdshader and
#  shaders/ScreenDamage.gdshader, marked "MITOMA".)
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]

# (file, exact Thrive text, MITOMA text)
EDITS = [
    ("simulation_parameters/common/visual_resources.json",
     '"NormalQualityPath": "res://src/microbe_stage/particles/CellBurstEffect.tscn"',
     '"NormalQualityPath": "res://src/mitoma/gore/CellBurstGore.tscn"'),
    ("src/microbe_stage/Membrane.tscn",
     'shader_parameter/waveSpeed = 10.0\r\nshader_parameter/fade = 0.2\r\n'
     'shader_parameter/tint = Color(0, 0.55, 0.8, 1)',
     'shader_parameter/waveSpeed = 10.0\r\nshader_parameter/fade = 0.2\r\n'
     'shader_parameter/tint = Color(0.6, 0.62, 0.12, 1)'),
    ("src/microbe_stage/gui/DamageEffect.tscn",
     'shader_parameter/damageColor = Color(0.85, 0, 0, 0.65)',
     'shader_parameter/damageColor = Color(0.56, 0.03, 0.04, 0.72)'),
]


def main():
    dry = "--dry-run" in sys.argv
    for rel, old, new in EDITS:
        path = ROOT / rel
        raw = path.read_bytes()
        bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw.decode("utf-8-sig")
        # Match whatever line ending the file uses.
        if "\r\n" not in text:
            old, new = old.replace("\r\n", "\n"), new.replace("\r\n", "\n")
        if new in text:
            print(f"{rel}: already applied")
            continue
        if text.count(old) != 1:
            sys.exit(f"{rel}: expected Thrive text not found once; check by hand")
        if not dry:
            text = text.replace(old, new)
            path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))
        print(f"{rel}: {'would apply' if dry else 'applied'}")


if __name__ == "__main__":
    main()
