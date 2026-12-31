class_name VignetteEcran
extends Control
## Vignette d'écran : assombrit les bords (texture vignette.png étirée sur tout l'écran), sous le HUD.

var _tex: Texture2D = null
var _opacite := 0.9


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_tex = load("res://assets/sprites/fx/vignette.png")
	get_viewport().size_changed.connect(_adapter)
	_adapter()


func _adapter() -> void:
	size = get_viewport_rect().size
	queue_redraw()


func _draw() -> void:
	if _tex == null:
		return
	draw_texture_rect(_tex, Rect2(Vector2.ZERO, size), false, Color(1, 1, 1, _opacite))
