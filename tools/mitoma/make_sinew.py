# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Draws the multicellular cell-to-cell connection as wet sinew instead of
# Thrive's smooth capsule. Keeps Thrive's capsule outline (alpha) so the
# piece still fits between cells; adds lengthwise fibres, a darker core and
# a bumpy normal map. Stays pale so the species tint still shows.
#   python tools/mitoma/make_sinew.py
# Writes assets/mitoma/textures/multicellular/Sinew.png and Sinew_normal.png.
import pathlib

import numpy as np
from PIL import Image, ImageFilter

ROOT = pathlib.Path(__file__).resolve().parents[2]
SRC = ROOT / "assets/textures/IntercellularMatrix.png"
OUT = ROOT / "assets/mitoma/textures/multicellular"
NORMAL_STRENGTH = 4.0


def fibres(w, h, seed):
    """Long thin streaks along the vertical (the connection's length)."""
    rng = np.random.default_rng(seed)
    out = np.zeros((h, w))
    for cols, weight in ((40, 0.45), (110, 0.35), (260, 0.2)):
        # Few rows, many columns, stretched tall: streaks.
        small = Image.fromarray((rng.random((6, cols)) * 255).astype(np.uint8))
        out += np.asarray(small.resize((w, h), Image.BICUBIC)) / 255 * weight
    return out


def blotches(w, h, seed):
    rng = np.random.default_rng(seed)
    small = Image.fromarray((rng.random((10, 10)) * 255).astype(np.uint8))
    return np.asarray(small.resize((w, h), Image.BICUBIC)) / 255


def main():
    src = np.asarray(Image.open(SRC).convert("RGBA")).astype(float)
    h, w = src.shape[:2]
    alpha = src[..., 3] / 255
    # Thrive's capsule is one flat color; its shape lives in the alpha
    # (solid rim, see-through middle, like a glass tube). Sinew should be
    # solid, fullest along the center line: flip the alpha into a profile.
    mask = (alpha > 0).astype(float)
    inside = alpha[alpha > 0]
    shade = mask * (1 - (alpha - inside.min()) / max(np.ptp(inside), 1e-6))

    f = fibres(w, h, 3)
    b = blotches(w, h, 5)

    # Pale flesh with darker clotted patches; fibres lighten and darken.
    flesh = np.array([205, 118, 112])
    clot = np.array([95, 24, 30])
    rgb = flesh * (1 - 0.45 * b[..., None]) + clot * 0.45 * b[..., None]
    rgb *= (0.35 + 0.95 * f)[..., None] * (0.35 + 0.75 * shade)[..., None]

    # Slightly translucent at the edges, like wet tissue.
    soft_mask = np.asarray(Image.fromarray((mask * 255).astype(np.uint8))
                           .filter(ImageFilter.GaussianBlur(3))) / 255 * mask
    a = soft_mask * (0.7 + 0.2 * shade + 0.1 * f)
    OUT.mkdir(parents=True, exist_ok=True)
    Image.fromarray(np.dstack([np.clip(rgb, 0, 255), a * 255]).astype(np.uint8),
                    "RGBA").save(OUT / "Sinew.png")

    # Normal map from fibre height + Thrive's rounded shape.
    height = np.asarray(Image.fromarray((f * 255).astype(np.uint8))
                        .filter(ImageFilter.GaussianBlur(1.5))) / 255 * 0.6 + shade * 0.4
    dy, dx = np.gradient(height)
    nx, ny, nz = -dx * NORMAL_STRENGTH, -dy * NORMAL_STRENGTH, np.ones_like(height)
    n = np.sqrt(nx ** 2 + ny ** 2 + nz ** 2)
    normal = np.dstack([nx / n, ny / n, nz / n]) * 0.5 + 0.5
    Image.fromarray((normal * 255).astype(np.uint8), "RGB").save(OUT / "Sinew_normal.png")
    print("wrote", OUT / "Sinew.png", "and Sinew_normal.png")


if __name__ == "__main__":
    main()
