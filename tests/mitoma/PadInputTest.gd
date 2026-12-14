# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# M7 sandbox: checks the controller map and the editor pad cursor with fake
# controller input (no real pad needed). Runs windowed because the pad cursor
# moves the real mouse pointer - don't touch the mouse while it runs.
#   godot --path . res://tests/mitoma/PadInputTest.tscn [-- multicellular]
# With "multicellular" it opens that editor instead and only checks the map
# and that the stick drives the pointer there.
# Prints "PAD TEST: N checks, M failed", saves tests/tools/shots/m7_*.png and
# quits with code 1 on failure.
extends Node

const SHOTS := "res://tests/tools/shots"
const EDITOR_STARTER := "res://src/stage_starters/MicrobeEditorStarter.tscn"
const MULTICELL_STARTER := "res://src/stage_starters/MulticellularEditorStarter.tscn"

# Same map as tools/mitoma/apply_pad_bindings.py: action -> [button] or [axis, sign]
const MAP := {
	"g_toggle_engulf": [JOY_AXIS_TRIGGER_LEFT, 1.0],
	"g_sprint": [JOY_BUTTON_LEFT_STICK],
	"g_secrete_slime": [JOY_BUTTON_X],
	"g_eject_engulfed": [JOY_BUTTON_LEFT_SHOULDER],
	"g_reproduce": [JOY_BUTTON_Y],
	"g_toggle_binding": [JOY_BUTTON_RIGHT_STICK],
	"g_zoom_in": [JOY_BUTTON_DPAD_UP],
	"g_zoom_out": [JOY_BUTTON_DPAD_DOWN],
	"g_toggle_mucocyst": [JOY_BUTTON_DPAD_LEFT],
	"g_fire_siderophore": [JOY_BUTTON_DPAD_RIGHT],
	"ui_cancel": [JOY_BUTTON_START],
	"g_pause": [JOY_BUTTON_BACK],
	"e_pan_left": [JOY_AXIS_RIGHT_X, -1.0],
	"e_pan_right": [JOY_AXIS_RIGHT_X, 1.0],
	"e_pan_up": [JOY_AXIS_RIGHT_Y, -1.0],
	"e_pan_down": [JOY_AXIS_RIGHT_Y, 1.0],
	"e_delete": [JOY_BUTTON_Y],
	"e_undo": [JOY_BUTTON_DPAD_LEFT],
	"e_redo": [JOY_BUTTON_DPAD_RIGHT],
	"e_reset_camera": [JOY_BUTTON_RIGHT_STICK],
}

var checks := 0
var failed := 0
var cursor: Node


func _ready() -> void:
	_run.call_deferred()


func _check(ok: bool, what: String) -> void:
	checks += 1
	if not ok:
		failed += 1
	print("PAD TEST ", "ok   " if ok else "FAIL ", what)


