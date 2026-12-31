class_name Stage
extends Node2D
## Scène de jeu d'un labyrinthe (J3 + J4) : génération, décor, lumières, Bobo, cœurs de lumière,
## portail de sortie, détecteur de proximité, Flash, vies et HUD.

signal stage_reussi(temps: float, coeurs: int)
signal stage_echoue()
signal vie_perdue(vies_restantes: int)
signal pause_demandee

const TAILLE_CASE := 64.0
const SOL_VARIANTES := 5
const ZOOM_CAMERA := 1.0

# --- équilibrage (valeurs par défaut ; surchargées par les stages en J6) ----
const VIES_MAX := 3
const FLASH_RECHARGE := 4.0
const FLASH_RAYON_CASES := 3.5
const FLASH_ETOURDISSEMENT := 3.0
const INVULNERABILITE := 2.0
const DELAI_FLECHE := 6.0
const PORTEE_DETECTEUR := 8.0
const LANTERNE_SCALE := 1.38
const LANTERNE_ENERGIE := 6.2
const LANTERNE_COULEUR := Color(1.0, 0.70, 0.36)
const ESCALADE_VITESSE := 0.08
const CLASSES_ENNEMIS := {
	"patrouilleur": preload("res://src/actors/Patrouilleur.gd"),
	"chasseur": preload("res://src/actors/Chasseur.gd"),
	"gardien": preload("res://src/actors/Gardien.gd"),
}

var config: Dictionary = {}
var grille: Grid
var depart := Vector2i(1, 1)
var sortie := Vector2i.ZERO
var coeurs: Array[Vector2i] = []
var rng := RandomNumberGenerator.new()

# --- état de la partie ------------------------------------------------------
var etat := "jeu"  # "jeu" | "reussi" | "echoue"
var vies := VIES_MAX
var temps := 0.0
var flash_dispo := 1.0
var coeurs_restants := 0
var coeurs_total := 0
var invulnerable := 0.0

# --- ennemis (J5) -----------------------------------------------------------
var vitesse_ennemis := 1.0
var _ennemis: Array[Sentinel] = []
var _coeurs_collectes := 0
var _renforts_index := 0
var _config_ennemis := {}
var _config_renforts: Array = []
var _compteur_ennemis := 0

# --- obstacles (J6) ---------------------------------------------------------
var coef_vitesse := 1.0
var _cases_bloquees := {}
var _pointes: Array[Spikes] = []
var _lasers: Array[Laser] = []
var _blocs: Array[MovingBlock] = []
var _portes: Array[Door] = []
var _leviers: Array[Lever] = []

var _temps_recherche := 0.0
var _intensite_detecteur := 0.0
var _secousse := 0.0
var _coeurs_noeuds: Array[Core] = []
var _portail: ExitGate
var _onde: FlashWave
var _fleche: IndicateurFleche
var _hud: Hud
var _vignette: VignetteDetecteur

# --- environnements (habillage des labyrinthes par monde : forêt / désert / volcan) ---
# Purement visuel : tuiles de sol/mur + teinte de nuit ; grilles, obstacles et règles inchangés.
const THEMES_MONDES := ["foret", "desert", "volcan"]  # Monde 1 AUBE, Monde 2 CRÉPUSCULE, Monde 3 ÉCLIPSE
const AMBIANCES_MONDES := {
	"foret": Color(0.11, 0.16, 0.22),   # nuit bleu-vert (forêt)
	"desert": Color(0.17, 0.11, 0.22),  # nuit prune (désert)
	"volcan": Color(0.20, 0.10, 0.11),  # nuit rouge-sombre (volcan)
}
# halo des ennemis (couleur du liseré de leur monde)
const THEME_LUEURS := {
	"foret": Color(0.34, 0.84, 0.54),
	"desert": Color(1.0, 0.43, 0.67),
	"volcan": Color(1.0, 0.52, 0.24),
}
var _theme := "foret"
var _tex_sol: Array[Texture2D] = []
var _tex_mur: Array[Texture2D] = []
var _tex_lumiere: Texture2D
static var _cache_tuiles := {}

var _bobo: Robot
var _camera: Camera2D
var _modulate: CanvasModulate
var _lumiere_bobo: PointLight2D
var _occulteurs: Node2D
var _tactile: TouchControls
var _couche_ui: CanvasLayer
var _vignette_ecran: VignetteEcran
var _poussiere: Poussiere


