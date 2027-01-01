class_name Sentinel
extends Node2D
## Base commune des ennemis d'ombre : déplacement fluide sur la grille, contact (dégât),
## étourdissement + repoussement par le Flash, apparition, halo magenta.
## Les sous-classes (Patrouilleur, Chasseur, Gardien) définissent le comportement.

const TAILLE_CASE := 64.0
const RAYON_CONTACT := 36.0

var stage: Stage
var type_ennemi := "patrouilleur"
var grille: Grid
var rng := RandomNumberGenerator.new()
var cellule := Vector2i.ZERO
var precedente := Vector2i(-1, -1)
var en_mouvement := false
var etourdi := 0.0
var apparition := 0.0
var vitesse := 2.8

var _depart_px := Vector2.ZERO
var _arrivee_px := Vector2.ZERO
var _t := 0.0
var _duree := 0.3
var _attente_mouvement := 0.0
var _frame_t := 0.0
var _textures: Array[Texture2D] = []
var _sprite: Sprite2D
var _lumiere: PointLight2D
var _derniere_case_bobo := Vector2i(-1, -1)
# --- animations (purement visuelles : appliquées au sprite / halo, jamais à la position logique) ---
var _eclat := 0.0          # > 0 : éclat d'alerte en cours (halo renforcé + « ! »)
var _repos_visuel := false  # état « repos » (Chasseur) : halo éteint, sprite teinté grisâtre
var _phase := 0.0           # déphasage pour désynchroniser les ennemis
var _label_alerte: Label
# --- particules de biome (Forêt / Désert / Volcan) : purement visuelles ---
var _effets: EffetsBiome
var _trainee_t := 0.0       # cadence d'émission de la traînée de déplacement
var _eclat_prec := 0.0      # pour déclencher la gerbe de particules une seule fois par éclat


static func centre_px(c: Vector2i) -> Vector2:
	return Vector2(c.x * TAILLE_CASE + TAILLE_CASE * 0.5, c.y * TAILLE_CASE + TAILLE_CASE * 0.5)


func _ready() -> void:
	add_to_group("ennemis")
	# particules du biome (créées avant le sprite pour être dessinées derrière l'ennemi)
	_effets = EffetsBiome.new()
	_effets.name = "Effets"
	add_child(_effets)
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	_textures = [load("res://assets/sprites/ennemis/%s_a.png" % type_ennemi),
			load("res://assets/sprites/ennemis/%s_b.png" % type_ennemi)]
	_sprite.texture = _textures[0]

	_lumiere = PointLight2D.new()
	_lumiere.name = "Halo"
	_lumiere.texture = load("res://assets/sprites/fx/lumiere_flash.png")
	_lumiere.texture_scale = 0.95
	_lumiere.color = Color(1.0, 0.36, 0.76)
	_lumiere.energy = 0.55
	_lumiere.shadow_enabled = false
	add_child(_lumiere)

	# « ! » affiché au-dessus de l'ennemi lors d'un éclat d'alerte (Chasseur qui repère Bobo)
	_label_alerte = Label.new()
	_label_alerte.name = "Alerte"
	_label_alerte.text = "!"
	_label_alerte.add_theme_font_size_override("font_size", 30)
	_label_alerte.add_theme_color_override("font_color", Color(1.0, 0.90, 0.45))
	_label_alerte.add_theme_color_override("font_outline_color", Color(0.22, 0.08, 0.02))
	_label_alerte.add_theme_constant_override("outline_size", 5)
	_label_alerte.position = Vector2(-6, -60)
	_label_alerte.visible = false
	add_child(_label_alerte)


## Amplitudes d'animation (surchargées par les sous-classes) — en pixels / facteur d'échelle.
func _amplitude_flottement() -> float:
	return 2.5


func _amplitude_respiration() -> float:
	return 0.0


