class_name Door
extends Node2D
## Porte de couloir : fermée (barrière d'énergie magenta), infranchissable et signalée au Stage.
## S'ouvre définitivement quand son levier associé (même identifiant) est activé.

const TAILLE_CASE := 64.0

var stage: Stage
var cellule := Vector2i.ZERO
var identifiant := 0
var orientation := "v"
var ouverte := false

var _sprite: Sprite2D
var _tex := {}
var _anim_t := 0.0
var _flash := 0.0


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	_tex["fermee"] = load("res://assets/sprites/objets/porte_fermee.png")
	_tex["ouverte"] = load("res://assets/sprites/objets/porte_ouverte.png")
	_sprite.texture = _tex["fermee"]


func initialiser(p_stage: Stage, p_cellule: Vector2i, p_id: int, p_orientation: String = "v") -> void:
	stage = p_stage
	cellule = p_cellule
	identifiant = p_id
	orientation = p_orientation
	position = Vector2(cellule.x * TAILLE_CASE + TAILLE_CASE * 0.5, cellule.y * TAILLE_CASE + TAILLE_CASE * 0.5)
	if orientation == "h":
		_sprite.rotation_degrees = 90.0
	# apparence adaptée au monde (forêt / désert / volcan)
	_tex["fermee"] = p_stage.texture_objet("porte_fermee")
	_tex["ouverte"] = p_stage.texture_objet("porte_ouverte")
	ouverte = false
	_flash = 0.0
	_anim_t = 0.0
	_sprite.texture = _tex["fermee"]
	_sprite.modulate = Color.WHITE
	_sprite.scale = Vector2.ONE


func ouvrir() -> void:
	if ouverte:
		return
	ouverte = true
	_flash = 0.3  # éclat puis fondu des barreaux avant d'afficher la porte ouverte (voir _process)


## Animations : barreaux d'énergie qui pulsent (fermée) ; ouverture = éclat + fondu 0,3 s.
func _process(delta: float) -> void:
	if _sprite == null:
		return
	_anim_t += delta
	if not ouverte:
		var b := 1.10 + 0.10 * sin(_anim_t * 3.4)
		_sprite.modulate = Color(b, b, b)
	elif _flash > 0.0:
		_flash = maxf(0.0, _flash - delta)
		var k := 1.0 - _flash / 0.3
		_sprite.texture = _tex["fermee"]
		_sprite.modulate = Color(1.0 + 0.45 * (1.0 - k), 1.0 + 0.40 * (1.0 - k), 1.0 + 0.20 * (1.0 - k), 1.0 - k)
		_sprite.scale = Vector2.ONE * (1.0 + 0.10 * sin(k * PI))
		if _flash <= 0.0:
			_sprite.texture = _tex["ouverte"]
			_sprite.modulate = Color.WHITE
			_sprite.scale = Vector2.ONE
