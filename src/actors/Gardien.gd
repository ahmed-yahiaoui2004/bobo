class_name Gardien
extends Sentinel
## Gardien : monte la garde autour d'un cœur de lumière (ronde + petites pauses),
## s'active quand Bobo approche (≤ 4 cases en ligne de vue, ou ≤ 2 cases), le poursuit
## brièvement puis retourne à son cœur. Activation : ≤ 2 cases ou ≤ 4 cases en ligne de vue.

const PORTEE_ACTIVATION := 4
const ABANDON := 2.6

var coeur_cellule := Vector2i(-1, -1)
var etat := "garde"  # "garde" | "poursuite" | "patrouille"
var _invisible_depuis := 0.0
var _attente := 0.0
var _garde_active := true


func _init() -> void:
	type_ennemi = "gardien"
	vitesse = 2.1


func _preparer() -> void:
	etat = "garde" if coeur_cellule.x >= 0 else "patrouille"
	_invisible_depuis = 0.0
	_attente = 0.0
	_garde_active = coeur_cellule.x >= 0


## Appelé par le Stage quand un cœur est ramassé : le gardien perd sa garde et patrouille.
func sur_coeur_disparu(cellule_coeur: Vector2i) -> void:
	if cellule_coeur != coeur_cellule:
		return
	_garde_active = false
	_attente = 0.0
	if etat == "garde":
		etat = "patrouille"
		if not en_mouvement and etourdi <= 0.0 and apparition <= 0.0:
			_choisir_et_partir()


func detecte_bobo() -> bool:
	if stage == null or stage._bobo == null:
		return false
	var cible: Vector2i = stage._bobo.cellule
	var d: int = Pathfinder.distance_manhattan(cellule, cible)
	if d <= 2:
		return true
	return d <= PORTEE_ACTIVATION and Chasseur.ligne_de_vue(grille, cellule, cible)


func _process_special(delta: float) -> void:
	if stage == null or stage._bobo == null or stage.etat != "jeu":
		return
	var detecte := detecte_bobo()
	if detecte:
		_invisible_depuis = 0.0
		_attente = 0.0
		if etat != "poursuite":
			etat = "poursuite"
			Audio.jouer("ennemi_alerte", -4.0)
		elif not en_mouvement:
			_choisir_et_partir()
		return
	if etat == "poursuite":
		_invisible_depuis += delta
		if _invisible_depuis >= ABANDON:
			etat = "garde" if _garde_active else "patrouille"
			_invisible_depuis = 0.0
			if not en_mouvement:
				_choisir_et_partir()
		return
	if _attente > 0.0:
		_attente -= delta
		if _attente <= 0.0 and not en_mouvement:
			_choisir_et_partir()


func _sur_arrivee() -> void:
	if etat == "garde" and _garde_active and not detecte_bobo():
		if Pathfinder.distance_manhattan(cellule, coeur_cellule) <= 1:
			_attente = rng.randf_range(0.6, 1.2)
			return
	super._sur_arrivee()


func choisir_case() -> Vector2i:
	if etat == "garde" and _attente > 0.0:
		return Vector2i(-1, -1)
	if etat == "poursuite" and stage != null and stage._bobo != null:
		var chemin: Array[Vector2i] = Pathfinder.astar(grille, cellule, stage._bobo.cellule, stage.cases_bloquees())
		if chemin.size() >= 2:
			return chemin[1]
		return Vector2i(-1, -1)
	if etat == "garde" and _garde_active and coeur_cellule.x >= 0:
		return _case_de_garde()
	return super.choisir_case()


## Ronde autour du cœur : choisit une case proche du cœur (différente de la précédente) et y va par A*.
func _case_de_garde() -> Vector2i:
	var cibles: Array[Vector2i] = [coeur_cellule]
	for v in grille.voisins_ouverts(coeur_cellule):
		cibles.append(v)
	var candidats: Array[Vector2i] = []
	for c in cibles:
		if c != cellule and grille.est_ouvert(c):
			candidats.append(c)
	if candidats.is_empty():
		return Vector2i(-1, -1)
	var preferes: Array[Vector2i] = []
	for c in candidats:
		if c != precedente:
			preferes.append(c)
	if not preferes.is_empty():
		candidats = preferes
	var cible: Vector2i = candidats[rng.randi_range(0, candidats.size() - 1)]
	var chemin: Array[Vector2i] = Pathfinder.astar(grille, cellule, cible)
	if chemin.size() >= 2:
		return chemin[1]
	return Vector2i(-1, -1)


# --- animations : le Gardien ne flotte pas, il « respire » (échelle du sprite) et son cœur pulse ---
func _amplitude_flottement() -> float:
	return 0.0


func _amplitude_respiration() -> float:
	return 0.05