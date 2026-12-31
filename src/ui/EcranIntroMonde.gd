class_name EcranIntroMonde
extends Control
## Carte d'introduction d'un monde (AUBE, CRÉPUSCULE, ÉCLIPSE) avant son premier stage.

signal continuer
signal retour

var monde_id := 0
var _btn_continuer: Bouton
var _btn_retour: Bouton
var _halo: Texture2D
var _t := 0.0


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_halo = load("res://assets/sprites/fx/halo_alpha.png")
	_btn_continuer = Bouton.new("", "principal", 300, 58, 22, true)
	_btn_continuer.presse.connect(func(): continuer.emit())
	add_child(_btn_continuer)
	_btn_retour = Bouton.new("", "secondaire", 190, 48, 17)
	_btn_retour.presse.connect(func(): Audio.jouer("retour"); retour.emit())
	add_child(_btn_retour)
	get_viewport().size_changed.connect(_adapter)
	_rafraichir_textes()
	_adapter()


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _rafraichir_textes() -> void:
	_btn_continuer.modifier(Loc.t("INTRO_CONTINUER"))
	_btn_retour.modifier(Loc.t("RETOUR"))


func _adapter() -> void:
	size = get_viewport_rect().size
	var cx := size.x * 0.5
	var cy := size.y * 0.5
	_btn_continuer.position = Vector2(cx - 150, cy + 96)
	_btn_retour.position = Vector2(cx - 95, cy + 168)
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo:
		if event.keycode == KEY_A or event.keycode == KEY_ESCAPE:
			Audio.jouer("retour")
			retour.emit()
		elif event.keycode == KEY_ENTER or event.keycode == KEY_KP_ENTER:
			Audio.jouer("clic")
			continuer.emit()


func _draw() -> void:
	var w := size.x
	var h := size.y
	var f := ThemeDB.fallback_font
	var m: Dictionary = Worlds.monde(monde_id)
	var col: Color = m["couleur"]
	draw_rect(Rect2(0, 0, w, h), Color(0.027, 0.043, 0.11))
	for x in range(0, int(w) + 1, 40):
		draw_line(Vector2(x, 0), Vector2(x, h), Color(0.043, 0.078, 0.173), 1.0)
	for y in range(0, int(h) + 1, 40):
		draw_line(Vector2(0, y), Vector2(w, y), Color(0.043, 0.078, 0.173), 1.0)

	var pulse := 0.5 + 0.5 * sin(_t * 1.5)
	var rayon := 420.0 + 20.0 * pulse
	draw_texture_rect(_halo, Rect2(w * 0.5 - rayon, h * 0.5 - 150.0 - rayon, rayon * 2, rayon * 2), false,
			Color(col.r, col.g, col.b, 0.32 + 0.08 * pulse))

	var cy := h * 0.5
	draw_string(f, Vector2(0, cy - 178), Loc.t("INTRO_LABEL", [monde_id + 1]), HORIZONTAL_ALIGNMENT_CENTER, w, 20, Color(0.62, 0.70, 0.85))
	draw_string(f, Vector2(0, cy - 92), Loc.t("MONDE_%d_NOM" % (monde_id + 1)), HORIZONTAL_ALIGNMENT_CENTER, w, 74, col)
	draw_string(f, Vector2(0, cy - 54), Loc.t("INTRO_STAGES"), HORIZONTAL_ALIGNMENT_CENTER, w, 17, Color(0.62, 0.70, 0.85))
	draw_line(Vector2(w * 0.5 - 140, cy - 30), Vector2(w * 0.5 + 140, cy - 30), col, 2.0)
	draw_string(f, Vector2(0, cy + 14), Loc.t("MONDE_%d_DESC" % (monde_id + 1)), HORIZONTAL_ALIGNMENT_CENTER, w, 20, Color(0.78, 0.84, 0.94))
	for j in 5:
		var c := Vector2(w * 0.5 - 60.0 + j * 30.0, cy + 54)
		draw_circle(c, 6.0, col if j == 0 else Color(col.r, col.g, col.b, 0.35))