func _ready() -> void:
	_charger_textures(_theme)
	_couche_ui = CanvasLayer.new()
	_couche_ui.name = "UI"
	add_child(_couche_ui)
	_vignette_ecran = VignetteEcran.new()
	_vignette_ecran.name = "VignetteEcran"
	_couche_ui.add_child(_vignette_ecran)
	_vignette = VignetteDetecteur.new()
	_vignette.name = "Detecteur"
	_couche_ui.add_child(_vignette)
	_hud = Hud.new()
	_hud.name = "Hud"
	_couche_ui.add_child(_hud)
	if config.is_empty():
		config = {"taille": Vector2i(21, 15), "coeurs": 3, "boucles": 0.04, "seed": 0}
	construire(config)


## Charge les tuiles de l'environnement du monde (forêt / désert / volcan) + la texture de lumière.
func _charger_textures(p_theme: String) -> void:
	if _tex_lumiere == null:
		_tex_lumiere = load("res://assets/sprites/fx/lumiere_radiale.png")
	if not _cache_tuiles.has(p_theme):
		var sols: Array = []
		var murs: Array = []
		for i in SOL_VARIANTES:
			sols.append(load("res://assets/sprites/tuiles/%s/sol_%d.png" % [p_theme, i]))
		for i in 4:
			murs.append(load("res://assets/sprites/tuiles/%s/mur_%d.png" % [p_theme, i]))
		_cache_tuiles[p_theme] = {"sol": sols, "mur": murs}
	_tex_sol.clear()
	for t in _cache_tuiles[p_theme]["sol"]:
		_tex_sol.append(t)
	_tex_mur.clear()
	for t2 in _cache_tuiles[p_theme]["mur"]:
		_tex_mur.append(t2)


## Texture d'objet du monde courant (assets/sprites/objets/<theme>/<nom>.png), repli sur la version de base.
func texture_objet(nom: String) -> Texture2D:
	var chemin := "res://assets/sprites/objets/%s/%s.png" % [_theme, nom]
	if ResourceLoader.exists(chemin):
		return load(chemin)
	return load("res://assets/sprites/objets/%s.png" % nom)


## Texture d'ennemi du monde courant (assets/sprites/ennemis/<theme>/<fichier>.png), repli sur la version de base.
func texture_ennemi(fichier: String) -> Texture2D:
	var chemin := "res://assets/sprites/ennemis/%s/%s.png" % [_theme, fichier]
	if ResourceLoader.exists(chemin):
		return load(chemin)
	return load("res://assets/sprites/ennemis/%s.png" % fichier)


## Construit (ou reconstruit) le labyrinthe du stage. config : taille, coeurs, boucles, seed, monde.
func construire(p_config: Dictionary) -> void:
	config = p_config.duplicate()
	# environnement visuel selon le monde (0 = forêt, 1 = désert, 2 = volcan)
	_theme = THEMES_MONDES[clampi(int(config.get("monde", 0)), 0, THEMES_MONDES.size() - 1)]
	_charger_textures(_theme)
	_nettoyer()

	# remise à zéro de la partie
	etat = "jeu"
	vies = VIES_MAX
	temps = 0.0
	flash_dispo = 1.0
	invulnerable = 0.0
	_temps_recherche = 0.0
	_intensite_detecteur = 0.0
	coef_vitesse = float(config.get("coef_vitesse", 1.0))
	vitesse_ennemis = coef_vitesse
	_coeurs_collectes = 0
	_renforts_index = 0
	_compteur_ennemis = 0
	_cases_bloquees = {}
	if _vignette != null:
		_vignette.definir(0.0)

	var graine: int = config.get("seed", 0)
	if graine == 0:
		rng.randomize()
	else:
		rng.seed = graine

	var plan: Dictionary = StagePlan.generer(config, rng)
	grille = plan["grille"]
	depart = plan["depart"]
	sortie = plan["sortie"]
	coeurs = plan["coeurs"]
	coeurs_total = coeurs.size()
	coeurs_restants = coeurs_total

	_construire_occulteurs()
	_construire_lumieres()
	_construire_coeurs()
	_construire_portail()
	_construire_obstacles(plan)
	_construire_fx()
	_construire_bobo()
	_construire_ennemis()
	_construire_camera()
	_construire_tactile()
	_rafraichir_hud()
	queue_redraw()


func regenerer(graine: int = 0) -> void:
	var c := config.duplicate()
	c["seed"] = graine
	construire(c)


