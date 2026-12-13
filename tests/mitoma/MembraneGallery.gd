# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Sandbox: the six membrane types on domes, drawn with the real membrane
# shader under stage-style lighting. Top row healthy, bottom row damaged.
#   godot --path . res://tests/tools/ScreenshotRunner.tscn -- \
#       res://tests/mitoma/MembraneGallery.tscn 3 <shot_name>
# Set env MITOMA_GALLERY_THRIVE=1 to show Thrive's original textures.
extends Node3D

const TYPES := ["Single", "Double", "Cellulose", "Chitin", "Carbonate", "Silica"]
const TINTS := [
	Color(0.55, 0.75, 0.55), Color(0.75, 0.45, 0.55), Color(0.6, 0.7, 0.4),
	Color(0.7, 0.55, 0.35), Color(0.7, 0.7, 0.75), Color(0.5, 0.7, 0.8),
]


func _ready() -> void:
	var thrive := OS.get_environment("MITOMA_GALLERY_THRIVE") == "1"
	var shader: Shader = load("res://shaders/Membrane.gdshader")
	var dome := _make_dome(1.0, 0.45, 48)
	for i in TYPES.size():
		for row in 2:
			var mat := ShaderMaterial.new()
			mat.shader = shader
			var base: String = ("res://assets/textures/%s" if thrive
				else "res://assets/mitoma/textures/membranes/%s") % TYPES[i]
			mat.set_shader_parameter("albedoTexture", load(base + "Membrane.png"))
			mat.set_shader_parameter("damagedTexture", load(base + "MembraneDamaged.png"))
			mat.set_shader_parameter("normalTexture", load(base + "Membrane_normal.png"))
			mat.set_shader_parameter("normal2Texture", load("res://assets/textures/MembraneNormals.png"))
			mat.set_shader_parameter("dissolveTexture", load("res://assets/textures/dissolve_noise.tres"))
			mat.set_shader_parameter("healthFraction", 1.0 if row == 0 else 0.1)
			mat.set_shader_parameter("tint", TINTS[i])
			mat.set_shader_parameter("wigglyNess", 0.0)
			var mesh := MeshInstance3D.new()
			mesh.mesh = dome
			mesh.material_override = mat
			mesh.position = Vector3((i - 2.5) * 2.2, 0, (row - 0.5) * 2.3)
			add_child(mesh)


# Half-ellipsoid with top-down planar UVs, like a microbe membrane seen from
# the game camera.
func _make_dome(radius: float, height: float, steps: int) -> ArrayMesh:
	var st := SurfaceTool.new()
	st.begin(Mesh.PRIMITIVE_TRIANGLES)
	var pts := []
	for zi in steps + 1:
		var row := []
		for xi in steps + 1:
			var x := (xi / float(steps)) * 2.0 - 1.0
			var z := (zi / float(steps)) * 2.0 - 1.0
			var r := minf(sqrt(x * x + z * z), 1.0)
			var y := height * sqrt(maxf(1.0 - r * r, 0.0))
			row.append(Vector3(x * radius, y, z * radius))
		pts.append(row)
	for zi in steps:
		for xi in steps:
			var quad := [pts[zi][xi], pts[zi][xi + 1], pts[zi + 1][xi + 1], pts[zi + 1][xi]]
			var centre: Vector3 = (quad[0] + quad[2]) * 0.5
			if Vector2(centre.x, centre.z).length() > radius:
				continue
			for idx in [0, 1, 2, 0, 2, 3]:
				var p: Vector3 = quad[idx]
				st.set_uv(Vector2(p.x / radius * 0.5 + 0.5, p.z / radius * 0.5 + 0.5))
				st.add_vertex(p)
	st.generate_normals()
	st.generate_tangents()
	return st.commit()
