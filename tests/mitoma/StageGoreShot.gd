# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Real-build check for M4: opens the microbe stage, drops MITOMA's death
# burst next to the player (with the stage's own lighting, camera and
# MITOMA filter), and screenshots it as it blooms.
#   python tests/tools/shot_settings.py on
#   godot --path . res://tests/mitoma/StageGoreShot.tscn
#   python tests/tools/shot_settings.py off
# Saves tests/tools/shots/m4_stage_gore_<n>.png and quits.
extends Node

const STAGE := "res://src/stage_starters/MicrobeStageStarter.tscn"
const BURST := "res://src/mitoma/gore/CellBurstGore.tscn"
const SHOTS := "res://tests/tools/shots"
const RADIUS := 4.0
const MOMENTS := [0.4, 1.2, 2.5]


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	# Step out of the current-scene slot so the stage can take it (as
	# ScreenshotRunner does).
	var tree := get_tree()
	get_parent().remove_child(self)
	tree.root.add_child(self)
	tree.current_scene = null
	var starter := (load(STAGE) as PackedScene).instantiate()
	tree.root.add_child(starter)
	tree.current_scene = starter

	await tree.create_timer(15.0).timeout

	var world := tree.root.find_child("DynamicallySpawned", true, false)
	var camera := tree.root.get_viewport().get_camera_3d()
	if world == null or camera == null:
		print("STAGE GORE: stage world or camera not found")
		tree.quit()
		return

	# Same steps as Thrive's CellBurstEffectSystem, a little beside the player.
	var burst: GPUParticles3D = load(BURST).instantiate()
	world.add_child(burst)
	burst.global_position = Vector3(camera.global_position.x + 6.0, 0, camera.global_position.z)
	var material := burst.process_material as ParticleProcessMaterial
	material.emission_sphere_radius = RADIUS / 2.0
	material.linear_accel_max = RADIUS * 0.5
	material.linear_accel_min = RADIUS * 0.25
	burst.one_shot = true

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS))
	var elapsed := 0.0
	for i in MOMENTS.size():
		await tree.create_timer(MOMENTS[i] - elapsed).timeout
		elapsed = MOMENTS[i]
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/m4_stage_gore_%d.png" % [SHOTS, i])
		print("STAGE GORE SHOT ", i)
	tree.quit()
