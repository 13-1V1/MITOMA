# Created by: Brennan Meyer with use of Claude Code 12/12/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Rewrites the English game text (locale/en.po) so the player sees MITOMA
# instead of Thrive. Safe to run again after pulling new text from upstream:
#   python tools/mitoma/rebrand_text.py
#
# Only the visible text (msgstr) changes. Translation keys, markup tags such
# as [thrive:compound] and link targets such as thriveopedia:nucleus are code
# and are left alone. The word "thrive" in lower case is the ordinary verb and
# is left alone too.
import io
import re
import sys

PO_PATH = "locale/en.po"
GAME = "MITOMA"
ENCYCLOPEDIA = "Codex"

# Text that talks about the real Thrive project or its team. A blind swap
# would make false claims about MITOMA, so these get written out by hand.
OVERRIDES = {
    # M8: the Thrive website/wiki links are removed from the Museum home page.
    "THRIVEOPEDIA_HOME_INFO": (
        "The Codex is the central library and information store for MITOMA content. Here you'll find the "
        "answers to any question you might have about the game, your current world, or the MITOMA "
        "development project.\n\nFor the moment, the Codex is relatively bare, but you can still explore "
        "several pages using the page tree and navigation buttons. Note that pages relating to a specific "
        "game in progress will only be shown when the Codex is opened via the in-game pause menu."
    ),
    "EASTEREGG_MESSAGE_6": "Fun Fact: MITOMA is built on Thrive, an open source game by Revolutionary Games Studio.",
    "EASTEREGG_MESSAGE_8": "Fun Fact: every cell you tear open was somebody's best attempt at staying alive.",
    "EASTEREGG_MESSAGE_9": "Fun Fact: MITOMA is made with the open source Godot engine, and all the game code can be "
    "viewed online.",
    "EASTEREGG_MESSAGE_17": "Fun Fact: the Amoeba hunts and catches prey with 'legs' made of cytoplasm called "
    "pseudopods.",
    "COMMUNITY_FORUM_BUTTON_TOOLTIP": "Community forum of Thrive, the game MITOMA is based on",
    "YOU_CAN_MAKE_PULL_REQUEST": "MITOMA is an open source project based on Thrive by Revolutionary Games Studio.",
    "YOU_CAN_SUPPORT_THRIVE_ON_PATREON": "MITOMA is based on Thrive. You can support Thrive's development on Patreon.",
    "CHANGE_GPU_IN_LAUNCHER": "The GPU used is chosen by your graphics driver settings",
    "SHOW_WEB_NEWS_FEED": "Show news feed (not available in MITOMA)",
    "BY_REVOLUTIONARY_GAMES": "Based on Thrive by Revolutionary Games Studio",
    "DEVELOPERS": "Thrive Developers",
    "DEVELOPMENT_SUPPORTED_BY": "MITOMA by Brennan Meyer  |  Thrive development supported by "
    "Revolutionary Games Studio ry",
    "LICENSES_COVERING_THRIVE": "Licenses covering MITOMA and Thrive, the game it is based on, are shown here",
    # Pass 2: shorter first-time tutorial text, in MITOMA's voice, controller-friendly (12/14/2026)
    "MICROBE_STAGE_INITIAL": "Deep under an alien sea, the vents have cooked up something new.\n\nYou.\n\n"
    "Eat. Grow. Split. Everything else down here is trying to do the same, and some of it will try it on you.",
    "MICROBE_STAGE_CONTROL_TEXT": "Move with [thrive:input]g_move_forward[/thrive:input] [thrive:input]g_move_left[/thrive:input] [thrive:input]g_move_backwards[/thrive:input] [thrive:input]g_move_right[/thrive:input].\n\nMove around for a few seconds to continue.",
    "MICROBE_STAGE_CONTROL_TEXT_CONTROLLER": "Move with the left stick. Point your cell with the right stick.\n\n"
    "Move around for a few seconds to continue.",
    "MICROBE_STAGE_COLLECT_TEXT": "You run on energy ([thrive:compound type=\"atp\"][/thrive:compound]), made from sugar ([thrive:compound type=\"glucose\"][/thrive:compound]).\n\nFollow the line to the white "
    "cloud of sugar and swim into it.",
    "MICROBE_STAGE_COLLECT_SEARCH_TEXT": "You run on energy ([thrive:compound type=\"atp\"][/thrive:compound]), made from sugar ([thrive:compound type=\"glucose\"][/thrive:compound]).\n\nNo sugar nearby. "
    "Swim around until you find a white cloud of it.",
    "TUTORIAL_MICROBE_EDITOR_CELL_TEXT": "This is the [b]editor[/b]. Spend [b]mutation points[/b] (MP) "
    "[thrive:icon]MP[/thrive:icon] to change your species. You get [b]100 MP[/b] every generation, so spend them.\n\n"
    "The hex in the middle is you.\n\n"
    "Pick a part from the left panel and place it next to the hex with [thrive:input]e_primary[/thrive:input]. Rotate it with [thrive:input]e_rotate_left[/thrive:input] and [thrive:input]e_rotate_right[/thrive:input].\n\n"
    "[b]Confirm stays locked until you've placed a part.[/b] A piece of cytoplasm or [b]hydrogenase[/b] is a safe "
    "first choice.",
    "MICROBE_STAGE_HEALTH_TEXT": "Bottom right: your health and energy ([thrive:compound type=\"atp\"][/thrive:compound]).\nNo energy, and you start losing health. "
    "No health, and you die.",
    "TUTORIAL_MICROBE_STAGE_REPRODUCE_TEXT": "Sugar keeps you alive. To split, you also need ammonia ([thrive:compound type=\"ammonia\"][/thrive:compound]) and "
    "phosphate ([thrive:compound type=\"phosphates\"][/thrive:compound]).\n\nThe orange and purple bars, bottom right, show how close you are.",
    "TUTORIAL_MICROBE_STAGE_EDITOR_BUTTON_TUTORIAL": "You're ready to split.\n\nPress [thrive:input]g_reproduce[/thrive:input] or the big button, "
    "bottom right, to evolve.",
    "TUTORIAL_MICROBE_STAGE_HELP_MENU_AND_ZOOM": "Lost? The ? button, bottom left, opens help.\n\n"
    "Zoom out with [thrive:input]g_zoom_out[/thrive:input].",
    "TUTORIAL_MICROBE_STAGE_ENVIRONMENT_PANEL": "The [b]environment panel[/b] on the left shows local conditions.\n\n"
    "Cells that live on sunlight go hungry at night unless they store enough to last.",
    "TUTORIAL_MICROBE_STAGE_MEMBER_DIED": "One of your kind just died. Deaths shrink your population, which you'll "
    "see in the editor.",
    "TUTORIAL_MICROBE_STAGE_PAUSING": "Press [thrive:input]g_pause[/thrive:input] to pause, then again to resume. While paused you can fossilize "
    "species you find interesting.",
    # Buttons and an achievement that pun on the Thrive name.
    "BEGIN_THRIVING": "Begin Evolving",
    "CONTINUE_THRIVING": "Continue Evolving",
    "THRIVIN_ACHIEVEMENT": "Festerin'",
}

