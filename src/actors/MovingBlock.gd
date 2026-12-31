class_name MovingBlock
extends Node2D
## Bloc mobile sur rail (2 cases adjacentes ou plus) : va-et-vient, petites pauses aux extrémités.
## Il bloque le passage (aucun dégât) : ses cases sont signalées au Stage (A* informé).

const TAILLE_CASE := 64.0

var stage: Stage
var cases: Array[Vector2i] = []
var vitesse := 1.4  # cases / seconde

var _index := 0
var _cible := 1
var _sens := 1
var _en_mouvement := false
var _pause := 0.35
var _t := 0.0
var _depart_px := Vector2.ZERO
var _arrivee_px := Vector2.ZERO
var _sprite: Sprite2D
var _anim_t := 0.0


func _ready() -> void:
	_sprite = Sprite2D.new()
	_sprite.name = "Sprite"
	add_child(_sprite)


func initialiser(p_stage: Stage, p_cases: Array, phase: float = 0.0) -> void:
	stage = p_stage
	cases.clear()
	for c in p_cases:
		cases.append(c)
	if cases.size() < 2:
		return
	var horizontal: bool = cases[0].y == cases[1].y
	# apparence adaptée au monde (forêt / désert / volcan)
	_sprite.texture = p_stage.texture_objet("bloc_%s" % ("horizontal" if horizontal else "vertical"))
	_index = 0
	_sens = 1
	_cible = 1
	position = _centre(cases[0])
	if phase > 0.0:
		_depart_px = _centre(cases[0])
		_arrivee_px = _centre(cases[1])
		_t = clampf(phase, 0.0, 0.99) / vitesse
		_en_mouvement = true
		position = _depart_px.lerp(_arrivee_px, clampf(phase, 0.0, 0.99))
	else:
		_pause = 0.35


func _centre(c: Vector2i) -> Vector2:
	return Vector2(c.x * TAILLE_CASE + TAILLE_CASE * 0.5, c.y * TAILLE_CASE + TAILLE_CASE * 0.5)


func _process(delta: float) -> void:
	if cases.size() < 2:
		return
	_anim_t += delta
	# chevrons qui « défilent » : la luminosité pulse (plus fort quand le bloc glisse)
	if _sprite != null:
		var amp := 0.28 if _en_mouvement else 0.08
		var b := 1.0 + amp * (0.5 + 0.5 * sin(_anim_t * 6.5))
		_sprite.modulate = Color(b, b, b)
	if not _en_mouvement:
		_pause -= delta
		if _pause <= 0.0:
			_commencer_segment()
		return
	_t += delta
	var duree := 1.0 / vitesse
	var p := clampf(_t / duree, 0.0, 1.0)
	var e := p * p * (3.0 - 2.0 * p)
	position = _depart_px.lerp(_arrivee_px, e)
	if p >= 1.0:
		position = _arrivee_px
		_en_mouvement = false
		_index = _cible
		_pause = 0.45
		if _index + _sens < 0 or _index + _sens >= cases.size():
			_sens = -_sens


func _commencer_segment() -> void:
	_cible = _index + _sens
	if _cible < 0 or _cible >= cases.size():
		_sens = -_sens
		_cible = _index + _sens
	_depart_px = _centre(cases[_index])
	_arrivee_px = _centre(cases[_cible])
	_t = 0.0
	_en_mouvement = true
	if stage != null and stage._bobo != null and position.distance_to(stage._bobo.position) < 250.0:
		Audio.jouer("bloc", -12.0)


## Cellules actuellement bloquées : origine + destination pendant le trajet, sinon la case courante.
func cases_occupees() -> Array[Vector2i]:
	var res: Array[Vector2i] = []
	if cases.is_empty():
		return res
	if _en_mouvement:
		res.append(cases[_index])
		res.append(cases[_cible])
	else:
		res.append(cases[_index])
	return res
