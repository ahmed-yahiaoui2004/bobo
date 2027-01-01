class_name Robot
extends Node2D
## Bobo — déplacement fluide case par case sur la grille du labyrinthe.
## Entrées : clavier / manette / joystick (via Stage) et tap-to-move A* (chemin fourni par Stage).

signal cellule_changee(cellule: Vector2i)
signal deplacement_termine(cellule: Vector2i)

const TAILLE_CASE := 64.0
const VITESSE_CASES := 7.5
const DOSSIER := "res://assets/sprites/bobo/"
const AMP_MARCHE := 1.0  # intensité des animations de marche (0.5 = « sobre », 1.0 = « marquée »)

var grille: Grid
var cellule := Vector2i.ZERO
var en_mouvement := false
var bloque := false  # vrai pendant les états bloquants (fin de stage…)
var vitesse_mult := 1.0  # multiplicateur de vitesse (1.0 = vitesse normale)
var theme_monde := "foret"  # forêt / désert / volcan : particules de pas adaptées

var _textures := {}
var _sprite: Sprite2D
var _direction := "down"
var _pose := "idle"
var _depart_px := Vector2.ZERO
var _arrivee_px := Vector2.ZERO
var _t := 0.0
var _duree := 0.0
var _chemin: Array[Vector2i] = []
var _direction_voulue := Vector2i.ZERO
var _bloques: Dictionary = {}
var _pose_forcee := ""
var _effets: EffetsBiome
var _pas_impair := false      # alterne walk1 / walk2 d'un pas à l'autre
var _passage_fait := false    # particules de passage déclenchées une fois par pas
var _dir_pas := Vector2i.ZERO
var _pulsation := 0.0         # pulsation de la lanterne au rythme des pas (0..0,30)
var _rng_son := RandomNumberGenerator.new()  # petite variation de hauteur des pas


func _ready() -> void:
	# particules de pas (dessinées derrière Bobo, en coordonnées monde)
	_effets = EffetsBiome.new()
	_effets.name = "Effets"
	add_child(_effets)
	_effets.definir_theme(theme_monde)
	_rng_son.randomize()
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	_charger_textures()
	_appliquer_pose("idle")


## Monde du stage (forêt / désert / volcan) : règle les particules de pas.
func definir_monde(theme: String) -> void:
	theme_monde = theme
	if _effets != null:
		_effets.definir_theme(theme)
		_effets.effacer()


func _charger_textures() -> void:
	for d in ["down", "up", "left", "right"]:
		for p in ["idle", "walk1", "walk2", "flash", "hurt"]:
			_textures["%s_%s" % [d, p]] = load(DOSSIER + "bobo_%s_%s.png" % [d, p])


static func centre_px(c: Vector2i) -> Vector2:
	return Vector2(c.x * TAILLE_CASE + TAILLE_CASE * 0.5, c.y * TAILLE_CASE + TAILLE_CASE * 0.5)


func initialiser(p_grille: Grid, p_depart: Vector2i) -> void:
	grille = p_grille
	cellule = p_depart
	position = centre_px(p_depart)
	en_mouvement = false
	bloque = false
	_chemin.clear()
	_direction_voulue = Vector2i.ZERO
	_bloques.clear()
	_pose_forcee = ""
	_pose = "idle"
	_pas_impair = false
	_passage_fait = false
	_dir_pas = Vector2i.ZERO
	_pulsation = 0.0
	_reinitialiser_sprite()
	if _effets != null:
		_effets.effacer()
	_appliquer_pose("idle")


func definir_bloques(bloques: Dictionary) -> void:
	_bloques = bloques


func demander_direction(dir: Vector2i) -> void:
	if bloque:
		return
	_direction_voulue = dir
	if dir == Vector2i.ZERO:
		return
	if not en_mouvement and _chemin.is_empty():
		_essayer_pas(dir)


func effacer_direction() -> void:
	_direction_voulue = Vector2i.ZERO


func suivre_chemin(chemin: Array[Vector2i]) -> void:
	if bloque:
		return
	_chemin.clear()
	if chemin.size() < 2:
		return
	for i in range(1, chemin.size()):
		_chemin.append(chemin[i])
	_direction_voulue = Vector2i.ZERO
	if not en_mouvement:
		_pas_suivant()


func arreter() -> void:
	_chemin.clear()
	_direction_voulue = Vector2i.ZERO


## Force une pose (ex. « flash », « hurt ») ; "" = pose normale.
func forcer_pose(pose: String) -> void:
	_pose_forcee = pose
	if not en_mouvement:
		_appliquer_pose(pose if pose != "" else "idle")


func _essayer_pas(dir: Vector2i) -> void:
	if grille == null or bloque or en_mouvement:
		return
	var cible: Vector2i = cellule + dir
	if grille.est_ouvert(cible) and not _bloques.has(cible):
		_demarrer_pas(cible)


