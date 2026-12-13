# Created by: Brennan Meyer with use of Claude Code 12/12/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Opens one scene, waits, saves a screenshot to tests/tools/shots/ and quits.
# Launch with:
#   godot --path . res://tests/tools/ScreenshotRunner.tscn -- <scene> <seconds> <name> [node_to_hide] [button_to_press]
# Pass "-" as node_to_hide to skip it. button_to_press is a node name (e.g. an
# editor tab button); it is pressed after <seconds>, then the shot waits 4 s more.
extends Node

const SHOTS_DIR := "res://tests/tools/shots"

var target: Node
var wait := 6.0
var shot_name := "shot"


func _ready() -> void:
	_start.call_deferred()


func _start() -> void:
	var args := OS.get_cmdline_user_args()
	var scene_path := args[0] if args.size() > 0 else "res://src/general/MainMenu.tscn"
	if args.size() > 1:
		wait = float(args[1])
	if args.size() > 2:
		shot_name = args[2]

	# Move out of the "current scene" slot so the target can take it.
	var tree := get_tree()
	get_parent().remove_child(self)
	tree.root.add_child(self)
	tree.current_scene = null

	target = (load(scene_path) as PackedScene).instantiate()
	tree.root.add_child(target)
	tree.current_scene = target

	await tree.create_timer(wait).timeout

	if args.size() > 4:
		var button := tree.root.find_child(args[4], true, false) as BaseButton
		if button != null:
			button.emit_signal("pressed")
			await tree.create_timer(4.0).timeout
		else:
			print("SCREENSHOT: button not found to press: ", args[4])

	await RenderingServer.frame_post_draw

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS_DIR))
	_save(shot_name)

	# Optional 4th arg: a node name to hide for a second, "without" shot of
	# the same moment (before/after comparisons).
	if args.size() > 3 and args[3] != "-":
		var node := tree.root.find_child(args[3], true, false)
		if node is CanvasItem:
			(node as CanvasItem).visible = false
			await RenderingServer.frame_post_draw
			await RenderingServer.frame_post_draw
			_save(shot_name + "_without")
		else:
			print("SCREENSHOT: node not found to hide: ", args[3])
	tree.quit()


func _save(name: String) -> void:
	var path := "%s/%s.png" % [SHOTS_DIR, name]
	get_viewport().get_texture().get_image().save_png(path)
	print("SCREENSHOT SAVED: ", path)