func _run() -> void:

	var tree := get_tree()
	cursor = tree.root.get_node_or_null("PadCursor")
	_check(cursor != null, "PadCursor autoload exists")
	if cursor == null:
		_finish()
		return

	# Step out of the current-scene slot so the editor can take it
	get_parent().remove_child(self)
	tree.root.add_child(self)
	tree.current_scene = null
	var multicell := OS.get_cmdline_user_args().has("multicellular")
	var starter: Node = (load(MULTICELL_STARTER if multicell else EDITOR_STARTER) as PackedScene).instantiate()
	tree.root.add_child(starter)
	tree.current_scene = starter

	var editor := await _wait_for_editor()
	_check(editor != null, "editor loaded: %s" % (editor.name if editor != null else "none"))
	if editor == null:
		_finish()
		return
	await _wait(3.0)
	# Checked here, after saved controls have been applied on top of project.godot
	_check_map()

	# 1. Stick moves the pointer and wakes the cursor
	var start := get_viewport().get_mouse_position()
	await _hold_stick(Vector2(1, 0), 0.5)
	var moved := get_viewport().get_mouse_position()
	_check(moved.x > start.x + 20, "left stick moves the pointer (%s -> %s)" % [start, moved])
	_check(cursor.get("Awake") == true, "cursor is awake after stick input")
	if multicell:
		await _shot("m7_multicellular")
		_finish()
		return

	# 2. Drive to the cell editor tab and press A
	var tab := tree.root.find_child("CellEditorButton", true, false) as Control
	_check(tab != null, "cell editor tab button found")
	if tab != null:
		await _drive_to(tab.get_global_rect().get_center())
		await _press(JOY_BUTTON_A)
		await _wait(2.0)
	await _shot("m7_cell_editor")

	# 3. Pick cytoplasm from the parts list with the cursor
	var part := _find_visible(tree.root, "cytoplasm")
	_check(part != null, "cytoplasm part button found")
	if part != null:
		await _drive_to(part.get_global_rect().get_center())
		await _press(JOY_BUTTON_A)
		await _wait(0.5)

	# 4. Place it next to the starting cell: try spots around the screen center
	var undo := tree.root.find_child("UndoButton", true, false) as BaseButton
	_check(undo != null, "undo button found")
	var placed := false
	if undo != null:
		var undo_before := undo.disabled
		var center := get_viewport().get_visible_rect().get_center()
		for offset in [Vector2(70, 0), Vector2(-70, 0), Vector2(0, 70), Vector2(0, -70), Vector2(110, 40)]:
			await _drive_to(center + offset)
			await _press(JOY_BUTTON_A)
			await _wait(0.5)
			if not undo.disabled and undo_before:
				placed = true
				break
		_check(placed, "A places a part on the hex grid (undo became available)")
		await _shot("m7_placed")

		# 5. D-pad left undoes it
		if placed:
			await _press(JOY_BUTTON_DPAD_LEFT)
			await _wait(0.5)
			_check(undo.disabled, "D-pad left undoes the placement")
			_check(cursor.get("Awake") == false, "D-pad puts the cursor to sleep")

	_finish()


func _check_map() -> void:
	for action in MAP:
		var spec: Array = MAP[action]
		var event: InputEvent
		if spec.size() == 1:
			var b := InputEventJoypadButton.new()
			b.button_index = spec[0]
			b.pressed = true
			event = b
		else:
			var m := InputEventJoypadMotion.new()
			m.axis = spec[0]
			m.axis_value = spec[1]
			event = m
		_check(InputMap.has_action(action) and InputMap.event_is_action(event, action), "map %s" % action)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds).timeout


func _wait_for_editor() -> Node:
	for i in 60:
		var scene := get_tree().current_scene
		if scene != null and scene.name.contains("Editor") and not scene.name.contains("Starter"):
			return scene
		await _wait(0.5)
	return null


func _set_stick(dir: Vector2) -> void:
	for axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]:
		var m := InputEventJoypadMotion.new()
		m.device = 0
		m.axis = axis
		m.axis_value = dir.x if axis == JOY_AXIS_LEFT_X else dir.y
		Input.parse_input_event(m)


func _hold_stick(dir: Vector2, seconds: float) -> void:
	_set_stick(dir)
	await _wait(seconds)
	_set_stick(Vector2.ZERO)
	await get_tree().process_frame


# Closed loop: steer the stick toward a screen point like a player would
func _drive_to(target: Vector2) -> void:
	for i in 400:
		var delta := target - get_viewport().get_mouse_position()
		if delta.length() < 4.0:
			break
		_set_stick(delta.normalized() * clamp(delta.length() / 150.0, 0.35, 1.0))
		await get_tree().process_frame
	_set_stick(Vector2.ZERO)
	await get_tree().process_frame


func _press(button: JoyButton) -> void:
	for pressed in [true, false]:
		var b := InputEventJoypadButton.new()
		b.device = 0
		b.button_index = button
		b.pressed = pressed
		Input.parse_input_event(b)
		await _wait(0.1)


func _find_visible(node: Node, needle: String) -> Control:
	for child in node.find_children("*" + needle + "*", "Control", true, false):
		if (child as Control).is_visible_in_tree():
			return child
	return null


func _shot(shot_name: String) -> void:
	await RenderingServer.frame_post_draw
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS))
	get_viewport().get_texture().get_image().save_png(SHOTS + "/" + shot_name + ".png")


func _finish() -> void:
	print("PAD TEST: %d checks, %d failed" % [checks, failed])
	get_tree().quit(1 if failed > 0 else 0)
