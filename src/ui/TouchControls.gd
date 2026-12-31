class_name TouchControls
extends Control
## Contrôles tactiles : joystick virtuel (moitié gauche) + boutons Flash / Furtif (droite).
## Visible sur écran tactile (ou si la variable d'environnement BOBO_TACTILE est définie).

signal flash_presse
signal furtif_presse
signal pause_presse

const RAYON_BASE := 66.0
const RAYON_KNOB := 28.0
const RAYON_FLASH := 50.0
const RAYON_FURTIF := 38.0
const ZONE_MORTE := 0.35

var _origine := Vector2.ZERO
var _knob := Vector2.ZERO
var _actif := false
var _vec := Vector2.ZERO
var _flash := Vector2.ZERO
var _furtif := Vector2.ZERO
var _pause_pos := Vector2.ZERO


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_process_input(true)
	get_viewport().size_changed.connect(_adapter)
	_adapter()


func _adapter() -> void:
	size = get_viewport_rect().size
	_origine = Vector2(140.0, size.y - 120.0)
	if not _actif:
		_knob = _origine
	_flash = Vector2(size.x - 148.0, size.y - 122.0)
	_furtif = Vector2(size.x - 260.0, size.y - 72.0)
	_pause_pos = Vector2(size.x - 56.0, 36.0)
	queue_redraw()


func _draw() -> void:
	# --- joystick virtuel ---
	draw_circle(_origine, RAYON_BASE, Color(0.04, 0.07, 0.16, 0.45))
	draw_arc(_origine, RAYON_BASE, 0.0, TAU, 48, Color(0.13, 0.83, 0.93, 0.7), 4.0)
	draw_circle(_knob, RAYON_KNOB, Color(0.13, 0.83, 0.93, 0.8))
	draw_arc(_knob, RAYON_KNOB, 0.0, TAU, 32, Color(0.78, 0.98, 1.0, 0.9), 3.0)

	# --- bouton Flash ---
	draw_circle(_flash, RAYON_FLASH, Color(0.08, 0.09, 0.14, 0.9))
	draw_arc(_flash, RAYON_FLASH, 0.0, TAU, 48, Color(1.0, 0.78, 0.34, 1.0), 4.0)
	draw_circle(_flash, RAYON_FLASH * 0.2, Color(1.0, 0.94, 0.8, 0.95))
	for i in 8:
		var a := i * TAU / 8.0
		var d := Vector2(cos(a), sin(a))
		draw_line(_flash + d * RAYON_FLASH * 0.34, _flash + d * RAYON_FLASH * 0.68,
				Color(1.0, 0.78, 0.34, 1.0), 4.0)

	# --- bouton Furtif ---
	draw_circle(_furtif, RAYON_FURTIF, Color(0.04, 0.07, 0.16, 0.75))
	draw_arc(_furtif, RAYON_FURTIF, 0.0, TAU, 40, Color(0.43, 0.53, 0.71, 0.95), 3.0)
	draw_arc(_furtif, 12.0, 0.0, TAU, 24, Color(0.43, 0.53, 0.71, 1.0), 3.0)
	draw_line(_furtif + Vector2(-15, 16), _furtif + Vector2(15, -16), Color(0.0, 0.9, 1.0, 1.0), 4.0)

	# --- bouton pause (en haut à droite) ---
	draw_circle(_pause_pos, 19.0, Color(0.04, 0.07, 0.16, 0.9))
	draw_arc(_pause_pos, 19.0, 0.0, TAU, 28, Color(0.0, 0.72, 0.84, 1.0), 2.4)
	draw_rect(Rect2(_pause_pos.x - 6.5, _pause_pos.y - 8.0, 4.5, 16.0), Color(0.72, 0.97, 1.0))
	draw_rect(Rect2(_pause_pos.x + 2.0, _pause_pos.y - 8.0, 4.5, 16.0), Color(0.72, 0.97, 1.0))


func _input(event: InputEvent) -> void:
	if not visible:
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		var pos: Vector2 = event.position
		if event.pressed:
			if pos.distance_to(_pause_pos) <= 28.0:
				pause_presse.emit()
				get_viewport().set_input_as_handled()
				return
			if pos.distance_to(_flash) <= RAYON_FLASH + 8.0:
				flash_presse.emit()
				get_viewport().set_input_as_handled()
				return
			if pos.distance_to(_furtif) <= RAYON_FURTIF + 8.0:
				furtif_presse.emit()
				get_viewport().set_input_as_handled()
				return
			if pos.x < size.x * 0.5 and pos.y > size.y * 0.35:
				_actif = true
				_origine = pos
				_knob = pos
				_vec = Vector2.ZERO
				queue_redraw()
				get_viewport().set_input_as_handled()
		elif _actif:
			_actif = false
			_vec = Vector2.ZERO
			_adapter()
			get_viewport().set_input_as_handled()
	elif event is InputEventMouseMotion and _actif:
		var delta: Vector2 = event.position - _origine
		if delta.length() > RAYON_BASE:
			delta = delta.normalized() * RAYON_BASE
		_knob = _origine + delta
		_vec = delta / RAYON_BASE
		queue_redraw()
		get_viewport().set_input_as_handled()


## Direction de case demandée par le joystick (Vector2i.ZERO si zone morte).
func direction_case() -> Vector2i:
	if _vec.length() < ZONE_MORTE:
		return Vector2i.ZERO
	if absf(_vec.x) >= absf(_vec.y):
		return Vector2i(1, 0) if _vec.x > 0.0 else Vector2i(-1, 0)
	return Vector2i(0, 1) if _vec.y > 0.0 else Vector2i(0, -1)
