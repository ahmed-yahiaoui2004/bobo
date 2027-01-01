class_name Stage
extends Node2D

## Fond ambiant thématique autour de l'arène de boss (motifs discrets, sans tuiles) :
## dessiné sur un CanvasLayer séparé (layer -1), donc ni modulé par la nuit ni éclairé par les lumières.
class FondArene extends Control:
	var theme_fond := "foret"

	func _draw() -> void:
		var w := maxf(size.x, 64.0)
		var h := maxf(size.y, 64.0)
		var base := Color(0.035, 0.075, 0.07)
		var acc := Color(0.30, 0.95, 0.62)
		match theme_fond:
			"desert":
				base = Color(0.085, 0.045, 0.095)
				acc = Color(1.0, 0.45, 0.78)
			"volcan":
				base = Color(0.095, 0.04, 0.035)
				acc = Color(1.0, 0.48, 0.20)
		draw_rect(Rect2(0.0, 0.0, w, h), base, true)
		var rng := RandomNumberGenerator.new()
		rng.seed = 2027 + theme_fond.hash()
		# grands halos doux du thème
		for k in 12:
			var p := Vector2(rng.randf_range(0.0, w), rng.randf_range(0.0, h))
			var r := rng.randf_range(minf(w, h) * 0.16, minf(w, h) * 0.42)
			draw_circle(p, r, Color(acc.r, acc.g, acc.b, 0.045))
		if theme_fond == "foret":
			for k in 120:
				var p := Vector2(rng.randf_range(0.0, w), rng.randf_range(0.0, h))
				if k % 3 == 0:
					draw_circle(p, rng.randf_range(1.4, 2.8), Color(1.0, 0.92, 0.5, 0.55))
				elif k % 3 == 1:
					var a := rng.randf_range(0.0, TAU)
					draw_line(p, p + Vector2(cos(a), sin(a)) * rng.randf_range(8.0, 17.0), Color(0.35, 0.85, 0.52, 0.32), 2.2)
				else:
					draw_circle(p, rng.randf_range(3.0, 7.0), Color(0.22, 0.62, 0.40, 0.22))
		elif theme_fond == "desert":
			for k in 13:
				var y0 := h * (0.06 + 0.075 * k)
				var pts := PackedVector2Array()
				for i in 22:
					var xx := w * float(i) / 21.0
					pts.append(Vector2(xx, y0 + sin(i * 0.75 + k) * 14.0))
				draw_polyline(pts, Color(1.0, 0.52, 0.80, 0.20), 2.0, true)
			for k in 100:
				var p := Vector2(rng.randf_range(0.0, w), rng.randf_range(0.0, h))
				draw_circle(p, rng.randf_range(1.3, 2.8), Color(1.0, 0.86, 0.52, 0.48))
		else:
			for k in 14:
				var p := Vector2(rng.randf_range(0.0, w), rng.randf_range(0.0, h))
				var pts := PackedVector2Array()
				var a := rng.randf_range(0.0, TAU)
				for i in 6:
					a += rng.randf_range(-0.7, 0.7)
					pts.append(p + Vector2(cos(a), sin(a)) * (i * 16.0))
				draw_polyline(pts, Color(1.0, 0.50, 0.20, 0.34), 2.2, true)
			for k in 90:
				var p2 := Vector2(rng.randf_range(0.0, w), rng.randf_range(0.0, h))
				draw_circle(p2, rng.randf_range(1.3, 3.0), Color(1.0, 0.55, 0.25, 0.55) if k % 2 == 0 else Color(0.72, 0.68, 0.66, 0.32))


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

# --- Arènes de boss (fin de monde, stage x-5) : salle 15×11, caméra dézoomée (planche 18) ---
const ZOOM_ARENE := 0.75
const ARENE_L := 15
const ARENE_H := 11
const BOSS_ARENES := {
	"foret": {"nom": "Gardien Sylvestre", "pv": 10, "vitesse": 1.7, "invocations": []},
	"desert": {"nom": "Gardien du Crépuscule", "pv": 10, "vitesse": 2.0, "invocations": []},
	"volcan": {"nom": "Colosse de Lave", "pv": 10, "vitesse": 1.9, "invocations": []},
}
const ARENES_BOSS := {
	"foret": {"l": 13, "h": 9, "zoom": 0.85,
		"piliers": [Vector2i(2, 2), Vector2i(10, 2), Vector2i(2, 6), Vector2i(10, 6)], "blocs": []},
	"desert": {"l": 15, "h": 11, "zoom": 0.75,
		"piliers": [Vector2i(3, 4), Vector2i(11, 4), Vector2i(3, 6), Vector2i(11, 6)],
		"blocs": [Vector2i(6, 3), Vector2i(8, 3)]},
	"volcan": {"l": 17, "h": 11, "zoom": 0.66,
		"piliers": [Vector2i(2, 3), Vector2i(14, 3), Vector2i(2, 7), Vector2i(14, 7), Vector2i(5, 5), Vector2i(11, 5)],
		"blocs": [Vector2i(6, 4), Vector2i(10, 4)]},
}
const THEME_COULEURS_HUD := {
	"foret": Color(0.55, 0.93, 0.69), "desert": Color(1.0, 0.61, 0.81), "volcan": Color(1.0, 0.65, 0.38),
}
# --- Armes (planches 19/20) : déblocage par monde, utilisations en stage, 1 min dans l'arène de boss ---
const ARMES_MONDE := {
	"foret": ["pistolet"], "desert": ["pistolet", "givre"], "volcan": ["pistolet", "givre", "marteau"],
}
const ARMES_CHARGES := {"pistolet": 2, "givre": 1, "marteau": 1}
const ARMES_RECHARGE := {"pistolet": 2.5, "givre": 5.0, "marteau": 4.5}
const ARMES_COULEURS := {"pistolet": Color(1.0, 0.84, 0.43), "givre": Color(0.55, 0.86, 1.0), "marteau": Color(1.0, 0.59, 0.27)}
const ARME_DUREE_BOSS := 60.0
const PISTOLET_PORTEE := 7
const GIVRE_PORTEE := 3
const MARTEAU_RAYON := 2.1
const COEUR_SOIN_INTERVALLE := 10.0
const COEUR_SOIN_DUREE := 12.0
const COEUR_ARME_DELAI := 15.0
const COEUR_ARME_DUREE := 20.0
const COEUR_ARME_INTERVALLE := 120.0  # nouveau pickup d'arme toutes les 2 min (stages et arène)
const MAX_SOINS_SOL := 2
const MAX_OMBRES_ARENE := 4

