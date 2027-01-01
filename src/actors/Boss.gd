class_name Boss
extends Node2D
## Boss de fin de monde (Gardien Sylvestre / Gardien du Crépuscule / Colosse de Lave) :
## se déplace sur la grille de l'arène, poursuit Bobo, attaque avec l'arme de son monde
## (Pistolet / Givre / Marteau), perd des PV sous les coups (Flash, Pistolet, Givre, Marteau),
## peut être gelé par le Givre (fragile : coup suivant ×2). Le contact blesse Bobo (1 vie, recul).

const TAILLE_CASE := 64.0
const RAYON_CONTACT := 44.0
const INVULNERABLE_APRES_COUP := 2.0
const ETOURDI_APRES_COUP := 1.5

## Arme utilisée par chaque boss (même famille que l'arme du monde) + réglages de tir.
const ARMES_BOSS := {
	"foret": {"arme": "pistolet", "cadence": 2.4, "delai": 1.3, "vitesse": 300.0, "portee": 7.0},
	"desert": {"arme": "givre", "cadence": 2.7, "delai": 1.5, "vitesse": 260.0, "portee": 4.2},
	"volcan": {"arme": "marteau", "cadence": 2.9, "delai": 1.5, "vitesse": 240.0, "portee": 3.0},
}

var stage: Stage
var theme := "foret"
var nom := "Gardien Sylvestre"
var pv := 10.0
var pv_max := 10.0
var vitesse := 1.7
var arme_boss := "pistolet"
var cadence_tir := 2.4
var vitesse_tir := 300.0
var portee_tir := 7.0
var cellule := Vector2i.ZERO
var precedente := Vector2i(-1, -1)
var en_mouvement := false
var etourdi := 0.0
var gele := 0.0
var fragile := false
var invulnerable := 0.0
var apparition := 0.0
var mort := false

var _depart := Vector2.ZERO
var _arrivee := Vector2.ZERO
var _t := 0.0
var _duree := 0.5
var _delai := 0.1
var _sprite: Sprite2D
var _lumiere: PointLight2D
var _textures: Array[Texture2D] = []
var _frame_t := 0.0
var _phase := 0.0
var _flash := 0.0
var _tir_temps := 1.3
var _attaque_anim := 0.0


static func centre_px(c: Vector2i) -> Vector2:
	return Vector2(c.x * TAILLE_CASE + TAILLE_CASE * 0.5, c.y * TAILLE_CASE + TAILLE_CASE * 0.5)


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	_lumiere = PointLight2D.new()
	_lumiere.name = "Halo"
	_lumiere.texture = load("res://assets/sprites/fx/lumiere_flash.png")
	_lumiere.texture_scale = 1.7
	_lumiere.color = Stage.THEME_LUEURS.get(theme, Color(1.0, 0.5, 0.7))
	_lumiere.energy = 1.2
	_lumiere.shadow_enabled = false
	add_child(_lumiere)
	_charger_textures()


func _charger_textures() -> void:
	_textures = [load("res://assets/sprites/boss/%s_a.png" % theme), load("res://assets/sprites/boss/%s_b.png" % theme)]
	if _sprite != null:
		_sprite.texture = _textures[0]


