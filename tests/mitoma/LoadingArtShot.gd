# Created by: Brennan Meyer with use of Claude Code 12/15/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Shows the loading screen for the microbe stage, microbe editor and creature
# stage and saves a screenshot of each to tests/tools/shots/loading_<n>.png.
extends Node

# MainGameState values: MicrobeStage = 1, MicrobeEditor = 2, MacroscopicStage = 4
const STATES := [1, 2, 4]


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var tree := get_tree()
	var loading: Node = tree.root.get_node("ScreenOverlays").find_child("LoadingScreen", true, false)
	await tree.create_timer(2.0, true, false, true).timeout
	for state in STATES:
		loading.call("Show", "Loading", state, "", null)
		await tree.create_timer(1.5, true, false, true).timeout
		var image := get_viewport().get_texture().get_image()
		image.save_png("res://tests/tools/shots/loading_%d.png" % state)
		loading.visible = false
		await tree.create_timer(0.3, true, false, true).timeout
		print("LOADING shot %d: %s" % [state, loading.get("ArtDescription")])
	tree.quit()
