class_name Poussiere
extends Node2D
## Poussières lumineuses qui flottent autour de la lanterne de Bobo.
## Dessinées sur le calque du monde : elles ne sont visibles que dans la lumière (CanvasModulate + PointLight2D).

const NB_MOTES := 24
const RAYON := 250.0

var cible: Node2D = null

var _motes: Array = []
var _t := 0.0


func _ready() -> void:
	var rng := RandomNumberGenerator.new()
	rng.seed = 4242
	for i in NB_MOTES:
		_motes.append({
			"pos": Vector2(rng.randf_range(-RAYON, RAYON), rng.randf_range(-RAYON, RAYON)),
			"vit": Vector2(rng.randf_range(-7.0, 7.0), rng.randf_range(-9.0, 5.0)),
			"phase": rng.randf() * TAU,
			"taille": rng.randf_range(0.9, 2.2),
			"brillance": rng.randf_range(0.25, 0.7),
		})


func _process(delta: float) -> void:
	_t += delta
	if cible != null and is_instance_valid(cible):
		position = cible.position
	for m in _motes:
		var p: Vector2 = m["pos"] + m["vit"] * delta
		if p.x > RAYON:
			p.x -= RAYON * 2.0
		elif p.x < -RAYON:
			p.x += RAYON * 2.0
		if p.y > RAYON:
			p.y -= RAYON * 2.0
		elif p.y < -RAYON:
			p.y += RAYON * 2.0
		m["pos"] = p
	queue_redraw()


func _draw() -> void:
	for m in _motes:
		var p: Vector2 = m["pos"]
		var d := p.length() / RAYON
		if d >= 1.0:
			continue
		var scintillement := 0.65 + 0.35 * sin(_t * 1.3 + float(m["phase"]))
		var a: float = float(m["brillance"]) * scintillement * pow(1.0 - d, 1.4)
		if a <= 0.01:
			continue
		var coul := Color(1.0, 0.93, 0.74)
		var r: float = m["taille"]
		draw_circle(p, r * 2.6, Color(coul.r, coul.g, coul.b, a * 0.22))
		draw_circle(p, r, Color(coul.r, coul.g, coul.b, a))


## Nombre de poussières (pour les tests).
func nombre() -> int:
	return _motes.size()