## À appeler juste après add_child() : place le boss et lance son apparition (0,6 s).
func initialiser(p_stage: Stage, p_theme: String, p_cellule: Vector2i, p_config: Dictionary) -> void:
	stage = p_stage
	theme = p_theme
	cellule = p_cellule
	nom = str(p_config.get("nom", "Gardien"))
	pv = float(p_config.get("pv", 10))
	pv_max = pv
	vitesse = float(p_config.get("vitesse", 1.7))
	var arme_cfg: Dictionary = ARMES_BOSS.get(theme, ARMES_BOSS["foret"])
	arme_boss = str(arme_cfg["arme"])
	cadence_tir = float(arme_cfg["cadence"])
	vitesse_tir = float(arme_cfg["vitesse"])
	portee_tir = float(arme_cfg["portee"])
	_tir_temps = float(arme_cfg["delai"])
	position = centre_px(cellule)
	precedente = Vector2i(-1, -1)
	en_mouvement = false
	etourdi = 0.0
	gele = 0.0
	fragile = false
	invulnerable = 0.0
	mort = false
	_flash = 0.0
	_frame_t = 0.0
	_attaque_anim = 0.0
	_phase = float((cellule.x * 37 + cellule.y * 91) % 100) * 0.0628
	apparition = 0.6
	scale = Vector2(0.2, 0.2)
	modulate = Color(1.0, 0.7, 0.9, 0.0)
	_delai = 0.1
	_lumiere.color = Stage.THEME_LUEURS.get(theme, Color(1.0, 0.5, 0.7))
	_lumiere.energy = 1.2
	_charger_textures()


func _process(delta: float) -> void:
	_frame_t += delta
	if _attaque_anim > 0.0:
		_attaque_anim = maxf(0.0, _attaque_anim - delta)
	# --- apparition (0,6 s) ---
	if apparition > 0.0:
		apparition = maxf(0.0, apparition - delta)
		var pa := clampf(1.0 - apparition / 0.6, 0.0, 1.0)
		scale = Vector2.ONE * lerpf(0.2, 1.0, pa)
		modulate = Color(1.0, lerpf(0.7, 1.0, pa), lerpf(0.9, 1.0, pa), clampf(pa * 1.6, 0.0, 1.0))
		if apparition <= 0.0:
			scale = Vector2.ONE
			modulate = Color.WHITE
			invulnerable = 0.0
			_delai = 0.2
			if stage != null and stage._effets_jeu != null:
				stage._effets_jeu.apparition_boss(position, theme)
		_animer()
		return
	if mort:
		_animer()
		return
	if invulnerable > 0.0:
		invulnerable = maxf(0.0, invulnerable - delta)
	if etourdi > 0.0:
		etourdi = maxf(0.0, etourdi - delta)
	if gele > 0.0:
		gele = maxf(0.0, gele - delta)
	if _flash > 0.0:
		_flash = maxf(0.0, _flash - delta)
	# --- tir avec l'arme du monde (suspendu si étourdi, gelé ou invulnérable) ---
	if stage != null and stage.etat == "jeu" and gele <= 0.0 and etourdi <= 0.0 and invulnerable <= 0.0:
		_tir_temps -= delta
		if _tir_temps <= 0.0:
			_attaquer()
			var variation := stage.rng.randf_range(-0.25, 0.30) if stage.rng != null else 0.0
			_tir_temps = maxf(1.2, cadence_tir + variation)
	_animer()
	# --- déplacement sur la grille (suspendu si étourdi ou gelé) ---
	if en_mouvement:
		if gele <= 0.0 and etourdi <= 0.0:
			_t += delta
			var p := clampf(_t / _duree, 0.0, 1.0)
			position = _depart.lerp(_arrivee, p * p * (3.0 - 2.0 * p))
			if p >= 1.0:
				position = _arrivee
				en_mouvement = false
				_delai = 0.05
	elif gele <= 0.0 and etourdi <= 0.0 and stage != null and stage.etat == "jeu":
		_delai -= delta
		if _delai <= 0.0:
			_choisir_et_partir()
	_verifier_contact()


## Tire avec l'arme du monde du boss : Pistolet = 1 rayon droit, Givre = cône de 3 éclats, Marteau = orbe de choc.
func _attaquer() -> void:
	if stage == null or stage._bobo == null or mort or apparition > 0.0 or gele > 0.0 or etourdi > 0.0:
		return
	var cible: Vector2 = stage._bobo.position
	var dir: Vector2 = cible - position
	if dir.length() < 8.0:
		return
	dir = dir.normalized()
	if arme_boss == "pistolet":
		if absf(dir.x) >= absf(dir.y):
			dir = Vector2(1.0 if dir.x > 0.0 else -1.0, 0.0)
		else:
			dir = Vector2(0.0, 1.0 if dir.y > 0.0 else -1.0)
	_attaque_anim = 0.32
	match arme_boss:
		"givre":
			_lancer_projectile(dir, -0.20)
			_lancer_projectile(dir, 0.0)
			_lancer_projectile(dir, 0.20)
			Audio.jouer("souffle_givre", -6.0, 0.82)
		"marteau":
			_lancer_projectile(dir, 0.0)
			Audio.jouer("onde_marteau", -6.0, 0.82)
		_:
			_lancer_projectile(dir, 0.0)
			Audio.jouer("tir_pistolet", -5.0, 0.80)


