# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Sandbox for M4 death bursts. Top row: Thrive's original burst. Bottom row:
# MITOMA's gore burst. Three cell sizes. Spawned the way Thrive's
# CellBurstEffectSystem does it, then photographed at a few moments.
#   godot --path . res://tests/mitoma/GoreTest.tscn
# Saves tests/tools/shots/m4_gore_<seconds>.png and quits.
extends Node3D

const THRIVE_BURST := "res://src/microbe_stage/particles/CellBurstEffect.tscn"
const GORE_BURST := "res://src/mitoma/gore/CellBurstGore.tscn"
const RADII := [1.5, 3.0, 5.0]
const MOMENTS := [0.3, 1.0, 2.5]
const SHOTS := "res://tests/tools/shots"


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	# Dark water, like the stage, instead of the editor's gray.
	RenderingServer.set_default_clear_color(Color(0.02, 0.04, 0.04))
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS))
	for i in RADII.size():
		var x: float = (i - 1) * 16.0
		_spawn(THRIVE_BURST, Vector3(x, 0, -9), RADII[i])
		_spawn(GORE_BURST, Vector3(x, 0, 9), RADII[i])

	var elapsed := 0.0
	for moment in MOMENTS:
		await get_tree().create_timer(moment - elapsed).timeout
		elapsed = moment
		await RenderingServer.frame_post_draw
		get_viewport().get_texture().get_image().save_png("%s/m4_gore_%.1f.png" % [SHOTS, moment])
		print("GORE SHOT: ", moment)
	get_tree().quit()


# Same steps as Thrive's CellBurstEffectSystem.Update.
func _spawn(path: String, at: Vector3, radius: float) -> void:
	var particles: GPUParticles3D = load(path).instantiate()
	add_child(particles)
	particles.position = at
	var material := particles.process_material as ParticleProcessMaterial
	if path == THRIVE_BURST:
		material = material.duplicate()
		particles.process_material = material
	material.emission_sphere_radius = radius / 2.0
	material.linear_accel_max = radius * 0.5
	material.linear_accel_min = radius * 0.25
	particles.one_shot = true