func _nettoyer() -> void:
	for coeur in _coeurs_noeuds:
		if is_instance_valid(coeur):
			coeur.queue_free()
	_coeurs_noeuds.clear()
	for e in _ennemis:
		if is_instance_valid(e):
			e.queue_free()
	_ennemis.clear()
	for n in _pointes + _lasers + _blocs + _portes + _leviers:
		if is_instance_valid(n):
			n.queue_free()
	_pointes.clear()
	_lasers.clear()
	_blocs.clear()
	_portes.clear()
	_leviers.clear()
	_cases_bloquees = {}
	for n in [_tactile, _camera, _bobo, _portail, _onde, _fleche, _poussiere, _lumiere_bobo, _modulate, _occulteurs]:
		if is_instance_valid(n):
			n.queue_free()
	_tactile = null
	_camera = null
	_bobo = null
	_portail = null
	_onde = null
	_fleche = null
	_poussiere = null
	_lumiere_bobo = null
	_modulate = null
	_occulteurs = null


# ---------------------------------------------------------------------------
#  Décor (dessiné en une passe, statique) + occluseurs pour les ombres portées
# ---------------------------------------------------------------------------
func _draw() -> void:
	if grille == null:
		return
	for y in grille.hauteur:
		for x in grille.largeur:
			var c := Vector2i(x, y)
			var pos := Vector2(x * TAILLE_CASE, y * TAILLE_CASE)
			var rect := Rect2(pos, Vector2(TAILLE_CASE, TAILLE_CASE))
			if grille.est_ouvert(c):
				var v: int = (x * 3 + y * 7) % 5
				draw_texture_rect(_tex_sol[v], rect, false)
			else:
				var v2: int = (x * 2 + y * 5) % 7
				var variant := 0
				if v2 == 2:
					variant = 2
				elif v2 == 1:
					variant = 1
				elif v2 == 4:
					variant = 3
				draw_texture_rect(_tex_mur[variant], rect, false)


func _construire_occulteurs() -> void:
	_occulteurs = Node2D.new()
	_occulteurs.name = "Occulteurs"
	add_child(_occulteurs)
	# fusion horizontale des murs intérieurs → un seul occluseur par segment
	for y in range(1, grille.hauteur - 1):
		var x := 0
		while x < grille.largeur:
			if grille.est_mur(Vector2i(x, y)):
				var debut := x
				while x < grille.largeur and grille.est_mur(Vector2i(x, y)):
					x += 1
				var poly := OccluderPolygon2D.new()
				poly.polygon = PackedVector2Array([
					Vector2(debut * TAILLE_CASE, y * TAILLE_CASE),
					Vector2(x * TAILLE_CASE, y * TAILLE_CASE),
					Vector2(x * TAILLE_CASE, (y + 1) * TAILLE_CASE),
					Vector2(debut * TAILLE_CASE, (y + 1) * TAILLE_CASE),
				])
				var occ := LightOccluder2D.new()
				occ.occluder = poly
				_occulteurs.add_child(occ)
			else:
				x += 1


# ---------------------------------------------------------------------------
#  Lumières (CanvasModulate nuit + lanterne de Bobo avec ombres portées)
# ---------------------------------------------------------------------------
func _construire_lumieres() -> void:
	_modulate = CanvasModulate.new()
	_modulate.name = "Nuit"
	_modulate.color = AMBIANCES_MONDES.get(_theme, Color(0.13, 0.15, 0.24))
	add_child(_modulate)

	_lumiere_bobo = PointLight2D.new()
	_lumiere_bobo.name = "LanterneBobo"
	_lumiere_bobo.texture = _tex_lumiere
	_lumiere_bobo.texture_scale = LANTERNE_SCALE
	_lumiere_bobo.color = LANTERNE_COULEUR
	_lumiere_bobo.energy = LANTERNE_ENERGIE
	_lumiere_bobo.shadow_enabled = true
	_lumiere_bobo.shadow_filter = Light2D.SHADOW_FILTER_PCF13
	_lumiere_bobo.shadow_filter_smooth = 2.5
	add_child(_lumiere_bobo)


func _construire_bobo() -> void:
	_bobo = Robot.new()
	_bobo.name = "Bobo"
	add_child(_bobo)
	_bobo.initialiser(grille, depart)
	_bobo.definir_monde(_theme)
	_lumiere_bobo.position = _bobo.position
	if _poussiere != null:
		_poussiere.cible = _bobo
		_poussiere.position = _bobo.position
	_recalculer_bloques()


