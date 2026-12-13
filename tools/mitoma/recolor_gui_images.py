# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Recolors Thrive's cyan UI line images (separators) to MITOMA murky teal,
# keeping each pixel's transparency. Safe to run again:
#   python tools/mitoma/recolor_gui_images.py
#
# Files are replaced in place, so each one needs a plain-git exception in
# .gitattributes (see CLAUDE.md, "Asset storage").
import pathlib

from PIL import Image

LINE = (0x4F, 0x7F, 0x73)  # murky teal, a step brighter than borders so fades stay visible

FILES = [
    "assets/textures/gui/bevel/hSeparatorCentered.png",
    "assets/textures/gui/bevel/vSeparatorUp.png",
]


def main():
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
