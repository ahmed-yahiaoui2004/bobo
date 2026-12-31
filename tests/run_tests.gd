extends SceneTree
## Tests automatiques headless de BOBO (noyau : grille, labyrinthe, pathfinding).
## Usage : godot --headless --path . -s res://tests/run_tests.gd

const GridScript = preload("res://src/core/Grid.gd")
const MazeGen = preload("res://src/core/MazeGenerator.gd")
const PathScript = preload("res://src/core/Pathfinder.gd")
const StagePlanScript = preload("res://src/core/StagePlan.gd")
const WorldsScript = preload("res://levels/worlds.gd")
const ProgScript = preload("res://src/core/Progression.gd")
const SaveScript = preload("res://src/autoload/Save.gd")
const LocScript = preload("res://src/autoload/Loc.gd")

var _total := 0
var _echecs := 0
var _section := ""


func _init() -> void:
	_lancer("Grid", _test_grid)
	_lancer("MazeGenerator", _test_generateur)
	_lancer("Pathfinder", _test_pathfinder)
	_lancer("Stabilite (1000 labyrinthes)", _test_stabilite)
	_lancer("Stages J6 (15 stages x 6 graines)", _test_stages)
	_lancer("J7 (progression, sauvegarde, localisation)", _test_j7)
	print("")
	if _echecs == 0:
		print("TESTS OK : %d verifications reussies" % _total)
	else:
		print("TESTS ECHOUES : %d echec(s) sur %d verifications" % [_echecs, _total])
	quit(1 if _echecs > 0 else 0)


func _lancer(section: String, methode: Callable) -> void:
	_section = section
	var avant := _total
	methode.call()
	print("  %-46s %4d verifications" % [section, _total - avant])


func _ok(condition: bool, message: String) -> void:
	_total += 1
	if not condition:
		_echecs += 1
		print("  [ECHEC] %s - %s" % [_section, message])


func _rng(graine: int) -> RandomNumberGenerator:
	var r := RandomNumberGenerator.new()
	r.seed = graine
	return r


# ---------------------------------------------------------------------------
func _test_grid() -> void:
	var g := GridScript.new(5, 5)
	_ok(g.largeur == 5 and g.hauteur == 5, "dimensions 5x5")
	_ok(g.est_mur(Vector2i(0, 0)), "une grille neuve est pleine de murs")
	_ok(not g.est_ouvert(Vector2i(2, 2)), "case non creusee fermee")
	g.creuser(Vector2i(2, 2))
	_ok(g.est_ouvert(Vector2i(2, 2)), "case creusee ouverte")
	_ok(not g.est_ouvert(Vector2i(-1, 0)) and not g.est_ouvert(Vector2i(5, 0)), "hors limites = ferme")
	_ok(g.est_mur(Vector2i(7, 7)), "hors limites = mur")
	g.creuser(Vector2i(2, 1))
	_ok(g.voisins_ouverts(Vector2i(2, 2)).size() == 1, "un voisin ouvert")
	_ok(g.nb_ouverts() == 2, "comptage des cases ouvertes")
	var copie := g.dupliquer()
	copie.creuser(Vector2i(0, 0))
	_ok(g.est_mur(Vector2i(0, 0)), "dupliquer = copie independante")


# ---------------------------------------------------------------------------
func _compter_aretes(g) -> int:
	var aretes := 0
	for c in g.cellules_ouvertes():
		aretes += g.voisins_ouverts(c).size()
	return aretes / 2


