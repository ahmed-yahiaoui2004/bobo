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
	_sprite.texture = _tex["fermee"]


func ouvrir() -> void:
	if ouverte:
		return
	ouverte = true
	_sprite.texture = _tex["ouverte"]
