# Created by: Brennan Meyer with use of Claude Code 12/12/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# Runs the built-in microbe benchmark unattended, saves its result text to
# tests/perf/results/ and quits. Used to compare frame rate before and after
# visual changes. Launch with:
#   godot --path . res://tests/perf/BenchmarkRunner.tscn -- [label]
extends Node

const BENCHMARK_SCENE := "res://src/benchmark/microbe/MicrobeBenchmark.tscn"
const RESULTS_PATH := "GUIContainer/VBoxContainer/ScrollContainer/VBoxContainer/Results"
const FINISHED_PATH := "GUIContainer/VBoxContainer/FinishedText"
const RESULTS_DIR := "res://tests/perf/results"
const TIMEOUT_SECONDS := 900.0

var benchmark: Node
var elapsed := 0.0


func _ready() -> void:
	_start.call_deferred()


func _start() -> void:
	# Move out of the "current scene" slot so the benchmark can take it.
	var tree := get_tree()
	get_parent().remove_child(self)
	tree.root.add_child(self)
	tree.current_scene = null

	benchmark = (load(BENCHMARK_SCENE) as PackedScene).instantiate()
	tree.root.add_child(benchmark)
	tree.current_scene = benchmark


func _process(delta: float) -> void:
	if benchmark == null:
		return

	elapsed += delta

	var finished := benchmark.get_node_or_null(FINISHED_PATH) as CanvasItem
	if finished != null and finished.visible:
		_save_and_quit(0)
	elif elapsed > TIMEOUT_SECONDS:
		push_error("Benchmark did not finish in time")
		_save_and_quit(1)


func _save_and_quit(code: int) -> void:
	var text := str(benchmark.get_node(RESULTS_PATH).get("text"))
	var args := OS.get_cmdline_user_args()
	var label := args[0] if args.size() > 0 else "run"
	var stamp := Time.get_datetime_string_from_system().replace(":", "-")
	var path := "%s/%s_%s.txt" % [RESULTS_DIR, label, stamp]

	DirAccess.make_dir_recursive_absolute(ProjectSettings.globalize_path(RESULTS_DIR))
	var file := FileAccess.open(path, FileAccess.WRITE)
	file.store_string(text)
	file.close()

	print("BENCHMARK RESULT (%s):\n%s" % [path, text])
	benchmark = null
	get_tree().quit(code)