var config: Dictionary = {}
var grille: Grid
var depart := Vector2i(1, 1)
var sortie := Vector2i.ZERO
var coeurs: Array[Vector2i] = []
var rng := RandomNumberGenerator.new()

# --- état de la partie ------------------------------------------------------
var etat := "jeu"  # "jeu" | "reussi" | "echoue"
var vies := VIES_MAX
var vies_max := VIES_MAX  # 5 en Facile, 3 en Moyen/Difficile, 1 en Impossible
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
# --- arène de boss / armes / cœurs bonus (sessions boss & armes) ---
var _mode_arene := false
var _fond_arene: FondArene = null
var _boss: Boss
var _boss_pv := 0.0
var _boss_pv_max := 0.0
var _boss_nom := ""
var _boss_couleur := Color.WHITE
var _boss_invocations: Array = []
var _boss_drop_index := 0
var _boss_flash_requis := 1   # nb de Flash pour déclencher les dégâts (Impossible 3/4/5 ; Facile Désert 2, Volcan 3)
var _boss_arme_requis := 1    # nb de coups d'arme pour déclencher les dégâts (Impossible 2/3/4)
var _boss_flash_degats := 1.0 # dégâts par palier de Flash (Facile : 0,5)
var _boss_arme_degats := 1.0  # dégâts par palier d'arme (Facile : 1 ou 0,5)
var _boss_coups_flash := 0
var _boss_coups_arme := 0
var _effets_jeu: EffetsJeu
var _coeurs_bonus: Array[CoeurBonus] = []
var _arme_equipee := ""       # "" = Flash ; sinon pistolet / givre / marteau
var _arme_kind := ""          # arme obtenue dans un stage normal (1 seule par stage)
var _arme_charges := 0
var _arme_charges_max := 1
var _armes_boss := {}         # kind -> secondes restantes (arène de boss, 1 min)
var _recharges := {"pistolet": 1.0, "givre": 1.0, "marteau": 1.0}
var _t_coeur_arme := 0.0
var _coeur_arme_fait := false
var _prochaine_arme_temps := 0.0   # stage normal : prochain pickup périodique (120 s, 240 s...)
var _t_arme_arene := 0.0           # arène : chrono du pickup d'arme périodique (120 s)
var _t_coeur_soin := 0.0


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
	get_viewport().size_changed.connect(_sur_redimension)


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
	var diff: Dictionary = Game.reglages_difficulte()
	vies_max = int(diff["vies"])
	vies = vies_max
	temps = 0.0
	flash_dispo = 1.0
	invulnerable = 0.0
	_temps_recherche = 0.0
	_intensite_detecteur = 0.0
	coef_vitesse = float(config.get("coef_vitesse", 1.0)) * float(diff["vitesse"])
	vitesse_ennemis = coef_vitesse
	_coeurs_collectes = 0
	_renforts_index = 0
	_compteur_ennemis = 0
	_cases_bloquees = {}
	_mode_arene = false
	_boss = null
	_boss_pv = 0.0
	_boss_pv_max = 0.0
	_boss_nom = ""
	_boss_couleur = Color.WHITE
	_boss_invocations = []
	_boss_drop_index = 0
	_boss_flash_requis = 1
	_boss_arme_requis = 1
	_boss_flash_degats = 1.0
	_boss_arme_degats = 1.0
	_boss_coups_flash = 0
	_boss_coups_arme = 0
	_effets_jeu = null
	_coeurs_bonus.clear()
	_arme_equipee = ""
	_arme_kind = ""
	_arme_charges = 0
	_arme_charges_max = 1
	_armes_boss = {}
	_recharges = {"pistolet": 1.0, "givre": 1.0, "marteau": 1.0}
	_t_coeur_arme = 0.0
	_coeur_arme_fait = false
	_prochaine_arme_temps = 0.0
	_t_arme_arene = 0.0
	_t_coeur_soin = 0.0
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
	for c in _coeurs_bonus:
		if is_instance_valid(c):
			c.queue_free()
	_coeurs_bonus.clear()
	for n in [_tactile, _camera, _bobo, _portail, _onde, _fleche, _poussiere, _lumiere_bobo, _modulate, _occulteurs, _boss, _effets_jeu]:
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
	_boss = null
	_effets_jeu = null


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
	_tactile.arme_presse.connect(_changer_arme)
	_tactile.pause_presse.connect(func(): pause_demandee.emit())


