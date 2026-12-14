# Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Checks MITOMA's tutorial slot: right-edge tutorial boxes move to the top
# left, only the newest open box is drawn, and the older one comes back when
# the newer one closes. Also checks the HUD look tweaks are applied.
#   godot --path . res://tests/mitoma/TutorialSlotTest.tscn
# Prints PASS/FAIL lines and saves tests/tools/shots/m7b_slot_*.png.
extends Node

const SHOTS := "res://tests/tools/shots"
const STAGE := "res://src/stage_starters/MicrobeStageStarter.tscn"

var passed := 0
var failed := 0


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var tree := get_tree()
	get_parent().remove_child(self)
	tree.root.add_child(self)
	var starter: Node = (load(STAGE) as PackedScene).instantiate()
	tree.root.add_child(starter)
	tree.current_scene = starter
	await _wait(12.0)
	# The welcome box pauses the game; A on "Begin Evolving" closes it
	await _press(JOY_BUTTON_A)
	await _wait(1.0)

	var gui := tree.root.find_child("TutorialGUI", true, false)
	_check(gui != null, "tutorial GUI found")
	if gui == null:
		_finish()
		return

	# Thrive drives its own boxes from tutorial state every frame, so park the
	# real ones under another name and add test boxes with the real names, in
	# the spot Thrive uses (middle of the right edge)
	var goal := _make_box(gui, "GlucoseTutorial")
	var info := _make_box(gui, "MemberDiedTutorial")
	var button := _make_box(gui, "EditorButtonTutorial")
	await _wait(0.5)

	_check(goal.get_global_rect().position.x < 100 and goal.get_global_rect().position.y < 100,
		"goal box moved to top left (%s)" % goal.get_global_rect().position)

	goal.show()
	await _wait_drawn(goal)
	info.show()
	await _wait_drawn(info)
	_check(_drawn(goal), "goal box still drawn when an info box opens")
	_check(_drawn(info), "info box drawn in its own lane")
	_check(info.get_global_rect().position.x > 900, "info box on the right (%s)" % info.get_global_rect().position)
	_check(not goal.get_global_rect().intersects(info.get_global_rect()), "goal and info boxes don't overlap")
	await _shot("m7b_slot_goal_and_info")

	button.show()
	await _wait_drawn(button)
	_check(not get_tree().paused, "game running (not paused) during the check")
	_check(_drawn(button), "editor-button box drawn over the info lane")
	_check(button.get_global_rect().position.x > 900, "editor-button box next to its button (%s)" % button.get_global_rect().position)
	_check(not _drawn(info), "info box tucked away behind the editor-button box")
	_check(info.visible, "tucked box still Visible to Thrive")
	_check(_drawn(goal), "goal box unaffected")
	await _shot("m7b_slot_editor_button")

	# Opening the environment panel (left side) must push the goal box clear
	var env := tree.root.find_child("EnvironmentPanel", true, false) as Control
	var env_was := env.visible
	env.show()
	await _wait(0.5)
	_check(not goal.get_global_rect().intersects(env.get_global_rect()),
		"goal box clear of the open environment panel (goal %s, env %s)" % [goal.get_global_rect(), env.get_global_rect()])
	_check(not goal.get_global_rect().intersects(button.get_global_rect()), "goal box clear of the info lane box")
	await _shot("m7b_slot_env_open")
	env.visible = env_was

	button.hide()
	await _wait(0.5)
	_check(_drawn(info), "info box back after editor-button box closes")
	goal.hide()
	info.hide()

	# Look tweaks
	var hover := tree.root.find_child("MouseHoverPanel", true, false)
	var nothing_label := hover.get_node_or_null("MarginContainer/VBoxContainer/NothingHere/NothingHereLabel") as Control
	_check(nothing_label != null and not nothing_label.visible, "'Nothing here' label hidden")
	var banner := tree.root.find_child("PatchNameOverlay", true, false) as Control
	_check(banner != null and banner.anchor_top < 0.2, "patch banner moved up")
	_finish()


func _make_box(gui: Node, box_name: String) -> Control:
	var real := gui.get_node_or_null(box_name)
	if real != null:
		real.name = box_name + "Real"
	var box := (load("res://src/gui_common/dialogs/TutorialDialog.tscn") as PackedScene).instantiate() as Control
	box.visible = false
	box.anchor_left = 1.0
	box.anchor_right = 1.0
	box.anchor_top = 0.5
	box.anchor_bottom = 0.5
	box.offset_left = -260.0
	box.offset_right = 0.0
	box.offset_top = -150.0
	box.offset_bottom = 90.0
	box.set("Description", "test " + box_name)
	box.name = box_name
	gui.add_child(box)
	return box


func _press(button: JoyButton) -> void:
	for pressed in [true, false]:
		var b := InputEventJoypadButton.new()
		b.device = 0
		b.button_index = button
		b.pressed = pressed
		Input.parse_input_event(b)
		await _wait(0.12)


# Boxes scale in over ~0.3 s after a short delay; frame hitches stretch that
func _wait_drawn(c: Control) -> void:
	var waited := 0.0
	while waited < 5.0 and not (c.scale.x > 0.99):
		await _wait(0.1)
		waited += 0.1
	await _wait(0.2)


func _drawn(c: Control) -> bool:
	return c.is_visible_in_tree() and c.modulate.a > 0.5 and c.scale.x > 0.5


func _check(ok: bool, what: String) -> void:
	if ok:
		passed += 1
		print("PASS ", what)
	else:
		failed += 1
		print("FAIL ", what)


func _shot(name: String) -> void:
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [SHOTS, name])


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout


func _finish() -> void:
	print("SLOT RESULT %d passed, %d failed" % [passed, failed])
	get_tree().quit()