func _pas_suivant() -> void:
	while not _chemin.is_empty():
		var cible: Vector2i = _chemin.pop_front()
		if absi(cible.x - cellule.x) + absi(cible.y - cellule.y) == 1 and grille.est_ouvert(cible) and not _bloques.has(cible):
			_demarrer_pas(cible)
			return
	_chemin.clear()


func _demarrer_pas(cible: Vector2i) -> void:
	var delta: Vector2i = cible - cellule
	if delta.x > 0:
		_direction = "right"
	elif delta.x < 0:
		_direction = "left"
	elif delta.y > 0:
		_direction = "down"
	else:
		_direction = "up"
	_depart_px = position
	_arrivee_px = centre_px(cible)
	cellule = cible
	_duree = 1.0 / (VITESSE_CASES * maxf(0.1, vitesse_mult))
	_t = 0.0
	en_mouvement = true
	# contact du pas : particules du biome derrière le pied arrière (purement visuel)
	_dir_pas = delta
	_passage_fait = false
	_pas_impair = not _pas_impair
	if _effets != null:
		_effets.contact_pas(position, delta)
	# SFX de pas du monde (2 variantes en alternance : A / B) avec petite variation de hauteur ±4 %
	Audio.jouer("pas_%s_%s" % [theme_monde, "b" if _pas_impair else "a"], -14.0, _rng_son.randf_range(0.96, 1.04))
	cellule_changee.emit(cellule)


## Recul d'une case (dégât) : seulement à l'arrêt, si la case est libre.
func reculer(dir: Vector2i) -> void:
	if dir == Vector2i.ZERO or grille == null or en_mouvement or bloque:
		return
	var cible: Vector2i = cellule + dir
	if grille.est_ouvert(cible) and not _bloques.has(cible):
		_chemin.clear()
		_demarrer_pas(cible)


func _process(delta: float) -> void:
	if en_mouvement:
		_t += delta
		var p := clampf(_t / _duree, 0.0, 1.0)
		var e := p * p * (3.0 - 2.0 * p)
		position = _depart_px.lerp(_arrivee_px, e)
		if p >= 0.5 and not _passage_fait:
			_passage_fait = true
			if _effets != null:
				_effets.passage_pas(position, _dir_pas)
		if _pose_forcee == "":
			_animer_marche(p)
		else:
			_reinitialiser_sprite()
			_pulsation = 0.0
		if p >= 1.0:
			position = _arrivee_px
			en_mouvement = false
			deplacement_termine.emit(cellule)
			if not _chemin.is_empty():
				_pas_suivant()
			elif _direction_voulue != Vector2i.ZERO:
				_essayer_pas(_direction_voulue)
	else:
		_reinitialiser_sprite()
		_pulsation = 0.0
		if not bloque:
			if _pose_forcee != "":
				_appliquer_pose(_pose_forcee)
			elif _direction_voulue != Vector2i.ZERO and _chemin.is_empty():
				_essayer_pas(_direction_voulue)
			else:
				_appliquer_pose("idle")


## Animation de marche (purement visuelle ; la position logique ne change pas) :
## cycle en 4 temps (contact walk1/walk2 ↔ passage idle), rebond, étirement/écrasement,
## léger penché vers l'avant en profil. `osc` = +1 au contact, -1 au passage.
func _animer_marche(p: float) -> void:
	var osc := cos(TAU * p)
	var pose := ("walk1" if not _pas_impair else "walk2") if osc >= 0.0 else "idle"
	_appliquer_pose(pose)
	if _sprite == null:
		return
	var a := AMP_MARCHE
	var sy := 1.0 + 0.045 * osc * a
	var sx := 1.0 - 0.030 * osc * a
	var decal := -2.0 * osc * a
	var penche := (2.1 + 1.1 * osc) * a
	var rot := 0.0
	if _direction == "left":
		rot = -penche
	elif _direction == "right":
		rot = penche
	_sprite.rotation_degrees = rot
	_sprite.scale = Vector2(sx, sy)
	# ancre basse : les pieds restent au sol malgré l'étirement autour du centre du sprite
	_sprite.position = Vector2(0.0, decal - (sy - 1.0) * 21.0)
	_pulsation = maxf(0.0, osc) * 0.30


func _reinitialiser_sprite() -> void:
	if _sprite == null:
		return
	_sprite.position = Vector2.ZERO
	_sprite.rotation_degrees = 0.0
	_sprite.scale = Vector2.ONE


## Pulsation de la lanterne au rythme des pas (0..0,30) — lue par le Stage.
func pulsation_lanterne() -> float:
	return _pulsation


## Direction de déplacement / regard en vecteur de case (pour viser Pistolet et Givre).
func direction_case() -> Vector2i:
	match _direction:
		"up":
			return Vector2i(0, -1)
		"down":
			return Vector2i(0, 1)
		"left":
			return Vector2i(-1, 0)
	return Vector2i(1, 0)


func _appliquer_pose(pose: String) -> void:
	if pose == _pose and _sprite.texture != null:
		return
	_pose = pose
	var cle := "%s_%s" % [_direction, pose]
	if _textures.has(cle):
		_sprite.texture = _textures[cle]