func _construire_camera() -> void:
	_camera = Camera2D.new()
	_camera.name = "Camera"
	_camera.zoom = Vector2(ZOOM_CAMERA, ZOOM_CAMERA)
	_camera.position = _bobo.position
	add_child(_camera)
	_camera.make_current()
	_borner_camera()


func _construire_tactile() -> void:
	_tactile = TouchControls.new()
	_tactile.name = "Tactile"
	_couche_ui.add_child(_tactile)
	_tactile.visible = Game.tactile_visible()
	_tactile.flash_presse.connect(_declencher_flash)
	_tactile.pause_presse.connect(func(): pause_demandee.emit())


func _construire_coeurs() -> void:
	_coeurs_noeuds.clear()
	var i := 0
	for c in coeurs:
		var coeur := Core.new()
		coeur.name = "Coeur%d" % i
		add_child(coeur)
		coeur.initialiser(c, float(i) * 1.3)
		coeur.collecte.connect(_sur_coeur_collecte)
		_coeurs_noeuds.append(coeur)
		i += 1


func _construire_portail() -> void:
	_portail = ExitGate.new()
	_portail.name = "Portail"
	add_child(_portail)
	_portail.initialiser(sortie)


func _construire_fx() -> void:
	_onde = FlashWave.new()
	_onde.name = "OndeFlash"
	add_child(_onde)
	_fleche = IndicateurFleche.new()
	_fleche.name = "Fleche"
	add_child(_fleche)
	_poussiere = Poussiere.new()
	_poussiere.name = "Poussiere"
	add_child(_poussiere)


# ---------------------------------------------------------------------------
#  Obstacles (J6) : pointes, lasers, blocs mobiles, portes + leviers
# ---------------------------------------------------------------------------
func _construire_obstacles(plan: Dictionary) -> void:
	for c in plan.get("pointes", []):
		var s := Spikes.new()
		s.name = "Pointes_%d_%d" % [c.x, c.y]
		add_child(s)
		s.initialiser(self, c, rng.randf() * 2.5)
		_pointes.append(s)
	for l in plan.get("lasers", []):
		var las := Laser.new()
		las.name = "Laser_%d_%d" % [l["cellule"].x, l["cellule"].y]
		add_child(las)
		las.initialiser(self, l["cellule"], str(l["orientation"]), rng.randf() * 1.8)
		_lasers.append(las)
	for b in plan.get("blocs", []):
		var mb := MovingBlock.new()
		mb.name = "Bloc_%d" % _blocs.size()
		add_child(mb)
		mb.initialiser(self, b["cases"], rng.randf() * 0.85)
		_blocs.append(mb)
	for p in plan.get("portes", []):
		var porte := Door.new()
		porte.name = "Porte_%d" % int(p["id"])
		add_child(porte)
		porte.initialiser(self, p["cellule"], int(p["id"]), str(p.get("orientation", "v")))
		_portes.append(porte)
	for l in plan.get("leviers", []):
		var lev := Lever.new()
		lev.name = "Levier_%d" % int(l["id"])
		add_child(lev)
		lev.initialiser(self, l["cellule"], int(l["id"]))
		_leviers.append(lev)


## Recalcule les cases infranchissables (portes fermées + blocs mobiles) et en informe Bobo.
func _recalculer_bloques() -> void:
	var d := {}
	for porte in _portes:
		if is_instance_valid(porte) and not porte.ouverte:
			d[porte.cellule] = true
	for b in _blocs:
		if is_instance_valid(b):
			for c in b.cases_occupees():
				d[c] = true
	_cases_bloquees = d
	if _bobo != null:
		_bobo.definir_bloques(_cases_bloquees)


func est_bloquee(c: Vector2i) -> bool:
	return _cases_bloquees.has(c)


func cases_bloquees() -> Dictionary:
	return _cases_bloquees


func _verifier_leviers() -> void:
	if _bobo == null:
		return
	for lev in _leviers:
		if is_instance_valid(lev) and not lev.actif and _bobo.cellule == lev.cellule:
			lev.activer()
			var nb := 0
			for porte in _portes:
				if is_instance_valid(porte) and porte.identifiant == lev.identifiant and not porte.ouverte:
					porte.ouvrir()
					nb += 1
			Audio.jouer("levier")
			if nb > 0:
				Audio.jouer("porte_ouvre", -3.0)
			_recalculer_bloques()


