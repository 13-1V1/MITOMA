# Created by: Brennan Meyer with use of Claude Code 12/13/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Sandbox check for MITOMA's look toggles in Options → Graphics:
# opens the options menu, scrolls to the "MITOMA look" block, screenshots it,
# flips "Film grain" like a click would, and checks the setting was saved.
# Launch: godot --path . res://tests/mitoma/OptionsToggleTest.tscn
# Prints "OPTIONS TEST PASS" or "OPTIONS TEST FAIL: ...". Restores the file.
extends Node

const SETTINGS_PATH := "user://mitoma_settings.json"


func _ready() -> void:
	_run.call_deferred()


func _run() -> void:
	var had_file := FileAccess.file_exists(SETTINGS_PATH)
	var original := FileAccess.get_file_as_string(SETTINGS_PATH) if had_file else ""

	var menu: Control = load("res://src/gui_common/menus/OptionsMenu.tscn").instantiate()
	add_child(menu)
	await get_tree().process_frame
	menu.call("OpenFromMainMenu")
	await get_tree().process_frame

	var block: Control = menu.find_child("MitomaLook", true, false)
	if block == null:
		_finish("block MitomaLook not found", had_file, original)
		return

	# Let layout settle, then scroll so the block sits near the top.
	await get_tree().create_timer(0.5).timeout
	var scroll := block.get_parent().get_parent().get_parent() as ScrollContainer
	if scroll:
		scroll.scroll_vertical = int(block.position.y) - 150
	await get_tree().create_timer(0.3).timeout
	await RenderingServer.frame_post_draw
	get_viewport().get_texture().get_image().save_png("res://tests/tools/shots/m3_options.png")

	# Children: separator, label, grade, vignette, grain (index 4), caustics.
	var grain_row := block.get_child(4) as HBoxContainer
	var toggle := grain_row.get_child(1) as CheckButton
	var before := toggle.button_pressed
	toggle.button_pressed = not before
	await get_tree().process_frame

	var saved := JSON.parse_string(FileAccess.get_file_as_string(SETTINGS_PATH)) as Dictionary
	if saved == null or saved.get("FilmGrain") != (not before):
		_finish("FilmGrain not saved (got %s)" % [saved], had_file, original)
		return

	_finish("", had_file, original)


func _finish(error: String, had_file: bool, original: String) -> void:
	if had_file:
		var f := FileAccess.open(SETTINGS_PATH, FileAccess.WRITE)
		f.store_string(original)
		f.close()
	elif FileAccess.file_exists(SETTINGS_PATH):
		DirAccess.remove_absolute(ProjectSettings.globalize_path(SETTINGS_PATH))

	print("OPTIONS TEST PASS" if error == "" else "OPTIONS TEST FAIL: " + error)
	get_tree().quit()