func _construire_coeurs() -> void:
	_coeurs_noeuds.clear()
	var i := 0
	for c in coeurs:
		var coeur := Core.new()
		coeur.name = "Coeur%d" % i
		add_child(coeur)
		coeur.initialiser(c, float(i) * 1.3, _theme)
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
	_effets_jeu = EffetsJeu.new()
	_effets_jeu.name = "EffetsJeu"
	add_child(_effets_jeu)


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
	# pas de son ici : le renfort est invoque par la ramassage d'une cle, seul le son de la cle doit s'entendre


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
		_mettre_a_jour_bonus(delta)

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
	# recharges des armes (chacune a sa propre recharge)
	for k in _recharges.keys():
		if float(_recharges[k]) < 1.0:
			_recharges[k] = minf(1.0, float(_recharges[k]) + delta / float(ARMES_RECHARGE[k]))


func _entrees(_delta: float) -> void:
	if _bobo.bloque:
		return
	if Input.is_action_just_pressed("pause"):
		pause_demandee.emit()
		return
	if Input.is_action_just_pressed("flash"):
		_declencher_flash()
	if Input.is_action_just_pressed("arme_speciale"):
		_declencher_arme()
	if Input.is_action_just_pressed("arme_suivante"):
		_changer_arme()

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
	# PC et mobile : l'arme spéciale s'active automatiquement quand Bobo vise un ennemi / le boss à portée
	_auto_arme()


func _verifier_collecte() -> void:
	for coeur in _coeurs_noeuds:
		if is_instance_valid(coeur) and not coeur.collecte_fait and coeur.cellule == _bobo.cellule:
			coeur.ramasser()
			break
	# cœurs bonus : soin (+1 vie) ou cœur d'arme
	for cb in _coeurs_bonus.duplicate():
		if is_instance_valid(cb) and not cb.ramasse and cb.cellule == _bobo.cellule:
			_coeurs_bonus.erase(cb)
			cb.ramasse = true
			if _effets_jeu != null:
				if cb.type == "soin":
					_effets_jeu.soin_ramasse(cb.position)
				else:
					_effets_jeu.halo(cb.position, cb.couleur, 30.0, 0.25, 0.5)
			if cb.type == "soin":
				_soigner(1)
			else:
				Audio.jouer("arme_obtenue")
				_obtenir_arme(cb.kind, cb.position)
			cb.queue_free()


func _verifier_portail() -> void:
	if _portail != null and _portail.ouvert and _bobo.cellule == sortie:
		if _doit_arene() and not _mode_arene:
			_demarrer_arene()
		else:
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
		Audio.jouer("toutes_cles")
		if _portail != null:
			_portail.ouvrir()
	else:
		Audio.jouer("cle_ramassee")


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
## Appui sur la touche « Espace » (E / bouton A) : 1 appui = Flash, 2 appuis rapides (≤ 0,35 s) = arme.
## PC et mobile : arme spéciale automatique quand Bobo vise un ennemi / le boss à portée de l'arme et que la recharge est prête.
func _auto_arme() -> void:
	if etat != "jeu" or _bobo == null or _bobo.bloque:
		return
	if not _arme_possedee():
		return
	if _arme_equipee == "":
		_selectionner_arme_disponible()
	var kind := _arme_equipee
	if kind == "" or float(_recharges.get(kind, 0.0)) < 1.0:
		return
	if _cible_arme_auto(kind):
		_utiliser_arme()


func _cible_arme_auto(kind: String) -> bool:
	var dir := _bobo.direction_case()
	if dir == Vector2i.ZERO:
		return false
	match kind:
		"pistolet":
			var cell := _bobo.cellule
			for d in range(1, PISTOLET_PORTEE + 1):
				cell += dir
				if not grille.est_ouvert(cell):
					break
				if _mode_arene and _boss != null and is_instance_valid(_boss) and not _boss.mort and _boss.cellule == cell:
					return true
				for e in get_tree().get_nodes_in_group("ennemis"):
					if is_instance_valid(e) and (e as Sentinel).cellule == cell:
						return true
			return false
		"givre":
			var perp := Vector2i(-dir.y, dir.x)
			var cells := {}
			for d in range(1, GIVRE_PORTEE + 1):
				for o in range(-(d - 1), d):
					var c: Vector2i = _bobo.cellule + dir * d + perp * o
					if grille.est_ouvert(c):
						cells[c] = true
			if _mode_arene and _boss != null and is_instance_valid(_boss) and not _boss.mort and cells.has(_boss.cellule):
				return true
			for e in get_tree().get_nodes_in_group("ennemis"):
				if is_instance_valid(e) and cells.has((e as Sentinel).cellule):
					return true
			return false
		"marteau":
			var rayon := (MARTEAU_RAYON + 0.15) * TAILLE_CASE
			if _mode_arene and _boss != null and is_instance_valid(_boss) and not _boss.mort and _boss.position.distance_to(_bobo.position) <= rayon:
				return true
			for e in get_tree().get_nodes_in_group("ennemis"):
				if is_instance_valid(e) and (e as Node2D).position.distance_to(_bobo.position) <= rayon:
					return true
			return false
	return false


## Active l’arme sélectionnée (Entrée sur PC, automatiquement sur mobile quand Bobo vise un ennemi) - le Flash reste à part.
func _declencher_arme() -> void:
	if etat != "jeu" or _bobo == null or _bobo.bloque:
		return
	if not _arme_possedee():
		return
	if _arme_equipee == "":
		_selectionner_arme_disponible()
	if _arme_equipee != "":
		_utiliser_arme()


