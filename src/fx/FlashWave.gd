class_name FlashWave
extends Node2D
## Onde de lumière du Flash : anneaux qui s'étendent + éclat (PointLight2D) qui s'éteint.

const DUREE := 0.45
const RAYON_FINAL := 224.0  # 3,5 cases × 64 px

var _t := 0.0
var _actif := false
var _lumiere: PointLight2D


func _ready() -> void:
	_lumiere = PointLight2D.new()
	_lumiere.name = "Eclat"
	_lumiere.texture = load("res://assets/sprites/fx/lumiere_flash.png")
	_lumiere.color = Color(1.0, 0.86, 0.60)
	_lumiere.energy = 0.0
	_lumiere.texture_scale = 1.0
	_lumiere.shadow_enabled = false
	add_child(_lumiere)
	visible = false


func lancer() -> void:
	_t = 0.0
	_actif = true
	visible = true
	queue_redraw()


func _process(delta: float) -> void:
	if not _actif:
		return
	_t += delta
	var p := clampf(_t / DUREE, 0.0, 1.0)
	_lumiere.texture_scale = 0.8 + 2.6 * p
	_lumiere.energy = 3.4 * (1.0 - p)
	if p >= 1.0:
		_actif = false
		_lumiere.energy = 0.0
		visible = false
	queue_redraw()


func _draw() -> void:
	if not _actif:
		return
	var p := clampf(_t / DUREE, 0.0, 1.0)
	var r := 30.0 + (RAYON_FINAL - 30.0) * p
	var a := 0.9 * (1.0 - p)
	draw_arc(Vector2.ZERO, r, 0.0, TAU, 56, Color(1.0, 0.86, 0.56, a), 7.0)
	draw_arc(Vector2.ZERO, r * 0.82, 0.0, TAU, 48, Color(1.0, 0.78, 0.42, a * 0.6), 3.5)
	draw_arc(Vector2.ZERO, r * 0.5, 0.0, TAU, 36, Color(1.0, 0.95, 0.85, a * 0.5), 2.5)
