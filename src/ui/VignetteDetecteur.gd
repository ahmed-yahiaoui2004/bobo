class_name VignetteDetecteur
extends Control
## Détecteur de proximité : vignette ambre sur les bords de l'écran, qui s'intensifie près d'un cœur de lumière.

var intensite := 0.0
var _derniere := -1.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	get_viewport().size_changed.connect(_adapter)
	_adapter()


func _adapter() -> void:
	size = get_viewport_rect().size
	queue_redraw()


func definir(p_intensite: float) -> void:
	intensite = clampf(p_intensite, 0.0, 1.0)
	if absf(intensite - _derniere) > 0.015:
		_derniere = intensite
		queue_redraw()


func _draw() -> void:
	if intensite <= 0.01:
		return
	var w := size.x
	var h := size.y
	var bandes := 9
	var profondeur := 96.0
	var epaisseur := profondeur / float(bandes)
	for i in bandes:
		var p := float(i) / float(bandes)  # 0 au bord extérieur → 1 vers l'intérieur
		var alpha := intensite * 0.17 * (1.0 - p) * (1.0 - p)
		var t := profondeur * p
		var col := Color(1.0, 0.70, 0.30, alpha)
		draw_rect(Rect2(0.0, t, w, epaisseur + 1.0), col)
		draw_rect(Rect2(0.0, h - t - epaisseur - 1.0, w, epaisseur + 1.0), col)
		draw_rect(Rect2(t, 0.0, epaisseur + 1.0, h), col)
		draw_rect(Rect2(w - t - epaisseur - 1.0, 0.0, epaisseur + 1.0, h), col)