# Text MITOMA adds (new keys, appended to the end of the file if missing).
NEW_ENTRIES = {
    "MITOMA_ART": "MITOMA Field Footage",
    "MITOMA_GOAL_EVOLVE": "Ready to evolve. Press",
    "MITOMA_GOAL_GAMETE": "Ready to release a gamete. Press",
    "MITOMA_GOAL_LOW_ENERGY": "Low on energy. Find food.",
    "MITOMA_LINEAGE_TITLE": "Lineage Record",
    "MITOMA_LINEAGE_HUNTER": "Hunter line. Your ancestors ate other cells, and the hunger stayed in the blood.",
    "MITOMA_LINEAGE_VENTBORN": "Vent-born. Your line grew up in the heat and the poison and learned to live on it.",
    "MITOMA_LINEAGE_SURVIVOR": "Survivor line. Your ancestors died, again and again, and the ones that lived "
    "remembered why.",
    "MITOMA_LINEAGE_GRAZER": "Grazer line. Your ancestors drifted, fed and split. Quiet, patient, still here.",
    "MITOMA_LINEAGE_STATS": "Splits: {0}    Cells digested: {1}    Deaths: {2}",
    "MITOMA_LINEAGE_HOME": "Home waters: {0}",
    "MITOMA_LINEAGE_UNLOCK": "Heritage: {0} is now available in the editor.",
    "MITOMA_IMPORT_SPECIMEN": "Import specimen",
    "MITOMA_IMPORT_SPECIMEN_TOOLTIP": "Add a species someone shared with you (.thrivefossil file)",
    "MITOMA_GOAL_POISONED": "The yellow clouds are poisoning you. Swim clear of them.",
    "MITOMA_GOAL_STARVING": "Running low on sugar. Follow the line to food.",
    "MITOMA_GOAL_RESPAWN": "Your cell died. A new one is on its way.",
    "MITOMA_GOAL_GROW": "Eat ammonia and phosphate to fill the ring ({0}%).",
}

