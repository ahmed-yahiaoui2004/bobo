class_name Pathfinder
extends RefCounted
## Recherche de chemin sur la grille :
##  - A* (distance de Manhattan) pour le déplacement au tap et les Chasseurs ;
##  - BFS pour les distances, le placement de la sortie et des cœurs.
## « bloques » est un Dictionary {Vector2i: true} de cellules dynamiquement infranchissables
## (blocs mobiles, portes fermées…).

const DIRS4: Array[Vector2i] = [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]


static func distance_manhattan(a: Vector2i, b: Vector2i) -> int:
	return absi(a.x - b.x) + absi(a.y - b.y)


## Retourne {cellule: distance} pour toutes les cellules atteignables depuis « source ».
static func bfs_distances(grille: Grid, source: Vector2i, bloques: Dictionary = {}) -> Dictionary:
	var dist := {}
	if not grille.est_ouvert(source) or bloques.has(source):
		return dist
	dist[source] = 0
	var file: Array[Vector2i] = [source]
	var tete := 0
	while tete < file.size():
		var c: Vector2i = file[tete]
		tete += 1
		for d in DIRS4:
			var v: Vector2i = c + d
			if grille.est_ouvert(v) and not bloques.has(v) and not dist.has(v):
				dist[v] = dist[c] + 1
				file.append(v)
	return dist


## Cellule ouverte la plus éloignée de « source » (distance BFS).
static func cellule_la_plus_eloignee(grille: Grid, source: Vector2i, bloques: Dictionary = {}) -> Vector2i:
	var dist := bfs_distances(grille, source, bloques)
	var meilleure: Vector2i = source
	var dmax := 0
	for c in dist.keys():
		if dist[c] > dmax:
			dmax = dist[c]
			meilleure = c
	return meilleure


## A* : retourne le chemin [depart, ..., arrivee] (liste de Vector2i) ou [] si aucun chemin.
static func astar(grille: Grid, depart: Vector2i, arrivee: Vector2i, bloques: Dictionary = {}) -> Array[Vector2i]:
	if not grille.est_ouvert(depart) or not grille.est_ouvert(arrivee):
		return []
	if bloques.has(depart) or bloques.has(arrivee):
		return []
	if depart == arrivee:
		return [depart]

	var tas: Array = []
	var g_score := {depart: 0}
	var parent := {depart: depart}
	var fermes := {}
	_tas_pousser(tas, [float(distance_manhattan(depart, arrivee)), 0, depart])

	while not tas.is_empty():
		var entree: Array = _tas_extraire(tas)
		var courant: Vector2i = entree[2]
		if fermes.has(courant):
			continue
		fermes[courant] = true

		if courant == arrivee:
			var chemin: Array[Vector2i] = [arrivee]
			var c: Vector2i = arrivee
			while c != depart:
				c = parent[c]
				chemin.push_front(c)
			return chemin

		for d in DIRS4:
			var v: Vector2i = courant + d
			if not grille.est_ouvert(v) or bloques.has(v) or fermes.has(v):
				continue
			var ng: int = g_score[courant] + 1
			if (not g_score.has(v)) or ng < g_score[v]:
				g_score[v] = ng
				parent[v] = courant
				_tas_pousser(tas, [float(ng + distance_manhattan(v, arrivee)), ng, v])

	return []


# --- petit tas binaire (min-heap) sur le premier élément (f) ------------------
static func _tas_pousser(tas: Array, element: Array) -> void:
	tas.append(element)
	var i := tas.size() - 1
	while i > 0:
		var p := (i - 1) >> 1
		if tas[i][0] < tas[p][0]:
			var tmp = tas[i]
			tas[i] = tas[p]
			tas[p] = tmp
			i = p
		else:
			break


static func _tas_extraire(tas: Array) -> Array:
	var sommet: Array = tas[0]
	var dernier: Array = tas.pop_back()
	if not tas.is_empty():
		tas[0] = dernier
		var i := 0
		var n := tas.size()
		while true:
			var g := i * 2 + 1
			var d := g + 1
			var m := i
			if g < n and tas[g][0] < tas[m][0]:
				m = g
			if d < n and tas[d][0] < tas[m][0]:
				m = d
			if m == i:
				break
			var tmp = tas[i]
			tas[i] = tas[m]
			tas[m] = tmp
			i = m
	return sommet
