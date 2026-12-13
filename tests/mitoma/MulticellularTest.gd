# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Sandbox for M5: three joined cells per row, with the real connection scene
# placed the way IntercellularMatrixSystem does (scale 5 x len+3, flat quad).
# Top row: Thrive's capsule texture. Bottom row: MITOMA sinew.
#   godot --path . res://tests/mitoma/MulticellularTest.tscn
# Saves tests/tools/shots/m5_sinew.png and quits.
extends Node3D

const SHOTS := "res://tests/tools/shots"
const CONNECTION := "res://src/multicellular_stage/IntercellularConnection.tscn"
const RADIUS := 4.0
const GAP := 3.0
# Species tints, like ApplyConnectionMaterialParameters passes in.
const TINTS := [Vector3(0.85, 0.75, 0.6), Vector3(0.7, 0.85, 0.65), Vector3(0.9, 0.7, 0.75)]


func _ready() -> void:
	RenderingServer.set_default_clear_color(Color(0.02, 0.04, 0.04))
	var dome: ArrayMesh = load("res://tests/mitoma/MembraneGallery.gd").new()._make_dome(RADIUS, RADIUS * 0.45, 48)
	for row in 2:
		var z := (row - 0.5) * 12.0
		var step := RADIUS * 2.0 + GAP
		for i in 3:
			_add_cell(dome, Vector3((i - 1) * step, 0, z))
		for i in 2:
			var a := Vector3((i - 1) * step + RADIUS, 0, z)
			var b := a + Vector3(GAP, 0, 0)
			_add_connection(a, b, row == 0, TINTS[i + row])
	_shoot.call_deferred()


func _add_cell(dome: ArrayMesh, at: Vector3) -> void:
	var base := "res://assets/mitoma/textures/membranes/Single"
	var mat := ShaderMaterial.new()
	mat.shader = load("res://shaders/Membrane.gdshader")
	mat.set_shader_parameter("albedoTexture", load(base + "Membrane.png"))
	mat.set_shader_parameter("damagedTexture", load(base + "MembraneDamaged.png"))
	mat.set_shader_parameter("normalTexture", load(base + "Membrane_normal.png"))
	mat.set_shader_parameter("normal2Texture", load("res://assets/textures/MembraneNormals.png"))
	mat.set_shader_parameter("dissolveTexture", load("res://assets/textures/dissolve_noise.tres"))
	mat.set_shader_parameter("healthFraction", 1.0)
	mat.set_shader_parameter("tint", Color(0.75, 0.7, 0.6))
	mat.set_shader_parameter("wigglyNess", 0.0)
	var mesh := MeshInstance3D.new()
	mesh.mesh = dome
	mesh.material_override = mat
	mesh.position = at
	add_child(mesh)


func _add_connection(a: Vector3, b: Vector3, thrive: bool, tint: Vector3) -> void:
	var connection: MeshInstance3D = load(CONNECTION).instantiate()
	add_child(connection)
	var rel := b - a
	var angle := Vector3(rel.x, 0, rel.z).angle_to(Vector3.FORWARD)
	if rel.x > 0:
		angle *= -1.0
	connection.scale = Vector3(5.0, 1.0, rel.length() + 3.0)
	connection.quaternion = Quaternion.from_euler(Vector3(0, angle, 0))
	connection.position = (a + b) * 0.5 - Vector3(0, 0.05, 0)
	var mat := (connection.material_override as ShaderMaterial).duplicate() as ShaderMaterial
	connection.material_override = mat
	mat.set_shader_parameter("tint", tint)
	if thrive:
		mat.set_shader_parameter("mainTexture", load("res://assets/textures/IntercellularMatrix.png"))
		mat.set_shader_parameter("normalTexture", load("res://assets/textures/IntercellularMatrixNormal.png"))


func _shoot() -> void:
	await get_tree().create_timer(1.0).timeout
	await RenderingServer.frame_post_draw
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS))
	get_viewport().get_texture().get_image().save_png(SHOTS + "/m5_sinew.png")
	print("SINEW SHOT")
	get_tree().quit()
