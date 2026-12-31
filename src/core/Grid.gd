class_name Grid
extends RefCounted
## Grille du labyrinthe : 1 = mur, 0 = sol.
## Repère : x = colonne (vers la droite), y = ligne (vers le bas).

const MUR := 1
const SOL := 0

var largeur: int
var hauteur: int
var cases: PackedByteArray


func _init(p_largeur: int = 21, p_hauteur: int = 15) -> void:
	largeur = max(3, p_largeur)
	hauteur = max(3, p_hauteur)
	cases = PackedByteArray()
	cases.resize(largeur * hauteur)
	remplir_murs()


func index(c: Vector2i) -> int:
	return c.y * largeur + c.x


func dans_limites(c: Vector2i) -> bool:
	return c.x >= 0 and c.y >= 0 and c.x < largeur and c.y < hauteur


func est_mur(c: Vector2i) -> bool:
	return (not dans_limites(c)) or cases[index(c)] == MUR


func est_ouvert(c: Vector2i) -> bool:
	return dans_limites(c) and cases[index(c)] == SOL


func remplir_murs() -> void:
	cases.fill(MUR)


func creuser(c: Vector2i) -> void:
	if dans_limites(c):
		cases[index(c)] = SOL


func poser_mur(c: Vector2i) -> void:
	if dans_limites(c):
		cases[index(c)] = MUR


func voisins_ouverts(c: Vector2i) -> Array[Vector2i]:
	var res: Array[Vector2i] = []
	for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		var v: Vector2i = c + d
		if est_ouvert(v):
			res.append(v)
	return res


func nb_ouverts() -> int:
	var n := 0
	for v in cases:
		if v == SOL:
			n += 1
	return n


func cellules_ouvertes() -> Array[Vector2i]:
	var res: Array[Vector2i] = []
	for y in hauteur:
		for x in largeur:
			var c := Vector2i(x, y)
			if cases[index(c)] == SOL:
				res.append(c)
	return res


func dupliquer() -> Grid:
	var g := Grid.new(largeur, hauteur)
	g.cases = cases.duplicate()
	return g
