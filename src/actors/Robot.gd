class_name Robot
extends Node2D
## Bobo — déplacement fluide case par case sur la grille du labyrinthe.
## Entrées : clavier / manette / joystick (via Stage) et tap-to-move A* (chemin fourni par Stage).

signal cellule_changee(cellule: Vector2i)
signal deplacement_termine(cellule: Vector2i)

const TAILLE_CASE := 64.0
const VITESSE_CASES := 7.5
const DOSSIER := "res://assets/sprites/bobo/"

var grille: Grid
var cellule := Vector2i.ZERO
var en_mouvement := false
var bloque := false  # vrai pendant les états bloquants (fin de stage…)
var vitesse_mult := 1.0  # multiplicateur de vitesse (mode furtif : 0.85)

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


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	_charger_textures()
	_appliquer_pose("idle")


func _charger_textures() -> void:
	for d in ["down", "up", "left", "right"]:
		for p in ["idle", "walk1", "walk2", "flash", "stealth", "hurt"]:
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


## Force une pose (ex. « flash », « hurt », « stealth ») ; "" = pose normale.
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
		if _pose_forcee == "":
			_appliquer_pose("walk1" if p < 0.5 else "walk2")
		if p >= 1.0:
			position = _arrivee_px
			en_mouvement = false
			deplacement_termine.emit(cellule)
			if not _chemin.is_empty():
				_pas_suivant()
			elif _direction_voulue != Vector2i.ZERO:
				_essayer_pas(_direction_voulue)
	elif not bloque:
		if _pose_forcee != "":
			_appliquer_pose(_pose_forcee)
		elif _direction_voulue != Vector2i.ZERO and _chemin.is_empty():
			_essayer_pas(_direction_voulue)
		else:
			_appliquer_pose("idle")


func _appliquer_pose(pose: String) -> void:
	if pose == _pose and _sprite.texture != null:
		return
	_pose = pose
	var cle := "%s_%s" % [_direction, pose]
	if _textures.has(cle):
		_sprite.texture = _textures[cle]