func _test_generateur() -> void:
	var tailles := [[15, 11], [21, 15], [31, 21], [45, 33]]
	for taille in tailles:
		var w: int = taille[0]
		var h: int = taille[1]
		for graine in range(1, 16):
			var g = MazeGen.generer(w, h, _rng(graine * 31 + w), 0.0)
			_ok(g.largeur == w and g.hauteur == h, "dimensions %dx%d" % [w, h])
			var bord_ok := true
			for x in w:
				if not (g.est_mur(Vector2i(x, 0)) and g.est_mur(Vector2i(x, h - 1))):
					bord_ok = false
			for y in h:
				if not (g.est_mur(Vector2i(0, y)) and g.est_mur(Vector2i(w - 1, y))):
					bord_ok = false
			_ok(bord_ok, "bordure entierement fermee (%dx%d, graine %d)" % [w, h, graine])
			_ok(g.est_ouvert(Vector2i(1, 1)), "case (1,1) creusee")
			var dist: Dictionary = PathScript.bfs_distances(g, Vector2i(1, 1))
			_ok(dist.size() == g.nb_ouverts(), "labyrinthe connexe (%dx%d, graine %d)" % [w, h, graine])
			_ok(_compter_aretes(g) == g.nb_ouverts() - 1, "labyrinthe parfait sans boucle (%dx%d)" % [w, h])

		# avec boucles : toujours connexe et cycles presents
		var gb = MazeGen.generer(w, h, _rng(777 + w), 0.12)
		_ok(PathScript.bfs_distances(gb, Vector2i(1, 1)).size() == gb.nb_ouverts(), "connexe avec boucles (%dx%d)" % [w, h])
		_ok(_compter_aretes(gb) > gb.nb_ouverts() - 1, "boucles bien ajoutees (%dx%d)" % [w, h])

	# dimensions paires -> ajustees en impair
	var gp = MazeGen.generer(20, 14, _rng(5), 0.0)
	_ok(gp.largeur == 21 and gp.hauteur == 15, "dimensions paires ajustees en impair")

	# placement depart / sortie / coeurs
	for graine in range(1, 25):
		var rng := _rng(graine * 13)
		var g = MazeGen.generer(31, 21, rng, 0.05)
		var info: Dictionary = MazeGen.placer_depart_et_sortie(g, rng)
		var depart: Vector2i = info["depart"]
		var sortie: Vector2i = info["sortie"]
		_ok(g.est_ouvert(depart) and g.est_ouvert(sortie), "depart et sortie ouverts")
		_ok(depart != sortie, "depart different de la sortie")
		var dist: Dictionary = PathScript.bfs_distances(g, depart)
		var dmax := 0
		for c in dist.keys():
			dmax = maxi(dmax, dist[c])
		_ok(dist.get(sortie, -1) == dmax, "la sortie est la cellule la plus eloignee")
		_ok(dmax >= 20, "distance depart-sortie raisonnable (%d)" % dmax)

		var nb := 3 + (graine % 4)
		var coeurs: Array[Vector2i] = MazeGen.placer_coeurs(g, nb, depart, sortie, rng)
		_ok(coeurs.size() == nb, "nombre de coeurs place = %d" % nb)
		var uniques := {}
		var valides := true
		for c in coeurs:
			uniques[c] = true
			if not g.est_ouvert(c) or c == depart or c == sortie:
				valides = false
		_ok(valides and uniques.size() == nb, "coeurs ouverts, uniques, hors depart/sortie")
		var dmin := 1 << 30
		for i in coeurs.size():
			for j in range(i + 1, coeurs.size()):
				dmin = mini(dmin, PathScript.distance_manhattan(coeurs[i], coeurs[j]))
		_ok(dmin >= 3, "coeurs espaces (distance min %d)" % dmin)

	# petit labyrinthe : secours sur les cellules ouvertes si trop peu d'impasses
	var gpetit = MazeGen.generer(9, 7, _rng(3), 0.0)
	var cp: Array[Vector2i] = MazeGen.placer_coeurs(gpetit, 6, Vector2i(1, 1), Vector2i(7, 5), _rng(4))
	_ok(cp.size() == 6, "6 coeurs places meme sur un petit labyrinthe")


