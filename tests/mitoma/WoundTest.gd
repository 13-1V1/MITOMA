# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Sandbox for M4: membranes partway through dissolving (death / digestion
# edge) and the player-hurt screen, at full strength.
#   godot --path . res://tests/mitoma/WoundTest.tscn
# Saves tests/tools/shots/m4_wound.png and quits.
extends Node3D

const SHOTS := "res://tests/tools/shots"
const DISSOLVE := [0.0, 0.25, 0.5, 0.75]


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	RenderingServer.set_default_clear_color(Color(0.02, 0.04, 0.04))
	var gallery: Node3D = load("res://tests/mitoma/MembraneGallery.tscn").instantiate()
	add_child(gallery)
	await get_tree().process_frame

	# Reuse the gallery's single-membrane domes: show a dissolve sequence.
	var domes := gallery.get_children().filter(func(n): return n is MeshInstance3D)
	for i in domes.size():
		var mat := (domes[i] as MeshInstance3D).material_override as ShaderMaterial
		mat.set_shader_parameter("dissolveValue", DISSOLVE[i % DISSOLVE.size()])
		mat.set_shader_parameter("healthFraction", 0.4)

	var hurt: Control = load("res://src/microbe_stage/gui/DamageEffect.tscn").instantiate()
	$UI.add_child(hurt)
	hurt.visible = true
	(hurt.material as ShaderMaterial).set_shader_parameter("fade", 1.0)

	await get_tree().create_timer(1.0).timeout
	await RenderingServer.frame_post_draw
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS))
	get_viewport().get_texture().get_image().save_png(SHOTS + "/m4_wound.png")
	print("WOUND SHOT")
	get_tree().quit()