func _selectionner_arme_disponible() -> void:
	if _mode_arene:
		for k in _armes_boss.keys():
			if float(_armes_boss[k]) > 0.0:
				_arme_equipee = str(k)
				return
	elif _arme_kind != "" and _arme_charges > 0:
		_arme_equipee = _arme_kind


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
	for e in get_tree().get_nodes_in_group("ennemis").duplicate():
		if not is_instance_valid(e):
			continue
		var d: Vector2 = (e as Node2D).position - _bobo.position
		if d.length() <= rayon_px:
			var dir_rep := Vector2i.ZERO
			if absf(d.x) > absf(d.y):
				dir_rep = Vector2i(1 if d.x > 0.0 else -1, 0)
			else:
				dir_rep = Vector2i(0, 1 if d.y > 0.0 else -1)
			if _mode_arene:
				# dans l'arène, un Flash élimine les ombres invoquées (1 PV)
				_eliminer_ennemi(e as Sentinel)
			elif e.has_method("etourdir"):
				e.etourdir(FLASH_ETOURDISSEMENT, dir_rep)
			touches += 1
	# Boss (arène) : touché par le Flash s'il est dans le rayon
	if _mode_arene and _boss != null and is_instance_valid(_boss) and not _boss.mort:
		if _boss.position.distance_to(_bobo.position) <= rayon_px:
			_frapper_boss(1, "flash")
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


## Zoom « couverture » de l'arène : la salle remplit toute la fenêtre (aucune bande vide sur les côtés).
## La caméra suit Bobo ; les murs de bordure sont partiellement coupés selon le format de la fenêtre.
func _zoom_arene_pour_taille(view: Vector2) -> float:
	if grille == null:
		return ZOOM_ARENE
	var zw := maxf(0.1, view.x) / float(grille.largeur * TAILLE_CASE)
	var zh := maxf(0.1, view.y) / float(grille.hauteur * TAILLE_CASE)
	return maxf(0.25, maxf(zw, zh))


func _sur_redimension() -> void:
	if not _mode_arene or grille == null or _camera == null:
		return
	if _fond_arene != null and is_instance_valid(_fond_arene):
		_fond_arene.size = get_viewport_rect().size
		_fond_arene.queue_redraw()
	var z := _zoom_arene_pour_taille(get_viewport_rect().size)
	_camera.zoom = Vector2(z, z)
	_camera.position = Vector2(grille.largeur * TAILLE_CASE * 0.5, grille.hauteur * TAILLE_CASE * 0.5)
	_borner_camera()
	queue_redraw()


func _borner_camera() -> void:
	if _camera == null or grille == null:
		return
	var vue: Vector2 = get_viewport_rect().size / maxf(0.1, _camera.zoom.x)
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
	if _mode_arene:
		_hud.maj(vies, vies_max, 0, 0, flash_dispo, temps, etat)
	else:
		_hud.maj(vies, vies_max, coeurs_total - coeurs_restants, coeurs_total, flash_dispo, temps, etat)
	# arme sélectionnée (le Flash a sa propre jauge à part, toujours affichée)
	var possede := _arme_possedee()
	if possede and _arme_equipee == "":
		_selectionner_arme_disponible()
	var kind_aff := ""
	var mode_aff := "stage"
	var val_aff := 0.0
	var max_aff := 1.0
	if possede and _arme_equipee != "":
		kind_aff = _arme_equipee
		if _mode_arene:
			mode_aff = "boss"
			val_aff = float(_armes_boss.get(_arme_equipee, 0.0))
			max_aff = ARME_DUREE_BOSS
		else:
			mode_aff = "stage"
			val_aff = float(_arme_charges)
			max_aff = float(_arme_charges_max)
	_hud.maj_arme(kind_aff, mode_aff, val_aff, max_aff, possede)
	if _mode_arene:
		_hud.maj_boss(true, _boss_pv, _boss_pv_max, _boss_couleur)
	else:
		_hud.maj_boss(false, 0, 0, Color.WHITE)
	if _tactile != null:
		_tactile.zone_arme = _hud.zone_arme()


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
	# Clic sur l'icône d'arme du HUD → changer d'arme (testé avant le tap-to-move)
	if event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT \
			and etat == "jeu" and _hud != null and _hud.zone_arme().size.x > 0.0 and _hud.zone_arme().has_point(event.position):
		_changer_arme()
		get_viewport().set_input_as_handled()
		return
	if event is InputEventMouseMotion and etat == "jeu":
		var pointeur: bool = _dans_bouton_pause(event.position) or (_hud != null and _hud.zone_arme().size.x > 0.0 and _hud.zone_arme().has_point(event.position))
		Input.set_default_cursor_shape(Input.CURSOR_POINTING_HAND if pointeur else Input.CURSOR_ARROW)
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



# ===========================================================================
#  ARÈNE DE BOSS (fin de monde x-5) — planches 17 & 18
# ===========================================================================
func _doit_arene() -> bool:
	return bool(config.get("boss", false))


func _armes_autorisees() -> bool:
	return bool(config.get("armes", true))


func couleur_arme(kind: String) -> Color:
	return ARMES_COULEURS.get(kind, Color.WHITE)


## Libère le contenu du stage normal (cœurs, ennemis, obstacles, portail, occulteurs) avant l'arène.
func _nettoyer_projectiles_boss() -> void:
	for p in get_tree().get_nodes_in_group("projectiles_boss").duplicate():
		if is_instance_valid(p):
			p.queue_free()


func _vider_stage_normal() -> void:
	_nettoyer_projectiles_boss()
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
	if _portail != null and is_instance_valid(_portail):
		_portail.queue_free()
		_portail = null
	if _occulteurs != null and is_instance_valid(_occulteurs):
		_occulteurs.queue_free()
		_occulteurs = null
	for c in _coeurs_bonus:
		if is_instance_valid(c):
			c.queue_free()
	_coeurs_bonus.clear()
	if _fleche != null:
		_fleche.definir(Vector2.ZERO, 0.0)
	_intensite_detecteur = 0.0
	_temps_recherche = 0.0
	if _vignette != null:
		_vignette.definir(0.0)


