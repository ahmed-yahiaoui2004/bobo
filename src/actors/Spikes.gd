class_name Spikes
extends Node2D
## Piège à pointes : cycle repos → pré-alerte (LED rouge clignotante) → pointes sorties → repos.
## Toucher une pointe sortie retire une vie (stage.blesser).

const TAILLE_CASE := 64.0

var stage: Stage
var cellule := Vector2i.ZERO
var duree_repos := 1.4
var duree_alerte := 0.5
var duree_sortie := 0.6
var etat := "repos"  # "repos" | "alerte" | "sorti"

var _t := 0.0
var _sprite: Sprite2D
var _tex := {}


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	for nom in ["repos", "alerte_a", "alerte_b", "sorti"]:
		_tex[nom] = load("res://assets/sprites/objets/pointes_%s.png" % nom)
	_sprite.texture = _tex["repos"]


func initialiser(p_stage: Stage, p_cellule: Vector2i, phase: float) -> void:
	stage = p_stage
	cellule = p_cellule
	position = Vector2(cellule.x * TAILLE_CASE + TAILLE_CASE * 0.5, cellule.y * TAILLE_CASE + TAILLE_CASE * 0.5)
	if _sprite != null:
		# apparence adaptée au monde (forêt / désert / volcan)
		for nom in ["repos", "alerte_a", "alerte_b", "sorti"]:
			_tex[nom] = p_stage.texture_objet("pointes_" + nom)
	_t = fposmod(phase, _cycle())
	_appliquer()


func _cycle() -> float:
	return duree_repos + duree_alerte + duree_sortie


func _process(delta: float) -> void:
	_t = fposmod(_t + delta, _cycle())
	_appliquer()
	if etat == "sorti" and stage != null and stage.etat == "jeu" and stage._bobo != null and stage._bobo.cellule == cellule:
		stage.blesser(Vector2i.ZERO)


func _appliquer() -> void:
	var nouvel := "repos"
	if _t < duree_repos:
		nouvel = "repos"
	elif _t < duree_repos + duree_alerte:
		nouvel = "alerte"
	else:
		nouvel = "sorti"

	if nouvel != etat:
		etat = nouvel
		if etat == "alerte" and _proche_bobo(4):
			Audio.jouer("pointes_alerte", -6.0)
		elif etat == "sorti" and _proche_bobo(3):
			Audio.jouer("pointes_sortie", -4.0)

	if etat == "repos":
		_sprite.texture = _tex["repos"]
	elif etat == "alerte":
		_sprite.texture = _tex["alerte_a"] if fmod(_t, 0.18) < 0.09 else _tex["alerte_b"]
	else:
		_sprite.texture = _tex["sorti"]


func _proche_bobo(d: int) -> bool:
	return stage != null and stage._bobo != null and Pathfinder.distance_manhattan(cellule, stage._bobo.cellule) <= d