# ---------------------------------------------------------------------------
func _chemin_valide(g, chemin: Array, depart: Vector2i, arrivee: Vector2i, bloques: Dictionary = {}) -> bool:
	if chemin.is_empty():
		return false
	if chemin[0] != depart or chemin[chemin.size() - 1] != arrivee:
		return false
	for i in chemin.size():
		if not g.est_ouvert(chemin[i]) or bloques.has(chemin[i]):
			return false
		if i > 0 and PathScript.distance_manhattan(chemin[i - 1], chemin[i]) != 1:
			return false
	return true


func _test_pathfinder() -> void:
	# couloir simple
	var g := GridScript.new(7, 5)
	for x in range(1, 6):
		g.creuser(Vector2i(x, 1))
	var p: Array[Vector2i] = PathScript.astar(g, Vector2i(1, 1), Vector2i(5, 1))
	_ok(p == [Vector2i(1, 1), Vector2i(2, 1), Vector2i(3, 1), Vector2i(4, 1), Vector2i(5, 1)], "couloir droit")
	_ok(_chemin_valide(g, p, Vector2i(1, 1), Vector2i(5, 1)), "chemin droit valide")

	# meme case
	_ok(PathScript.astar(g, Vector2i(1, 1), Vector2i(1, 1)) == [Vector2i(1, 1)], "depart = arrivee")
	# cible mur / hors limites
	_ok(PathScript.astar(g, Vector2i(1, 1), Vector2i(3, 3)).is_empty(), "cible dans un mur -> aucun chemin")
	_ok(PathScript.astar(g, Vector2i(1, 1), Vector2i(99, 99)).is_empty(), "cible hors limites -> aucun chemin")
	# case isolee
	g.creuser(Vector2i(3, 3))
	_ok(PathScript.astar(g, Vector2i(1, 1), Vector2i(3, 3)).is_empty(), "case isolee inaccessible")

	# contournement d'un bloc (bloques)
	var g2 := GridScript.new(5, 5)
	for c in [Vector2i(1, 1), Vector2i(2, 1), Vector2i(3, 1), Vector2i(1, 2), Vector2i(3, 2),
			Vector2i(1, 3), Vector2i(2, 3), Vector2i(3, 3)]:
		g2.creuser(c)
	var direct: Array[Vector2i] = PathScript.astar(g2, Vector2i(1, 1), Vector2i(3, 1))
	_ok(direct.size() == 3, "chemin direct de 2 pas")
	var contour: Array[Vector2i] = PathScript.astar(g2, Vector2i(1, 1), Vector2i(3, 1), {Vector2i(2, 1): true})
	_ok(_chemin_valide(g2, contour, Vector2i(1, 1), Vector2i(3, 1), {Vector2i(2, 1): true}), "contournement d'un bloc")
	_ok(contour.size() == 7, "contournement optimal (6 pas)")
	_ok(PathScript.astar(g2, Vector2i(1, 1), Vector2i(3, 1), {Vector2i(1, 2): true, Vector2i(2, 1): true}).is_empty(), "chemin coupe par des blocs")

	# optimalite sur labyrinthes reels (avec et sans blocs)
	for graine in range(1, 31):
		var rng := _rng(graine * 101)
		var g3 = MazeGen.generer(31, 21, rng, 0.05)
		var ouverts: Array[Vector2i] = g3.cellules_ouvertes()
		var a: Vector2i = ouverts[rng.randi_range(0, ouverts.size() - 1)]
		var b: Vector2i = ouverts[rng.randi_range(0, ouverts.size() - 1)]
		var chemin: Array[Vector2i] = PathScript.astar(g3, a, b)
		var dist: Dictionary = PathScript.bfs_distances(g3, a)
		_ok(_chemin_valide(g3, chemin, a, b), "chemin A* valide (graine %d)" % graine)
		_ok(chemin.size() - 1 == dist[b], "A* optimal comme BFS (graine %d)" % graine)

		# avec 12 blocs aleatoires
		var bloques := {}
		for i in 12:
			var c: Vector2i = ouverts[rng.randi_range(0, ouverts.size() - 1)]
			if c != a and c != b:
				bloques[c] = true
		var ch2: Array[Vector2i] = PathScript.astar(g3, a, b, bloques)
		var d2: Dictionary = PathScript.bfs_distances(g3, a, bloques)
		if d2.has(b):
			_ok(_chemin_valide(g3, ch2, a, b, bloques) and ch2.size() - 1 == d2[b], "A* optimal avec blocs (graine %d)" % graine)
		else:
			_ok(ch2.is_empty(), "A* vide quand BFS ne trouve rien (graine %d)" % graine)

	# distances BFS de base
	var g4 := GridScript.new(4, 2)
	for c in [Vector2i(0, 0), Vector2i(1, 0), Vector2i(2, 0), Vector2i(0, 1), Vector2i(1, 1)]:
		g4.creuser(c)
	var d4: Dictionary = PathScript.bfs_distances(g4, Vector2i(0, 0))
	_ok(d4.get(Vector2i(2, 0), -1) == 2 and d4.get(Vector2i(1, 1), -1) == 2, "distances BFS correctes")
	_ok(PathScript.cellule_la_plus_eloignee(g4, Vector2i(0, 0)) == Vector2i(2, 0) or PathScript.cellule_la_plus_eloignee(g4, Vector2i(0, 0)) == Vector2i(1, 1), "cellule la plus eloignee")