## À appeler juste après add_child() : place l'ennemi et lance son comportement.
func initialiser(p_stage: Stage, p_cellule: Vector2i, graine: int, avec_apparition: bool = false) -> void:
	stage = p_stage
	grille = p_stage.grille
	# apparence adaptée au monde (forêt / désert / volcan) : sprites + couleur du halo
	if _sprite != null:
		_textures = [p_stage.texture_ennemi(type_ennemi + "_a"), p_stage.texture_ennemi(type_ennemi + "_b")]
		_sprite.texture = _textures[0]
	if _lumiere != null:
		_lumiere.color = Stage.THEME_LUEURS.get(p_stage._theme, Color(1.0, 0.36, 0.76))
	if _effets != null:
		_effets.definir_theme(p_stage._theme)
		_effets.effacer()
	_trainee_t = 0.0
	_eclat_prec = 0.0
	cellule = p_cellule
	position = centre_px(cellule)
	precedente = Vector2i(-1, -1)
	en_mouvement = false
	etourdi = 0.0
	_attente_mouvement = 0.0
	rng.seed = graine
	apparition = 0.0
	scale = Vector2.ONE
	modulate = Color.WHITE
	_eclat = 0.0
	_repos_visuel = false
	_phase = rng.randf_range(0.0, TAU)
	if _label_alerte != null:
		_label_alerte.visible = false
	if _sprite != null:
		_sprite.position = Vector2.ZERO
		_sprite.scale = Vector2.ONE
		_sprite.modulate = Color.WHITE
	if avec_apparition:
		apparition = 0.6
		scale = Vector2(0.2, 0.2)
		modulate = Color(1.0, 0.6, 0.9, 0.0)
	_preparer()
	if not en_mouvement and apparition <= 0.0:
		_choisir_et_partir()


func _preparer() -> void:
	pass


func _process(delta: float) -> void:
	# --- animation d'apparition ---
	if apparition > 0.0:
		apparition = maxf(0.0, apparition - delta)
		var pa := clampf(1.0 - apparition / 0.6, 0.0, 1.0)
		scale = Vector2.ONE * lerpf(0.2, 1.0, pa)
		modulate = Color(1.0, lerpf(0.6, 1.0, pa), lerpf(0.9, 1.0, pa), clampf(pa * 1.5, 0.0, 1.0))
		if apparition <= 0.0:
			scale = Vector2.ONE
			modulate = Color.WHITE
			_choisir_et_partir()
		return

	# --- étourdi par le Flash ---
	if etourdi > 0.0:
		etourdi -= delta
		_sprite.modulate = Color(0.6, 0.75, 1.0, 0.85) if fmod(etourdi, 0.2) < 0.1 else Color.WHITE
		_lumiere.energy = 0.15
		if etourdi <= 0.0:
			etourdi = 0.0
			_sprite.modulate = Color.WHITE
			_lumiere.energy = 0.55
			_choisir_et_partir()
		return

	# --- animations d'ambiance (images A/B, flottement / respiration, halo, éclat, repos) ---
	_animer(delta)

	_verifier_contact()
	_process_special(delta)

	# case suivante bloquée (porte fermée, bloc mobile…) : on réessaie un peu plus tard
	if not en_mouvement and _attente_mouvement > 0.0:
		_attente_mouvement -= delta
		if _attente_mouvement <= 0.0:
			_choisir_et_partir()

	if en_mouvement:
		_t += delta
		var p := clampf(_t / _duree, 0.0, 1.0)
		position = _depart_px.lerp(_arrivee_px, p * p * (3.0 - 2.0 * p))
		if p >= 1.0:
			position = _arrivee_px
			en_mouvement = false
			_sur_arrivee()


func _process_special(_delta: float) -> void:
	pass


## Gèle l'ombre (Souffle de givre) : immobile pendant `duree` secondes (même mécanique visuelle que l'étourdissement).
func figer(duree: float) -> void:
	etourdi = maxf(etourdi, duree)


