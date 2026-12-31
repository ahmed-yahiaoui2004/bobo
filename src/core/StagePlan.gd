class_name StagePlan
extends RefCounted
## Génère le plan complet d'un stage : labyrinthe, départ, sortie, cœurs de lumière et obstacles placés
## (pointes, lasers, blocs mobiles, portes + leviers). Logique pure, testable en headless.
##
## Règles de placement :
##  - aucun obstacle sur le départ, la sortie, un cœur ou un autre obstacle ;
##  - pointes / lasers / blocs dans des couloirs, à distance ≥ 3 ou 4 cases du départ ;
##  - portes sur le chemin vers un cœur / la sortie, chacune avec un levier accessible portes fermées ;
##  - faisabilité : portes fermées → tous les leviers accessibles ; portes ouvertes → cœurs + sortie accessibles.


static func generer(config: Dictionary, rng: RandomNumberGenerator) -> Dictionary:
	var taille: Vector2i = config.get("taille", Vector2i(21, 15))
	var grille: Grid = MazeGenerator.generer(taille.x, taille.y, rng, config.get("boucles", 0.04))
	var info: Dictionary = MazeGenerator.placer_depart_et_sortie(grille, rng)
	var depart: Vector2i = info["depart"]
	var sortie: Vector2i = info["sortie"]
	var nb_coeurs: int = clampi(int(config.get("coeurs", 3)), 1, 6)
	var coeurs: Array[Vector2i] = MazeGenerator.placer_coeurs(grille, nb_coeurs, depart, sortie, rng)

	var plan := {
		"grille": grille, "depart": depart, "sortie": sortie, "coeurs": coeurs,
		"pointes": [], "lasers": [], "blocs": [], "portes": [], "leviers": [],
	}
	var obs: Dictionary = config.get("obstacles", {})
	var dist: Dictionary = Pathfinder.bfs_distances(grille, depart)
	var reserves := {depart: true, sortie: true}
	for c in coeurs:
		reserves[c] = true

	_placer_portes(plan, int(obs.get("portes", 0)), rng, reserves)
	_placer_pointes(plan, int(obs.get("pointes", 0)), rng, reserves, dist)
	_placer_lasers(plan, int(obs.get("lasers", 0)), rng, reserves, dist)
	_placer_blocs(plan, int(obs.get("blocs", 0)), rng, reserves, dist)
	return plan


## Type de couloir d'une case : "h" (voisins gauche+droite), "v" (haut+bas) ou "" (virage, impasse, jonction).
static func type_couloir(g: Grid, c: Vector2i) -> String:
	var gauche := g.est_ouvert(c + Vector2i(-1, 0))
	var droite := g.est_ouvert(c + Vector2i(1, 0))
	var haut := g.est_ouvert(c + Vector2i(0, -1))
	var bas := g.est_ouvert(c + Vector2i(0, 1))
	if gauche and droite:
		return "h"
	if haut and bas:
		return "v"
	return ""


static func _tirage(rng: RandomNumberGenerator, candidats: Array) -> Variant:
	if candidats.is_empty():
		return null
	return candidats[rng.randi_range(0, candidats.size() - 1)]


static func _placer_pointes(plan: Dictionary, nb: int, rng: RandomNumberGenerator,
		reserves: Dictionary, dist: Dictionary) -> void:
	if nb <= 0:
		return
	var grille: Grid = plan["grille"]
	var candidats: Array[Vector2i] = []
	for c in grille.cellules_ouvertes():
		if reserves.has(c) or dist.get(c, 0) < 3:
			continue
		if type_couloir(grille, c) != "" and grille.voisins_ouverts(c).size() == 2:
			candidats.append(c)
	for i in nb:
		var c = _tirage(rng, candidats)
		if c == null:
			break
		candidats.erase(c)
		plan["pointes"].append(c)
		reserves[c] = true


