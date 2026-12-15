# Created by: Brennan Meyer with use of Claude Code 12/15/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
"""Install MITOMA loading-screen art and register it as the "MitomaArt" gallery.

Usage: python tools/mitoma/install_loading_art.py [source_dir]

Source images are the Gemini JPEGs listed in SOURCES (file names relative to
source_dir, default: assets/mitoma/source/loading/, where the
Gemini originals are kept). Each is resized to 1920x1080 and saved
to assets/mitoma/textures/loading/<slug>.jpg. Then a "MitomaArt" gallery is
written at the end of simulation_parameters/common/gallery.json (replacing
any earlier copy), keeping the file's BOM and CRLF. The loading screen reads
that gallery (MitomaBrand.LOADING_GALLERY); the Museum's gallery viewer lists
it next to Thrive's concept art. Safe to re-run.
"""
import json
import re
import sys
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
OUT_DIR = ROOT / "assets" / "mitoma" / "textures" / "loading"
GALLERY = ROOT / "simulation_parameters" / "common" / "gallery.json"
ARTIST = "MITOMA"
SIZE = (1920, 1080)

# (category, slug, title, source file name)
SOURCES = [
    ("MicrobeStage", "engulfment", "Engulfment", "engulfment.jpg"),
    ("MicrobeStage", "vent_bloom", "Vent Bloom", "vent_bloom.jpg"),
    ("MicrobeStage", "dividing", "Dividing", "dividing.jpg"),
    ("MulticellularStage", "colony", "Colony", "colony.jpg"),
    ("MulticellularStage", "feeding_mass", "Feeding Mass", "feeding_mass.jpg"),
    ("MulticellularStage", "bud", "Bud", "bud.jpg"),
    ("MacroscopicStage", "first_crawler", "First Crawler", "first_crawler.jpg"),
    ("MacroscopicStage", "shoal", "Shoal", "shoal.jpg"),
]

CATEGORY_NAMES = {
    "MicrobeStage": "MICROBE_STAGE",
    "MulticellularStage": "MULTICELLULAR_STAGE",
    "MacroscopicStage": "MACROSCOPIC_STAGE",
    "General": "GENERAL",
}

# Loading screens for anything that is not a stage (editors, menus) use
# "General": every MITOMA picture plus the MITOMA menu backgrounds.
MENU_BACKGROUNDS = [
    ("Vent Field", "res://assets/textures/gui/BG_Menu01.png"),
    ("Microscope Slide", "res://assets/textures/gui/BG_Menu02.png"),
    ("Hot Vents", "res://assets/textures/gui/BG_Menu03.png"),
]


def install_images(src_dir):
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    for _, slug, _, name in SOURCES:
        src = src_dir / name
        if not src.exists():
            sys.exit(f"missing source image: {src}")
        img = Image.open(src).convert("RGB")
        if abs(img.width / img.height - 16 / 9) > 0.02:
            sys.exit(f"{src} is {img.width}x{img.height}, not 16:9")
        img = img.resize(SIZE, Image.LANCZOS)
        img.save(OUT_DIR / f"{slug}.jpg", quality=90, optimize=True)
        print(f"  {name} -> {slug}.jpg")


def build_gallery():
    cats = {}
    for cat, slug, title, _ in SOURCES:
        cats.setdefault(cat, []).append(
            {"Title": title, "Artist": ARTIST,
             "ResourcePath": f"res://assets/mitoma/textures/loading/{slug}.jpg"})
    general = [a for assets in cats.values() for a in assets]
    general += [{"Title": t, "Artist": ARTIST, "ResourcePath": p} for t, p in MENU_BACKGROUNDS]
    cats["General"] = general
    return {"Name": "MITOMA_ART",
            "AssetCategories": {c: {"Name": CATEGORY_NAMES[c], "Assets": a} for c, a in cats.items()}}


def write_gallery():
    raw = GALLERY.read_bytes()
    bom = raw.startswith(b"\xef\xbb\xbf")
    text = raw.decode("utf-8-sig").replace("\r\n", "\n")

    # Drop an earlier MitomaArt block (always the last key), then the final brace.
    text = re.sub(r',\n  "MitomaArt": \{.*\Z', "\n}\n", text, flags=re.S)
    body = text.rstrip()
    if not body.endswith("}"):
        sys.exit("gallery.json does not end with '}'")
    body = body[:-1].rstrip()

    block = json.dumps({"MitomaArt": build_gallery()}, indent=2, ensure_ascii=False)
    inner = "\n".join(block.splitlines()[1:-1])  # strip the outer { }
    text = f"{body},\n{inner}\n}}\n"

    json.loads(text)  # must still parse
    out = text.replace("\n", "\r\n").encode("utf-8")
    GALLERY.write_bytes((b"\xef\xbb\xbf" if bom else b"") + out)
    print(f"  wrote MitomaArt gallery to {GALLERY.relative_to(ROOT)}")


def main():
    src_dir = Path(sys.argv[1]) if len(sys.argv) > 1 else ROOT / "assets" / "mitoma" / "source" / "loading"
    install_images(src_dir)
    write_gallery()


if __name__ == "__main__":
    main()
