class_name MazeGenerator
extends RefCounted
## Génération de labyrinthes parfaits (creusement récursif, pile explicite)
## + boucles optionnelles pour permettre l'esquive dans les grands labyrinthes.
## Placement : départ, sortie (cellule la plus éloignée), cœurs de lumière (impasses espacées).

const DIRS4: Array[Vector2i] = [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]


## Génère un labyrinthe aux dimensions impaires (>= 7) ; « boucles » ∈ [0, 1] = part des murs
## intérieurs supprimés pour créer des raccourcis.
static func generer(largeur: int, hauteur: int, rng: RandomNumberGenerator, boucles: float = 0.0) -> Grid:
	var w: int = largeur if largeur % 2 == 1 else largeur + 1
	var h: int = hauteur if hauteur % 2 == 1 else hauteur + 1
	w = max(7, w)
	h = max(7, h)
	var grille := Grid.new(w, h)
	grille.remplir_murs()

	# --- creusement récursif -------------------------------------------------
	var depart := Vector2i(1, 1)
	grille.creuser(depart)
	var pile: Array[Vector2i] = [depart]
	while not pile.is_empty():
		var c: Vector2i = pile[pile.size() - 1]
		var candidats: Array[Vector2i] = []
		for d in DIRS4:
			var n: Vector2i = c + d * 2
			if n.x >= 1 and n.x < w - 1 and n.y >= 1 and n.y < h - 1 and grille.est_mur(n):
				candidats.append(n)
		if candidats.is_empty():
			pile.pop_back()
		else:
			var n: Vector2i = candidats[rng.randi_range(0, candidats.size() - 1)]
			var milieu := Vector2i((c.x + n.x) / 2, (c.y + n.y) / 2)
			grille.creuser(milieu)
			grille.creuser(n)
			pile.append(n)

	# --- boucles optionnelles ------------------------------------------------
	if boucles > 0.0:
		var murailles: Array[Vector2i] = []
		for y in range(1, h - 1):
			for x in range(1, w - 1):
				var c := Vector2i(x, y)
				if grille.est_mur(c) and nb_ouvert_autour(grille, c) >= 2:
					murailles.append(c)
		for i in range(murailles.size() - 1, 0, -1):
			var j := rng.randi_range(0, i)
			var tmp := murailles[i]
			murailles[i] = murailles[j]
			murailles[j] = tmp
		var nb := int(round(murailles.size() * clampf(boucles, 0.0, 1.0)))
		for i in nb:
			grille.creuser(murailles[i])

	return grille


static func nb_ouvert_autour(grille: Grid, c: Vector2i) -> int:
	var n := 0
	for d in DIRS4:
		if grille.est_ouvert(c + d):
			n += 1
	return n


## Toutes les impasses (cellules ouvertes à un seul voisin ouvert).
static func impasses(grille: Grid) -> Array[Vector2i]:
	var res: Array[Vector2i] = []
	for c in grille.cellules_ouvertes():
		if grille.voisins_ouverts(c).size() == 1:
			res.append(c)
	return res


## Choisit un départ (impasse au hasard) et une sortie (cellule ouverte la plus éloignée).
## Retourne {"depart": Vector2i, "sortie": Vector2i, "distance": int}.
static func placer_depart_et_sortie(grille: Grid, rng: RandomNumberGenerator) -> Dictionary:
	var liste := impasses(grille)
	var depart := Vector2i(1, 1)
	if not liste.is_empty():
		depart = liste[rng.randi_range(0, liste.size() - 1)]
	var sortie: Vector2i = Pathfinder.cellule_la_plus_eloignee(grille, depart)
	var distance: int = Pathfinder.bfs_distances(grille, depart).get(sortie, 0)
	return {"depart": depart, "sortie": sortie, "distance": distance}


## Place « nb » cœurs de lumière : d'abord dans les impasses (hors départ/sortie),
## en maximisant la distance de Manhattan entre les cœurs (aléa du rng pour les égalités).
static func placer_coeurs(grille: Grid, nb: int, depart: Vector2i, sortie: Vector2i,
		rng: RandomNumberGenerator) -> Array[Vector2i]:
	var choisis: Array[Vector2i] = []
	if nb <= 0:
		return choisis

	var candidats: Array[Vector2i] = []
	for c in impasses(grille):
		if c != depart and c != sortie:
			candidats.append(c)
	if candidats.size() < nb:
		for c in grille.cellules_ouvertes():
			if c != depart and c != sortie and not candidats.has(c):
				candidats.append(c)
	if candidats.is_empty():
		return choisis

	# premier cœur : au hasard parmi les impasses (ou cellules candidates)
	choisis.append(candidats[rng.randi_range(0, candidats.size() - 1)])

	# cœurs suivants : maximiser la distance minimale aux cœurs déjà choisis
	while choisis.size() < nb and choisis.size() < candidats.size():
		var meilleur := Vector2i(-1, -1)
		var meilleur_score := -1
		for c in candidats:
			if choisis.has(c):
				continue
			var dmin := 1 << 30
			for coeur in choisis:
				dmin = mini(dmin, Pathfinder.distance_manhattan(c, coeur))
			var score := dmin * 1000 + rng.randi_range(0, 999)
			if score > meilleur_score:
				meilleur_score = score
				meilleur = c
		if meilleur.x < 0:
			break
		choisis.append(meilleur)

	return choisis
