class_name EcranReglages
extends Control
## Panneau de réglages : langue FR/EN, volumes musique & effets, plein écran, contrôles tactiles, secousses.

signal fermer
signal tout_rafraichir

const LIGNES := 7
const CLES_LIBELLES := ["REG_LANGUE", "REG_MUSIQUE", "REG_SFX", "REG_PLEIN_ECRAN", "REG_TACTILE", "REG_SECOUSSES", "REG_DIFFICULTE"]

var _zones: Array = []
var _survol := ""
var _panneau := Rect2()
var _btn_retour: Bouton


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_btn_retour = Bouton.new("", "secondaire", 220, 46, 17)
	_btn_retour.presse.connect(func(): Audio.jouer("retour"); fermer.emit())
	add_child(_btn_retour)
	get_viewport().size_changed.connect(_adapter)
	_rafraichir_textes()
	_adapter()


func _rafraichir_textes() -> void:
	_btn_retour.modifier(Loc.t("REG_RETOUR"))
	queue_redraw()


func _adapter() -> void:
	size = get_viewport_rect().size
	var pw := 640.0
	var ph := 624.0
	_panneau = Rect2(size.x * 0.5 - pw * 0.5, size.y * 0.5 - ph * 0.5, pw, ph)
	_btn_retour.position = Vector2(_panneau.position.x + pw * 0.5 - 110, _panneau.position.y + ph - 68)
	_construire_zones()
	queue_redraw()


func _construire_zones() -> void:
	_zones.clear()
	var x := _panneau.position.x + 30.0
	var y := _panneau.position.y + 104.0
	var w := _panneau.size.x - 60.0
	for i in LIGNES:
		var yy := y + i * 58.0
		if i == 1 or i == 2:
			_zones.append({"id": "moins_%d" % i, "rect": Rect2(x + w - 250, yy - 20, 40, 44)})
			_zones.append({"id": "plus_%d" % i, "rect": Rect2(x + w - 42, yy - 20, 40, 44)})
		else:
			_zones.append({"id": "ligne_%d" % i, "rect": Rect2(x, yy - 22, w, 50)})


func _trouver_zone(pos: Vector2) -> String:
	for z in _zones:
		if (z["rect"] as Rect2).has_point(pos):
			return str(z["id"])
	return ""


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		_survol = _trouver_zone(event.position)
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if _survol != "" else Control.CURSOR_ARROW
		queue_redraw()
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		var id := _trouver_zone(event.position)
		if id != "":
			_action(id)
			accept_event()


func _action(id: String) -> void:
	if id == "ligne_0":
		Game.basculer_langue()
		Audio.jouer("clic")
		tout_rafraichir.emit()
	elif id.begins_with("moins_") or id.begins_with("plus_"):
		var delta := -0.1 if id.begins_with("moins_") else 0.1
		if id.ends_with("1"):
			Game.definir_volume_musique(Game.volume_musique + delta)
		else:
			Game.definir_volume_sfx(Game.volume_sfx + delta)
		Audio.jouer("clic")
	elif id == "ligne_3":
		Audio.jouer("clic")
		Game.basculer_plein_ecran()
	elif id == "ligne_4":
		Audio.jouer("clic")
		Game.cycler_tactile()
	elif id == "ligne_5":
		Audio.jouer("clic")
		Game.basculer_secousses()
	elif id == "ligne_6":
		Audio.jouer("clic")
		Game.cycler_difficulte()
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo \
			and (event.keycode == KEY_A or event.keycode == KEY_ESCAPE):
		Audio.jouer("retour")
		fermer.emit()
		get_viewport().set_input_as_handled()