## Lance l'arène de boss (phase 2 du stage x-5, après le portail) : salle 15×11, caméra dézoomée 0,75.
func _demarrer_arene() -> void:
	if _mode_arene or etat != "jeu":
		return
	_mode_arene = true
	_vider_stage_normal()
	# grille propre au boss (Forêt 13×9, Désert 15×11, Volcan 17×11) : murs + piliers + blocs du monde
	var arene: Dictionary = ARENES_BOSS.get(_theme, ARENES_BOSS["foret"])
	var ale := int(arene["l"])
	var ahe := int(arene["h"])
	var g := Grid.new(ale, ahe)
	for y in range(1, ahe - 1):
		for x in range(1, ale - 1):
			g.creuser(Vector2i(x, y))
	for p in arene["piliers"]:
		if g.dans_limites(p):
			g.poser_mur(p)
	for b in arene["blocs"]:
		if g.dans_limites(b):
			g.poser_mur(b)
	grille = g
	if _fond_arene == null:
		var couche_fond := CanvasLayer.new()
		couche_fond.name = "FondAreneLayer"
		couche_fond.layer = -1
		add_child(couche_fond)
		_fond_arene = FondArene.new()
		_fond_arene.name = "FondArene"
		_fond_arene.theme_fond = _theme
		_fond_arene.mouse_filter = Control.MOUSE_FILTER_IGNORE
		_fond_arene.size = get_viewport_rect().size
		couche_fond.add_child(_fond_arene)
	var zoom_arene := _zoom_arene_pour_taille(get_viewport_rect().size)
	var col := ale / 2
	sortie = Vector2i(col, ahe - 1)
	g.creuser(sortie)
	depart = Vector2i(col, ahe - 2)
	coeurs.clear()
	coeurs_restants = 0
	vitesse_ennemis = coef_vitesse
	# Bobo replacé en bas centre (7,9)
	_bobo.initialiser(grille, depart)
	_bobo.definir_monde(_theme)
	_bobo.bloque = false
	_lumiere_bobo.position = _bobo.position
	if _poussiere != null:
		_poussiere.cible = _bobo
		_poussiere.position = _bobo.position
	_construire_occulteurs()
	_construire_portail()
	# boss : PV selon la difficulté (Facile/Moyen/Impossible 10, Difficile 12) + règles de dégâts
	var diff: Dictionary = Game.reglages_difficulte()
	var cfg: Dictionary = (BOSS_ARENES.get(_theme, BOSS_ARENES["foret"]) as Dictionary).duplicate(true)
	cfg["pv"] = float(diff["boss_pv"])
	_boss_pv_max = float(cfg["pv"])
	_boss_pv = _boss_pv_max
	_boss_flash_requis = 1
	_boss_arme_requis = 1
	_boss_flash_degats = 1.0
	_boss_arme_degats = 1.0
	var monde := clampi(int(config.get("monde", 0)), 0, 2)
	if Game.difficulte == "impossible":
		_boss_flash_requis = 3 + monde  # Forêt 3, Désert 4, Volcan 5 Flash pour -1 PV
		_boss_arme_requis = 2 + monde   # Forêt 2, Désert 3, Volcan 4 coups d'arme pour -1 PV
	elif Game.difficulte == "facile":
		# Facile : demi-PV possibles (0,5 PV par Flash ; armes -1 ou -0,5 selon le monde)
		_boss_flash_degats = 0.5
		match monde:
			0:  # Forêt : 1 Flash = -0,5 ; Pistolet = -1
				_boss_flash_requis = 1
				_boss_arme_requis = 1
				_boss_arme_degats = 1.0
			1:  # Désert : 2 Flash = -0,5 ; armes = -1
				_boss_flash_requis = 2
				_boss_arme_requis = 1
				_boss_arme_degats = 1.0
			_:  # Volcan : 3 Flash = -0,5 ; armes = -0,5
				_boss_flash_requis = 3
				_boss_arme_requis = 1
				_boss_arme_degats = 0.5
	_boss_coups_flash = 0
	_boss_coups_arme = 0
	_t_arme_arene = 0.0
	_boss_nom = str(cfg["nom"])
	_boss_couleur = THEME_COULEURS_HUD.get(_theme, Color.WHITE)
	_boss_invocations = cfg["invocations"]
	_boss_drop_index = 0
	_boss = Boss.new()
	_boss.name = "Boss"
	add_child(_boss)
	_boss.initialiser(self, _theme, Vector2i(col, 1 if ahe <= 9 else 2), cfg)
	# armes : on repart du Flash seul dans l'arène (on les obtient via les cœurs d'armes du boss)
	_arme_equipee = ""
	_arme_kind = ""
	_arme_charges = 0
	_armes_boss = {}
	for k in _recharges.keys():
		_recharges[k] = 1.0
	flash_dispo = 1.0
	_t_coeur_soin = 0.0
	_t_coeur_arme = 0.0
	# caméra dézoomée : toute l'arène visible (paysage et portrait)
	if _camera != null:
		_camera.zoom = Vector2(zoom_arene, zoom_arene)
		_camera.position = Vector2(ale * TAILLE_CASE * 0.5, ahe * TAILLE_CASE * 0.5)
		_borner_camera()
	Audio.jouer_musique("musique_boss")
	Audio.jouer("boss_apparition")
	_rafraichir_hud()
	queue_redraw()


