class_name Bouton
extends Control
## Bouton d'interface (style des maquettes) : "principal" (ambre), "secondaire" (contour cyan), "danger".
## Signaux : presse. Navigation clavier (Entrée / Espace) quand le bouton a le focus.

signal presse

var texte := ""
var style := "secondaire"
var taille_police := 18
var play := false
var actif := true

var _survol := false
var _en_press := false
var _focus := false


func _init(p_texte: String = "", p_style: String = "secondaire", largeur: float = 220.0,
		hauteur: float = 48.0, p_taille: int = 18, p_play: bool = false) -> void:
	texte = p_texte
	style = p_style
	taille_police = p_taille
	play = p_play
	custom_minimum_size = Vector2(largeur, hauteur)
	size = Vector2(largeur, hauteur)
	focus_mode = Control.FOCUS_ALL
	mouse_filter = Control.MOUSE_FILTER_STOP


func _ready() -> void:
	mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if actif else Control.CURSOR_ARROW
	mouse_entered.connect(_sur_entree)
	mouse_exited.connect(_sur_sortie)
	focus_entered.connect(func(): _focus = true; queue_redraw())
	focus_exited.connect(func(): _focus = false; queue_redraw())


func modifier(p_texte: String, p_style: String = "") -> void:
	texte = p_texte
	if p_style != "":
		style = p_style
	queue_redraw()


func _sur_entree() -> void:
	_survol = true
	if actif:
		Audio.jouer("survol", -10.0)
	queue_redraw()


func _sur_sortie() -> void:
	_survol = false
	_en_press = false
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if not actif:
		return
	if event is InputEventMouseButton and event.button_index == MOUSE_BUTTON_LEFT:
		if event.pressed:
			_en_press = true
			queue_redraw()
		elif _en_press:
			_en_press = false
			queue_redraw()
			if Rect2(Vector2.ZERO, size).has_point(event.position):
				_presser()
		accept_event()
	elif event is InputEventKey and event.pressed and not event.echo \
			and (event.keycode == KEY_ENTER or event.keycode == KEY_KP_ENTER or event.keycode == KEY_SPACE):
		_presser()
		accept_event()


func _presser() -> void:
	Audio.jouer("clic")
	presse.emit()


static func _sb(couleur: Color, bord: Color, epaisseur: int, rayon: int) -> StyleBoxFlat:
	var sb := StyleBoxFlat.new()
	sb.bg_color = couleur
	sb.border_color = bord
	sb.set_border_width_all(epaisseur)
	sb.set_corner_radius_all(rayon)
	return sb


func _draw() -> void:
	var w := size.x
	var h := size.y
	var f := ThemeDB.fallback_font
	var col := Color(0.4, 0.46, 0.58)
	if actif and style == "principal":
		draw_style_box(_sb(Color(0, 0, 0, 0), Color(0.48, 0.36, 0.15), 3, 20), Rect2(-4, -4, w + 8, h + 8))
		var corps := Color(1.0, 0.80, 0.36)
		if _survol:
			corps = Color(1.0, 0.87, 0.52)
		if _en_press:
			corps = Color(0.82, 0.63, 0.26)
		draw_style_box(_sb(corps, Color(1.0, 0.94, 0.80), 2, 16), Rect2(0, 0, w, h))
		draw_line(Vector2(24, 8), Vector2(w - 24, 8), Color(1.0, 0.96, 0.84), 2.0)
		col = Color(0.12, 0.08, 0.02)
	elif actif and style == "danger":
		var corps2 := Color(0.16, 0.07, 0.10) if not _survol else Color(0.24, 0.10, 0.14)
		draw_style_box(_sb(corps2, Color(1.0, 0.36, 0.48), 2, 14), Rect2(0, 0, w, h))
		col = Color(1.0, 0.78, 0.82)
	elif actif and style == "secondaire":
		var corps3 := Color(0.055, 0.094, 0.204) if not _survol else Color(0.085, 0.145, 0.29)
		draw_style_box(_sb(corps3, Color(0.0, 0.72, 0.84), 2, 14), Rect2(0, 0, w, h))
		col = Color(0.80, 0.94, 1.0)
	else:
		draw_style_box(_sb(Color(0.06, 0.09, 0.18), Color(0.16, 0.23, 0.37), 2, 14), Rect2(0, 0, w, h))
		col = Color(0.40, 0.46, 0.58)

	if _focus:
		draw_style_box(_sb(Color(0, 0, 0, 0), Color(1, 1, 1), 2, 14), Rect2(2, 2, w - 4, h - 4))

	var ts := f.get_string_size(texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille_police)
	var tx := (w - ts.x) / 2.0 + (10.0 if play else 0.0)
	var ty := (h + f.get_ascent(taille_police) - f.get_descent(taille_police)) / 2.0
	if play:
		var px := tx - 26.0
		var py := h / 2.0
		draw_colored_polygon(PackedVector2Array([Vector2(px - 5, py - 10), Vector2(px + 11, py), Vector2(px - 5, py + 10)]), col)
	draw_string(f, Vector2(tx, ty), texte, HORIZONTAL_ALIGNMENT_LEFT, -1, taille_police, col)
