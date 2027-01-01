class_name TouchControls
extends Control
## Contrôles tactiles (mobile) :
##  - joystick LIBRE : n'apparaît qu'au moment de l'appui, là où le doigt (ou le clic) touche l'écran
##    (n'importe où sous la barre du HUD), disparaît au relâchement ; glisser pour se déplacer ;
##  - double-tap rapide sur le joystick → Flash ; triple-tap au même endroit → arme équipée
##    (le Flash du double-tap attend un court instant pour ne pas se déclencher pendant un triple-tap) ;
##  - l'icône d'arme du HUD change d'arme (armes possédées) ;
##  - bouton Pause fixe en haut à droite.
## Visible sur écran tactile (ou si la variable d'environnement BOBO_TACTILE est définie).

signal flash_presse
signal pause_presse
signal arme_presse
signal arme_pouvoir_presse

const RAYON_BASE := 92.0   # grand cercle du joystick
const RAYON_KNOB := 36.0   # poignée centrale
const ZONE_MORTE := 0.30
const DOUBLE_TAP_DELAI := 0.40  # secondes entre deux appuis (double-tap = Flash, triple-tap = arme)
const DOUBLE_TAP_DISTANCE := 70.0  # pixels max entre les deux appuis
const HAUTEUR_HUD := 72.0  # bande du haut (barre HUD) où l'appui ne crée pas de joystick

var zone_arme := Rect2()  # zone cliquable du chip / emplacement d'arme (renseignée par le Stage via le HUD)

var _origine := Vector2.ZERO
var _knob := Vector2.ZERO
var _actif := false
var _vec := Vector2.ZERO
var _pause_pos := Vector2.ZERO
var _dernier_tap_ms := -100000
var _dernier_tap_pos := Vector2.ZERO
var _nb_taps := 0  # 0 = premier appui ; 1 = double-tap en attente (Flash) ; 2 = triple-tap (arme)
var _attente_flash_ms := -1  # horodatage du double-tap en attente ; -1 = aucun


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_process_input(true)
	set_process(true)
	get_viewport().size_changed.connect(_adapter)
	_adapter()


func _adapter() -> void:
	size = get_viewport_rect().size
	_pause_pos = Vector2(size.x - 56.0, 36.0)
	if not _actif:
		_knob = _origine
	queue_redraw()


func _process(_delta: float) -> void:
	# double-tap : le Flash n'est déclenché qu'après le délai, si aucun 3e appui (arme) n'est arrivé
	if _attente_flash_ms >= 0 and Time.get_ticks_msec() - _attente_flash_ms > int(DOUBLE_TAP_DELAI * 1000.0):
		_attente_flash_ms = -1
		_nb_taps = 0
		_dernier_tap_ms = -100000
		flash_presse.emit()


func _draw() -> void:
	# --- bouton pause (toujours visible, en haut à droite) ---
	draw_circle(_pause_pos, 19.0, Color(0.04, 0.07, 0.16, 0.9))
	draw_arc(_pause_pos, 19.0, 0.0, TAU, 28, Color(0.0, 0.72, 0.84, 1.0), 2.4)
	draw_rect(Rect2(_pause_pos.x - 6.5, _pause_pos.y - 8.0, 4.5, 16.0), Color(0.72, 0.97, 1.0))
	draw_rect(Rect2(_pause_pos.x + 2.0, _pause_pos.y - 8.0, 4.5, 16.0), Color(0.72, 0.97, 1.0))

	# --- joystick libre : visible uniquement pendant l'appui, centré sur le point touché ---
	if not _actif:
		return
	draw_circle(_origine, RAYON_BASE, Color(0.04, 0.07, 0.16, 0.42))
	draw_arc(_origine, RAYON_BASE, 0.0, TAU, 56, Color(0.13, 0.83, 0.95, 0.75), 5.0)
	draw_arc(_origine, RAYON_BASE * 0.55, 0.0, TAU, 40, Color(0.13, 0.83, 0.95, 0.28), 2.0)
	draw_circle(_knob, RAYON_KNOB, Color(0.13, 0.83, 0.93, 0.82))
	draw_arc(_knob, RAYON_KNOB, 0.0, TAU, 36, Color(0.78, 0.98, 1.0, 0.9), 3.0)


func _input(event: InputEvent) -> void:
	if not visible:
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		var pos: Vector2 = event.position
		if event.pressed:
			# zone de l'arme (chip paysage / emplacement actif portrait) : changer d'arme
			if zone_arme.size.x > 0.0 and zone_arme.has_point(pos):
				arme_presse.emit()
				get_viewport().set_input_as_handled()
				return
			# bouton Pause (pastille fixe du HUD, en haut à droite)
			if pos.distance_to(_pause_pos) <= 28.0:
				pause_presse.emit()
				get_viewport().set_input_as_handled()
				return
			# appui dans la bande du HUD : on ignore (pas de joystick sous la barre)
			if pos.y < HAUTEUR_HUD:
				get_viewport().set_input_as_handled()
				return
			# joystick libre : il apparaît ici, où que ce soit sur le reste de l'écran
			_actif = true
			_origine = pos
			_knob = pos
			_vec = Vector2.ZERO
			var maintenant := Time.get_ticks_msec()
			# double-tap (Flash, différé) ; triple-tap au même endroit = arme uniquement (annule le Flash en attente)
			if maintenant - _dernier_tap_ms <= int(DOUBLE_TAP_DELAI * 1000.0) \
					and pos.distance_to(_dernier_tap_pos) <= DOUBLE_TAP_DISTANCE:
				_nb_taps += 1
				_dernier_tap_ms = maintenant
				_dernier_tap_pos = pos
				if _nb_taps == 1:
					_attente_flash_ms = maintenant
				elif _nb_taps >= 2:
					_attente_flash_ms = -1
					arme_pouvoir_presse.emit()
					_nb_taps = 0
					_dernier_tap_ms = -100000
			else:
				_nb_taps = 0
				_attente_flash_ms = -1
				_dernier_tap_ms = maintenant
				_dernier_tap_pos = pos
			get_viewport().set_input_as_handled()
			queue_redraw()
		elif _actif:
			_actif = false
			_vec = Vector2.ZERO
			_knob = _origine
			get_viewport().set_input_as_handled()
			queue_redraw()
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


## Vrai quand le joystick est affiché (appui en cours) — utilisé par les tests.
func joystick_visible() -> bool:
	return _actif