func _sur_boss_touche() -> void:
	Audio.jouer("boss_touche", -2.0)
	# le boss est seul dans l'arène (aucune invocation d'ombre) ; il lâche une arme
	_drop_arme_boss()


func _invoquer_ombres() -> void:
	var vivants := 0
	for e in _ennemis:
		if is_instance_valid(e):
			vivants += 1
	var place := MAX_OMBRES_ARENE - vivants
	if place <= 0:
		return
	var faits := 0
	for i in _boss_invocations.size():
		if faits >= place:
			break
		var cel := _cellule_libre_aleatoire()
		if cel.x < 0:
			break
		var e := _creer_ennemi(str(_boss_invocations[i]), cel, 7000 + _compteur_ennemis, true)
		if e != null:
			faits += 1
	if faits > 0:
		Audio.jouer("boss_invocation", -3.0)


## Le boss lâche un cœur d'arme à chaque PV perdu (arme du monde : 1 / 2 / 3 selon le monde).
func _drop_arme_boss() -> void:
	var liste: Array = ARMES_MONDE.get(_theme, ["pistolet"])
	if liste.is_empty():
		return
	var kind := str(liste[_boss_drop_index % liste.size()])
	_boss_drop_index += 1
	_spawn_coeur_arme(kind, COEUR_ARME_DUREE)


func _frapper_boss(points: float, source: String) -> void:
	if _boss == null or not is_instance_valid(_boss):
		return
	if _boss.mort or _boss.apparition > 0.0 or _boss.invulnerable > 0.0:
		return
	# Multi-coups : plusieurs coups (Flash ou arme) peuvent être nécessaires avant de retirer des PV (Impossible, Facile Désert/Volcan)
	var degats := points
	if source == "flash":
		if _boss_flash_requis > 1:
			_boss_coups_flash += 1
			if _boss_coups_flash < _boss_flash_requis:
				_boss._flash = 0.10
				return
			_boss_coups_flash = 0
		degats = _boss_flash_degats
	elif source == "pistolet" or source == "marteau":
		if _boss_arme_requis > 1:
			_boss_coups_arme += 1
			if _boss_coups_arme < _boss_arme_requis:
				_boss._flash = 0.10
				return
			_boss_coups_arme = 0
		degats = _boss_arme_degats
	if not _boss.blesser(degats):
		return
	_boss_pv = _boss.pv
	if _effets_jeu != null:
		_effets_jeu.boss_touche(_boss.position, _boss_couleur)
	if _boss_pv <= 0.001:
		_sur_boss_vaincu()
	else:
		_sur_boss_touche()


func _sur_boss_vaincu() -> void:
	_nettoyer_projectiles_boss()
	var pos: Vector2 = _bobo.position
	if _boss != null and is_instance_valid(_boss):
		pos = _boss.position
	Audio.jouer("boss_vaincu")
	if _effets_jeu != null:
		_effets_jeu.boss_vaincu(pos, _boss_couleur)
	# les ombres invoquées restantes éclatent
	for e in get_tree().get_nodes_in_group("ennemis").duplicate():
		if is_instance_valid(e):
			_eliminer_ennemi(e as Sentinel)
	# le cœur d'arme au sol disparaît ; le boss s'efface
	for c in _coeurs_bonus.duplicate():
		if is_instance_valid(c) and c.type == "arme":
			_coeurs_bonus.erase(c)
			_expirer_coeur_bonus(c)
	if _boss != null and is_instance_valid(_boss):
		_boss.queue_free()
	_boss = null
	_boss_pv = 0
	# le portail s'ouvre → Bobo sort → MISSION ACCOMPLIE (flux normal)
	if _portail != null:
		_portail.ouvrir()
		Audio.jouer("portail_ouvre")
	_rafraichir_hud()


# ===========================================================================
#  CŒURS BONUS (soin +1 vie dans l'arène, cœur d'arme en stage / arène)
# ===========================================================================
func _mettre_a_jour_bonus(delta: float) -> void:
	# expiration des cœurs bonus
	for c in _coeurs_bonus.duplicate():
		if is_instance_valid(c) and not c.ramasse and c.age >= c.duree:
			_coeurs_bonus.erase(c)
			_expirer_coeur_bonus(c)
	if _mode_arene:
		# armes obtenues au boss : 1 minute puis disparition (retour au Flash si c'était l'arme active)
		for k in _armes_boss.keys():
			_armes_boss[k] = float(_armes_boss[k]) - delta
			if float(_armes_boss[k]) <= 0.0:
				_armes_boss.erase(k)
				if _arme_equipee == k:
					_fin_arme(k)
		# pickup d'arme périodique : toutes les 2 min s'il n'y en a pas déjà un au sol (durée 1 min)
		_t_arme_arene += delta
		if _t_arme_arene >= COEUR_ARME_INTERVALLE:
			_t_arme_arene = 0.0
			if _nb_coeurs_bonus("arme") == 0:
				_spawn_arme_aleatoire(ARME_DUREE_BOSS)
		# cœurs de soin : 1 toutes les 10 s si Bobo a moins de 3 vies, max 2 au sol
		if vies < vies_max:
			_t_coeur_soin += delta
			if _t_coeur_soin >= COEUR_SOIN_INTERVALLE and _nb_coeurs_bonus("soin") < MAX_SOINS_SOL:
				_t_coeur_soin = 0.0
				_spawn_coeur_soin()
		else:
			_t_coeur_soin = 0.0
	else:
		# stage normal : 1er pickup vers 15 s, puis un nouveau toutes les 2 min (120 s, 240 s...), reste 20 s
		if _armes_autorisees():
			_t_coeur_arme += delta
			if not _coeur_arme_fait:
				if _t_coeur_arme >= COEUR_ARME_DELAI:
					_coeur_arme_fait = true
					_spawn_arme_aleatoire(COEUR_ARME_DUREE)
					_prochaine_arme_temps = COEUR_ARME_INTERVALLE
			elif _t_coeur_arme >= _prochaine_arme_temps:
				if _nb_coeurs_bonus("arme") == 0:
					_spawn_arme_aleatoire(COEUR_ARME_DUREE)
				_prochaine_arme_temps += COEUR_ARME_INTERVALLE