# ---------------------------------------------------------------------------
func _test_stabilite() -> void:
	var tailles := [[11, 9], [15, 11], [21, 15], [31, 21], [45, 33]]
	var echecs_avant := _echecs
	for i in 1000:
		var taille: Array = tailles[i % tailles.size()]
		var rng := _rng(i * 7 + 1)
		var g = MazeGen.generer(taille[0], taille[1], rng, 0.10 if i % 2 == 1 else 0.0)
		var dist: Dictionary = PathScript.bfs_distances(g, Vector2i(1, 1))
		if dist.size() != g.nb_ouverts():
			_ok(false, "labyrinthe non connexe (i=%d)" % i)
			continue
		var info: Dictionary = MazeGen.placer_depart_et_sortie(g, rng)
		var depart: Vector2i = info["depart"]
		var sortie: Vector2i = info["sortie"]
		var nb := 3 + (i % 4)
		var coeurs: Array[Vector2i] = MazeGen.placer_coeurs(g, nb, depart, sortie, rng)
		var chemin: Array[Vector2i] = PathScript.astar(g, depart, sortie)
		var ok := coeurs.size() == nb and _chemin_valide(g, chemin, depart, sortie)
		if ok:
			_ok(true, "")
		else:
			_ok(false, "placement/chemin invalide (i=%d)" % i)
	_ok(_echecs == echecs_avant, "1000 labyrinthes generes, places et resolus sans erreur")


