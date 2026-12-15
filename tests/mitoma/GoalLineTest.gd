# Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Checks MITOMA's always-on goal line: it shows a goal at the top centre,
# steps aside while a next-step tutorial box is up, and switches to "ready to
# evolve" with the reproduce key when the editor button lights.
#   godot --path . res://tests/mitoma/GoalLineTest.tscn
# Prints PASS/FAIL lines and saves tests/tools/shots/m7b_goal_*.png.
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
	await _press(JOY_BUTTON_A)
	await _wait(1.0)

	var gui := tree.root.find_child("TutorialGUI", true, false)
	var line := tree.root.find_child("MitomaGoalLine", true, false) as Control
	_check(line != null, "goal line added to the HUD")
	if line == null or gui == null:
		_finish()
		return
	var text := line.find_children("*", "Label", true, false)[0] as Label

	# Park any real next-step box so the line is free to show
	var goal := _make_box(gui, "GlucoseTutorial")
	await _wait(0.5)
	_check(line.visible, "line shown when no next-step box is up")
	_check(text.text.contains("%") or text.text.contains("energy"), "line says what to do (%s)" % text.text)
	var r := line.get_global_rect()
	var screen := line.get_viewport_rect().size
	_check(r.position.y < 60 and absf(r.get_center().x - screen.x / 2) < 4, "line at top centre (%s)" % r)
	for other in ["MouseHoverPanel", "CompoundPanels", "HUDMessages"]:
		var c := tree.root.find_child(other, true, false) as Control
		if c != null and c.is_visible_in_tree() and other != "HUDMessages":
			_check(not r.intersects(c.get_global_rect()), "line clear of %s" % other)
	await _shot("m7b_goal_grow")

	goal.show()
	await _wait_drawn(goal)
	_check(not line.visible, "line hidden while the next-step box is up")
	goal.hide()
	await _wait(0.3)
	_check(line.visible, "line back when the box closes")

	var hud := tree.root.find_child("MicrobeHUD", true, false)
	hud.call("ShowReproductionDialog")
	await _wait(0.5)
	_check(text.text.begins_with("Ready to"), "line says ready to evolve (%s)" % text.text)
	var key := line.find_children("GoalKey", "", true, false)
	_check(key.size() == 1 and (key[0] as Control).visible, "reproduce key shown")
	_check(line.get_global_rect().position.y < 60, "line still at the top")
	await _shot("m7b_goal_evolve")

	# Brennan's playtest screen: editor ready, a member died, At Cursor tall.
	# Nothing may overlap anything else.
	var died := _make_box(gui, "MemberDiedTutorial")
	var hover := tree.root.find_child("MouseHoverPanel", true, false) as Control
	for tall in [0.0, 300.0, 520.0]:
		hover.custom_minimum_size.y = tall
		died.show()
		await _wait_drawn(died)
		await _wait(0.3)
		var rects := {"goal line": line.get_global_rect(), "member-died box": died.get_global_rect(),
			"At Cursor": hover.get_global_rect()}
		# Every other HUD piece the player reads
		for n in ["CompoundPanels", "EnvironmentPanel", "HUDBottomBar", "HotBar"]:
			var c := tree.root.find_child(n, true, false) as Control
			if c != null and c.is_visible_in_tree():
				rects[n] = c.get_global_rect()
		var br := tree.root.find_child("BottomRight", true, false)
		for c in br.get_children():
			if c is Control and (c as Control).is_visible_in_tree():
				rects["bottom-right " + c.name] = (c as Control).get_global_rect()
		var strip := tree.root.find_child("HUDMessages", true, false)
		for m in strip.get_children():
			if m is Label and (m as Label).visible and (m as Label).text != "":
				var l := m as Label
				var mr := l.get_global_rect()
				var f: Font = l.label_settings.font if l.label_settings and l.label_settings.font else l.get_theme_font("font")
				var fs: int = l.label_settings.font_size if l.label_settings else l.get_theme_font_size("font_size")
				var w := minf(f.get_string_size(l.text, HORIZONTAL_ALIGNMENT_LEFT, -1, fs).x, mr.size.x)
				rects["message " + m.name] = Rect2(mr.get_center().x - w / 2, mr.position.y, w, mr.size.y)
		var box_rect: Rect2 = rects["member-died box"]
		_check(Rect2(Vector2.ZERO, screen).encloses(box_rect), "At Cursor %d px tall: box fully on screen (%s)" % [tall, box_rect])
		for other in rects.keys():
			if other != "member-died box":
				_check(not box_rect.intersects(rects[other]), "At Cursor %d px tall: box clear of %s" % [tall, other])
		_check(not rects["goal line"].intersects(rects["At Cursor"]), "goal line clear of At Cursor")
		_check(_drawn(died), "member-died box drawn (At Cursor %d px)" % tall)
		_check(line.visible, "goal line still shown (At Cursor %d px)" % tall)
		var key_shown := line.find_children("GoalKey", "", true, false)[0] as Control
		_check(key_shown.is_visible_in_tree(), "button icon visible (At Cursor %d px)" % tall)
		await _shot("m7b_goal_died_%d" % tall)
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
	print("GOAL RESULT %d passed, %d failed" % [passed, failed])
	get_tree().quit()
