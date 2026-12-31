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


static func centre_px(c: Vector2i) -> Vector2:
	return Vector2(c.x * TAILLE_CASE + TAILLE_CASE * 0.5, c.y * TAILLE_CASE + TAILLE_CASE * 0.5)


func _ready() -> void:
	add_to_group("ennemis")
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

	# --- animation A/B (flottement) ---
	_frame_t += delta
	_sprite.texture = _textures[int(_frame_t * 2.5) % 2]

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
