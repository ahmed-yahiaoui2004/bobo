class_name Chasseur
extends Sentinel
## Chasseur : patrouille, détecte Bobo (~6 cases en ligne de vue, ou ≤ 2 cases au bruit),
## le poursuit avec A*, abandonne après 3 s sans le voir et retourne patrouiller.
## Le mode furtif de Bobo l'aveugle (détection au contact très proche seulement).

const PORTEE_VUE := 6
const PORTEE_BRUIT := 2
const ABANDON := 3.0

var etat := "patrouille"  # "patrouille" | "poursuite"
var _invisible_depuis := 0.0


func _init() -> void:
	type_ennemi = "chasseur"
	vitesse = 2.4


func _preparer() -> void:
	etat = "patrouille"
	_invisible_depuis = 0.0


func _process_special(delta: float) -> void:
	if stage == null or stage._bobo == null or stage.etat != "jeu":
		return
	var detecte := detecte_bobo()
	if detecte:
		_invisible_depuis = 0.0
		_derniere_case_bobo = stage._bobo.cellule
		if etat != "poursuite":
			etat = "poursuite"
			Audio.jouer("ennemi_alerte")
		elif not en_mouvement:
			_choisir_et_partir()
	elif etat == "poursuite":
		_invisible_depuis += delta
		if _invisible_depuis >= ABANDON and not en_mouvement:
			etat = "patrouille"
			_invisible_depuis = 0.0
			_choisir_et_partir()


func detecte_bobo() -> bool:
	if stage == null or stage._bobo == null:
		return false
	var cible: Vector2i = stage._bobo.cellule
	var d: int = Pathfinder.distance_manhattan(cellule, cible)
	if stage.furtif_actif:
		return d <= 1
	if d <= PORTEE_BRUIT:
		return true
	if d <= PORTEE_VUE and ligne_de_vue(grille, cellule, cible):
		return true
	return false


## Ligne de vue dans les couloirs : même ligne / colonne et toutes les cases intermédiaires ouvertes.
static func ligne_de_vue(g: Grid, a: Vector2i, b: Vector2i) -> bool:
	if a.x == b.x:
		var pas := 1 if b.y > a.y else -1
		for y in range(a.y + pas, b.y + pas, pas):
			if not g.est_ouvert(Vector2i(a.x, y)):
				return false
		return true
	if a.y == b.y:
		var pas2 := 1 if b.x > a.x else -1
		for x in range(a.x + pas2, b.x + pas2, pas2):
			if not g.est_ouvert(Vector2i(x, a.y)):
				return false
		return true
	return false


func choisir_case() -> Vector2i:
	if etat == "poursuite" and stage != null and stage._bobo != null:
		if _invisible_depuis >= ABANDON:
			etat = "patrouille"
		else:
			var bloques: Dictionary = stage.cases_bloquees()
			var cible: Vector2i = stage._bobo.cellule
			var chemin: Array[Vector2i] = Pathfinder.astar(grille, cellule, cible, bloques)
			if chemin.size() >= 2:
				return chemin[1]
			if _derniere_case_bobo.x >= 0 and _derniere_case_bobo != cellule:
				var ch2: Array[Vector2i] = Pathfinder.astar(grille, cellule, _derniere_case_bobo, bloques)
				if ch2.size() >= 2:
					return ch2[1]
			# sur la dernière case connue et Bobo reste invisible : on attend l'abandon
			if _invisible_depuis > 0.0:
				return Vector2i(-1, -1)
	return super.choisir_case()