# ---------------------------------------------------------------------------
#  Ennemis (J5) : Patrouilleurs, Chasseurs, Gardiens + renforts à chaque cœur
# ---------------------------------------------------------------------------
func _construire_ennemis() -> void:
	_config_ennemis = config.get("ennemis", {"patrouilleur": 2, "chasseur": 1, "gardien": 1})
	_config_renforts = config.get("renforts", ["patrouilleur", "chasseur"])
	var graine_max: int = 9000
	var dist: Dictionary = Pathfinder.bfs_distances(grille, depart)
	var interdites := {depart: true, sortie: true}
	for c in coeurs:
		interdites[c] = true

	# --- gardiens d'abord : postés autour des cœurs ---
	var nb_gardiens: int = int(_config_ennemis.get("gardien", 0))
	if nb_gardiens > 0 and not coeurs.is_empty():
		for k in nb_gardiens:
			var coeur_cible: Vector2i = coeurs[k % coeurs.size()]
			var voisins: Array[Vector2i] = grille.voisins_ouverts(coeur_cible)
			if voisins.is_empty():
				continue
			var cel: Vector2i = voisins[0]
			var g := _creer_ennemi("gardien", cel, graine_max + k)
			if g != null:
				(g as Gardien).coeur_cellule = coeur_cible
				interdites[cel] = true

	# --- patrouilleurs + chasseurs : au hasard, loin du départ ---
	var autres: Array[String] = []
	for k in int(_config_ennemis.get("patrouilleur", 0)):
		autres.append("patrouilleur")
	for k in int(_config_ennemis.get("chasseur", 0)):
		autres.append("chasseur")
	# mélange déterministe (rng du stage)
	for i in range(autres.size() - 1, 0, -1):
		var j := rng.randi_range(0, i)
		var tmp := autres[i]
		autres[i] = autres[j]
		autres[j] = tmp
	for i in autres.size():
		var cel := _case_ennemi_eloignee(4, dist, interdites)
		if cel.x < 0:
			break
		_creer_ennemi(autres[i], cel, graine_max + 100 + i)
		interdites[cel] = true


func _creer_ennemi(type_ennemi: String, cel: Vector2i, graine: int, avec_apparition: bool = false) -> Sentinel:
	if not CLASSES_ENNEMIS.has(type_ennemi):
		return null
	var script_ennemi = CLASSES_ENNEMIS[type_ennemi]
	var e: Sentinel = script_ennemi.new()
	e.name = "%s_%d" % [type_ennemi, _compteur_ennemis]
	_compteur_ennemis += 1
	add_child(e)
	e.initialiser(self, cel, graine, avec_apparition)
	_ennemis.append(e)
	return e


## Choisit une case ouverte à distance BFS >= dist_min, hors cellules interdites et hors ennemis.
func _case_ennemi_eloignee(dist_min: int, dist_map: Dictionary, interdites: Dictionary) -> Vector2i:
	var occupees := {}
	for e in _ennemis:
		if is_instance_valid(e):
			occupees[e.cellule] = true
	var candidats: Array[Vector2i] = []
	for c in dist_map.keys():
		if dist_map[c] >= dist_min and not interdites.has(c) and not occupees.has(c):
			candidats.append(c)
	if candidats.is_empty():
		# secours : la case ouverte non interdite la plus éloignée
		var max_d := -1
		for c in dist_map.keys():
			if not interdites.has(c) and not occupees.has(c) and dist_map[c] > max_d:
				max_d = dist_map[c]
				candidats = [c]
	if candidats.is_empty():
		return Vector2i(-1, -1)
	return candidats[rng.randi_range(0, candidats.size() - 1)]


## Escalade : à chaque cœur ramassé, un ennemi supplémentaire apparaît loin de Bobo.
func _faire_apparaitre_renfort() -> void:
	if _config_renforts.is_empty() or _bobo == null:
		return
	var type_renfort: String = str(_config_renforts[_renforts_index % _config_renforts.size()])
	_renforts_index += 1
	var dist: Dictionary = Pathfinder.bfs_distances(grille, _bobo.cellule)
	var interdites := {_bobo.cellule: true, sortie: true, depart: true}
	for c in coeurs:
		interdites[c] = true
	var cel := _case_ennemi_eloignee(6, dist, interdites)
	if cel.x < 0:
		return
	_creer_ennemi(type_renfort, cel, 5000 + _compteur_ennemis, true)
	Audio.jouer("ennemi_apparait", -3.0)


