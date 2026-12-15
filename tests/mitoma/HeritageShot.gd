# Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Run with MITOMA_TEST_HERITAGE=1: the game fakes a hunter history and shows the
# Lineage Record over the microbe stage; this saves a screenshot of it.
extends Node

const STAGE := "res://src/stage_starters/MicrobeStageStarter.tscn"


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var tree := get_tree()
	get_parent().remove_child(self)
	tree.root.add_child(self)
	var starter: Node = (load(STAGE) as PackedScene).instantiate()
	tree.root.add_child(starter)
	tree.current_scene = starter
	await tree.create_timer(12.0, true, false, true).timeout
	# A closes the welcome box
	for pressed in [true, false]:
		var b := InputEventJoypadButton.new()
		b.button_index = JOY_BUTTON_A
		b.pressed = pressed
		Input.parse_input_event(b)
		await tree.create_timer(0.15, true, false, true).timeout
	# The game fakes the stage change ~10 s in; the record waits 2.5 s of no tutorial boxes
	await tree.create_timer(16.0, true, false, true).timeout
	var image := get_viewport().get_texture().get_image()
	image.save_png("res://tests/tools/shots/p2_heritage.png")
	print("HERITAGE shot saved")
	tree.quit()
