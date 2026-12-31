class_name EcranCredits
extends Control
## Écran de fin (après le stage 3-5) et écran des crédits (depuis le titre).

signal fermer

var final := false
var _btn: Bouton
var _halo: Texture2D
var _t := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_halo = load("res://assets/sprites/fx/halo_alpha.png")
	_btn = Bouton.new("", "principal" if final else "secondaire", 300, 54, 20)
	_btn.presse.connect(func(): fermer.emit())
	add_child(_btn)
	get_viewport().size_changed.connect(_adapter)
	_rafraichir_textes()
	_adapter()


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _rafraichir_textes() -> void:
	_btn.modifier(Loc.t("FIN_MENU") if final else Loc.t("CREDITS_RETOUR"))
	queue_redraw()


func _adapter() -> void:
	size = get_viewport_rect().size
	_btn.position = Vector2(size.x * 0.5 - 150, size.y * 0.5 + (200 if final else 232))
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo \
			and (event.keycode == KEY_A or event.keycode == KEY_ESCAPE or event.keycode == KEY_ENTER or event.keycode == KEY_KP_ENTER):
		Audio.jouer("retour")
		fermer.emit()
		get_viewport().set_input_as_handled()


func _draw() -> void:
	var w := size.x
	var h := size.y
	var f := ThemeDB.fallback_font
	draw_rect(Rect2(0, 0, w, h), Color(0.027, 0.043, 0.11))
	for x in range(0, int(w) + 1, 40):
		draw_line(Vector2(x, 0), Vector2(x, h), Color(0.043, 0.078, 0.173), 1.0)
	for y in range(0, int(h) + 1, 40):
		draw_line(Vector2(0, y), Vector2(w, y), Color(0.043, 0.078, 0.173), 1.0)

	var cx := w * 0.5
	var cy := h * 0.5
	var pulse := 0.5 + 0.5 * sin(_t * 1.4)
	var rayon := 360.0 + 16.0 * pulse
	var col_halo := Color(0.22, 0.96, 0.65, 0.30 + 0.08 * pulse) if final else Color(1.0, 0.74, 0.40, 0.32 + 0.08 * pulse)
	draw_texture_rect(_halo, Rect2(cx - rayon, cy - 40 - rayon, rayon * 2, rayon * 2), false, col_halo)

	var col_titre := Color(0.22, 0.96, 0.65) if final else Color(1.0, 0.80, 0.42)
	draw_string(f, Vector2(0, cy - 190), Loc.t("FIN_TITRE" if final else "CREDITS_TITRE"), HORIZONTAL_ALIGNMENT_CENTER, w, 46, col_titre)
	draw_line(Vector2(cx - 120, cy - 168), Vector2(cx + 120, cy - 168), col_titre, 2.0)

	if final:
		draw_string(f, Vector2(0, cy - 126), Loc.t("FIN_SOUS"), HORIZONTAL_ALIGNMENT_CENTER, w, 21, Color(0.78, 0.84, 0.94))
		draw_string(f, Vector2(0, cy - 92), Loc.t("FIN_STATS", [Save.nb_termines(), Worlds.nombre_stages()]), HORIZONTAL_ALIGNMENT_CENTER, w, 18, Color(1.0, 0.80, 0.42))
		var y0 := cy - 40.0
		for i in 7:
			var t := Loc.t("CREDITS_L%d" % (i + 1))
			draw_string(f, Vector2(0, y0 + i * 34.0), t, HORIZONTAL_ALIGNMENT_CENTER, w, 18, Color(0.86, 0.92, 1.0) if i != 6 else col_titre)
	else:
		var y0b := cy - 112.0
		for i in 7:
			var t2 := Loc.t("CREDITS_L%d" % (i + 1))
			draw_string(f, Vector2(0, y0b + i * 38.0), t2, HORIZONTAL_ALIGNMENT_CENTER, w, 19, Color(0.86, 0.92, 1.0) if i != 6 else col_titre)