# ---------------------------------------------------------------------------
#  Boucle principale
# ---------------------------------------------------------------------------
func _process(delta: float) -> void:
	if _bobo == null:
		return
	_recalculer_bloques()
	if etat == "jeu":
		_temps_joue(delta)
		_entrees(delta)
	else:
		_bobo.effacer_direction()

	if etat == "jeu":
		_verifier_collecte()
		_verifier_leviers()
		_verifier_portail()

	_mettre_a_jour_detecteur(delta)
	_mettre_a_jour_lanterne(delta)
	_mettre_a_jour_camera(delta)
	_rafraichir_hud()


func _temps_joue(delta: float) -> void:
	temps += delta
	if flash_dispo < 1.0:
		var avant := flash_dispo
		flash_dispo = minf(1.0, flash_dispo + delta / FLASH_RECHARGE)
		if avant < 1.0 and flash_dispo >= 1.0:
			Audio.jouer("flash_pret")
	if invulnerable > 0.0:
		invulnerable = maxf(0.0, invulnerable - delta)
		_bobo.modulate.a = 0.45 if fmod(invulnerable, 0.18) < 0.09 else 1.0
	else:
		_bobo.modulate.a = 1.0


func _entrees(_delta: float) -> void:
	if _bobo.bloque:
		return
	if Input.is_action_just_pressed("pause"):
		pause_demandee.emit()
		return
	if Input.is_action_just_pressed("flash"):
		_declencher_flash()

	var dir := Vector2i.ZERO
	if Input.is_action_pressed("move_right"):
		dir = Vector2i(1, 0)
	elif Input.is_action_pressed("move_left"):
		dir = Vector2i(-1, 0)
	elif Input.is_action_pressed("move_down"):
		dir = Vector2i(0, 1)
	elif Input.is_action_pressed("move_up"):
		dir = Vector2i(0, -1)
	if dir == Vector2i.ZERO and _tactile != null and _tactile.visible:
		dir = _tactile.direction_case()
	if dir != Vector2i.ZERO:
		_bobo.demander_direction(dir)
	else:
		_bobo.effacer_direction()


func _verifier_collecte() -> void:
	for coeur in _coeurs_noeuds:
		if is_instance_valid(coeur) and not coeur.collecte_fait and coeur.cellule == _bobo.cellule:
			coeur.ramasser()
			break


func _verifier_portail() -> void:
	if _portail != null and _portail.ouvert and _bobo.cellule == sortie:
		_reussir()


# ---------------------------------------------------------------------------
#  Cœurs, portail, fin de stage
# ---------------------------------------------------------------------------
func _sur_coeur_collecte(coeur: Core) -> void:
	if etat != "jeu":
		return
	coeurs.erase(coeur.cellule)
	coeurs_restants = coeurs.size()
	_temps_recherche = 0.0
	_coeurs_collectes += 1

	# les gardiens dont le cœur a disparu passent en patrouille
	for e in _ennemis:
		if is_instance_valid(e) and e.has_method("sur_coeur_disparu"):
			e.sur_coeur_disparu(coeur.cellule)

	# escalade : vitesse +8 % par cœur et un ennemi supplémentaire loin de Bobo
	vitesse_ennemis = coef_vitesse * (1.0 + ESCALADE_VITESSE * _coeurs_collectes)
	_faire_apparaitre_renfort()

	if coeurs_restants <= 0:
		Audio.jouer("coeur_tous")
		if _portail != null:
			_portail.ouvrir()
			Audio.jouer("portail_ouvre")
	else:
		Audio.jouer("coeur")


func _reussir() -> void:
	if etat != "jeu":
		return
	etat = "reussi"
	# Contrôles tactiles masqués : sinon TouchControls._input avalerait les clics sur les boutons
	# de l'écran « Mission accomplie » (SUIVANT / REJOUER / MENU).
	if _tactile != null:
		_tactile.visible = false
	_bobo.arreter()
	_bobo.bloque = true
	_bobo.effacer_direction()
	_bobo.forcer_pose("idle")
	if _portail != null:
		_portail.desactiver()
	Audio.jouer("sortie_prise")
	Audio.jouer("victoire")
	stage_reussi.emit(temps, coeurs_total)
	_rafraichir_hud()


func _echouer() -> void:
	if etat != "jeu":
		return
	etat = "echoue"
	# Contrôles tactiles masqués : les clics doivent atteindre les boutons « Éclipse totale ».
	if _tactile != null:
		_tactile.visible = false
	_bobo.arreter()
	_bobo.bloque = true
	_bobo.effacer_direction()
	_bobo.forcer_pose("hurt")
	Audio.jouer("defaite")
	stage_echoue.emit()
	_rafraichir_hud()