static func _placer_lasers(plan: Dictionary, nb: int, rng: RandomNumberGenerator,
		reserves: Dictionary, dist: Dictionary) -> void:
	if nb <= 0:
		return
	var grille: Grid = plan["grille"]
	var candidats: Array[Dictionary] = []
	for c in grille.cellules_ouvertes():
		if reserves.has(c) or dist.get(c, 0) < 4:
			continue
		var t := type_couloir(grille, c)
		if t != "":
			candidats.append({"cellule": c, "orientation": t})
	for i in nb:
		var choix = _tirage(rng, candidats)
		if choix == null:
			break
		candidats.erase(choix)
		plan["lasers"].append(choix)
		reserves[choix["cellule"]] = true


static func _placer_blocs(plan: Dictionary, nb: int, rng: RandomNumberGenerator,
		reserves: Dictionary, dist: Dictionary) -> void:
	if nb <= 0:
		return
	var grille: Grid = plan["grille"]
	var candidats: Array[Dictionary] = []
	# rails horizontaux de 2 cases
	for y in grille.hauteur:
		for x in grille.largeur - 1:
			var a := Vector2i(x, y)
			var b := Vector2i(x + 1, y)
			if grille.est_ouvert(a) and grille.est_ouvert(b) \
					and not reserves.has(a) and not reserves.has(b) \
					and dist.get(a, 0) >= 4 and dist.get(b, 0) >= 4 \
					and type_couloir(grille, a) == "h" and type_couloir(grille, b) == "h":
				candidats.append({"cases": [a, b]})
	# rails verticaux de 2 cases
	for x in grille.largeur:
		for y in grille.hauteur - 1:
			var a := Vector2i(x, y)
			var b := Vector2i(x, y + 1)
			if grille.est_ouvert(a) and grille.est_ouvert(b) \
					and not reserves.has(a) and not reserves.has(b) \
					and dist.get(a, 0) >= 4 and dist.get(b, 0) >= 4 \
					and type_couloir(grille, a) == "v" and type_couloir(grille, b) == "v":
				candidats.append({"cases": [a, b]})
	for i in nb:
		var libres: Array[Dictionary] = []
		for cand in candidats:
			var libre := true
			for c in cand["cases"]:
				if reserves.has(c):
					libre = false
			if libre:
				libres.append(cand)
		var choix = _tirage(rng, libres)
		if choix == null:
			break
		plan["blocs"].append(choix)
		for c in choix["cases"]:
			reserves[c] = true


static func _placer_portes(plan: Dictionary, nb: int, rng: RandomNumberGenerator,
		reserves: Dictionary) -> void:
	if nb <= 0:
		return
	var grille: Grid = plan["grille"]
	var depart: Vector2i = plan["depart"]
	for k in nb:
		var bloques := {}
		for porte in plan["portes"]:
			bloques[porte["cellule"]] = true

		# candidats « utiles » : cases de couloir sur le trajet vers un cœur ou la sortie
		var cand_utiles: Array[Vector2i] = []
		var cibles: Array[Vector2i] = []
		for c in plan["coeurs"]:
			cibles.append(c)
		cibles.append(plan["sortie"])
		for cible in cibles:
			var chemin: Array[Vector2i] = Pathfinder.astar(grille, depart, cible, bloques)
			if chemin.size() < 3:
				continue
			for i in range(1, chemin.size() - 1):
				var c: Vector2i = chemin[i]
				if not reserves.has(c) and not cand_utiles.has(c) and type_couloir(grille, c) != "":
					cand_utiles.append(c)
		# candidats de secours : n'importe quelle case de couloir libre
		var cand_secours: Array[Vector2i] = []
		for c in grille.cellules_ouvertes():
			if not reserves.has(c) and type_couloir(grille, c) != "":
				cand_secours.append(c)

		var place := false
		for passe in 2:
			var source: Array[Vector2i] = cand_utiles if passe == 0 else cand_secours
			var candidats: Array[Vector2i] = []
			for c in source:
				candidats.append(c)
			var essais := 0
			while not place and essais < 30 and not candidats.is_empty():
				essais += 1
				var d: Vector2i = _tirage(rng, candidats)
				candidats.erase(d)
				var bloques2 := bloques.duplicate()
				bloques2[d] = true
				var accessibles: Dictionary = Pathfinder.bfs_distances(grille, depart, bloques2)
				# les leviers déjà placés doivent rester accessibles avec toutes les portes fermées
				var ok_prec := true
				for lev in plan["leviers"]:
					if not accessibles.has(lev["cellule"]):
						ok_prec = false
						break
				if not ok_prec:
					continue
				var cand_leviers: Array[Vector2i] = []
				for c in accessibles.keys():
					if not reserves.has(c) and c != d:
						cand_leviers.append(c)
				var l = _tirage(rng, cand_leviers)
				if l == null:
					continue
				plan["portes"].append({"cellule": d, "id": k, "orientation": type_couloir(grille, d)})
				plan["leviers"].append({"cellule": l, "id": k})
				reserves[d] = true
				reserves[l] = true
				place = true
			if place:
				break
		if not place:
			break


