class_name ProjectileBoss
extends Node2D
## Projectile tiré par le boss avec son arme de monde (Pistolet / Givre / Marteau) :
## avance en ligne droite, s'arrête sur un mur/pilier ou après sa portée, et blesse Bobo au contact (1 vie).

const TAILLE_CASE := 64.0

var stage: Stage
var kind := "pistolet"
var direction := Vector2.RIGHT
var vitesse := 300.0
var portee := 448.0
var rayon := 24.0
var couleur := Color(1.0, 0.84, 0.43)
var mort := false

var _t := 0.0
var _lumiere: PointLight2D


func initialiser(p_stage: Stage, p_kind: String, pos: Vector2, dir: Vector2, p_vitesse: float, p_portee_cases: float) -> void:
	stage = p_stage
	kind = p_kind
	position = pos
	direction = dir.normalized() if dir.length() > 0.01 else Vector2.RIGHT
	vitesse = p_vitesse
	portee = p_portee_cases * TAILLE_CASE
	match kind:
		"givre":
			couleur = Color(0.55, 0.86, 1.0)
			rayon = 26.0
		"marteau":
			couleur = Color(1.0, 0.59, 0.27)
			rayon = 30.0
		_:
			couleur = Color(1.0, 0.84, 0.43)
			rayon = 24.0


func _ready() -> void:
	add_to_group("projectiles_boss")
	z_index = 8
	_lumiere = PointLight2D.new()
	_lumiere.name = "Halo"
	_lumiere.texture = load("res://assets/sprites/fx/lumiere_flash.png")
	_lumiere.texture_scale = 0.55 if kind == "pistolet" else 0.78
	_lumiere.color = couleur
	_lumiere.energy = 0.95
	_lumiere.shadow_enabled = false
	add_child(_lumiere)


func _process(delta: float) -> void:
	if mort or stage == null or stage.etat != "jeu":
		return
	_t += delta
	var pas := vitesse * delta
	position += direction * pas
	portee -= pas
	queue_redraw()
	# mur ou pilier de l'arène : le projectile s'éteint
	var cel := Vector2i(int(floor(position.x / TAILLE_CASE)), int(floor(position.y / TAILLE_CASE)))
	if not stage.grille.dans_limites(cel) or not stage.grille.est_ouvert(cel):
		_fin()
		return
	# Bobo touché : 1 vie (Stage.blesser gère l'invulnérabilité et le recul)
	var b: Robot = stage._bobo
	if b != null and not b.bloque and position.distance_to(b.position) <= rayon:
		var d: Vector2 = b.position - position
		var dir_case := Vector2i.ZERO
		if absf(d.x) > absf(d.y):
			dir_case = Vector2i(1 if d.x > 0.0 else -1, 0)
		else:
			dir_case = Vector2i(0, 1 if d.y > 0.0 else -1)
		stage.blesser(dir_case)
		_fin()
		return
	if portee <= 0.0:
		_fin()


func _fin() -> void:
	if mort:
		return
	mort = true
	queue_free()
	if stage != null and stage._effets_jeu != null:
		stage._effets_jeu.halo(position, couleur, 22.0, 0.22, 0.5)


func _draw() -> void:
	var pulse := 0.5 + 0.5 * sin(_t * 18.0)
	match kind:
		"pistolet":
			draw_line(-direction * 22.0, Vector2.ZERO, Color(couleur.r, couleur.g, couleur.b, 0.45), 6.0)
			draw_circle(Vector2.ZERO, 6.5 + 1.0 * pulse, couleur)
			draw_circle(Vector2.ZERO, 3.0, Color(1.0, 0.98, 0.88))
		"givre":
			var r := 11.0 + 2.0 * pulse
			draw_colored_polygon(PackedVector2Array([Vector2(0, -r), Vector2(r * 0.65, 0), Vector2(0, r), Vector2(-r * 0.65, 0)]), couleur)
			draw_circle(Vector2.ZERO, 3.5, Color(0.94, 0.99, 1.0))
			for k in 4:
				var a := _t * 5.0 + k * PI / 2.0
				var p := Vector2(cos(a), sin(a)) * (r + 4.0)
				draw_line(p * 0.72, p, Color(0.78, 0.94, 1.0, 0.85), 2.0)
		_:
			draw_arc(Vector2.ZERO, 13.0 + 4.0 * pulse, 0.0, TAU, 24, Color(couleur.r, couleur.g, couleur.b, 0.5), 3.0)
			draw_circle(Vector2.ZERO, 9.0 + 2.0 * pulse, couleur)
			draw_circle(Vector2.ZERO, 4.5, Color(1.0, 0.9, 0.72))
