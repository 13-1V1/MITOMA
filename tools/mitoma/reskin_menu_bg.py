# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Main menu background for MITOMA: drops Thrive's space scene (planet and
# comets) from the rotation and regrades the two deep-sea vent scenes darker
# and murkier. Safe to run again:
#   python tools/mitoma/reskin_menu_bg.py
#
# Each edit sets "property = value" inside one [section] of a Godot text
# scene. Files keep their BOM and line endings.
import pathlib
import re

BG = "assets/models/menu_backgrounds/"

MENU_SCENES = (
    '["res://assets/models/menu_backgrounds/MainMenuScene2.tscn", '
    '"res://assets/models/menu_backgrounds/MainMenuScene3.tscn"]'
)

# file -> [(section header regex, {property: value})]
EDITS = {
    # Root node only: a child VBoxContainer is also called "MainMenu".
    "src/general/MainMenu.tscn": [
        (r'^\[node name="MainMenu" type="Control"', {"Menu3DBackgroundScenes": MENU_SCENES}),
    ],
    # Vent field in cold, murky water.
    BG + "MainMenuScene2.tscn": [
        (r'^\[sub_resource type="Environment"', {
            "ambient_light_color": "Color(0.07, 0.14, 0.13, 1)",
            "tonemap_exposure": "0.5",
            "fog_light_color": "Color(0.03, 0.06, 0.055, 1)",
            "fog_density": "0.035",
            "adjustment_contrast": "1.15",
            "adjustment_saturation": "0.75",
        }),
        (r'^\[node name="DirectionalLight3D"', {
            "light_color": "Color(0.45, 0.6, 0.5, 1)",
            "light_energy": "0.9",
        }),
    ],
    # Hot vents, lit like an open wound.
    BG + "MainMenuScene3.tscn": [
        (r'^\[sub_resource type="Environment"', {
            "ambient_light_color": "Color(0.4, 0.16, 0.12, 1)",
            "tonemap_exposure": "0.65",
            "fog_light_color": "Color(0.06, 0.025, 0.02, 1)",
            "fog_density": "0.03",
            "adjustment_contrast": "1.15",
            "adjustment_saturation": "0.8",
        }),
        (r'^\[node name="OmniLight3D" type="OmniLight3D" parent="UnderwaterChimney\d"', {
            "light_color": "Color(0.75, 0.12, 0.06, 1)",
        }),
        (r'^\[node name="DirectionalLight3D"', {
            "light_color": "Color(0.4, 0.45, 0.5, 1)",
            "light_energy": "0.4",
        }),
    ],
}


def apply(text, header_re, props):
    nl = "\r\n" if "\r\n" in text else "\n"
    lines = text.split(nl)
    hdr = re.compile(header_re)
    changes = 0
    i = 0
    while i < len(lines):
        if not hdr.match(lines[i]):
            i += 1
            continue
        end = i + 1
        while end < len(lines) and not lines[end].startswith("["):
            end += 1
        for prop, value in props.items():
            want = f"{prop} = {value}"
            for j in range(i + 1, end):
                if lines[j].startswith(prop + " = "):
                    if lines[j] != want:
                        lines[j] = want
                        changes += 1
                    break
            else:
                # Insert before the blank line that ends the section.
                k = end
                while k > i + 1 and lines[k - 1] == "":
                    k -= 1
                lines.insert(k, want)
                end += 1
                changes += 1
        i = end
    return nl.join(lines), changes


def main():
    total = 0
    for name, edits in EDITS.items():
        path = pathlib.Path(name)
        raw = path.read_bytes()
        bom = raw.startswith(b"\xef\xbb\xbf")
        text = raw[3:].decode("utf-8") if bom else raw.decode("utf-8")
        n = 0
        for header_re, props in edits:
            text, c = apply(text, header_re, props)
            n += c
        if n:
            path.write_bytes((b"\xef\xbb\xbf" if bom else b"") + text.encode("utf-8"))
        print(f"{n:4d}  {name}")
        total += n
    print(f"{total} changes")


if __name__ == "__main__":
    main()
