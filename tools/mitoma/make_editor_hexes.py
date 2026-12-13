# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Redraws the editor hex tiles in place (microbe + multicellular editors):
#   assets/textures/single_hex.png          valid spot: bile-green rim, faint
#                                           tissue grain fading to clear
#   assets/textures/single_hex_invalid.png  blocked spot: dark clotted red
# Same 512x512 size and hex outline as Thrive's, so materials need no change.
# Draws from Thrive's originals (taken from git master), so it's safe to
# re-run.  python tools/mitoma/make_editor_hexes.py
import io
import pathlib
import subprocess

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parents[2]
FILES = {
    "assets/textures/single_hex.png": "valid",
    "assets/textures/single_hex_invalid.png": "invalid",
}

# Edge -> inside colors (0-255).
VALID_RIM = np.array([196, 206, 92])      # bile green
VALID_INNER = np.array([214, 200, 170])   # pale wet tissue
INVALID_RIM = np.array([120, 16, 22])     # arterial red
INVALID_INNER = np.array([62, 8, 12])     # clot


def thrive_original(rel):
    """Thrive's version of the file, so re-runs don't stack effects."""
    blob = subprocess.run(["git", "show", f"master:{rel}"], cwd=ROOT,
                          capture_output=True, check=True).stdout
    if blob.startswith(b"version https://git-lfs"):
        # Thrive keeps these in LFS; expand the pointer from the local cache.
        blob = subprocess.run(["git", "lfs", "smudge"], cwd=ROOT, input=blob,
                              capture_output=True, check=True).stdout
    return np.asarray(Image.open(io.BytesIO(blob)).convert("RGBA")).astype(float)


def grain(size, seed):
    """Soft cell-like blotches: a few octaves of smoothed random noise."""
    rng = np.random.default_rng(seed)
    out = np.zeros((size, size))
    for cells, weight in ((8, 0.5), (24, 0.3), (64, 0.2)):
        small = Image.fromarray((rng.random((cells, cells)) * 255).astype(np.uint8))
        out += np.asarray(small.resize((size, size), Image.BICUBIC)) / 255 * weight
    return out


def remake(src, kind):
    h, w = src.shape[:2]
    alpha = src[..., 3] / 255
    # Distance into the tile, from the hex's own alpha falloff: 1 at the
    # rim, 0 in the clear middle.
    edge = np.clip(alpha / max(alpha.max(), 1e-6), 0, 1)
    noise = grain(w, 7 if kind == "valid" else 11)

    rim, inner = (VALID_RIM, VALID_INNER) if kind == "valid" else (INVALID_RIM, INVALID_INNER)
    t = edge[..., None] ** 0.6
    rgb = inner * (1 - t) + rim * t
    rgb *= (0.8 + 0.4 * noise)[..., None]

    # Keep the outline crisp; let the grain show faintly inside.
    if kind == "valid":
        a = alpha * (0.85 + 0.3 * noise)
    else:
        a = np.clip(alpha * 1.6, 0, 1) * (0.75 + 0.5 * noise)
    out = np.dstack([np.clip(rgb, 0, 255), np.clip(a, 0, 1) * 255]).astype(np.uint8)
    return Image.fromarray(out, "RGBA")


def main():
    for rel, kind in FILES.items():
        img = remake(thrive_original(rel), kind)
        img.save(ROOT / rel)
        print("wrote", rel)


if __name__ == "__main__":
    main()
