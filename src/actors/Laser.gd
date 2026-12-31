class_name Laser
extends Node2D
## Faisceau laser : émetteur mural + faisceau qui alterne allumé / éteint en rythme.
## Traverser un faisceau allumé retire une vie (stage.blesser).

const TAILLE_CASE := 64.0

var stage: Stage
var cellule := Vector2i.ZERO
var orientation := "h"  # "h" (émetteur à gauche) ou "v" (émetteur en haut)
var duree_allume := 0.9
var duree_eteint := 0.9
var allume := false

var _t := 0.0
var _flash := 0.0
var _sprite: Sprite2D
var _lumiere: PointLight2D
var _tex := {}


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	for nom in ["allume_a", "allume_b", "eteint"]:
		_tex[nom] = load("res://assets/sprites/objets/laser_%s.png" % nom)
	_sprite.texture = _tex["eteint"]

	_lumiere = PointLight2D.new()
	_lumiere.name = "Halo"
	_lumiere.texture = load("res://assets/sprites/fx/lumiere_flash.png")
	_lumiere.texture_scale = 0.95
	_lumiere.color = Color(1.0, 0.30, 0.36)
	_lumiere.energy = 0.0
	_lumiere.shadow_enabled = false
	_lumiere.visible = false
	add_child(_lumiere)


func initialiser(p_stage: Stage, p_cellule: Vector2i, p_orientation: String, phase: float) -> void:
	stage = p_stage
	cellule = p_cellule
	orientation = p_orientation
	position = Vector2(cellule.x * TAILLE_CASE + TAILLE_CASE * 0.5, cellule.y * TAILLE_CASE + TAILLE_CASE * 0.5)
	if _sprite != null:
		# apparence adaptée au monde (forêt / désert / volcan)
		for nom in ["allume_a", "allume_b", "eteint"]:
			_tex[nom] = p_stage.texture_objet("laser_" + nom)
	if orientation == "v":
		_sprite.rotation_degrees = 90.0
	_flash = 0.0
	_t = fposmod(phase, duree_allume + duree_eteint)
	_appliquer(false)


func _process(delta: float) -> void:
	if _flash > 0.0:
		_flash = maxf(0.0, _flash - delta)
	_t = fposmod(_t + delta, duree_allume + duree_eteint)
	_appliquer(true)
	if allume and stage != null and stage.etat == "jeu" and stage._bobo != null and stage._bobo.cellule == cellule:
		stage.blesser(Vector2i.ZERO)


func _appliquer(avec_son: bool) -> void:
	var nouvel := _t < duree_allume
	if nouvel != allume:
		allume = nouvel
		if allume:
			_flash = 0.12  # petit éclat à l'allumage (halo renforcé)
		if avec_son and _proche_bobo(4):
			Audio.jouer("laser", -8.0)
	allume = nouvel
	_lumiere.visible = allume
	if allume:
		# halo corail qui pulse + éclat bref à l'allumage
		_lumiere.energy = 0.72 + 0.20 * (0.5 + 0.5 * sin(_t * 24.0)) + (0.9 if _flash > 0.0 else 0.0)
		_sprite.texture = _tex["allume_a"] if fmod(_t, 0.22) < 0.11 else _tex["allume_b"]
		var b := 1.0 + (0.25 if _flash > 0.0 else 0.0)
		_sprite.modulate = Color(b, b, b)
	else:
		_lumiere.energy = 0.0
		_sprite.texture = _tex["eteint"]
		_sprite.modulate = Color.WHITE


func _proche_bobo(d: int) -> bool:
	return stage != null and stage._bobo != null and Pathfinder.distance_manhattan(cellule, stage._bobo.cellule) <= d
