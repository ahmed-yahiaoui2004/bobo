class_name ExitGate
extends Node2D
## Portail de sortie : verrouillé (cadenas) tant qu'il manque des cœurs, puis ouvert (vortex animé + lumière verte).

const TAILLE_CASE := 64.0

var cellule := Vector2i.ZERO
var ouvert := false

var _sprite: Sprite2D
var _lumiere: PointLight2D
var _tex_verrouille: Texture2D
var _tex_ouvert: Array[Texture2D] = []
var _t := 0.0
var _actif := true


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)
	_tex_verrouille = load("res://assets/sprites/objets/portail_verrouille.png")
	_tex_ouvert = [load("res://assets/sprites/objets/portail_ouvert_a.png"),
			load("res://assets/sprites/objets/portail_ouvert_b.png")]
	_sprite.texture = _tex_verrouille

	_lumiere = PointLight2D.new()
	_lumiere.name = "Halo"
	_lumiere.texture = load("res://assets/sprites/fx/lumiere_flash.png")
	_lumiere.texture_scale = 1.6
	_lumiere.color = Color(0.30, 1.0, 0.68)
	_lumiere.energy = 0.0
	_lumiere.shadow_enabled = false
	add_child(_lumiere)


func initialiser(c: Vector2i) -> void:
	cellule = c
	position = Vector2(c.x * TAILLE_CASE + TAILLE_CASE * 0.5, c.y * TAILLE_CASE + TAILLE_CASE * 0.5)
	ouvert = false
	_actif = true
	_t = 0.0
	_sprite.texture = _tex_verrouille
	_lumiere.energy = 0.0


func ouvrir() -> void:
	if ouvert:
		return
	ouvert = true
	_lumiere.energy = 1.4


func desactiver() -> void:
	_actif = false


func _process(delta: float) -> void:
	if not ouvert or not _actif:
		return
	_t += delta
	_sprite.texture = _tex_ouvert[int(_t * 4.0) % 2]
	_lumiere.energy = 1.25 + 0.45 * sin(_t * 4.0)
