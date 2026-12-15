# Created by: Brennan Meyer with use of Claude Code 12/15/2026 Santa Clarita, CA
# brennanmmeyer@gmail.com
#
# M8 branding sweep: opens the main menu, each main menu page and the Museum
# (home page and a wiki page) and lists everything a player can see that
# names Thrive or links outside the game.
#   godot --path . res://tests/mitoma/BrandSweep.tscn
# Prints "BRAND hit ..." lines, then "BRAND SWEEP: N hits".
extends Node

const MAIN_MENU := "res://src/general/MainMenu.tscn"
const LINK_METHODS := ["OnSocialMediaButtonPressed", "OnViewOnlinePressed"]

var hits := 0
var seen := {}


func _ready() -> void:
	_run.call_deferred()


func _wait(seconds: float) -> void:
	await get_tree().create_timer(seconds, true, false, true).timeout


func _run() -> void:
	var tree := get_tree()
	get_parent().remove_child(self)
	tree.root.add_child(self)
	var menu: Node = (load(MAIN_MENU) as PackedScene).instantiate()
	tree.root.add_child(menu)
	tree.current_scene = menu
	await _wait(8.0)
	_scan(tree.root, "main menu")

	for page in ["NewGame", "LoadGame", "Options", "Extras", "Credits"]:
		var button := menu.find_child(page, true, false) as BaseButton
		if button == null:
			print("BRAND note: no button ", page)
			continue
		button.emit_signal("pressed")
		await _wait(2.5)
		_scan(tree.root, "main/" + page)
		var back := _visible_back_button(tree.root)
		if back:
			back.emit_signal("pressed")
		await _wait(1.5)

	menu.call("ThriveopediaPressed")
	await _wait(3.0)
	_scan(tree.root, "museum home")
	var museum := menu.get_node_or_null("Thriveopedia")
	if museum:
		museum.call("ChangePage", "nucleus", false)
		await _wait(2.0)
		_scan(tree.root, "museum wiki page")

	print("BRAND SWEEP: %d hits" % hits)
	tree.quit()


func _visible_back_button(node: Node) -> BaseButton:
	for b in node.find_children("*Back*", "BaseButton", true, false):
		if (b as Control).is_visible_in_tree():
			return b
	return null


func _report(where: String, what: String) -> void:
	if seen.has(what):
		return
	seen[what] = true
	hits += 1
	print("BRAND hit [", where, "] ", what)


func _scan(node: Node, where: String) -> void:
	if node is CanvasItem and not (node as CanvasItem).is_visible_in_tree():
		return
	var text := ""
	if node is Label:
		text = node.tr((node as Label).text)
	elif node is Button:
		text = node.tr((node as Button).text) + " " + node.tr((node as Button).tooltip_text)
	elif node is RichTextLabel:
		text = (node as RichTextLabel).text
	if text != "":
		var plain := RegEx.create_from_string("\\[/?thrive:[^\\]]*\\]|thriveopedia:\\w+").sub(text, "", true)
		if plain.to_lower().contains("thriv"):
			_report(where, "%s: %s" % [node.name, plain.strip_edges().replace("\n", " ").left(300)])
		for m in RegEx.create_from_string("url=(https?://[^\\]]+)").search_all(text):
			_report(where, "%s links to %s" % [node.name, m.get_string(1)])
	if node is BaseButton:
		for c in node.get_signal_connection_list("pressed"):
			var method: String = (c["callable"] as Callable).get_method()
			if method in LINK_METHODS:
				_report(where, "%s opens a web link (%s)" % [node.get_path(), method])
	for child in node.get_children():
		_scan(child, where)
