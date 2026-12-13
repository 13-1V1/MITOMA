# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Builds MITOMA's wet membrane textures and points the game at them.
#
#   python tools/mitoma/make_membranes.py
#
# Reads    assets/mitoma/source/membranes/<Type>.jpg and <Type>Damaged.jpg
#          (Gemini images, 2048 px, grayscale discs)
# Writes   assets/mitoma/textures/membranes/<Type>Membrane.png,
#          <Type>MembraneDamaged.png and <Type>Membrane_normal.png (1024 px)
# Patches  simulation_parameters/microbe_stage/membranes.json texture paths
#          only (no gameplay values), and the textures' .import options.
#          Safe to re-run; re-run after an upstream merge if Thrive's
#          membranes.json wins a conflict. First time: run, import, run, import.
import json
import pathlib
import re
import sys

import numpy as np
from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "assets/mitoma/source/membranes"
OUT = ROOT / "assets/mitoma/textures/membranes"
THRIVE_TEX = ROOT / "assets/textures"
MEMBRANES_JSON = ROOT / "simulation_parameters/microbe_stage/membranes.json"
SIZE = 1024

# Thrive file prefix -> how strong the surface detail is (std dev of gray
# levels, 0-255). Thrive's originals are very flat; these read as wetter
# and more organic under the species tint without getting noisy.
TYPES = {
    "Single": 20,
    "Double": 24,
    "Cellulose": 34,
    "Chitin": 30,
    "Carbonate": 30,
    "Silica": 34,
}

# Damaged images that came back from Gemini with too little visible damage
# also get the crack lines of another type laid over their own.
BORROW_CRACKS = {"Silica": "Chitin", "Cellulose": "Single"}

NORMAL_STRENGTH = 3.0
CRACK_WHITE = 240


def load_gray(path):
    img = Image.open(path).convert("L").resize((SIZE, SIZE), Image.LANCZOS)
    return np.asarray(img, dtype=np.float32)


def disc_mask():
    y, x = np.mgrid[0:SIZE, 0:SIZE]
    r = np.hypot(x - SIZE / 2 + 0.5, y - SIZE / 2 + 0.5) / (SIZE / 2)
    return r < 0.97


def thrive_mean(name):
    """Average gray inside the disc of Thrive's own texture, so the species
    tint comes out about as bright as before."""
    g = np.asarray(Image.open(THRIVE_TEX / name).convert("L").resize((SIZE, SIZE)), np.float32)
    return float(g[disc_mask()].mean())


def match(gray, mean, std, ref=None):
    """Scale gray levels to the wanted mean/std, measured inside the disc.
    ref: use another image's stats (keeps a damaged map in step with its
    healthy one, so cracks stay bright instead of being normalized away)."""
    m = disc_mask()
    base = gray if ref is None else ref
    cur_mean, cur_std = base[m].mean(), base[m].std() + 1e-6
    out = (gray - cur_mean) * (std / cur_std) + mean
    return np.clip(out, 0, 255)


def crack_lines(kind):
    healthy = load_gray(SRC / f"{kind}.jpg")
    damaged = load_gray(SRC / f"{kind}Damaged.jpg")
    return np.clip(damaged - healthy - 20, 0, 255) * 1.6


def normal_from_height(gray):
    h = np.asarray(Image.fromarray(gray.astype(np.uint8)).filter(ImageFilter.GaussianBlur(1.5)), np.float32) / 255.0
    dx = (np.roll(h, -1, axis=1) - np.roll(h, 1, axis=1)) * 0.5
    dy = (np.roll(h, -1, axis=0) - np.roll(h, 1, axis=0)) * 0.5
    nx, ny, nz = -dx * NORMAL_STRENGTH * 8, dy * NORMAL_STRENGTH * 8, np.ones_like(h)
    length = np.sqrt(nx * nx + ny * ny + nz * nz)
    n = np.stack([nx / length, ny / length, nz / length], axis=-1)
    return ((n * 0.5 + 0.5) * 255).astype(np.uint8)


def save_gray(arr, path):
    Image.fromarray(arr.astype(np.uint8)).convert("RGB").save(path, optimize=True)


def build():
    OUT.mkdir(parents=True, exist_ok=True)
    for kind, std in TYPES.items():
        healthy_raw = load_gray(SRC / f"{kind}.jpg")
        damaged_raw = load_gray(SRC / f"{kind}Damaged.jpg")
        mean = thrive_mean(f"{kind}Membrane.png")
        healthy = match(healthy_raw, mean, std)
        damaged = match(damaged_raw, mean, std, ref=healthy_raw)
        # Matching brightness flattens the cracks, so pull them toward pale
        # raw-tissue white, like Thrive's damaged maps.
        cracks = crack_lines(kind)
        if kind in BORROW_CRACKS:
            cracks = np.maximum(cracks, crack_lines(BORROW_CRACKS[kind]))
        amount = np.clip(cracks / 50.0, 0, 1) * disc_mask()
        damaged = damaged + (CRACK_WHITE - damaged) * amount

        save_gray(healthy, OUT / f"{kind}Membrane.png")
        save_gray(damaged, OUT / f"{kind}MembraneDamaged.png")
        Image.fromarray(normal_from_height(healthy)).save(OUT / f"{kind}Membrane_normal.png", optimize=True)
        print(f"{kind}: mean {mean:.0f}, std {std}")


def patch_json():
    raw = MEMBRANES_JSON.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig")
    new = re.sub(
        r'"res://assets/textures/(\w+?Membrane(?:Damaged|_normal)?)\.png"',
        r'"res://assets/mitoma/textures/membranes/\1.png"',
        text)
    for path in re.findall(r'"res://assets/mitoma/textures/membranes/(\w+\.png)"', new):
        if not (OUT / path).exists():
            sys.exit(f"missing {path}; not patching membranes.json")
    json.loads(new)  # still valid JSON
    if new != text:
        MEMBRANES_JSON.write_bytes((b"\xef\xbb\xbf" if bom else b"") + new.encode("utf-8"))
        print("membranes.json: texture paths now point at assets/mitoma")
    else:
        print("membranes.json: already patched")


def fix_import_settings():
    """Match Thrive's texture import options (VRAM-compressed, normal maps
    flagged). The .import files exist only after Godot's first import, so
    run this script, import, run it again, import again."""
    changed = 0
    for imp in sorted(OUT.glob("*.png.import")):
        text = imp.read_text(encoding="utf-8")
        new = re.sub(r"(?m)^compress/mode=\d+$", "compress/mode=2", text)
        new = re.sub(r"(?m)^detect_3d/compress_to=\d+$", "detect_3d/compress_to=0", new)
        if imp.name.endswith("_normal.png.import"):
            new = re.sub(r"(?m)^compress/normal_map=\d+$", "compress/normal_map=1", new)
        if new != text:
            imp.write_text(new, encoding="utf-8")
            changed += 1
    print(f"import settings updated: {changed} files (re-import if > 0)")


if __name__ == "__main__":
    build()
    patch_json()
    fix_import_settings()
