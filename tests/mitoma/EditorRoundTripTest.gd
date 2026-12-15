# Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Catches errors from MITOMA's HUD code while the stage is out of the scene
# tree (editor open). Default: press the editor button and sit in the editor.
# "-- detach": take the stage out of the tree and put it back, as the editor
# round trip does, and check the goal line returns.
#   godot --path . res://tests/mitoma/EditorRoundTripTest.tscn [-- detach] > log
# Prints PASS/FAIL lines; also grep the log for "ERROR".
extends Node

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

	var hud := tree.root.find_child("MicrobeHUD", true, false)
	hud.call("ShowReproductionDialog")
	await _wait(1.0)
	var line := tree.root.find_child("MitomaGoalLine", true, false) as Control
	_check(line != null and line.visible, "goal line up before the editor")

	if not OS.get_cmdline_user_args().has("detach"):
		await _enter_editor(tree, hud, line)
		return

	# 1) What the editor does to the stage: take it out of the tree, later put it back
	var stage := hud.get_parent()
	var holder := stage.get_parent()
	print("ROUNDTRIP detaching stage")
	holder.remove_child(stage)
	await _wait(3.0)
	_check(not line.is_inside_tree(), "stage HUD out of the tree")
	holder.add_child(stage)
	await _wait(2.0)
	print("ROUNDTRIP stage reattached")
	_check(line.is_inside_tree() and line.visible, "goal line back after reattach (%s)" % (line.find_children("*", "Label", true, false)[0] as Label).text)
	_check(line.get_global_rect().position.y < 60, "goal line still at the top")

	print("ROUNDTRIP RESULT %d passed, %d failed" % [passed, failed])
	tree.quit()


# 2) The real thing: press the editor button and sit in the editor
func _enter_editor(tree: SceneTree, hud: Node, line: Control) -> void:
	print("ROUNDTRIP entering editor")
	hud.call("EditorButtonPressed")
	await _wait(20.0)
	_check(_find_editor(tree.root) != null, "editor open")
	_check(not line.is_inside_tree(), "stage HUD out of the tree while editing")
	print("ROUNDTRIP RESULT %d passed, %d failed" % [passed, failed])
	tree.quit()


func _find_editor(n: Node) -> Node:
	var s = n.get_script()
	if s != null and (s as Script).resource_path.ends_with("/MicrobeEditor.cs"):
		return n
	for c in n.get_children():
		var f := _find_editor(c)
		if f != null:
			return f
	return null


func _press(button: JoyButton) -> void:
	for pressed in [true, false]:
		var b := InputEventJoypadButton.new()
		b.device = 0
		b.button_index = button
		b.pressed = pressed
		Input.parse_input_event(b)
		await _wait(0.12)


func _check(ok: bool, what: String) -> void:
	if ok:
		passed += 1
		print("PASS ", what)
	else:
		failed += 1
		print("FAIL ", what)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout
