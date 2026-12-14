# Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Plays the opening minutes of the microbe stage like a new player on a
# controller (dismiss the welcome, then swim around, leaving other boxes
# open) and records which tutorial boxes and HUD panels are on screen and
# which overlap. A screenshot is saved whenever that set changes.
#   godot --path . res://tests/mitoma/OnboardingCapture.tscn [-- <seconds>]
# Writes tests/tools/shots/m7b_<n>.png and prints "ONBOARD" log lines,
# ending with a summary of every overlap seen.
extends Node

const SHOTS := "res://tests/tools/shots"
const STAGE := "res://src/stage_starters/MicrobeStageStarter.tscn"
const SAMPLE_SECONDS := 2.0
# Overlaps smaller than this share of the screen are ignored (borders touching)
const MIN_OVERLAP_SHARE := 0.003

# HUD panels to watch, found by node name under MicrobeHUD
const HUD_PANELS := ["MouseHoverPanel", "EnvironmentPanel", "CompoundPanels", "HUDBottomBar",
	"BottomRight", "HUDMessages", "ProcessPanel", "HintText", "HotBar", "PausePrompt",
	"HeatAccumulationBar", "RadialPopup"]

var duration := 240.0
var shot_index := 0
var last_signature := ""
var overlaps_seen := {}
var boxes_seen := {}


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		duration = float(args[0])
	_run.call_deferred()


func _run() -> void:
	var tree := get_tree()
	get_parent().remove_child(self)
	tree.root.add_child(self)
	tree.current_scene = null
	var starter: Node = (load(STAGE) as PackedScene).instantiate()
	tree.root.add_child(starter)
	tree.current_scene = starter
	await _wait(12.0)

	print("ONBOARD screen ", get_viewport().get_visible_rect().size)
	await _sample(0.0)

	# Welcome box: "Begin Evolving" has focus, A dismisses it
	await _press(JOY_BUTTON_A)
	await _wait(1.0)

	var elapsed := 0.0
	while elapsed < duration:
		# Wander: slow turning arcs with pauses, like someone looking for food
		var phase := elapsed * 0.35
		var stick := Vector2(cos(phase), sin(phase * 0.7)) * (0.9 if fmod(elapsed, 20.0) < 15.0 else 0.0)
		_set_stick(stick)
		await _wait(SAMPLE_SECONDS)
		elapsed += SAMPLE_SECONDS
		await _sample(elapsed)

	_set_stick(Vector2.ZERO)
	_summary()
	tree.quit()


func _sample(t: float) -> void:
	var rects := _visible_rects()
	var names := rects.keys()
	names.sort()
	for n in names:
		boxes_seen[n] = boxes_seen.get(n, 0) + 1

	var screen_area := get_viewport().get_visible_rect().get_area()
	var overlaps: Array[String] = []
	for i in names.size():
		for j in range(i + 1, names.size()):
			var a: Rect2 = rects[names[i]]
			var b: Rect2 = rects[names[j]]
			var cut := a.intersection(b)
			if cut.get_area() / screen_area >= MIN_OVERLAP_SHARE:
				var key := "%s x %s" % [names[i], names[j]]
				overlaps.append(key)
				overlaps_seen[key] = overlaps_seen.get(key, 0) + 1

	var signature := ",".join(names) + "|" + ",".join(overlaps)
	if signature == last_signature:
		return
	last_signature = signature

	shot_index += 1
	print("ONBOARD t=%3ds shot %d" % [int(t), shot_index])
	print("ONBOARD   showing: ", ", ".join(names))
	if not overlaps.is_empty():
		print("ONBOARD   OVERLAP: ", "; ".join(overlaps))
	await RenderingServer.frame_post_draw
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS))
	get_viewport().get_texture().get_image().save_png("%s/m7b_%02d.png" % [SHOTS, shot_index])


func _visible_rects() -> Dictionary:
	var result := {}
	var root := get_tree().root

	var tutorial := root.find_child("TutorialGUI", true, false)
	if tutorial != null:
		for child in tutorial.get_children():
			if child is Control and _drawn(child as Control):
				var rect := _content_rect(child as Control)
				if rect.get_area() > 1.0:
					result["tut:" + String(child.name)] = rect

	var hud := root.find_child("MicrobeHUD", true, false)
	if hud != null:
		for panel_name in HUD_PANELS:
			var panel := hud.find_child(panel_name, true, false) as Control
			if panel != null and _drawn(panel):
				# Empty labels draw nothing
				if panel is Label and (panel as Label).text.strip_edges().is_empty():
					continue
				var rect := _content_rect(panel)
				if rect.get_area() > 1.0:
					result["hud:" + panel_name] = rect

	# The outer node is always visible; only its inner window counts
	var mode_holder := root.find_child("MovementModeSelectionPopup", true, false)
	var mode_popup := mode_holder.get_node_or_null("Popup") as Control if mode_holder != null else null
	if mode_popup != null and mode_popup.is_visible_in_tree():
		result["popup:MovementMode"] = _content_rect(mode_popup)

	return result


# Visible and actually drawn: MITOMA's TutorialSlot tucks older boxes away
# with zero scale and alpha while leaving them Visible
func _drawn(control: Control) -> bool:
	if not control.is_visible_in_tree():
		return false
	if control.modulate.a < 0.05 or control.scale.x < 0.05:
		return false
	return true


# Full-screen holder controls report the whole screen; use the union of their
# visible children instead so only drawn boxes count
func _content_rect(control: Control) -> Rect2:
	var rect := control.get_global_rect()
	var screen := get_viewport().get_visible_rect()
	if rect.get_area() < screen.get_area() * 0.8:
		return rect
	var union := Rect2()
	var first := true
	for child in control.get_children():
		if child is Control and _drawn(child as Control):
			var r := _content_rect(child as Control)
			if r.get_area() <= 1.0:
				continue
			union = r if first else union.merge(r)
			first = false
	return union


func _summary() -> void:
	print("ONBOARD ===== summary over %d s =====" % int(duration))
	var keys := boxes_seen.keys()
	keys.sort()
	for k in keys:
		print("ONBOARD   seen %-40s %3d samples" % [k, boxes_seen[k]])
	var o := overlaps_seen.keys()
	o.sort_custom(func(a, b): return overlaps_seen[a] > overlaps_seen[b])
	for k in o:
		print("ONBOARD   overlap %-60s %3d samples" % [k, overlaps_seen[k]])
	print("ONBOARD done: %d shots" % shot_index)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _set_stick(dir: Vector2) -> void:
	for axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]:
		var m := InputEventJoypadMotion.new()
		m.device = 0
		m.axis = axis
		m.axis_value = dir.x if axis == JOY_AXIS_LEFT_X else dir.y
		Input.parse_input_event(m)


func _press(button: JoyButton) -> void:
	for pressed in [true, false]:
		var b := InputEventJoypadButton.new()
		b.device = 0
		b.button_index = button
		b.pressed = pressed
		Input.parse_input_event(b)
		await _wait(0.12)