## Vérifie un plan : retourne la liste des erreurs (vide = plan valide).
static func valider(plan: Dictionary) -> Array[String]:
	var erreurs: Array[String] = []
	var grille: Grid = plan["grille"]
	var depart: Vector2i = plan["depart"]
	var sortie: Vector2i = plan["sortie"]

	if not grille.est_ouvert(depart):
		erreurs.append("depart ferme")
	if not grille.est_ouvert(sortie):
		erreurs.append("sortie fermee")
	if depart == sortie:
		erreurs.append("depart == sortie")

	var utilises := {depart: true, sortie: true}
	var vus := {}
	for c in plan["coeurs"]:
		if not grille.est_ouvert(c):
			erreurs.append("coeur sur un mur")
		if depart == c or sortie == c:
			erreurs.append("coeur sur depart/sortie")
		if vus.has(c):
			erreurs.append("coeur en double")
		vus[c] = true
		utilises[c] = true

	for c in plan["pointes"]:
		_verifier_case(erreurs, grille, c, utilises, "pointe")
	for l in plan["lasers"]:
		_verifier_case(erreurs, grille, l["cellule"], utilises, "laser")
		if type_couloir(grille, l["cellule"]) == "":
			erreurs.append("laser hors couloir")
	for b in plan["blocs"]:
		var cases_b: Array = b["cases"]
		if cases_b.size() != 2:
			erreurs.append("bloc : 2 cases attendues")
			continue
		if Pathfinder.distance_manhattan(cases_b[0], cases_b[1]) != 1:
			erreurs.append("bloc : cases non adjacentes")
		if cases_b[0].x != cases_b[1].x and cases_b[0].y != cases_b[1].y:
			erreurs.append("bloc : rail non droit")
		for c in cases_b:
			_verifier_case(erreurs, grille, c, utilises, "bloc")
	for p in plan["portes"]:
		_verifier_case(erreurs, grille, p["cellule"], utilises, "porte")
	for l in plan["leviers"]:
		_verifier_case(erreurs, grille, l["cellule"], utilises, "levier")

	if plan["portes"].size() != plan["leviers"].size():
		erreurs.append("portes / leviers desynchronises")

	# accessibilité : portes fermées → tous les leviers accessibles
	var fermes := {}
	for p in plan["portes"]:
		fermes[p["cellule"]] = true
	var access_ferme: Dictionary = Pathfinder.bfs_distances(grille, depart, fermes)
	for l in plan["leviers"]:
		if not access_ferme.has(l["cellule"]):
			erreurs.append("levier inaccessible portes fermees")
	# portes ouvertes → tous les cœurs et la sortie accessibles
	var access_ouvert: Dictionary = Pathfinder.bfs_distances(grille, depart)
	for c in plan["coeurs"]:
		if not access_ouvert.has(c):
			erreurs.append("coeur inaccessible")
	if not access_ouvert.has(sortie):
		erreurs.append("sortie inaccessible")

	return erreurs


static func _verifier_case(erreurs: Array[String], grille: Grid, c: Vector2i, utilises: Dictionary, nom: String) -> void:
	if not grille.est_ouvert(c):
		erreurs.append("%s sur un mur" % nom)
	if utilises.has(c):
		erreurs.append("%s en conflit de case %s" % [nom, str(c)])
	utilises[c] = true