func _lancer_projectile(dir: Vector2, angle: float) -> void:
	if stage == null:
		return
	var p := ProjectileBoss.new()
	p.initialiser(stage, arme_boss, position, dir.rotated(angle), vitesse_tir, portee_tir)
	stage.add_child(p)


func _animer() -> void:
	if _sprite == null:
		return
	var bouge := en_mouvement and gele <= 0.0 and etourdi <= 0.0 and apparition <= 0.0
	var cadence := 4.0 if bouge else 2.4
	if gele > 0.0:
		_sprite.texture = _textures[0]
	else:
		_sprite.texture = _textures[int(_frame_t * cadence) % 2]
	# mouvement : rebond + balancement quand il marche, oscillation douce sinon ; tremblement quand touché
	var saut := 0.0
	var penche := 0.0
	var etire := 1.0
	if gele > 0.0:
		saut = 0.0
	elif bouge:
		var rebond := absf(sin(_frame_t * 7.6 + _phase))
		saut = 5.5 * rebond
		penche = sin(_frame_t * 7.6 + _phase) * 0.075
		etire = 1.0 + 0.07 * sin(_frame_t * 15.2 + _phase)
	elif etourdi > 0.0:
		saut = 1.2 + 1.2 * sin(_frame_t * 5.0)
		penche = sin(_frame_t * 10.0) * 0.15
	else:
		var p := 0.5 + 0.5 * sin(_frame_t * 2.4 + _phase)
		saut = 2.5 * p
		penche = sin(_frame_t * 2.4 + _phase) * 0.025
		etire = 1.0 + 0.04 * p
	if _attaque_anim > 0.0:
		var k := clampf(_attaque_anim / 0.32, 0.0, 1.0)
		etire *= 1.0 + 0.10 * k
		saut += 3.0 * k
	var tremble := 0.0
	if _flash > 0.0:
		tremble = sin(_frame_t * 72.0) * 6.0 * clampf(_flash / 0.26, 0.0, 1.0)
	_sprite.position = Vector2(tremble, -saut)
	_sprite.rotation = penche
	_sprite.scale = Vector2(1.0 / sqrt(maxf(0.5, etire)), etire)
	# teintes d'état : gelé (bleu glacé), touché (blanchit), étourdi (gris-bleu), invulnérable (scintille)
	var c := Color.WHITE
	if gele > 0.0:
		c = Color(0.62, 0.86, 1.18)
	elif _flash > 0.0:
		c = Color(2.4, 2.4, 2.4)
	elif etourdi > 0.0:
		c = Color(0.72, 0.78, 0.9)
	elif invulnerable > 0.0:
		c = Color(1.55, 1.6, 1.75) if fmod(invulnerable, 0.16) < 0.11 else Color(1.2, 1.22, 1.3)
	_sprite.modulate = c
	# halo : respire, baisse quand gelé / étourdi, s'intensifie au tir
	var eco := 1.15 + 0.35 * sin(_frame_t * 2.6 + _phase)
	if gele > 0.0:
		eco = 0.75
	elif etourdi > 0.0:
		eco = 0.55
	if _attaque_anim > 0.0:
		eco += 0.45 * clampf(_attaque_anim / 0.32, 0.0, 1.0)
	_lumiere.energy = eco


