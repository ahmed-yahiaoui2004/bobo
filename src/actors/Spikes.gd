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
var _lumiere: PointLight2D
var _tex := {}


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	for nom in ["repos", "alerte_a", "alerte_b", "sorti"]:
		_tex[nom] = load("res://assets/sprites/objets/pointes_%s.png" % nom)
	_sprite.texture = _tex["repos"]
	# halo d'alerte (ambre clignotant en pré-alerte, corail quand les pointes sont sorties)
	_lumiere = PointLight2D.new()
	_lumiere.name = "Halo"
	_lumiere.texture = load("res://assets/sprites/fx/lumiere_flash.png")
	_lumiere.texture_scale = 0.85
	_lumiere.color = Color(1.0, 0.72, 0.35)
	_lumiere.energy = 0.0
	_lumiere.shadow_enabled = false
	_lumiere.visible = false
	add_child(_lumiere)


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

	var clignote := fmod(_t, 0.18) < 0.09
	if etat == "repos":
		_sprite.texture = _tex["repos"]
		_sprite.modulate = Color.WHITE
	elif etat == "alerte":
		_sprite.texture = _tex["alerte_a"] if clignote else _tex["alerte_b"]
		_sprite.modulate = Color(1.15, 1.15, 1.1) if clignote else Color.WHITE
	else:
		_sprite.texture = _tex["sorti"]
		# petite étincelle au moment où les pointes jaillissent
		var k := clampf((_t - duree_repos - duree_alerte) / 0.12, 0.0, 1.0)
		_sprite.modulate = Color(1.0 + 0.30 * (1.0 - k), 1.0 + 0.22 * (1.0 - k), 1.0 + 0.20 * (1.0 - k))
	# halo : clignotant en pré-alerte (ambre), pulsé une fois sorti (corail)
	if _lumiere != null:
		if etat == "alerte":
			_lumiere.visible = true
			_lumiere.color = Color(1.0, 0.72, 0.35)
			_lumiere.energy = 0.95 if clignote else 0.30
		elif etat == "sorti":
			_lumiere.visible = true
			_lumiere.color = Color(1.0, 0.36, 0.42)
			_lumiere.energy = 0.80 + 0.25 * sin(_t * 26.0)
		else:
			_lumiere.visible = false
			_lumiere.energy = 0.0


func _proche_bobo(d: int) -> bool:
	return stage != null and stage._bobo != null and Pathfinder.distance_manhattan(cellule, stage._bobo.cellule) <= d
