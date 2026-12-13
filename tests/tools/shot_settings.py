# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Puts the game's settings into a clean state for screenshots, then back.
#   python tests/tools/shot_settings.py on [menu2d]   (backs up, then edits)
#   python tests/tools/shot_settings.py off           (restores the backup)
# "on": tutorials off, movement-mode popup dismissed, optional 2D menu.
# Always run "off" afterward; "on" refuses to run twice.
import json
import os
import pathlib
import shutil
import sys

DIR = pathlib.Path(os.environ["APPDATA"]) / "MITOMA"
SETTINGS = DIR / "thrive_settings.json"
BACKUP = DIR / "thrive_settings.json.shotbak"
MOVEMENT_MODE_NOTICE = 3  # DismissibleNotice.MicrobeMovementMode


def on(menu2d):
    if BACKUP.exists():
        sys.exit(f"backup already exists ({BACKUP}); run 'off' first")
    shutil.copy2(SETTINGS, BACKUP)
    data = json.loads(SETTINGS.read_text(encoding="utf-8-sig"))
    data["TutorialsEnabled"]["Value"] = False
    notices = data["PermanentlyDismissedNotices"]["Value"]
    if MOVEMENT_MODE_NOTICE not in notices:
        notices.append(MOVEMENT_MODE_NOTICE)
    if menu2d:
        data["Menu3DBackgroundEnabled"]["Value"] = False
    SETTINGS.write_text(json.dumps(data), encoding="utf-8")
    print("screenshot settings on")


def off():
    if not BACKUP.exists():
        print("no backup; nothing to restore")
        return
    shutil.move(BACKUP, SETTINGS)
    print("settings restored")


if __name__ == "__main__":
    mode = sys.argv[1] if len(sys.argv) > 1 else ""
    if mode == "on":
        on("menu2d" in sys.argv[2:])
    elif mode == "off":
        off()
    else:
        sys.exit(__doc__ or "usage: shot_settings.py on|off")
