# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# M7 menu sweep: drives the menus with fake controller presses only (D-pad,
# A, B, Start) and checks every screen gets a focused control, so a pad player
# is never stuck. Lists which controls each screen's D-pad walk reaches and
# saves tests/tools/shots/m7_focus_<screen>.png for a visual check.
#   godot --path . res://tests/mitoma/FocusSweepTest.tscn
# Prints "FOCUS SWEEP: N checks, M failed" and quits with 1 on failure.
extends Node

const SHOTS := "res://tests/tools/shots"
const MAIN_MENU := "res://src/general/MainMenu.tscn"
const STAGE := "res://src/stage_starters/MicrobeStageStarter.tscn"

var checks := 0
var failed := 0


func _ready() -> void:
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("FOCUS SWEEP ", "ok   " if ok else "FAIL ", what)


func _run() -> void:
	var tree := get_tree()
	get_parent().remove_child(self)
	tree.root.add_child(self)
	tree.current_scene = null

	await _open(MAIN_MENU, 8.0)
	await _screen("main_menu")

	# Each main menu entry: open it with A, look around with the D-pad, back out with B
	for entry in ["NewGame", "LoadGame", "Options", "Extras", "Credits"]:
		var reached := await _focus_to(entry)
		_check(reached, "main menu: D-pad reaches %s" % entry)
		if not reached:
			continue
		await _press(JOY_BUTTON_A)
		await _wait(2.0)
		await _screen("main_" + entry.to_lower())
		await _press(JOY_BUTTON_B)
		await _wait(2.0)
		await _press(JOY_BUTTON_DPAD_DOWN)
		_check(_focus() != null, "main menu: focus back after leaving %s" % entry)

	# In the microbe stage: Start opens the pause menu, which must be navigable
	await _open(STAGE, 12.0)
	# The welcome tutorial opens first with "Begin Evolving" focused: A dismisses it
	await _screen("stage_tutorial")
	await _press(JOY_BUTTON_A)
	await _wait(1.5)
	await _press(JOY_BUTTON_START)
	await _wait(1.5)
	var pause_menu := tree.root.get_node_or_null("PauseMenu") as CanvasLayer
	_check(pause_menu != null and pause_menu.visible, "stage: Start opens the pause menu")
	await _screen("pause_menu")
	await _press(JOY_BUTTON_START)
	await _wait(1.5)
	_check(pause_menu != null and not pause_menu.visible, "stage: Start closes the pause menu")

	print("FOCUS SWEEP: %d checks, %d failed" % [checks, failed])
	tree.quit(1 if failed > 0 else 0)


func _open(path: String, settle: float) -> void:
	var tree := get_tree()
	if tree.current_scene != null:
		tree.current_scene.queue_free()
		tree.current_scene = null
		await tree.process_frame
	var scene: Node = (load(path) as PackedScene).instantiate()
	tree.root.add_child(scene)
	tree.current_scene = scene
	await _wait(settle)


# Walks the screen with the D-pad, records what it reaches, checks focus exists
func _screen(screen_name: String) -> void:
	await _press(JOY_BUTTON_DPAD_DOWN)
	var start := _focus()
	_check(start != null, "%s: D-pad gives a focused control" % screen_name)
	var seen: Array[String] = []
	for i in 12:
		var f := _focus()
		if f == null:
			break
		if not seen.has(String(f.name)):
			seen.append(String(f.name))
		await _press(JOY_BUTTON_DPAD_DOWN)
	print("FOCUS SWEEP   %s reaches: %s" % [screen_name, ", ".join(seen)])
	await RenderingServer.frame_post_draw
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS))
	get_viewport().get_texture().get_image().save_png("%s/m7_focus_%s.png" % [SHOTS, screen_name])


func _focus_to(target: String) -> bool:
	for direction in [JOY_BUTTON_DPAD_DOWN, JOY_BUTTON_DPAD_UP]:
		for i in 14:
			var f := _focus()
			if f != null and f.name == target:
				return true
			await _press(direction)
	return false


func _focus() -> Control:
	return get_viewport().gui_get_focus_owner()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _press(button: JoyButton) -> void:
	for pressed in [true, false]:
		var b := InputEventJoypadButton.new()
		b.device = 0
		b.button_index = button
		b.pressed = pressed
		Input.parse_input_event(b)
		await _wait(0.12)
