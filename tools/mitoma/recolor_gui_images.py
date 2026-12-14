# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Recolors Thrive's cyan UI PNGs, keeping each pixel's transparency:
#   - line images (separators) to MITOMA murky teal;
#   - "Active" (pressed/toggled) button images to the bile-yellow accent,
#     keeping each pixel's brightness so the dark glyph stays readable.
# Safe to run again (recolored pixels are no longer cyan):
#   python tools/mitoma/recolor_gui_images.py
#
# Files are replaced in place, so each one needs a plain-git exception in
# .gitattributes (see CLAUDE.md, "Asset storage").
import pathlib

from PIL import Image

LINE = (0x4F, 0x7F, 0x73)  # murky teal, a step brighter than borders so fades stay visible

ACCENT = (0xC2, 0xB8, 0x5A)  # bile yellow, the M2 accent for pressed states

ACTIVE_GLOB = "assets/textures/gui/bevel/*Active.png"

FILES = [
    "assets/textures/gui/bevel/hSeparatorCentered.png",
    "assets/textures/gui/bevel/vSeparatorUp.png",
]


def recolor_active(path):
    im = Image.open(path).convert("RGBA")
    px = im.load()
    changed = 0
    for y in range(im.height):
        for x in range(im.width):
            r, g, b, a = px[x, y]
            # Cyan-hued: blue and green well above red
            if a and b > r + 30 and g > r + 20:
                v = max(g, b) / 255
                px[x, y] = (round(ACCENT[0] * v), round(ACCENT[1] * v), round(ACCENT[2] * v), a)
                changed += 1
    if changed:
        im.save(path)
    print(f"{changed:5d} px  {path.as_posix()}")


def main():
    for path in sorted(pathlib.Path().glob(ACTIVE_GLOB)):
        recolor_active(path)
    for name in FILES:
        path = pathlib.Path(name)
        im = Image.open(path).convert("RGBA")
        px = im.load()
        changed = 0
        for y in range(im.height):
            for x in range(im.width):
                r, g, b, a = px[x, y]
                if a and (r, g, b) != LINE:
                    px[x, y] = (*LINE, a)
                    changed += 1
        if changed:
            im.save(path)
        print(f"{changed:5d} px  {name}")


if __name__ == "__main__":
    main()
