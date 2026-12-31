class_name Lever
extends Node2D
## Levier au sol : s'active quand Bobo passe dessus et ouvre la porte associée (même identifiant).

const TAILLE_CASE := 64.0

var stage: Stage
var cellule := Vector2i.ZERO
var identifiant := 0
var actif := false

var _sprite: Sprite2D
var _lumiere: PointLight2D
var _tex := {}
var _anim_t := 0.0
var _bascule := 0.0


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	_tex["repos"] = load("res://assets/sprites/objets/levier_repos.png")
	_tex["active"] = load("res://assets/sprites/objets/levier_active.png")
	_sprite.texture = _tex["repos"]
	# halo ambre (pulse une fois le levier activé)
	_lumiere = PointLight2D.new()
	_lumiere.name = "Halo"
	_lumiere.texture = load("res://assets/sprites/fx/lumiere_flash.png")
	_lumiere.texture_scale = 0.85
	_lumiere.color = Color(1.0, 0.78, 0.40)
	_lumiere.energy = 0.0
	_lumiere.shadow_enabled = false
	_lumiere.visible = false
	add_child(_lumiere)


func initialiser(p_stage: Stage, p_cellule: Vector2i, p_id: int) -> void:
	stage = p_stage
	cellule = p_cellule
	identifiant = p_id
	position = Vector2(cellule.x * TAILLE_CASE + TAILLE_CASE * 0.5, cellule.y * TAILLE_CASE + TAILLE_CASE * 0.5)
	# apparence adaptée au monde (forêt / désert / volcan)
	_tex["repos"] = p_stage.texture_objet("levier_repos")
	_tex["active"] = p_stage.texture_objet("levier_active")
	actif = false
	_bascule = 0.0
	_anim_t = 0.0
	_sprite.texture = _tex["repos"]
	_sprite.scale = Vector2.ONE
	_sprite.modulate = Color.WHITE
	if _lumiere != null:
		_lumiere.visible = false
		_lumiere.energy = 0.0


func activer() -> void:
	if actif:
		return
	actif = true
	_bascule = 0.15  # petite impulsion (la poignée bascule) ; halo ambre dans _process
	_sprite.texture = _tex["active"]


## Animations : impulsion de bascule (0,15 s) puis halo ambre qui pulse tant que le levier est actif.
func _process(delta: float) -> void:
	_anim_t += delta
	if _sprite != null:
		if _bascule > 0.0:
			_bascule = maxf(0.0, _bascule - delta)
			var k := 1.0 - _bascule / 0.15
			_sprite.scale = Vector2.ONE * (1.0 + 0.20 * sin(k * PI))
		elif _sprite.scale != Vector2.ONE:
			_sprite.scale = Vector2.ONE
	if _lumiere != null:
		_lumiere.visible = actif
		if actif:
			_lumiere.energy = 0.62 + 0.28 * sin(_anim_t * 3.2)
		else:
			_lumiere.energy = 0.0
