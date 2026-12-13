# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Sandbox: shows each biome's own background art, with and without the
# MITOMA filter graded for that biome, and saves one before/after strip per
# biome to tests/tools/shots/m3_grade_<biome>.png, then quits.
#   godot --path . res://tests/mitoma/BiomeGradeTest.tscn
extends Control

const BIOMES := ["ocean", "tidepool", "bathypelagic", "vent", "iceshelf"]
const SHOTS := "res://tests/tools/shots"


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var backgrounds: Dictionary = JSON.parse_string(
		FileAccess.get_file_as_string("res://simulation_parameters/microbe_stage/backgrounds.json"))
	var post: Control = $MitomaPostFX
	var layers: Array[TextureRect] = [$Layer0, $Layer1, $Layer2, $Layer3]
	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(SHOTS))

	for biome in BIOMES:
		var textures: Array = backgrounds[biome]["Textures"]
		for i in layers.size():
			layers[i].texture = load(textures[i])

		post.set("ForcedBiome", biome)
		post.visible = true
		# The filter checks the biome every 0.5 s and blends over 2 s.
		await get_tree().create_timer(3.2).timeout
		await RenderingServer.frame_post_draw
		var after := get_viewport().get_texture().get_image()

		post.visible = false
		await RenderingServer.frame_post_draw
		await RenderingServer.frame_post_draw
		var before := get_viewport().get_texture().get_image()

		var w := before.get_width()
		var h := before.get_height()
		var strip := Image.create(w * 2 + 8, h, false, before.get_format())
		strip.blit_rect(before, Rect2i(0, 0, w, h), Vector2i(0, 0))
		strip.blit_rect(after, Rect2i(0, 0, w, h), Vector2i(w + 8, 0))
		strip.save_png("%s/m3_grade_%s.png" % [SHOTS, biome])
		print("GRADE SHOT: ", biome)

	get_tree().quit()
