# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Loads every audio file MITOMA replaced and checks Godot reads it as a
# non-empty stream. Headless:
#   godot --headless --path . -s res://tests/mitoma/AudioLoadTest.gd
extends SceneTree

const DIRS := ["res://assets/sounds/", "res://assets/sounds/soundeffects/",
		"res://assets/sounds/soundeffects/gui/"]


func _init() -> void:
	var names := _mitoma_files()
	var bad := 0
	for path in names:
		var stream := load(path) as AudioStream
		if stream == null or stream.get_length() <= 0.0:
			# Thrive's radiation.ogg is a deliberate 0.01 s placeholder.
			if not path.ends_with("radiation.ogg"):
				printerr("FAIL ", path)
				bad += 1
		else:
			print("ok  %6.1fs  %s" % [stream.get_length(), path])
	print("AUDIO LOAD: %d files, %d failed" % [names.size(), bad])
	quit(1 if bad > 0 else 0)


func _mitoma_files() -> Array:
	# Every .ogg in the folders MITOMA writes to.
	var out := []
	for d in DIRS:
		for f in DirAccess.get_files_at(d):
			if f.ends_with(".ogg"):
				out.append(d + f)
	return out
