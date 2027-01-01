class_name CoeurBonus
extends Node2D
## Cœur bonus au sol : soin (+1 vie) ou cœur d'arme (Pistolet / Givre / Marteau).
## Flotte, pulse, clignote dans les 3 dernières secondes ; c'est le Stage qui gère le ramassage et l'expiration.

const TAILLE_CASE := 64.0
const COULEURS := {"pistolet": Color(1.0, 0.84, 0.43), "givre": Color(0.55, 0.86, 1.0), "marteau": Color(1.0, 0.59, 0.27)}

var type := "soin"   # "soin" | "arme"
var kind := ""       # "pistolet" | "givre" | "marteau" (si type == "arme")
var cellule := Vector2i.ZERO
var duree := 12.0
var age := 0.0
var ramasse := false
var couleur := Color(1.0, 0.86, 0.48)

var _sprite: Sprite2D
var _lumiere: PointLight2D
var _tex: Array[Texture2D] = []
var _t := 0.0
var _phase := 0.0


static func centre_px(c: Vector2i) -> Vector2:
	return Vector2(c.x * TAILLE_CASE + TAILLE_CASE * 0.5, c.y * TAILLE_CASE + TAILLE_CASE * 0.5)


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	_lumiere = PointLight2D.new()
	_lumiere.name = "Halo"
	_lumiere.texture = load("res://assets/sprites/fx/lumiere_flash.png")
	_lumiere.texture_scale = 0.90
	_lumiere.energy = 1.0
	_lumiere.shadow_enabled = false
	add_child(_lumiere)


func initialiser(p_cellule: Vector2i, p_type: String, p_kind: String, p_duree: float, phase: float = 0.0) -> void:
	cellule = p_cellule
	type = p_type
	kind = p_kind
	duree = maxf(0.5, p_duree)
	age = 0.0
	ramasse = false
	_phase = phase
	_t = phase
	position = centre_px(cellule)
	if type == "soin":
		_tex = [load("res://assets/sprites/objets/coeur_a.png"), load("res://assets/sprites/objets/coeur_b.png")]
		couleur = Color(1.0, 0.86, 0.48)
	else:
		_tex = [load("res://assets/sprites/objets/arme_%s_a.png" % kind), load("res://assets/sprites/objets/arme_%s_b.png" % kind)]
		couleur = COULEURS.get(kind, Color(1.0, 0.84, 0.43))
	_lumiere.color = couleur
	_lumiere.energy = 1.0
	if _sprite != null:
		_sprite.texture = _tex[0]
		_sprite.modulate = Color.WHITE


func _process(delta: float) -> void:
	if ramasse:
		return
	_t += delta
	age += delta
	var p := 0.5 + 0.5 * sin(_t * 4.0)
	_sprite.texture = _tex[1 if (p > 0.5 and _tex.size() > 1) else 0]
	_sprite.position.y = -2.0 * sin(_t * 2.4)
	_sprite.scale = Vector2.ONE * (0.94 + 0.10 * p)
	_lumiere.energy = 0.9 + 0.5 * p
	var restant := duree - age
	if restant <= 3.0:
		var clignote := fmod(age, 0.36) < 0.18
		_sprite.modulate = Color(1, 1, 1, 0.42 if clignote else 1.0)
		_lumiere.energy *= 0.5 if clignote else 1.0
	else:
		_sprite.modulate = Color.WHITE
