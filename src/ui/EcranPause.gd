class_name EcranPause
extends Control
## Overlay de pause (le jeu est figé par get_tree().paused = true) : Reprendre, Recommencer, Réglages, Menu.

signal reprendre
signal recommencer
signal reglages
signal menu

var _btn_reprendre: Bouton
var _btn_recommencer: Bouton
var _btn_reglages: Bouton
var _btn_menu: Bouton


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_btn_reprendre = Bouton.new("", "principal", 300, 56, 21)
	_btn_reprendre.presse.connect(func(): reprendre.emit())
	add_child(_btn_reprendre)
	_btn_recommencer = Bouton.new("", "secondaire", 300, 46, 17)
	_btn_recommencer.presse.connect(func(): recommencer.emit())
	add_child(_btn_recommencer)
	_btn_reglages = Bouton.new("", "secondaire", 300, 46, 17)
	_btn_reglages.presse.connect(func(): reglages.emit())
	add_child(_btn_reglages)
	_btn_menu = Bouton.new("", "secondaire", 300, 46, 17)
	_btn_menu.presse.connect(func(): menu.emit())
	add_child(_btn_menu)
	get_viewport().size_changed.connect(_adapter)
	_rafraichir_textes()
	_adapter()


func _rafraichir_textes() -> void:
	_btn_reprendre.modifier(Loc.t("PAUSE_REPRENDRE"))
	_btn_recommencer.modifier(Loc.t("PAUSE_RECOMMENCER"))
	_btn_reglages.modifier(Loc.t("PAUSE_REGLAGES"))
	_btn_menu.modifier(Loc.t("PAUSE_MENU"))
	queue_redraw()


func _adapter() -> void:
	size = get_viewport_rect().size
	var cx := size.x * 0.5
	var cy := size.y * 0.5
	_btn_reprendre.position = Vector2(cx - 150, cy - 84)
	_btn_recommencer.position = Vector2(cx - 150, cy - 14)
	_btn_reglages.position = Vector2(cx - 150, cy + 42)
	_btn_menu.position = Vector2(cx - 150, cy + 98)
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	if event.is_action_pressed("pause"):
		Audio.jouer("retour")
		reprendre.emit()
		get_viewport().set_input_as_handled()


func _draw() -> void:
	var w := size.x
	var h := size.y
	var f := ThemeDB.fallback_font
	draw_rect(Rect2(0, 0, w, h), Color(0.02, 0.03, 0.08, 0.62))
	var pw := 420.0
	var ph := 430.0
	var px := w * 0.5 - pw * 0.5
	var py := h * 0.5 - ph * 0.5 - 8.0
	draw_style_box(Bouton._sb(Color(0.027, 0.055, 0.115, 0.97), Color(0.13, 0.83, 0.93), 3, 20), Rect2(px, py, pw, ph))
	draw_style_box(Bouton._sb(Color(0, 0, 0, 0), Color(0.08, 0.2, 0.36), 1, 15), Rect2(px + 8, py + 8, pw - 16, ph - 16))
	draw_string(f, Vector2(0, py + 72), Loc.t("PAUSE_TITRE"), HORIZONTAL_ALIGNMENT_CENTER, w, 38, Color(0.13, 0.83, 0.93))
	draw_line(Vector2(w * 0.5 - 70, py + 92), Vector2(w * 0.5 + 70, py + 92), Color(0.13, 0.83, 0.93), 2.0)
