class_name Lever
extends Node2D
## Levier au sol : s'active quand Bobo passe dessus et ouvre la porte associée (même identifiant).

const TAILLE_CASE := 64.0

var stage: Stage
var cellule := Vector2i.ZERO
var identifiant := 0
var actif := false

var _sprite: Sprite2D
var _tex := {}


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	_tex["repos"] = load("res://assets/sprites/objets/levier_repos.png")
	_tex["active"] = load("res://assets/sprites/objets/levier_active.png")
	_sprite.texture = _tex["repos"]


func initialiser(p_stage: Stage, p_cellule: Vector2i, p_id: int) -> void:
	stage = p_stage
	cellule = p_cellule
	identifiant = p_id
	position = Vector2(cellule.x * TAILLE_CASE + TAILLE_CASE * 0.5, cellule.y * TAILLE_CASE + TAILLE_CASE * 0.5)
	# apparence adaptée au monde (forêt / désert / volcan)
	_tex["repos"] = p_stage.texture_objet("levier_repos")
	_tex["active"] = p_stage.texture_objet("levier_active")
	actif = false
	_sprite.texture = _tex["repos"]


func activer() -> void:
	if actif:
		return
	actif = true
	_sprite.texture = _tex["active"]