func _nb_coeurs_bonus(type_f: String) -> int:
	var n := 0
	for c in _coeurs_bonus:
		if is_instance_valid(c) and c.type == type_f:
			n += 1
	return n


func _cellule_libre_aleatoire() -> Vector2i:
	var occ := {_bobo.cellule: true, sortie: true}
	if _boss != null and is_instance_valid(_boss):
		occ[_boss.cellule] = true
	for e in _ennemis:
		if is_instance_valid(e):
			occ[e.cellule] = true
	for c in _coeurs_bonus:
		if is_instance_valid(c):
			occ[c.cellule] = true
	for c2 in _coeurs_noeuds:
		if is_instance_valid(c2):
			occ[c2.cellule] = true
	var cand: Array[Vector2i] = []
	for y in grille.hauteur:
		for x in grille.largeur:
			var cell := Vector2i(x, y)
			if grille.est_ouvert(cell) and not occ.has(cell) and not est_bloquee(cell):
				cand.append(cell)
	if cand.is_empty():
		return Vector2i(-1, -1)
	return cand[rng.randi_range(0, cand.size() - 1)]


func _ajouter_coeur_bonus(cell: Vector2i, type_c: String, kind: String, duree: float) -> CoeurBonus:
	if cell.x < 0:
		return null
	var c := CoeurBonus.new()
	c.name = ("Soin_%d" if type_c == "soin" else "Arme_%d") % _coeurs_bonus.size()
	add_child(c)
	c.initialiser(cell, type_c, kind, duree, rng.randf() * TAU)
	_coeurs_bonus.append(c)
	return c


func _spawn_coeur_soin() -> CoeurBonus:
	var c := _ajouter_coeur_bonus(_cellule_libre_aleatoire(), "soin", "", COEUR_SOIN_DUREE)
	if c != null and _effets_jeu != null:
		_effets_jeu.coeur_apparait(c.position)
	return c


func _spawn_arme_aleatoire(duree: float) -> void:
	var liste: Array = ARMES_MONDE.get(_theme, ["pistolet"])
	if liste.is_empty():
		return
	var kind := str(liste[rng.randi_range(0, liste.size() - 1)])
	_spawn_coeur_arme(kind, duree)


func _spawn_coeur_arme(kind: String, duree: float) -> CoeurBonus:
	var c := _ajouter_coeur_bonus(_cellule_libre_aleatoire(), "arme", kind, duree)
	if c != null and _effets_jeu != null:
		_effets_jeu.coeur_apparait(c.position)
	return c


func _expirer_coeur_bonus(c: CoeurBonus) -> void:
	if not is_instance_valid(c):
		return
	if _effets_jeu != null:
		_effets_jeu.coeur_expire(c.position)
	c.queue_free()


func _soigner(n: int) -> void:
	if vies >= vies_max:
		return
	vies = min(vies_max, vies + n)
	Audio.jouer("coeur")
	_vie_gagnee()


func _vie_gagnee() -> void:
	pass


# ===========================================================================
#  ARMES (planches 19 & 20) : Flash de base + Pistolet / Givre / Marteau
# ===========================================================================
func _arme_possedee() -> bool:
	if _mode_arene:
		return not _armes_boss.is_empty()
	return _arme_kind != "" and _arme_charges > 0


func _obtenir_arme(kind: String, pos: Vector2) -> void:
	if _mode_arene:
		_armes_boss[kind] = ARME_DUREE_BOSS
	else:
		_arme_kind = kind
		_arme_charges_max = int(ARMES_CHARGES.get(kind, 1))
		_arme_charges = _arme_charges_max
	_arme_equipee = kind
	_recharges[kind] = 1.0
	if _effets_jeu != null:
		_effets_jeu.arme_obtenue(pos, couleur_arme(kind))


func _fin_arme(kind: String) -> void:
	if _mode_arene:
		_armes_boss.erase(kind)
	else:
		_arme_kind = ""
		_arme_charges = 0
	_arme_equipee = ""
	if _arme_possedee():
		# une autre arme est encore possédée (arène) : on la sélectionne
		_selectionner_arme_disponible()
	Audio.jouer("arme_fin")
	if _effets_jeu != null and _bobo != null:
		_effets_jeu.arme_fin(_bobo.position, couleur_arme(kind))


## Change d'arme sélectionnée : fait défiler UNIQUEMENT les armes possédées (X / Tab, LB/RB, clic / tap sur le HUD).
func _changer_arme() -> void:
	if etat != "jeu" or _bobo == null or _bobo.bloque:
		return
	var options: Array[String] = []
	if _mode_arene:
		for k in _armes_boss.keys():
			if float(_armes_boss[k]) > 0.0:
				options.append(str(k))
	elif _arme_kind != "" and _arme_charges > 0:
		options.append(_arme_kind)
	if options.is_empty():
		_arme_equipee = ""
		return
	var i := options.find(_arme_equipee)
	_arme_equipee = options[(i + 1) % options.size()]
	Audio.jouer("clic", -12.0)