# ---------------------------------------------------------------------------
#  Pouvoir : Flash
# ---------------------------------------------------------------------------
func _declencher_flash() -> void:
	if etat != "jeu" or _bobo == null or _bobo.bloque:
		return
	if flash_dispo < 1.0:
		return
	flash_dispo = 0.0
	Audio.jouer("flash")
	if _onde != null:
		_onde.position = _bobo.position
		_onde.lancer()
	_bobo.forcer_pose("flash")
	get_tree().create_timer(0.32).timeout.connect(_fin_pose_flash)

	# Étourdit et repousse les ennemis dans le rayon (groupe « ennemis »)
	var rayon_px := FLASH_RAYON_CASES * TAILLE_CASE
	var touches := 0
	for e in get_tree().get_nodes_in_group("ennemis"):
		if not is_instance_valid(e):
			continue
		var d: Vector2 = (e as Node2D).position - _bobo.position
		if d.length() <= rayon_px and e.has_method("etourdir"):
			var dir_rep := Vector2i.ZERO
			if absf(d.x) > absf(d.y):
				dir_rep = Vector2i(1 if d.x > 0.0 else -1, 0)
			else:
				dir_rep = Vector2i(0, 1 if d.y > 0.0 else -1)
			e.etourdir(FLASH_ETOURDISSEMENT, dir_rep)
			touches += 1
	if touches > 0:
		Audio.jouer("ennemi_etourdi", -2.0)


func _fin_pose_flash() -> void:
	if _bobo != null and etat == "jeu" and not _bobo.bloque:
		_bobo.forcer_pose("")


# ---------------------------------------------------------------------------
#  Vies : dégâts, invulnérabilité, recul, échec
# ---------------------------------------------------------------------------
## Inflige un dégât à Bobo (appelé par les ennemis / obstacles en J5–J6).
func blesser(dir_source: Vector2i = Vector2i.ZERO) -> void:
	if etat != "jeu" or _bobo == null or invulnerable > 0.0 or _bobo.bloque:
		return
	vies -= 1
	invulnerable = INVULNERABILITE
	if Game.secousses:
		_secousse = 0.28
	Audio.jouer("degat")
	_bobo.arreter()
	_bobo.forcer_pose("hurt")
	get_tree().create_timer(0.35).timeout.connect(_fin_pose_hurt)
	if dir_source != Vector2i.ZERO:
		_bobo.reculer(dir_source)
	vie_perdue.emit(vies)
	if vies <= 0:
		_echouer()


func _fin_pose_hurt() -> void:
	if _bobo != null and etat == "jeu" and not _bobo.bloque:
		_bobo.forcer_pose("")


# ---------------------------------------------------------------------------
#  Détecteur de proximité (vignette + flèche vers le cœur le plus proche)
# ---------------------------------------------------------------------------
func _mettre_a_jour_detecteur(delta: float) -> void:
	var intensite := 0.0
	var dir_fleche := Vector2.ZERO
	if etat == "jeu" and _bobo != null and not coeurs.is_empty():
		_temps_recherche += delta
		var meilleur := 1 << 30
		var cible := Vector2i.ZERO
		for c in coeurs:
			var d: int = absi(c.x - _bobo.cellule.x) + absi(c.y - _bobo.cellule.y)
			if d < meilleur:
				meilleur = d
				cible = c
		if meilleur <= int(PORTEE_DETECTEUR):
			var battement := 0.5 + 0.5 * sin(Time.get_ticks_msec() / 170.0)
			intensite = clampf(1.0 - (float(meilleur) - 1.0) / PORTEE_DETECTEUR, 0.0, 1.0)
			intensite *= 0.55 + 0.45 * battement
		if _temps_recherche >= DELAI_FLECHE:
			dir_fleche = Core.centre_px(cible) - _bobo.position
	_intensite_detecteur = lerpf(_intensite_detecteur, intensite, clampf(delta * 6.0, 0.0, 1.0))
	if _vignette != null:
		_vignette.definir(_intensite_detecteur)
	if _fleche != null and _bobo != null:
		_fleche.position = _bobo.position
		if dir_fleche != Vector2.ZERO:
			_fleche.definir(dir_fleche, 0.55 + 0.35 * sin(Time.get_ticks_msec() / 260.0))
		else:
			_fleche.definir(Vector2.ZERO, 0.0)


