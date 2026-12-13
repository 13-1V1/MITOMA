# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Real-build check for M5: opens the multicellular stage, turns on Thrive's
# own "infinite compounds" + "unlimited growth" cheats (through its cheat
# menu node) so the player's colony grows, then screenshots the joined cells.
#   python tests/tools/shot_settings.py on
#   godot --path . res://tests/mitoma/StageColonyShot.tscn -- [seconds] [name]
#   python tests/tools/shot_settings.py off
extends Node

const STAGE := "res://src/stage_starters/MulticellularStageStarter.tscn"
const SHOTS := "res://tests/tools/shots"


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var args := OS.get_cmdline_user_args()
	var wait := float(args[0]) if args.size() > 0 else 40.0
	var shot_name: String = args[1] if args.size() > 1 else "m5_colony"

	var tree := get_tree()
	get_parent().remove_child(self)
	tree.root.add_child(self)
	tree.current_scene = null
	var starter := (load(STAGE) as PackedScene).instantiate()
	tree.root.add_child(starter)
	tree.current_scene = starter

	await tree.create_timer(8.0).timeout
	var menu := tree.root.find_child("MicrobeCheatMenu", true, false)
	if menu == null:
		print("COLONY: cheat menu not found")
		tree.quit()
		return
	menu.call("SetInfiniteCompounds", true)
	menu.call("SetUnlimitGrowthSpeed", true)
	print("COLONY: cheats on")

	await tree.create_timer(wait).timeout
	await RenderingServer.frame_post_draw
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS))
	get_viewport().get_texture().get_image().save_png("%s/%s.png" % [SHOTS, shot_name])
	print("COLONY SHOT ", shot_name)
	menu.call("SetInfiniteCompounds", false)
	menu.call("SetUnlimitGrowthSpeed", false)
	tree.quit()