## Animations visuelles des ennemis (aucun effet sur la position logique ni sur les règles).
func _animer(delta: float) -> void:
	_frame_t += delta
	_sprite.texture = _textures[int(_frame_t * 2.5) % 2]
	# flottement vertical (Patrouilleur, Chasseur) ou respiration (Gardien) — appliqué au SPRITE seulement
	var amp_bob := _amplitude_flottement()
	if amp_bob > 0.0:
		_sprite.position.y = -amp_bob * (0.5 - 0.5 * cos(_frame_t * 3.2 + _phase))
	else:
		_sprite.position.y = 0.0
	var amp_resp := _amplitude_respiration()
	if amp_resp > 0.0:
		var s := 1.0 + amp_resp * (0.5 + 0.5 * sin(_frame_t * 2.4 + _phase))
		_sprite.scale = Vector2(s, s)
	else:
		_sprite.scale = Vector2.ONE
	# halo qui respire ; ×2 pendant l'éclat d'alerte ; éteint pendant le repos
	var eco := 0.0
	if not _repos_visuel:
		eco = 0.55 + 0.16 * sin(_frame_t * 2.6 + _phase)
		if _eclat > 0.0:
			eco = 1.35 + 0.25 * sin(_frame_t * 30.0)
	_lumiere.energy = eco
	# éclat d'alerte : « ! » au-dessus de la tête
	if _eclat > 0.0:
		_eclat = maxf(0.0, _eclat - delta)
		if _label_alerte != null:
			_label_alerte.visible = true
			_label_alerte.modulate.a = clampf(_eclat / 0.15, 0.0, 1.0)
	elif _label_alerte != null and _label_alerte.visible:
		_label_alerte.visible = false
	# état « repos » : sprite teinté grisâtre (sinon blanc)
	var cible := Color(0.66, 0.68, 0.76) if _repos_visuel else Color.WHITE
	if _sprite.modulate != cible:
		_sprite.modulate = cible
	# --- particules du biome (Forêt / Désert / Volcan) ---
	if _effets != null:
		# traînée de déplacement (pas en repos)
		if en_mouvement and not _repos_visuel:
			_trainee_t += delta
			if _trainee_t >= 0.085:
				_trainee_t = 0.0
				_effets.trainee_ennemi(position, _arrivee_px - _depart_px)
		else:
			_trainee_t = 0.0
		# éclat d'alerte : gerbe de particules (une seule fois par éclat)
		if _eclat > 0.0 and _eclat_prec <= 0.0:
			_effets.explosion_alerte(position)
		_eclat_prec = _eclat
		# Gardien : feuilles / grains dorés / braises en orbite + anneau au sol qui respirent avec lui
		if type_ennemi == "gardien":
			if _repos_visuel:
				_effets.orbite_arret()
			else:
				var souffle := 0.5 + 0.5 * sin(_frame_t * 2.4 + _phase)
				_effets.orbite(position + Vector2(0.0, 34.0), _frame_t * 0.9 + _phase, souffle)


# ---------------------------------------------------------------------------
#  Déplacement
# ---------------------------------------------------------------------------
func _choisir_et_partir() -> void:
	if apparition > 0.0 or etourdi > 0.0 or en_mouvement or stage == null:
		return
	_attente_mouvement = 0.0
	var cible := choisir_case()
	if cible.x >= 0 and grille.est_ouvert(cible) and cible != cellule and not stage.est_bloquee(cible):
		_partir(cible)
	else:
		_attente_mouvement = 0.45


func _partir(cible: Vector2i) -> void:
	precedente = cellule
	cellule = cible
	_depart_px = position
	_arrivee_px = centre_px(cible)
	_duree = 1.0 / maxf(0.2, vitesse * (stage.vitesse_ennemis if stage != null else 1.0))
	_t = 0.0
	en_mouvement = true


func _sur_arrivee() -> void:
	_choisir_et_partir()


## Comportement par défaut : marche aléatoire dans les couloirs (sans demi-tour immédiat).
func choisir_case() -> Vector2i:
	var voisins: Array[Vector2i] = []
	for v in grille.voisins_ouverts(cellule):
		if not stage.est_bloquee(v):
			voisins.append(v)
	if voisins.is_empty():
		return Vector2i(-1, -1)
	if voisins.size() > 1 and precedente.x >= 0:
		var sans_retour: Array[Vector2i] = []
		for v in voisins:
			if v != precedente:
				sans_retour.append(v)
		if not sans_retour.is_empty():
			voisins = sans_retour
	return voisins[rng.randi_range(0, voisins.size() - 1)]


# ---------------------------------------------------------------------------
#  Contact (dégât) + Flash (étourdissement + repoussement)
# ---------------------------------------------------------------------------
func _verifier_contact() -> void:
	if stage == null or stage._bobo == null or stage.etat != "jeu":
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


## Flash : étourdit l'ennemi « duree » secondes et le repousse d'une case.
func etourdir(duree: float, dir_repulsion: Vector2i) -> void:
	etourdi = maxf(etourdi, duree)
	if en_mouvement:
		en_mouvement = false
		position = centre_px(cellule)
	if dir_repulsion != Vector2i.ZERO:
		var cible: Vector2i = cellule + dir_repulsion
		if grille.est_ouvert(cible):
			precedente = cellule
			cellule = cible
			position = centre_px(cible)
	_sprite.modulate = Color(0.6, 0.75, 1.0, 0.85)
	_lumiere.energy = 0.15
	if _effets != null:
		_effets.orbite_arret()
