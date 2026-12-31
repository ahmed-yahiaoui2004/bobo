class_name Core
extends Node2D
## Cœur de lumière à collecter : pulsation (2 images), halo doré (PointLight2D), signal « collecte ».

signal collecte(coeur: Core)

const TAILLE_CASE := 64.0
const TEXTURES := ["res://assets/sprites/objets/coeur_a.png", "res://assets/sprites/objets/coeur_b.png"]

var cellule := Vector2i.ZERO
var collecte_fait := false

var _sprite: Sprite2D
var _lumiere: PointLight2D
var _textures: Array[Texture2D] = []
var _t := 0.0
var _phase := 0.0


static func centre_px(c: Vector2i) -> Vector2:
	return Vector2(c.x * TAILLE_CASE + TAILLE_CASE * 0.5, c.y * TAILLE_CASE + TAILLE_CASE * 0.5)


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	for chemin in TEXTURES:
		_textures.append(load(chemin))
	_sprite.texture = _textures[0]

	_lumiere = PointLight2D.new()
	_lumiere.name = "Halo"
	_lumiere.texture = load("res://assets/sprites/fx/lumiere_flash.png")
	_lumiere.texture_scale = 0.95
	_lumiere.color = Color(1.0, 0.82, 0.45)
	_lumiere.energy = 1.0
	_lumiere.shadow_enabled = false
	add_child(_lumiere)


func initialiser(c: Vector2i, phase: float = 0.0) -> void:
	cellule = c
	position = centre_px(c)
	_phase = phase
	collecte_fait = false


func _process(delta: float) -> void:
	if collecte_fait:
		return
	_t += delta
	var p := 0.5 + 0.5 * sin(_t * 4.0 + _phase)
	_sprite.texture = _textures[1 if p > 0.5 else 0]
	_sprite.scale = Vector2.ONE * (0.92 + 0.12 * p)
	_lumiere.energy = 0.9 + 0.55 * p


func ramasser() -> void:
	if collecte_fait:
		return
	collecte_fait = true
	collecte.emit(self)
	queue_free()
