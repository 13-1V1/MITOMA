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

	var gui := tree.root.find_child("TutorialGUI", true, false)
	_check(gui != null, "tutorial GUI found")
	if gui == null:
		_finish()
		return

	# Thrive drives its own boxes from tutorial state every frame, so add two
	# test boxes where Thrive parks its tutorials (middle of the right edge)
	var older := _make_box(gui, "older box")
	var newer := _make_box(gui, "newer box")
	await _wait(0.5)

	_check(older.get_global_rect().position.x < 100 and older.get_global_rect().position.y < 100,
		"box moved to top left (%s)" % older.get_global_rect().position)

	older.show()
	await _wait(1.5)
	_check(_drawn(older), "first box drawn when alone")

	newer.show()
	await _wait(1.5)
	_check(_drawn(newer), "newer box drawn")
	_check(not _drawn(older), "older box tucked away while newer is open")
	_check(older.visible, "older box still Visible to Thrive")
	await _shot("m7b_slot_two_open")

	newer.hide()
	await _wait(0.5)
	_check(_drawn(older), "older box back after newer closes")
	await _shot("m7b_slot_back")
	older.hide()

	# Look tweaks
	var hover := tree.root.find_child("MouseHoverPanel", true, false)
	var nothing_label := hover.get_node_or_null("MarginContainer/VBoxContainer/NothingHere/NothingHereLabel") as Control
	_check(nothing_label != null and not nothing_label.visible, "'Nothing here' label hidden")
	var banner := tree.root.find_child("PatchNameOverlay", true, false) as Control
	_check(banner != null and banner.anchor_top < 0.2, "patch banner moved up")
	_finish()


func _make_box(gui: Node, text: String) -> Control:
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
	box.set("Description", text)
	gui.add_child(box)
	return box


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