func _utiliser_arme() -> void:
	var kind := _arme_equipee
	if kind == "" or float(_recharges.get(kind, 0.0)) < 1.0:
		return
	_recharges[kind] = 0.0
	var dir := _bobo.direction_case()
	match kind:
		"pistolet":
			_arme_pistolet(dir)
		"givre":
			_arme_givre(dir)
		"marteau":
			_arme_marteau()
	if not _mode_arene:
		_arme_charges -= 1
		if _arme_charges <= 0:
			_fin_arme(kind)


func _dir_cardinale(v: Vector2) -> Vector2i:
	if absf(v.x) > absf(v.y):
		return Vector2i(1 if v.x > 0.0 else -1, 0)
	return Vector2i(0, 1 if v.y > 0.0 else -1)


## Pistolet de lumière : tir droit (7 cases, 1 case de large) — −1 PV au boss, élimine l'ombre touchée.
func _arme_pistolet(dir: Vector2i) -> void:
	Audio.jouer("tir_pistolet", -4.0)
	if _effets_jeu != null:
		_effets_jeu.rayon(_bobo.position, dir, PISTOLET_PORTEE * TAILLE_CASE, couleur_arme("pistolet"))
	var cell := _bobo.cellule
	for d in range(1, PISTOLET_PORTEE + 1):
		cell += dir
		if not grille.est_ouvert(cell):
			break
		if _mode_arene and _boss != null and is_instance_valid(_boss) and not _boss.mort and _boss.cellule == cell:
			_frapper_boss(1, "pistolet")
			break
		var cible: Sentinel = null
		for e in get_tree().get_nodes_in_group("ennemis"):
			if is_instance_valid(e) and (e as Sentinel).cellule == cell:
				cible = e as Sentinel
				break
		if cible != null:
			_eliminer_ennemi(cible)
			break


## Souffle de givre : cône de 3 cases devant Bobo — gèle (ombres 4 s ; boss 2,5 s + fragile ×2).
func _arme_givre(dir: Vector2i) -> void:
	Audio.jouer("souffle_givre", -3.0)
	if _effets_jeu != null:
		_effets_jeu.cone(_bobo.position, dir, (GIVRE_PORTEE + 0.4) * TAILLE_CASE, couleur_arme("givre"))
	var perp := Vector2i(-dir.y, dir.x)
	var cells := {}
	for d in range(1, GIVRE_PORTEE + 1):
		for o in range(-(d - 1), d):
			var c: Vector2i = _bobo.cellule + dir * d + perp * o
			if grille.est_ouvert(c):
				cells[c] = true
	for e in get_tree().get_nodes_in_group("ennemis"):
		if is_instance_valid(e) and cells.has((e as Sentinel).cellule):
			(e as Sentinel).figer(4.0)
	if _mode_arene and _boss != null and is_instance_valid(_boss) and not _boss.mort and cells.has(_boss.cellule):
		_boss.figer(2.5)


## Marteau (onde de choc) : repousse de 2 cases autour de Bobo (rayon 2 cases) ;
## une ombre qui percute un mur est éliminée ; le boss qui percute un mur/pilier perd 1 PV + étourdi 2 s.
func _arme_marteau() -> void:
	Audio.jouer("onde_marteau", -2.0)
	var rayon := (MARTEAU_RAYON + 0.15) * TAILLE_CASE
	if _effets_jeu != null:
		_effets_jeu.impact(_bobo.position, couleur_arme("marteau"), rayon)
	for e in get_tree().get_nodes_in_group("ennemis").duplicate():
		if not is_instance_valid(e):
			continue
		var s := e as Sentinel
		var d: Vector2 = s.position - _bobo.position
		if d.length() > rayon:
			continue
		var bouge := _repousser_ennemi(s, _dir_cardinale(d), 2)
		if bouge < 2:
			_eliminer_ennemi(s)
		else:
			s.etourdir(1.0, Vector2i.ZERO)
	if _mode_arene and _boss != null and is_instance_valid(_boss) and not _boss.mort:
		var db: Vector2 = _boss.position - _bobo.position
		if db.length() <= rayon:
			var bouge_b := _boss.repousser(_dir_cardinale(db), 2)
			if bouge_b < 2:
				_frapper_boss(1, "marteau")
				if _boss != null and is_instance_valid(_boss) and not _boss.mort:
					_boss.etourdi = maxf(_boss.etourdi, 2.0)


## Repousse une ombre de `cases` cases dans `dir`. Retourne les cases parcourues (< cases = mur touché).
func _repousser_ennemi(s: Sentinel, dir: Vector2i, cases: int) -> int:
	if dir == Vector2i.ZERO:
		return 0
	if s.en_mouvement:
		s.en_mouvement = false
		s.position = Sentinel.centre_px(s.cellule)
	var bouge := 0
	for k in cases:
		var c: Vector2i = s.cellule + dir
		if grille.est_ouvert(c) and not est_bloquee(c):
			s.precedente = s.cellule
			s.cellule = c
			bouge += 1
		else:
			break
	s.position = Sentinel.centre_px(s.cellule)
	return bouge


## Élimine une ombre (Pistolet, Marteau sur mur, Flash dans l'arène) : éclat + retrait.
func _eliminer_ennemi(s: Sentinel) -> void:
	if s == null or not is_instance_valid(s):
		return
	_ennemis.erase(s)
	if _effets_jeu != null:
		_effets_jeu.ombre_eliminee(s.position, _theme)
	s.queue_free()