# Sentences to cut out of otherwise fine text.
REMOVALS = [
    # MITOMA supports controllers fully (M7); a new player shouldn't be told otherwise.
    "WARNING: controller input is experimental and not fully usable (without a touch pad), also expect bugs\\n",
    " Or, if you share your save with the Thrive developers, the data might be fixable.",
]

PROTECTED = re.compile(r"\[/?thrive:[^\]]*\]|thrive://[^\s\[\]\"\\]*|thriveopedia:[A-Za-z0-9_/]+")


def rebrand(text):
    for cut in REMOVALS:
        text = text.replace(cut, "")

    kept = []

    def stash(match):
        kept.append(match.group(0))
        return "\x00%d\x00" % (len(kept) - 1)

    text = PROTECTED.sub(stash, text)
    text = re.sub(r"\b[Tt]he Thriveopedia\b", lambda m: m.group(0)[:4] + ENCYCLOPEDIA, text)
    text = text.replace("Thriveopedia", ENCYCLOPEDIA)
    text = re.sub(r"\bThrive Launcher\b", GAME, text)
    text = re.sub(r"\bThrive\b", GAME, text)
    return re.sub("\x00(\\d+)\x00", lambda m: kept[int(m.group(1))], text)


def po_escape(text):
    return text.replace("\\", "\\\\").replace('"', '\\"').replace("\n", "\\n")


def main():
    source = io.open(PO_PATH, encoding="utf-8", newline="").read()
    newline = "\r\n" if "\r\n" in source else "\n"
    entries = source.split(newline + newline)
    changed = 0

    for index, entry in enumerate(entries):
        lines = entry.split(newline)
        key = None
        start = None
        for i, line in enumerate(lines):
            if line.startswith('msgid "'):
                key = line[7:-1]
            elif line.startswith('msgstr "'):
                start = i
                break

        if not key or start is None:
            continue

        if key in OVERRIDES:
            new_lines = lines[:start] + ['msgstr "%s"' % po_escape(OVERRIDES[key])]
        else:
            new_lines = lines[:start] + [
                line if not (line.startswith('"') or line.startswith('msgstr "')) else rebrand_line(line)
                for line in lines[start:]
            ]

        if new_lines != lines:
            changed += 1
            entries[index] = newline.join(new_lines)

    for key, text in NEW_ENTRIES.items():
        entry = 'msgid "%s"%smsgstr "%s"' % (key, newline, po_escape(text))
        found = [i for i, e in enumerate(entries) if e.split(newline)[0] == 'msgid "%s"' % key]
        if found:
            old = entries[found[0]]
            tail = old[len(old.rstrip(newline)):]
            if old.rstrip(newline) != entry:
                entries[found[0]] = entry + tail
                changed += 1
        else:
            trailing = entries[-1].endswith(newline)
            entries[-1] = entries[-1].rstrip(newline)
            entries.append(entry + (newline if trailing else ""))
            changed += 1

    io.open(PO_PATH, "w", encoding="utf-8", newline="").write((newline + newline).join(entries))
    print("entries changed: %d" % changed)

    left = []
    for entry in entries:
        body = entry[entry.find("msgstr"):] if "msgstr" in entry and 'msgid ""' not in entry.split(newline)[-2:] else ""
        if re.search(r"\bThrive", PROTECTED.sub("", body)):
            left.append(entry.split(newline)[0][:80])
    print("entries still naming Thrive (expected: credits to the original game): %d" % len(left))
    return 0


def rebrand_line(line):
    prefix = 'msgstr "' if line.startswith('msgstr "') else '"'
    return prefix + rebrand(line[len(prefix):-1]) + '"'


if __name__ == "__main__":
    sys.exit(main())