# ---------------------------------------------------------------------------
#  Lanterne (lumière ambre de Bobo) + caméra
# ---------------------------------------------------------------------------
func _mettre_a_jour_lanterne(delta: float) -> void:
	if _lumiere_bobo == null:
		return
	_lumiere_bobo.position = _lumiere_bobo.position.lerp(_bobo.position, clampf(delta * 18.0, 0.0, 1.0))
	var k := clampf(delta * 8.0, 0.0, 1.0)
	_lumiere_bobo.texture_scale = lerpf(_lumiere_bobo.texture_scale, LANTERNE_SCALE, k)
	# petite pulsation de la lanterne au rythme des pas (0..30 %)
	_lumiere_bobo.energy = lerpf(_lumiere_bobo.energy, LANTERNE_ENERGIE * (1.0 + _bobo.pulsation_lanterne()), k)
	_lumiere_bobo.color = _lumiere_bobo.color.lerp(LANTERNE_COULEUR, k)


func _mettre_a_jour_camera(delta: float) -> void:
	if _camera == null:
		return
	_camera.position = _camera.position.lerp(_bobo.position, 1.0 - pow(0.0008, delta))
	_borner_camera()
	if _secousse > 0.0:
		_secousse = maxf(0.0, _secousse - delta)
		var force := 7.0 * (_secousse / 0.28)
		_camera.offset = Vector2(randf_range(-force, force), randf_range(-force, force))
	else:
		_camera.offset = Vector2.ZERO


func _borner_camera() -> void:
	if _camera == null or grille == null:
		return
	var vue: Vector2 = get_viewport_rect().size
	var carte := Vector2(grille.largeur * TAILLE_CASE, grille.hauteur * TAILLE_CASE)
	var p := _camera.position
	if carte.x <= vue.x:
		p.x = carte.x * 0.5
	else:
		p.x = clampf(p.x, vue.x * 0.5, carte.x - vue.x * 0.5)
	if carte.y <= vue.y:
		p.y = carte.y * 0.5
	else:
		p.y = clampf(p.y, vue.y * 0.5, carte.y - vue.y * 0.5)
	_camera.position = p


func _rafraichir_hud() -> void:
	if _hud == null:
		return
	_hud.maj(vies, VIES_MAX, coeurs_total - coeurs_restants, coeurs_total, flash_dispo, temps, etat)


# ---------------------------------------------------------------------------
#  Tap-to-move A* + rejouer / continuer (Entrée ou clic sur les overlays de fin)
# ---------------------------------------------------------------------------
## Vrai si « pos » (coordonnées viewport) tombe dans la pastille Pause dessinée par le HUD
## (cercle en haut à droite : centre (largeur - 56, 36), rayon 28). Même position en paysage et en portrait.
func _dans_bouton_pause(pos: Vector2) -> bool:
	var w: float = get_viewport_rect().size.x
	return pos.distance_to(Vector2(w - 56.0, 36.0)) <= 28.0


func _unhandled_input(event: InputEvent) -> void:
	if _bobo == null:
		return
	# Clic sur le bouton Pause rond du HUD → menu de pause (à tester AVANT le tap-to-move).
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT \
			and etat == "jeu" and _dans_bouton_pause(event.position):
		pause_demandee.emit()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventMouseMotion and etat == "jeu":
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if _dans_bouton_pause(event.position) else Input.CURSOR_ARROW)
	# (La touche Entrée sur l'écran « Mission accomplie / Éclipse totale » est traitée par EcranResultat :
	#  l'ancien raccourci qui régénérait le labyrinthe ici est supprimé — il volait la touche Entrée à l'écran de résultat.)
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		if etat != "jeu":
			return
		# Sur mobile (contrôles tactiles visibles) : pas de tap-to-move, on se déplace uniquement au joystick.
		if _tactile != null and _tactile.visible:
			get_viewport().set_input_as_handled()
			return
		var monde: Vector2 = get_global_mouse_position()
		var c := Vector2i(int(floor(monde.x / TAILLE_CASE)), int(floor(monde.y / TAILLE_CASE)))
		if grille.est_ouvert(c) and not est_bloquee(c):
			var chemin: Array[Vector2i] = Pathfinder.astar(grille, _bobo.cellule, c, _cases_bloquees)
			if not chemin.is_empty():
				_bobo.suivre_chemin(chemin)
