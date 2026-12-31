class_name EcranTitre
extends Control
## Écran titre : logo BOBO animé, halo de lanterne pulsant, étoiles, boutons Jouer / Réglages / Crédits / Quitter.

signal jouer
signal reglages
signal credits
signal quitter

var _logo: Texture2D
var _halo: Texture2D
var _etoiles: Array = []
var _t := 0.0
var _btn_jouer: Bouton
var _btn_reglages: Bouton
var _btn_credits: Bouton
var _btn_quitter: Bouton


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	_logo = load("res://assets/ui/logo_sombre.png")
	_halo = load("res://assets/sprites/fx/halo_alpha.png")
	var rng := RandomNumberGenerator.new()
	rng.seed = 5
	for i in 90:
		_etoiles.append([rng.randf(), rng.randf(), rng.randf_range(1.0, 2.4), rng.randi_range(0, 2)])

	_btn_jouer = Bouton.new("", "principal", 380, 72, 28, true)
	_btn_jouer.presse.connect(func(): jouer.emit())
	add_child(_btn_jouer)
	_btn_reglages = Bouton.new("", "secondaire", 190, 48, 17)
	_btn_reglages.presse.connect(func(): reglages.emit())
	add_child(_btn_reglages)
	_btn_credits = Bouton.new("", "secondaire", 190, 48, 17)
	_btn_credits.presse.connect(func(): credits.emit())
	add_child(_btn_credits)
	_btn_quitter = Bouton.new("", "secondaire", 190, 48, 17)
	_btn_quitter.presse.connect(func(): quitter.emit())
	add_child(_btn_quitter)

	get_viewport().size_changed.connect(_adapter)
	_rafraichir_textes()
	_adapter()


func _process(delta: float) -> void:
	_t += delta
	queue_redraw()


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo \
			and (event.keycode == KEY_ENTER or event.keycode == KEY_KP_ENTER):
		Audio.jouer("clic")
		jouer.emit()
		get_viewport().set_input_as_handled()


func _rafraichir_textes() -> void:
	_btn_jouer.modifier(Loc.t("TITRE_JOUER"))
	_btn_reglages.modifier(Loc.t("TITRE_REGLAGES"))
	_btn_credits.modifier(Loc.t("TITRE_CREDITS"))
	_btn_quitter.modifier(Loc.t("TITRE_QUITTER"))


func _adapter() -> void:
	size = get_viewport_rect().size
	var cx := size.x * 0.5
	var cy := size.y * 0.5
	_btn_jouer.position = Vector2(cx - 190, cy + 60)
	_btn_reglages.position = Vector2(cx - 302, cy + 166)
	_btn_credits.position = Vector2(cx - 95, cy + 166)
	_btn_quitter.position = Vector2(cx + 112, cy + 166)
	queue_redraw()


func _draw() -> void:
	var w := size.x
	var h := size.y
	var f := ThemeDB.fallback_font
	draw_rect(Rect2(0, 0, w, h), Color(0.027, 0.043, 0.11))
	for x in range(0, int(w) + 1, 40):
		draw_line(Vector2(x, 0), Vector2(x, h), Color(0.043, 0.078, 0.173), 1.0)
	for y in range(0, int(h) + 1, 40):
		draw_line(Vector2(0, y), Vector2(w, y), Color(0.043, 0.078, 0.173), 1.0)
	for e in _etoiles:
		var col := Color(0.56, 0.64, 0.78, 0.45)
		if e[3] == 1:
			col = Color(1.0, 0.82, 0.40, 0.5)
		elif e[3] == 2:
			col = Color(0.13, 0.83, 0.93, 0.5)
		draw_circle(Vector2(e[0] * w, e[1] * h), e[2], col)

	var cx := w * 0.5
	var cy := h * 0.5
	var pulse := 0.5 + 0.5 * sin(_t * 1.6)
	var rayon := 380.0 + 18.0 * pulse
	draw_texture_rect(_halo, Rect2(cx - rayon, cy - 320.0 - rayon, rayon * 2, rayon * 2), false,
			Color(1.0, 0.74, 0.40, 0.42 + 0.08 * pulse))

	var lw := 680.0
	var lh := lw * 210.0 / 720.0
	var ly := cy - 302.0 + 4.0 * sin(_t * 1.2)
	draw_texture_rect(_logo, Rect2(cx - lw * 0.5, ly, lw, lh), false)

	draw_string(f, Vector2(0, cy - 18.0), Loc.t("TITRE_PITCH"), HORIZONTAL_ALIGNMENT_CENTER, w,
			20 if w >= 1000.0 else 17, Color(0.78, 0.84, 0.94))
	draw_string(f, Vector2(44, 40), "FR / EN", HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0.13, 0.83, 0.93))
	draw_string(f, Vector2(w - 44 - 260, 40), Loc.t("TITRE_GENRE"), HORIZONTAL_ALIGNMENT_RIGHT, 260, 14, Color(1.0, 0.78, 0.34))
	draw_string(f, Vector2(0, h - 52), Loc.t("TITRE_PIED"), HORIZONTAL_ALIGNMENT_CENTER, w, 14, Color(0.50, 0.58, 0.74))
	draw_string(f, Vector2(0, h - 28), "BOBO  ·  %d / %d" % [Save.nb_termines(), Worlds.nombre_stages()],
			HORIZONTAL_ALIGNMENT_CENTER, w, 12, Color(0.38, 0.46, 0.62))
