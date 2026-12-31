class_name IndicateurFleche
extends Node2D
## Flèche discrète près de Bobo, pointant vers le cœur de lumière le plus proche (après un délai de recherche).

var direction := Vector2.RIGHT
var intensite := 0.0
var actif := false


func definir(dir: Vector2, p_intensite: float) -> void:
	actif = p_intensite > 0.02 and dir.length() > 0.5
	direction = dir.normalized() if dir.length() > 0.001 else Vector2.RIGHT
	intensite = clampf(p_intensite, 0.0, 1.0)
	queue_redraw()


func _draw() -> void:
	if not actif:
		return
	var a := intensite * 0.8
	var perp := Vector2(-direction.y, direction.x)
	var pulsation := 4.0 * sin(Time.get_ticks_msec() / 180.0)
	var base := direction * 50.0
	var pointe := direction * (68.0 + pulsation)
	draw_colored_polygon(PackedVector2Array([
		pointe, base + perp * 10.0, base - perp * 10.0,
	]), Color(1.0, 0.80, 0.42, a))
	draw_arc(base, 5.0, 0.0, TAU, 16, Color(1.0, 0.92, 0.72, a * 0.8), 2.0)
