# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
"""Add MITOMA's controller buttons to the input map in project.godot.

Data only: appends joypad events to existing actions, never removes any.
Safe to re-run (skips events that are already there). After an upstream
merge, take Thrive's project.godot and run this again.

Keep the action list in step with src/mitoma/input/MitomaPadDefaults.cs,
which gives old saved controls these buttons.

Button numbers are Godot's JoyButton / JoyAxis (Xbox names in comments).
"""

import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PROJECT = ROOT / "project.godot"

# action -> list of ("btn", index) or ("axis", index, +1/-1)
PAD = {
    # Microbe / multicellular stage
    "g_toggle_engulf": [("axis", 4, 1)],      # LT
    "g_sprint": [("btn", 7)],                 # L3
    "g_secrete_slime": [("btn", 2)],          # X
    "g_eject_engulfed": [("btn", 9)],         # LB
    "g_reproduce": [("btn", 3)],              # Y
    "g_toggle_binding": [("btn", 8)],         # R3
    "g_zoom_in": [("btn", 11)],               # D-pad up
    "g_zoom_out": [("btn", 12)],              # D-pad down
    "g_toggle_mucocyst": [("btn", 13)],       # D-pad left
    "g_fire_siderophore": [("btn", 14)],      # D-pad right
    "ui_cancel": [("btn", 6)],                # Start -> pause menu / back
    "g_pause": [("btn", 4)],                  # Back -> freeze time
    # Editors
    "e_pan_left": [("axis", 2, -1)],          # right stick
    "e_pan_right": [("axis", 2, 1)],
    "e_pan_up": [("axis", 3, -1)],
    "e_pan_down": [("axis", 3, 1)],
    "e_delete": [("btn", 3)],                 # Y
    "e_undo": [("btn", 13)],                  # D-pad left
    "e_redo": [("btn", 14)],                  # D-pad right
    "e_reset_camera": [("btn", 8)],           # R3
}


def event_text(spec):
    if spec[0] == "btn":
        return ('Object(InputEventJoypadButton,"resource_local_to_scene":false,'
                '"resource_name":"","device":-1,"button_index":%d,"pressure":0.0,'
                '"pressed":false,"script":null)' % spec[1])
    return ('Object(InputEventJoypadMotion,"resource_local_to_scene":false,'
            '"resource_name":"","device":-1,"axis":%d,"axis_value":%s,"script":null)'
            % (spec[1], "1.0" if spec[2] > 0 else "-1.0"))


def has_event(block, spec):
    if spec[0] == "btn":
        return re.search(r'InputEventJoypadButton[^)]*"button_index":%d,' % spec[1], block)
    val = "1.0" if spec[2] > 0 else "-1.0"
    return re.search(r'InputEventJoypadMotion[^)]*"axis":%d,"axis_value":%s,' % (spec[1], re.escape(val)), block)


def main():
    text = PROJECT.read_text(encoding="utf-8")
    added = 0
    for action, specs in PAD.items():
        m = re.search(r"^%s=\{\n.*?\n\]\n\}" % re.escape(action), text, re.S | re.M)
        if not m:
            raise SystemExit(f"action not found: {action}")
        block = m.group(0)
        new_block = block
        for spec in specs:
            if has_event(new_block, spec):
                continue
            new_block = new_block[: -len("\n]\n}")] + "\n, " + event_text(spec) + "\n]\n}"
            added += 1
        text = text[: m.start()] + new_block + text[m.end():]
    PROJECT.write_text(text, encoding="utf-8", newline="\n")
    print(f"pad bindings: {added} events added")


if __name__ == "__main__":
    main()