# ---------------------------------------------------------------------------
func _test_stages() -> void:
	_ok(WorldsScript.nombre_stages() == 15, "15 stages definis")
	_ok(WorldsScript.nombre_mondes() == 3, "3 mondes definis")
	var ids_attendus := ["1-1", "1-2", "1-3", "1-4", "1-5", "2-1", "2-2", "2-3", "2-4", "2-5",
			"3-1", "3-2", "3-3", "3-4", "3-5"]
	var tailles_attendues := [Vector2i(21, 15), Vector2i(23, 15), Vector2i(25, 17), Vector2i(25, 17), Vector2i(27, 19),
			Vector2i(29, 21), Vector2i(31, 21), Vector2i(33, 23), Vector2i(35, 25), Vector2i(37, 25),
			Vector2i(39, 27), Vector2i(41, 27), Vector2i(41, 29), Vector2i(43, 31), Vector2i(45, 33)]
	for i in 15:
		var st: Dictionary = WorldsScript.get_stage(i)
		_ok(st["id"] == ids_attendus[i], "id du stage %d = %s" % [i, ids_attendus[i]])
		_ok(WorldsScript.index_par_id(st["id"]) == i, "index_par_id %s" % st["id"])
		_ok(st["taille"] == tailles_attendues[i], "taille du stage %s" % st["id"])
		_ok(int(st["monde"]) == i / 5 and int(st["numero"]) == (i % 5) + 1, "monde/numero du stage %s" % st["id"])
		_ok(int(st["coeurs"]) >= 3 and int(st["coeurs"]) <= 6, "coeurs 3..6 (%s)" % st["id"])
	_ok(WorldsScript.index_monde(0).size() == 5 and WorldsScript.index_monde(1).size() == 5 and WorldsScript.index_monde(2).size() == 5, "5 stages par monde")

	for i in 15:
		for graine in range(1, 7):
			var cfg: Dictionary = WorldsScript.config_pour(i, graine * 97 + i * 13)
			var rng := _rng(cfg["seed"])
			var plan: Dictionary = StagePlanScript.generer(cfg, rng)
			var errs: Array = StagePlanScript.valider(plan)
			var etiquette := "%s g%d" % [str(cfg["id"]), graine]
			_ok(errs.is_empty(), "plan valide %s : %s" % [etiquette, str(errs)])
			var obs: Dictionary = cfg["obstacles"]
			_ok((plan["pointes"] as Array).size() == int(obs["pointes"]), "pointes placees %s" % etiquette)
			_ok((plan["lasers"] as Array).size() == int(obs["lasers"]), "lasers places %s" % etiquette)
			_ok((plan["blocs"] as Array).size() == int(obs["blocs"]), "blocs places %s" % etiquette)
			_ok((plan["portes"] as Array).size() == int(obs["portes"]), "portes placees %s" % etiquette)
			_ok((plan["leviers"] as Array).size() == (plan["portes"] as Array).size(), "leviers = portes %s" % etiquette)


