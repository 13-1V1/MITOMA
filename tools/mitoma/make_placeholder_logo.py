# Created by: Brennan Meyer with use of Claude Code 12/12/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Draws the placeholder MITOMA logo and icons and writes them over the logo
# files the game already loads. Run from the repo root:
#   python tools/mitoma/make_placeholder_logo.py
# Replace these with real art later by overwriting the same four files.
from PIL import Image, ImageDraw, ImageFont

FONT = "assets/fonts/Jura-Variable.ttf"
BONE = (222, 226, 214, 255)
SS = 4  # supersample factor for smooth edges


def mark(draw, cx, cy, r, width):
    """A cell: thin membrane ring, a gap where it is rupturing, a nucleus."""
    box = [cx - r, cy - r, cx + r, cy + r]
    draw.arc(box, start=-62, end=255, fill=BONE, width=width)
    n = r * 0.2
    nx, ny = cx - r * 0.28, cy + r * 0.18
    draw.ellipse([nx - n, ny - n, nx + n, ny + n], fill=BONE)
    # Three droplets leaving through the gap
    for i, s in enumerate((0.07, 0.05, 0.03)):
        dx = cx + r * (0.22 + i * 0.13)
        dy = cy - r * (1.02 + i * 0.16)
        d = r * s
        draw.ellipse([dx - d, dy - d, dx + d, dy + d], fill=BONE)


def spaced_text(draw, text, font, center_x, y, spacing):
    widths = [draw.textlength(ch, font=font) for ch in text]
    total = sum(widths) + spacing * (len(text) - 1)
    x = center_x - total / 2
    for ch, w in zip(text, widths):
        draw.text((x, y), ch, font=font, fill=BONE)
        x += w + spacing


def logo(size):
    big = size * SS
    im = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    mark(d, big / 2, big * 0.40, big * 0.27, max(2, int(big * 0.012)))
    font = ImageFont.truetype(FONT, int(big * 0.13))
    font.set_variation_by_axes([400])
    spaced_text(d, "MITOMA", font, big / 2, big * 0.76, big * 0.045)
    return im.resize((size, size), Image.LANCZOS)


def icon(size):
    big = size * SS
    im = Image.new("RGBA", (big, big), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([big * 0.02, big * 0.02, big * 0.98, big * 0.98], fill=(12, 20, 22, 255))
    mark(d, big / 2, big * 0.54, big * 0.30, max(2, int(big * 0.035)))
    return im.resize((size, size), Image.LANCZOS)


if __name__ == "__main__":
    logo(1000).save("assets/misc/thrive_logo_big.png")
    logo(167).resize((167, 168)).save("assets/textures/gui/logo_small.png")
    ic = icon(256)
    ic.save("assets/misc/icon.png")
    ic.save("assets/misc/icon.ico", sizes=[(16, 16), (32, 32), (48, 48), (64, 64), (128, 128), (256, 256)])
    print("placeholder logo and icons written")
