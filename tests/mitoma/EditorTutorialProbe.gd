# Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Opens an editor as a new player and records which tutorial boxes are on
# screen and whether any two overlap each other or a highlighted button.
# Steps through the editor tabs so per-tab tutorials appear.
#   godot --path . res://tests/mitoma/EditorTutorialProbe.tscn [-- multicellular]
# Prints "EDTUT" lines and saves tests/tools/shots/m7b_ed_<n>.png on changes.
# Run with %APPDATA%/MITOMA/tutorials.json.gz moved aside (restore after).
extends Node

const SHOTS := "res://tests/tools/shots"
const MICROBE := "res://src/stage_starters/MicrobeEditorStarter.tscn"
const MULTI := "res://src/stage_starters/MulticellularEditorStarter.tscn"

var last_signature := ""
var shot_index := 0
var overlaps := {}


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var tree := get_tree()
	var multi := OS.get_cmdline_user_args().has("multicellular")
	get_parent().remove_child(self)
	tree.root.add_child(self)
	if OS.get_cmdline_user_args().has("pad"):
		# Tap an unbound pad button so prompts switch to controller pictures
		for v in [true, false]:
			var m := InputEventJoypadButton.new()
			m.button_index = JOY_BUTTON_MISC1
			m.pressed = v
			Input.parse_input_event(m)
			await get_tree().process_frame
	var starter: Node = (load(MULTI if multi else MICROBE) as PackedScene).instantiate()
	tree.root.add_child(starter)
	tree.current_scene = starter
	await _wait(12.0)

	# Thrive shows the statistics panel partway through the tutorial; show it now
	# so every tutorial box gets checked against it
	for n in tree.root.find_children("*", "Control", true, false):
		var s: Script = n.get_script()
		if s != null and s.resource_path.ends_with("/CellEditorComponent.cs"):
			n.call("ShowStatisticsPanel", false)
	await _wait(1.0)

	for i in 15:
		await _sample("idle %d" % i)
		await _wait(1.0)

	# Visit each editor tab (top tab buttons) and sample there
	var tabs := tree.root.find_children("*Tab*", "Button", true, false)
	for tab in tabs:
		var b := tab as BaseButton
		if b == null or not b.is_visible_in_tree() or b.disabled:
			continue
		b.emit_signal("pressed")
		await _wait(2.0)
		await _sample("tab " + b.name)

	print("EDTUT ===== overlaps =====")
	for k in overlaps.keys():
		print("EDTUT   %s  (%d samples)" % [k, overlaps[k]])
	print("EDTUT done")
	tree.quit()


func _sample(label: String) -> void:
	var boxes := {}
	for d in get_tree().root.find_children("*", "Control", true, false):
		var c := d as Control
		if c == null or not c.is_visible_in_tree():
			continue
		var script: Script = c.get_script()
		if script == null:
			continue
		var path := script.resource_path
		if path.ends_with("OrganismStatisticsPanel.cs"):
			boxes["StatsPanel"] = c.get_global_rect()
			continue
		if not path.ends_with("TutorialDialog.cs"):
			continue
		if c.modulate.a < 0.05 or c.scale.x < 0.05:
			continue
		boxes[c.name] = c.get_global_rect()
	var names := boxes.keys()
	names.sort()
	var lines: Array[String] = []
	for i in names.size():
		for j in range(i + 1, names.size()):
			var a: Rect2 = boxes[names[i]]
			var b: Rect2 = boxes[names[j]]
			if a.intersects(b) and a.intersection(b).get_area() > 400.0:
				var key := "%s x %s" % [names[i], names[j]]
				overlaps[key] = overlaps.get(key, 0) + 1
				lines.append(key)
	var signature := ",".join(names)
	if signature != last_signature:
		last_signature = signature
		shot_index += 1
		print("EDTUT %s shot %d showing: %s" % [label, shot_index, signature])
		if not lines.is_empty():
			print("EDTUT   OVERLAP: " + "; ".join(lines))
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/m7b_ed_%02d.png" % [SHOTS, shot_index])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout
