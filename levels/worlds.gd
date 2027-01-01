class_name Worlds
extends RefCounted
## Définition des 3 mondes et des 15 stages de BOBO (voir PROJECT.md — tableau des 15 stages).
## Chaque stage est un dictionnaire de configuration directement utilisable par Stage.gd.

const MONDES := [
	{
		"id": 0, "nom": "AUBE", "sous_titre": "Monde 1",
		"couleur": Color(1.0, 0.78, 0.34), "musique": "musique_monde1",
		"theme": "foret", "environnement": "Forêt",
		"description": "Forêt à l'aube : premiers pas dans le noir, ombres rares.",
	},
	{
		"id": 1, "nom": "CRÉPUSCULE", "sous_titre": "Monde 2",
		"couleur": Color(1.0, 0.36, 0.76), "musique": "musique_monde2",
		"theme": "desert", "environnement": "Désert",
		"description": "Désert crépusculaire : gardiens, engrenages, ombres nombreuses.",
	},
	{
		"id": 2, "nom": "ÉCLIPSE", "sous_titre": "Monde 3",
		"couleur": Color(0.64, 0.52, 1.0), "musique": "musique_monde3",
		"theme": "volcan", "environnement": "Volcan",
		"description": "Volcan en éclipse : lasers, vitesse accrue, Le Réveil de l'Ombre.",
	},
]

static var _stages: Array = []


static func _e(p: int, c: int, g: int) -> Dictionary:
	return {"patrouilleur": p, "chasseur": c, "gardien": g}


static func _o(pointes: int, lasers: int, blocs: int, portes: int) -> Dictionary:
	return {"pointes": pointes, "lasers": lasers, "blocs": blocs, "portes": portes}


static func stages() -> Array:
	if _stages.is_empty():
		_stages = [
			# --- Monde 1 : AUBE --------------------------------------------------------
			{"id": "1-1", "monde": 0, "numero": 1, "taille": Vector2i(21, 15), "coeurs": 3, "boucles": 0.00,
				"ennemis": _e(0, 0, 0), "renforts": [], "obstacles": _o(0, 0, 0, 0), "coef_vitesse": 1.0},
			{"id": "1-2", "monde": 0, "numero": 2, "taille": Vector2i(23, 15), "coeurs": 3, "boucles": 0.02,
				"ennemis": _e(1, 0, 0), "renforts": ["patrouilleur"], "obstacles": _o(0, 0, 0, 0), "coef_vitesse": 1.0},
			{"id": "1-3", "monde": 0, "numero": 3, "taille": Vector2i(25, 17), "coeurs": 3, "boucles": 0.03,
				"ennemis": _e(1, 1, 0), "renforts": ["patrouilleur", "chasseur"], "obstacles": _o(0, 0, 0, 0), "coef_vitesse": 1.0},
			{"id": "1-4", "monde": 0, "numero": 4, "taille": Vector2i(25, 17), "coeurs": 4, "boucles": 0.03,
				"ennemis": _e(2, 1, 0), "renforts": ["patrouilleur", "chasseur"], "obstacles": _o(0, 0, 0, 0), "coef_vitesse": 1.0},
			{"id": "1-5", "monde": 0, "numero": 5, "taille": Vector2i(27, 19), "coeurs": 4, "boucles": 0.05,
				"ennemis": _e(2, 1, 0), "renforts": ["patrouilleur", "chasseur"], "obstacles": _o(2, 0, 0, 0), "coef_vitesse": 1.0},
			# --- Monde 2 : CRÉPUSCULE --------------------------------------------------
			{"id": "2-1", "monde": 1, "numero": 1, "taille": Vector2i(29, 21), "coeurs": 4, "boucles": 0.06,
				"ennemis": _e(2, 1, 1), "renforts": ["patrouilleur", "chasseur"], "obstacles": _o(0, 0, 0, 0), "coef_vitesse": 1.0},
			{"id": "2-2", "monde": 1, "numero": 2, "taille": Vector2i(31, 21), "coeurs": 4, "boucles": 0.06,
				"ennemis": _e(2, 1, 1), "renforts": ["patrouilleur", "chasseur"], "obstacles": _o(0, 0, 2, 0), "coef_vitesse": 1.0},
			{"id": "2-3", "monde": 1, "numero": 3, "taille": Vector2i(33, 23), "coeurs": 5, "boucles": 0.07,
				"ennemis": _e(2, 2, 1), "renforts": ["patrouilleur", "chasseur"], "obstacles": _o(3, 0, 0, 0), "coef_vitesse": 1.0},
			{"id": "2-4", "monde": 1, "numero": 4, "taille": Vector2i(35, 25), "coeurs": 5, "boucles": 0.07,
				"ennemis": _e(3, 2, 1), "renforts": ["patrouilleur", "chasseur"], "obstacles": _o(0, 0, 0, 1), "coef_vitesse": 1.0},
			{"id": "2-5", "monde": 1, "numero": 5, "taille": Vector2i(37, 25), "coeurs": 5, "boucles": 0.08,
				"ennemis": _e(3, 2, 2), "renforts": ["patrouilleur", "chasseur"], "obstacles": _o(2, 0, 2, 1), "coef_vitesse": 1.0},
			# --- Monde 3 : ÉCLIPSE ------------------------------------------------------
			{"id": "3-1", "monde": 2, "numero": 1, "taille": Vector2i(39, 27), "coeurs": 5, "boucles": 0.10,
				"ennemis": _e(3, 2, 2), "renforts": ["chasseur", "patrouilleur"], "obstacles": _o(0, 2, 0, 0), "coef_vitesse": 1.0},
			{"id": "3-2", "monde": 2, "numero": 2, "taille": Vector2i(41, 27), "coeurs": 5, "boucles": 0.10,
				"ennemis": _e(3, 3, 2), "renforts": ["chasseur", "patrouilleur"], "obstacles": _o(0, 2, 2, 0), "coef_vitesse": 1.0},
			{"id": "3-3", "monde": 2, "numero": 3, "taille": Vector2i(41, 29), "coeurs": 5, "boucles": 0.11,
				"ennemis": _e(4, 3, 2), "renforts": ["chasseur", "patrouilleur"], "obstacles": _o(3, 2, 0, 1), "coef_vitesse": 1.0},
			{"id": "3-4", "monde": 2, "numero": 4, "taille": Vector2i(43, 31), "coeurs": 6, "boucles": 0.11,
				"ennemis": _e(4, 4, 2), "renforts": ["chasseur", "patrouilleur"], "obstacles": _o(3, 2, 2, 1), "coef_vitesse": 1.12},
			{"id": "3-5", "monde": 2, "numero": 5, "taille": Vector2i(45, 33), "coeurs": 6, "boucles": 0.12,
				"ennemis": _e(5, 4, 3), "renforts": ["chasseur", "patrouilleur"], "obstacles": _o(4, 3, 3, 2), "coef_vitesse": 1.15},
		]
	return _stages


static func nombre_stages() -> int:
	return stages().size()


static func nombre_mondes() -> int:
	return MONDES.size()


static func monde(id: int) -> Dictionary:
	return MONDES[clampi(id, 0, MONDES.size() - 1)]


static func get_stage(index: int) -> Dictionary:
	return stages()[clampi(index, 0, stages().size() - 1)]


static func index_par_id(id: String) -> int:
	for i in stages().size():
		if stages()[i]["id"] == id:
			return i
	return -1


## Configuration prête pour Stage.construire() (avec la graine demandée).
static func config_pour(index: int, seed_override: int = 0) -> Dictionary:
	var s: Dictionary = get_stage(index).duplicate(true)
	s["seed"] = seed_override
	# dernier stage de chaque monde (x-5) : après le portail, arène de boss (fin de monde)
	s["boss"] = str(s.get("id", "")).ends_with("-5")
	return s


## Index (0..4) des stages d'un monde.
static func index_monde(monde_id: int) -> Array[int]:
	var res: Array[int] = []
	for i in stages().size():
		if int(stages()[i]["monde"]) == monde_id:
			res.append(i)
	return res
