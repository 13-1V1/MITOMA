# Created by: Brennan Meyer with use of Claude Code 12/14/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Plays the first minutes of a new microbe game like a new player who follows
# any guide line on screen toward food and otherwise wanders, and reports how
# long the cell lives. Run with MITOMA_STARTER_HELP=0 for the "before" number.
#   godot --path . res://tests/mitoma/SurvivalTest.tscn -- <seconds> <label>
# Prints "SURVIVE" lines.
extends Node

const STAGE := "res://src/stage_starters/MicrobeStageStarter.tscn"
const STEP := 0.25

var duration := 300.0
var label := "run"


func _ready() -> void:
	var args := OS.get_cmdline_user_args()
	if args.size() > 0:
		duration = float(args[0])
	if args.size() > 1:
		label = args[1]
	_run.call_deferred()


func _run() -> void:
	var tree := get_tree()
	get_parent().remove_child(self)
	tree.root.add_child(self)
	var starter: Node = (load(STAGE) as PackedScene).instantiate()
	tree.root.add_child(starter)
	tree.current_scene = starter
	await _wait(12.0)
	await _press(JOY_BUTTON_A)
	await _wait(1.0)

	var stage := tree.root.find_child("MicrobeStage", true, false)
	var elapsed := 0.0
	var deaths := 0
	var first_death := -1.0
	var was_alive := true
	var following := 0.0
	while elapsed < duration:
		var alive: bool = stage.get_meta("mitoma_player_alive", true)
		if was_alive and not alive:
			deaths += 1
			if first_death < 0:
				first_death = elapsed
			print("SURVIVE %s death %d at %.0f s" % [label, deaths, elapsed])
		was_alive = alive

		var stick := Vector2.ZERO
		if alive:
			if _line_showing(tree) and stage.get_meta("mitoma_food_known", false):
				var me: Vector3 = stage.get_meta("mitoma_player_pos", Vector3.ZERO)
				var food: Vector3 = stage.get_meta("mitoma_food_pos", me)
				var to := Vector2(food.x - me.x, food.z - me.z)
				if to.length() > 2.0:
					stick = to.normalized()
				following += STEP
			else:
				var phase := elapsed * 0.35
				stick = Vector2(cos(phase), sin(phase * 0.7)) * (0.9 if fmod(elapsed, 20.0) < 15.0 else 0.0)
		_set_stick(stick)
		if fmod(elapsed, 5.0) < STEP:
			var me2: Vector3 = stage.get_meta("mitoma_player_pos", Vector3.ZERO)
			var food2: Vector3 = stage.get_meta("mitoma_food_pos", me2)
			print("SURVIVE %s t=%.0f alive=%s atp=%.2f glucose=%.2f hp=%.0f h2s=%.2f poisoned=%s line=%s food_dist=%.0f" % [label, elapsed,
				alive, stage.get_meta("mitoma_atp", -1.0), stage.get_meta("mitoma_glucose", -1.0),
				stage.get_meta("mitoma_hp", -1.0), stage.get_meta("mitoma_h2s", -1.0),
				stage.get_meta("mitoma_poisoned", false), _line_showing(tree),
				Vector2(food2.x - me2.x, food2.z - me2.z).length()])
		# Keep tutorial boxes from pausing the run: close any that wait for A
		if fmod(elapsed, 10.0) < STEP:
			await _press(JOY_BUTTON_A)
		await _wait(STEP)
		elapsed += STEP

	_set_stick(Vector2.ZERO)
	print("SURVIVE %s RESULT deaths=%d first_death=%s followed_line=%.0f s of %.0f s" %
		[label, deaths, ("%.0f s" % first_death) if first_death >= 0 else "none", following, duration])
	tree.quit()


func _line_showing(tree: SceneTree) -> bool:
	for n in tree.root.find_children("*", "MeshInstance3D", true, false):
		var s: Script = n.get_script()
		if s != null and s.resource_path.ends_with("GuidanceLine.cs") and (n as Node3D).is_visible_in_tree():
			return true
	return false


func _set_stick(dir: Vector2) -> void:
	for axis in [JOY_AXIS_LEFT_X, JOY_AXIS_LEFT_Y]:
		var m := InputEventJoypadMotion.new()
		m.device = 0
		m.axis = axis
		m.axis_value = dir.x if axis == JOY_AXIS_LEFT_X else dir.y
		Input.parse_input_event(m)


func _press(button: JoyButton) -> void:
	for pressed in [true, false]:
		var b := InputEventJoypadButton.new()
		b.device = 0
		b.button_index = button
		b.pressed = pressed
		Input.parse_input_event(b)
		await _wait(0.12)


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout
