class_name EcranResultat
extends Control
## Écran de fin de stage : « Mission accomplie » (temps, record, vies ; Suivant / Rejouer / Menu)
## ou « Éclipse totale » (Réessayer / Menu).

signal suivant
signal rejouer
signal menu
signal reessayer

var reussi := true
var infos: Dictionary = {}
var index := 0
var dernier := false
var vies_max := 3

var _btn_principal: Bouton
var _btn_rejouer: Bouton
var _btn_menu: Bouton


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	if reussi:
		_btn_principal = Bouton.new("", "principal", 260, 56, 20)
		_btn_principal.presse.connect(func(): suivant.emit())
		add_child(_btn_principal)
		_btn_rejouer = Bouton.new("", "secondaire", 200, 46, 17)
		_btn_rejouer.presse.connect(func(): rejouer.emit())
		add_child(_btn_rejouer)
		_btn_menu = Bouton.new("", "secondaire", 200, 46, 17)
		_btn_menu.presse.connect(func(): Audio.jouer("retour"); menu.emit())
		add_child(_btn_menu)
	else:
		_btn_principal = Bouton.new("", "principal", 280, 56, 20)
		_btn_principal.presse.connect(func(): reessayer.emit())
		add_child(_btn_principal)
		_btn_menu = Bouton.new("", "secondaire", 200, 46, 17)
		_btn_menu.presse.connect(func(): Audio.jouer("retour"); menu.emit())
		add_child(_btn_menu)
	get_viewport().size_changed.connect(_adapter)
	_rafraichir_textes()
	_adapter()


func _rafraichir_textes() -> void:
	if reussi:
		_btn_principal.modifier(Loc.t("RES_TERMINER") if dernier else Loc.t("RES_SUIVANT"))
		_btn_rejouer.modifier(Loc.t("RES_REJOUER"))
		_btn_menu.modifier(Loc.t("RES_MENU"))
	else:
		_btn_principal.modifier(Loc.t("RES_REESSAYER"))
		_btn_menu.modifier(Loc.t("RES_MENU"))
	queue_redraw()


func _adapter() -> void:
	size = get_viewport_rect().size
	var cx := size.x * 0.5
	var cy := size.y * 0.5
	if reussi:
		_btn_principal.position = Vector2(cx - 130, cy + 92)
		_btn_rejouer.position = Vector2(cx - 206, cy + 164)
		_btn_menu.position = Vector2(cx + 6, cy + 164)
	else:
		_btn_principal.position = Vector2(cx - 140, cy + 40)
		_btn_menu.position = Vector2(cx - 100, cy + 116)
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if not visible:
		return
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_ENTER or event.keycode == KEY_KP_ENTER or event.keycode == KEY_SPACE:
			if reussi:
				suivant.emit()
			else:
				reessayer.emit()
			get_viewport().set_input_as_handled()
		elif event.keycode == KEY_A or event.keycode == KEY_ESCAPE:
			Audio.jouer("retour")
			menu.emit()
			get_viewport().set_input_as_handled()
		elif reussi and event.keycode == KEY_R:
			rejouer.emit()
			get_viewport().set_input_as_handled()


func _draw() -> void:
	var w := size.x
	var h := size.y
	var f := ThemeDB.fallback_font
	draw_rect(Rect2(0, 0, w, h), Color(0.02, 0.03, 0.08, 0.62))
	var pw := 660.0 if reussi else 620.0
	var ph := 460.0 if reussi else 380.0
	var px := w * 0.5 - pw * 0.5
	var py := h * 0.5 - ph * 0.5 - 12.0
	var col := Color(0.22, 0.96, 0.65) if reussi else Color(1.0, 0.36, 0.48)
	draw_style_box(Bouton._sb(Color(0.027, 0.055, 0.115, 0.97), col, 3, 18), Rect2(px, py, pw, ph))
	draw_style_box(Bouton._sb(Color(0, 0, 0, 0), Color(0.08, 0.2, 0.36), 1, 13), Rect2(px + 8, py + 8, pw - 16, ph - 16))

	if reussi:
		draw_string(f, Vector2(0, py + 70), Loc.t("RES_REUSSI_TITRE"), HORIZONTAL_ALIGNMENT_CENTER, w, 38, col)
		draw_string(f, Vector2(0, py + 114), Loc.t("RES_REUSSI_SOUS", [str(infos.get("id", "")), Progression.formater_temps_ms(int(infos.get("temps_ms", 0)))]),
				HORIZONTAL_ALIGNMENT_CENTER, w, 19, Color(1.0, 0.80, 0.42))
		if bool(infos.get("record", false)):
			draw_string(f, Vector2(0, py + 154), Loc.t("RES_RECORD"), HORIZONTAL_ALIGNMENT_CENTER, w, 19, Color(0.22, 0.96, 0.65))
		else:
			draw_string(f, Vector2(0, py + 154), Loc.t("RES_RECORD_TEMPS", [Progression.formater_temps_ms(int(infos.get("record_ms", 0)))]),
					HORIZONTAL_ALIGNMENT_CENTER, w, 17, Color(0.62, 0.70, 0.85))
		draw_string(f, Vector2(0, py + 192), Loc.t("RES_VIES", [int(infos.get("vies", 0)), vies_max]),
				HORIZONTAL_ALIGNMENT_CENTER, w, 17, Color(0.78, 0.84, 0.94))
		draw_string(f, Vector2(0, py + 240), "Entrée : continuer  ·  R : rejouer  ·  A : menu" if Loc.langue == "fr" else "Enter: continue  ·  R: replay  ·  A: menu",
				HORIZONTAL_ALIGNMENT_CENTER, w, 12, Color(0.44, 0.52, 0.68))
	else:
		draw_string(f, Vector2(0, py + 80), Loc.t("RES_ECHEC_TITRE"), HORIZONTAL_ALIGNMENT_CENTER, w, 38, col)
		draw_string(f, Vector2(0, py + 124), Loc.t("RES_ECHEC_SOUS"), HORIZONTAL_ALIGNMENT_CENTER, w, 19, Color(0.78, 0.84, 0.94))
		draw_string(f, Vector2(0, py + 164), "Entrée : réessayer  ·  A : menu" if Loc.langue == "fr" else "Enter: retry  ·  A: menu",
				HORIZONTAL_ALIGNMENT_CENTER, w, 12, Color(0.44, 0.52, 0.68))
