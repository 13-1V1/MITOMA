# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Recolors Thrive's UI into the MITOMA "specimen lab" palette.
# Safe to run again after pulling from upstream:
#   python tools/mitoma/reskin_ui.py            (apply)
#   python tools/mitoma/reskin_ui.py --dry-run  (only report)
#
# 1. Every UI scene/resource under src/: exact Thrive palette colors are
#    swapped for MITOMA colors (alpha kept). Other colors are left alone.
# 2. The main theme only: rounded corners are squared off and white text
#    becomes bone.
# Files keep their UTF-8 BOM and line endings. See docs/M2_PLAN.md.
import pathlib
import re
import sys

THEME = pathlib.Path("src/gui_common/thrive_theme.tres")
SCAN_ROOT = pathlib.Path("src")
# Not UI: 3D game visuals that happen to share a color. Reskinned in M3/M4.
SKIP = {"src/microbe_stage/Endosome.tscn"}


def hex_rgb(h):
    h = h.lstrip("#")
    return tuple(int(h[i:i + 2], 16) / 255 for i in (0, 2, 4))


# Thrive RGB (as written in the files) -> MITOMA hex. See docs/M2_PLAN.md.
COLOR_MAP = {
    (0.0666667, 1, 0.835294): "#C2B85A",           # cyan accent -> bile
    (0.00392157, 0.956863, 0.905882): "#D9D173",   # bright cyan -> bile bright
    (0.0823529, 0.698039, 0.623529): "#C2B85A",    # focus teal -> bile
    (0.0666667, 0.6, 0.537255): "#2F5A52",         # border teal -> murky teal
    (0.0666667, 0.168627, 0.211765): "#0E1513",    # button fill -> near black
    (0, 0.435294, 0.52549): "#1E3A33",             # hover fill -> deep green
    (0.164706, 0.215686, 0.235294): "#1F2120",     # disabled fill -> wet slate
    (0.360784, 0.552941, 0.52549): "#455F55",      # disabled border -> dead teal
    (0, 0.129412, 0.156863): "#090D0C",            # deep panel -> void
    (0, 0.129412, 0.141176): "#090D0C",            # deep panel -> void
    (0.109804, 0.156863, 0.168627): "#141A18",     # dark panel
    (0.34902, 0.823529, 1): "#C7738C",             # selection glow -> sickly pink
    (0.215686, 0.588235, 0.882353): "#80548C",     # link -> bruise
    (0.215686, 0.368627, 0.882353): "#6B4579",     # link hover -> deep bruise
    (0.439216, 0.623529, 0.623529): "#7A8577",     # muted teal text -> lichen
    (0.396078, 0.623529, 0.584314): "#7A8577",     # muted teal text -> lichen
}
BONE = "#DCD5C6"
CORNER_RADIUS = 2

COLOR_RE = re.compile(r"Color\(([-\d.e]+), ([-\d.e]+), ([-\d.e]+), ([-\d.e]+)\)")
FONT_WHITE_RE = re.compile(r"^([A-Za-z]+/colors/font_[a-z_]*color[a-z_]*) = Color\(1, 1, 1, 1\)(?=\r?$)", re.M)
CORNER_RE = re.compile(r"^(corner_radius_[a-z_]+) = (\d+)(?=\r?$)", re.M)


def key(rgb):
    return tuple(round(float(c), 4) for c in rgb)


LOOKUP = {key(k): hex_rgb(v) for k, v in COLOR_MAP.items()}


def fmt(x):
    s = f"{x:.6g}"
    return s


def color_str(rgb, a):
    return f"Color({fmt(rgb[0])}, {fmt(rgb[1])}, {fmt(rgb[2])}, {a})"


def swap_colors(text):
    count = 0

    def repl(m):
        nonlocal count
        new = LOOKUP.get(key(m.groups()[:3]))
        if new is None:
            return m.group(0)
        count += 1
        return color_str(new, m.group(4))

    return COLOR_RE.sub(repl, text), count


def theme_only(text):
    text, n1 = FONT_WHITE_RE.subn(lambda m: f"{m.group(1)} = {color_str(hex_rgb(BONE), 1)}", text)

    n2 = 0

    def corner(m):
        nonlocal n2
        if int(m.group(2)) > CORNER_RADIUS:
            n2 += 1
            return f"{m.group(1)} = {CORNER_RADIUS}"
        return m.group(0)

    text = CORNER_RE.sub(corner, text)
    return text, n1 + n2


def read(path):
    raw = path.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    return raw[3:].decode("utf-8") if bom else raw.decode("utf-8"), bom


def write(path, text, bom):
    data = text.encode("utf-8")
    path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + data)


def main():
    dry = "--dry-run" in sys.argv
    total = 0
    files = sorted(list(SCAN_ROOT.rglob("*.tscn")) + list(SCAN_ROOT.rglob("*.tres")))
    for path in files:
        if path.as_posix() in SKIP:
            continue
        text, bom = read(path)
        new, n = swap_colors(text)
        if path.as_posix() == THEME.as_posix():
            new, n2 = theme_only(new)
            n += n2
        if n:
            total += n
            print(f"{n:4d}  {path.as_posix()}")
            if not dry:
                write(path, new, bom)
    print(f"{total} changes{' (dry run)' if dry else ''}")


if __name__ == "__main__":
    main()
