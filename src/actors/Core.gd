class_name Core
extends Node2D
## Clé de lumière à collecter (pour ouvrir le portail) : 1 clé par monde (2 images), halo coloré (PointLight2D), signal « collecte ».

signal collecte(coeur: Core)

const TAILLE_CASE := 64.0
const DOSSIER_CLES := "res://assets/sprites/objets/cles/"
const COULEURS_LUMIERE := {"foret": Color(0.55, 0.94, 0.68), "desert": Color(1.0, 0.82, 0.45), "volcan": Color(1.0, 0.6, 0.28)}
var theme := "foret"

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
	_charger("foret")

	_lumiere = PointLight2D.new()
	_lumiere.name = "Halo"
	_lumiere.texture = load("res://assets/sprites/fx/lumiere_flash.png")
	_lumiere.texture_scale = 0.95
	_lumiere.color = Color(1.0, 0.82, 0.45)
	_lumiere.energy = 1.0
	_lumiere.shadow_enabled = false
	add_child(_lumiere)


func _charger(p_theme: String) -> void:
	theme = p_theme if p_theme in ["foret", "desert", "volcan"] else "foret"
	_textures = [load(DOSSIER_CLES + "cle_%s_a.png" % theme), load(DOSSIER_CLES + "cle_%s_b.png" % theme)]
	if _sprite != null and not _textures.is_empty():
		_sprite.texture = _textures[0]
	if _lumiere != null:
		_lumiere.color = COULEURS_LUMIERE.get(theme, Color(1.0, 0.82, 0.45))


func initialiser(c: Vector2i, phase: float = 0.0, p_theme: String = "foret") -> void:
	cellule = c
	position = centre_px(c)
	_phase = phase
	collecte_fait = false
	if _sprite != null:
		_charger(p_theme)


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