func _draw() -> void:
	var w := size.x
	var h := size.y
	var f := ThemeDB.fallback_font
	draw_rect(Rect2(0, 0, w, h), Color(0.02, 0.03, 0.08, 0.86))

	var px := _panneau.position.x
	var py := _panneau.position.y
	var pw := _panneau.size.x
	var ph := _panneau.size.y
	draw_style_box(Bouton._sb(Color(0.035, 0.06, 0.13, 0.98), Color(0.13, 0.83, 0.93), 3, 20), _panneau)
	draw_style_box(Bouton._sb(Color(0, 0, 0, 0), Color(0.08, 0.2, 0.36), 1, 15), Rect2(px + 8, py + 8, pw - 16, ph - 16))
	draw_string(f, Vector2(0, py + 62), Loc.t("REG_TITRE"), HORIZONTAL_ALIGNMENT_CENTER, w, 32, Color(0.91, 0.96, 1.0))
	draw_line(Vector2(px + 30, py + 82), Vector2(px + 30 + 120, py + 82), Color(0.13, 0.83, 0.93), 3.0)
	draw_line(Vector2(px + 30, py + 82), Vector2(px + pw - 30, py + 82), Color(0.11, 0.2, 0.38), 1.0)

	var x := px + 30.0
	var y := py + 104.0
	var iw := pw - 60.0
	for i in LIGNES:
		var yy := y + i * 58.0
		draw_string(f, Vector2(x, yy + 6), Loc.t(CLES_LIBELLES[i]), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(0.86, 0.92, 1.0))
		if i == 0:
			_pill(x + iw - 250, yy - 16, 250, 40, "Français" if Loc.langue == "fr" else "English", _survol == "ligne_0")
		elif i == 1 or i == 2:
			var val: float = Game.volume_musique if i == 1 else Game.volume_sfx
			_rond_bouton(Vector2(x + iw - 230, yy + 2), "-", _survol == "moins_%d" % i)
			_rond_bouton(Vector2(x + iw - 22, yy + 2), "+", _survol == "plus_%d" % i)
			draw_style_box(Bouton._sb(Color(0.063, 0.102, 0.204), Color(0.204, 0.29, 0.48), 2, 10), Rect2(x + iw - 196, yy - 10, 148, 20))
			var rempli := int(140.0 * clampf(val, 0.0, 1.0))
			if rempli > 4:
				draw_style_box(Bouton._sb(Color(0.13, 0.83, 0.93), Color(0.13, 0.83, 0.93), 0, 7), Rect2(x + iw - 194, yy - 8, rempli, 16))
			draw_string(f, Vector2(x + iw - 236, yy + 34), "%d %%" % int(round(val * 100.0)), HORIZONTAL_ALIGNMENT_LEFT, -1, 10, Color(0.5, 0.58, 0.74))
		elif i == 3:
			_pill(x + iw - 250, yy - 16, 250, 40, Loc.t("OUI") if Game.plein_ecran else Loc.t("NON"), _survol == "ligne_3")
		elif i == 4:
			var cle := "REG_TACTILE_" + Game.mode_tactile.to_upper()
			_pill(x + iw - 250, yy - 16, 250, 40, Loc.t(cle), _survol == "ligne_4")
		elif i == 5:
			_pill(x + iw - 250, yy - 16, 250, 40, Loc.t("OUI") if Game.secousses else Loc.t("NON"), _survol == "ligne_5")
		elif i == 6:
			_pill(x + iw - 250, yy - 16, 250, 40, Loc.t("REG_DIFF_" + Game.difficulte.to_upper()), _survol == "ligne_6")
		if i < LIGNES - 1:
			draw_line(Vector2(x, yy + 30), Vector2(x + iw, yy + 30), Color(0.11, 0.2, 0.38), 1.0)

	draw_string(f, Vector2(0, h - 14), "A ou Échap : fermer" if Loc.langue == "fr" else "A or Esc: close", HORIZONTAL_ALIGNMENT_CENTER, w, 11, Color(0.38, 0.46, 0.62))


func _pill(x: float, y: float, w: float, h: float, texte: String, survol: bool) -> void:
	var f := ThemeDB.fallback_font
	var fond := Color(0.06, 0.11, 0.22) if not survol else Color(0.10, 0.17, 0.32)
	var bord := Color(0.0, 0.72, 0.84) if not survol else Color(0.62, 0.95, 1.0)
	draw_style_box(Bouton._sb(fond, bord, 2, 12), Rect2(x, y, w, h))
	draw_string(f, Vector2(x, y + h * 0.5 + 6.5), texte, HORIZONTAL_ALIGNMENT_CENTER, w, 17, Color(0.80, 0.94, 1.0))


func _rond_bouton(centre: Vector2, symbole: String, survol: bool) -> void:
	var f := ThemeDB.fallback_font
	draw_circle(centre, 18.0, Color(0.10, 0.17, 0.32) if survol else Color(0.06, 0.11, 0.22))
	draw_arc(centre, 18.0, 0.0, TAU, 28, Color(0.62, 0.95, 1.0) if survol else Color(0.0, 0.72, 0.84), 2.2)
	draw_string(f, Vector2(centre.x - 20, centre.y + 7), symbole, HORIZONTAL_ALIGNMENT_CENTER, 40, 20, Color(0.86, 0.92, 1.0))