# ---------------------------------------------------------------------------
func _test_j7() -> void:
	# --- Progression : déblocage & records ---
	var d: Dictionary = ProgScript.donnees_par_defaut()
	_ok(ProgScript.est_debloque(d, 0), "1-1 debloque au depart")
	_ok(not ProgScript.est_debloque(d, 1), "1-2 verrouille au depart")
	_ok(not ProgScript.est_debloque(d, 5), "2-1 verrouille au depart")
	var rec1: bool = ProgScript.enregistrer_resultat(d, "1-1", 24.5)
	_ok(rec1 and ProgScript.record_ms(d, "1-1") == 24500, "record enregistre (24,5 s)")
	_ok(ProgScript.est_debloque(d, 1), "1-2 debloque apres 1-1")
	_ok(not ProgScript.est_debloque(d, 2), "1-3 verrouille tant que 1-2 non termine")
	var rec2: bool = ProgScript.enregistrer_resultat(d, "1-1", 28.0)
	_ok((not rec2) and ProgScript.record_ms(d, "1-1") == 24500, "mauvais temps : record conserve")
	var rec3: bool = ProgScript.enregistrer_resultat(d, "1-1", 21.2)
	_ok(rec3 and ProgScript.record_ms(d, "1-1") == 21200, "meilleur temps : record mis a jour")
	ProgScript.enregistrer_resultat(d, "1-2", 20.0)
	_ok(not ProgScript.est_debloque(d, 5), "2-1 verrouille avec 2 stages du monde 1")
	ProgScript.enregistrer_resultat(d, "1-4", 30.0)
	_ok(ProgScript.est_debloque(d, 5), "2-1 debloque avec 3 stages du monde 1 (3/5)")
	_ok(not ProgScript.est_debloque(d, 6), "2-2 verrouille tant que 2-1 non termine")
	_ok(not ProgScript.est_debloque(d, 10), "3-1 verrouille au depart")
	var fusion: Dictionary = ProgScript.fusion_tolerante({"stages_termines": ["1-1", 42, null],
		"records": {"1-1": -5, "1-2": 12345.0, "x": "oui"},
		"reglages": {"volume_musique": 9.0, "tactile": "bizarre", "plein_ecran": "non"}})
	_ok(fusion["stages_termines"] == ["1-1"], "fusion : stages valides uniquement")
	_ok(ProgScript.record_ms(fusion, "1-2") == 12345 and ProgScript.record_ms(fusion, "1-1") == 0, "fusion : records valides uniquement")
	_ok(is_equal_approx(float(fusion["reglages"]["volume_musique"]), 1.0), "fusion : volume borne a 1")
	_ok(fusion["reglages"]["tactile"] == "auto" and fusion["reglages"]["plein_ecran"] == false, "fusion : reglages invalides -> defaut")
	_ok(ProgScript.fusion_tolerante("pas un dict").has("reglages"), "fusion : JSON invalide -> defauts")
	_ok(ProgScript.formater_temps_ms(86400) == "01:26.40", "format temps mm:ss.cc")

	# --- Save : écriture / relecture sur fichier de test ---
	var save = SaveScript.new()
	save.chemin_fichier = "user://test_save_bobo.json"
	save.charger()
	save.donnees = ProgScript.donnees_par_defaut()
	_ok(save.enregistrer_resultat("1-1", 33.333), "save : enregistrer_resultat")
	save.definir_reglage("langue", "en")
	var save2 = SaveScript.new()
	save2.chemin_fichier = "user://test_save_bobo.json"
	save2.charger()
	_ok(save2.est_termine("1-1") and save2.record_ms("1-1") == 33333, "save : relecture du fichier")
	_ok(str(save2.reglage("langue", "")) == "en", "save : reglage relu")
	var f := FileAccess.open("user://test_save_bobo.json", FileAccess.WRITE)
	f.store_string("{ceci n'est pas du json")
	f.close()
	var save3 = SaveScript.new()
	save3.chemin_fichier = "user://test_save_bobo.json"
	save3.charger()
	_ok(save3.nb_termines() == 0 and save3.donnees.has("reglages"), "save : fichier corrompu -> defauts")
	save.free()
	save2.free()
	save3.free()
	DirAccess.remove_absolute("user://test_save_bobo.json")
	DirAccess.remove_absolute("user://test_save_bobo.json.tmp")

	# --- Localisation FR / EN ---
	var loc = LocScript.new()
	loc.charger()
	var cles_fr: Array = loc.cles("fr")
	var cles_en: Array = loc.cles("en")
	_ok(cles_fr.size() >= 60 and cles_en.size() >= 60, "loc : fr.lang / en.lang charges (%d / %d cles)" % [cles_fr.size(), cles_en.size()])
	var manquantes := []
	for c in cles_fr:
		if not cles_en.has(c):
			manquantes.append(c)
	for c in cles_en:
		if not cles_fr.has(c):
			manquantes.append(c)
	_ok(manquantes.is_empty(), "loc : memes cles en FR et EN %s" % str(manquantes))
	loc.definir_langue("fr")
	_ok(loc.t("TITRE_JOUER") == "JOUER", "loc FR : TITRE_JOUER")
	loc.definir_langue("en")
	_ok(loc.t("TITRE_JOUER") == "PLAY", "loc EN : TITRE_JOUER")
	_ok(loc.t("SEL_SOUS_TITRE", [3, 15]) == "3 stages completed out of 15  ·  local records", "loc EN : formatage %d")
	loc.definir_langue("fr")
	_ok(loc.t("SEL_SOUS_TITRE", [3, 15]).begins_with("3 stages terminés sur 15"), "loc FR : formatage %d")
	_ok(loc.t("CLE_INEXISTANTE") == "CLE_INEXISTANTE", "loc : cle inconnue retournee telle quelle")
	loc.free()