func _choisir_et_partir() -> void:
	if en_mouvement or mort or gele > 0.0 or etourdi > 0.0 or apparition > 0.0:
		return
	if stage == null or stage.grille == null or stage.etat != "jeu":
		return
	var cible := choisir_case()
	if cible.x >= 0 and stage.grille.est_ouvert(cible) and cible != cellule and not stage.est_bloquee(cible):
		_partir(cible)
	else:
		_delai = 0.25


func choisir_case() -> Vector2i:
	if stage == null or stage._bobo == null:
		return Vector2i(-1, -1)
	var cible: Vector2i = stage._bobo.cellule
	var chemin: Array[Vector2i] = Pathfinder.astar(stage.grille, cellule, cible, stage.cases_bloquees())
	if chemin.size() >= 2:
		return chemin[1]
	var voisins: Array[Vector2i] = stage.grille.voisins_ouverts(cellule)
	if voisins.is_empty():
		return Vector2i(-1, -1)
	return voisins[stage.rng.randi_range(0, voisins.size() - 1)]


func _partir(cible: Vector2i) -> void:
	if stage != null and stage._effets_jeu != null:
		stage._effets_jeu.sillage_boss(centre_px(cellule), theme)
	precedente = cellule
	cellule = cible
	_depart = position
	_arrivee = centre_px(cible)
	var boost := 1.0 + 0.10 * float(pv_max - pv)  # s'énerve à mesure qu'il perd des PV
	_duree = 1.0 / maxf(0.3, vitesse * boost)
	_t = 0.0
	en_mouvement = true


## Inflige des dégâts au boss. Retourne vrai si le coup a porté (pas invulnérable, pas en apparition).
func blesser(points: float = 1.0) -> bool:
	if mort or apparition > 0.0 or invulnerable > 0.0:
		return false
	if stage != null and stage.etat != "jeu":
		return false
	var degats: float = points * (2.0 if fragile else 1.0)
	fragile = false
	gele = 0.0
	pv = maxf(0.0, pv - degats)
	_flash = 0.26
	invulnerable = INVULNERABLE_APRES_COUP
	etourdi = maxf(etourdi, ETOURDI_APRES_COUP)
	if en_mouvement:
		en_mouvement = false
		position = centre_px(cellule)
	if pv <= 0.001:
		pv = 0.0
		mort = true
		en_mouvement = false
	return true


## Gèle le boss (Givre) : immobile pendant `duree` secondes et fragile (coup suivant ×2).
func figer(duree: float) -> void:
	if mort:
		return
	gele = maxf(gele, duree)
	etourdi = 0.0
	fragile = true
	if en_mouvement:
		en_mouvement = false
		position = centre_px(cellule)


## Repousse le boss de `cases` cases dans `dir`. Retourne les cases parcourues (< cases = mur/pilier touché).
func repousser(dir: Vector2i, cases: int) -> int:
	if mort or stage == null or dir == Vector2i.ZERO:
		return 0
	if en_mouvement:
		en_mouvement = false
		position = centre_px(cellule)
	var avant := position
	var bouge := 0
	for k in cases:
		var c: Vector2i = cellule + dir
		if stage.grille.est_ouvert(c) and not stage.est_bloquee(c):
			precedente = cellule
			cellule = c
			bouge += 1
		else:
			break
	if bouge > 0 and stage != null and stage._effets_jeu != null:
		stage._effets_jeu.sillage_boss(avant, theme)
	position = centre_px(cellule)
	return bouge


func _verifier_contact() -> void:
	if stage == null or stage._bobo == null or stage.etat != "jeu" or mort or apparition > 0.0:
		return
	var b: Robot = stage._bobo
	if b.bloque:
		return
	if position.distance_to(b.position) <= RAYON_CONTACT:
		var d: Vector2 = b.position - position
		var dir := Vector2i.ZERO
		if absf(d.x) > absf(d.y):
			dir = Vector2i(1 if d.x > 0.0 else -1, 0)
		else:
			dir = Vector2i(0, 1 if d.y > 0.0 else -1)
		stage.blesser(dir)
