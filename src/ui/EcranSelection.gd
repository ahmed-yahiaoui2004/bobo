class_name EcranSelection
extends Control
## Écran de sélection des stages : 3 mondes × 5 cartes (terminé + record / jouable / verrouillé).

signal stage_choisi(index: int)
signal retour

var _btn_retour: Bouton
var _cartes: Array = []
var _survol := -1
var _portrait := false
var _icone_cadenas: Texture2D


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_icone_cadenas = load("res://assets/ui/icones/cadenas.png")
	_btn_retour = Bouton.new("←", "secondaire", 52, 52, 22)
	_btn_retour.presse.connect(func(): Audio.jouer("retour"); retour.emit())
	add_child(_btn_retour)
	get_viewport().size_changed.connect(_adapter)
	_rafraichir_textes()
	_adapter()


func _rafraichir_textes() -> void:
	_btn_retour.modifier("←")
	queue_redraw()


func _adapter() -> void:
	size = get_viewport_rect().size
	_portrait = size.y > size.x
	_btn_retour.position = Vector2(36, 26)
	_construire_cartes()
	queue_redraw()


func _construire_cartes() -> void:
	_cartes.clear()
	var w := size.x
	var h := size.y
	if _portrait:
		# Portrait (largeur logique 720) : nom du monde au-dessus, 5 cartes par rangée.
		var marge := 20.0
		var gap := 8.0
		var cw := (w - 2.0 * marge - 4.0 * gap) / 5.0
		var ch := 96.0
		var haut := 116.0
		var bas := 62.0
		var bloc_h := (h - haut - bas) / 3.0
		for i in 3:
			var y := haut + i * bloc_h + maxf(44.0, (bloc_h - 44.0 - ch) * 0.5)
			for j in 5:
				_cartes.append({"index": i * 5 + j, "rect": Rect2(marge + j * (cw + gap), y, cw, ch)})
		return
	var cw := 170.0
	var gap := 14.0
	var bloc_h := clampf((h - 150.0) / 3.0, 150.0, 240.0)
	var y0 := 128.0 + maxf(0.0, (h - 128.0 - 60.0 - bloc_h * 3.0) * 0.5) + 18.0
	var total_w := 5.0 * cw + 4.0 * gap
	var x0 := w * 0.5 - total_w * 0.5 + 24.0
	for i in 3:
		for j in 5:
			_cartes.append({"index": i * 5 + j, "rect": Rect2(x0 + j * (cw + gap), y0 + i * bloc_h, cw, 118.0)})


func _process(_delta: float) -> void:
	queue_redraw()


func _gui_input(event: InputEvent) -> void:
	if event is InputEventMouseMotion:
		var s := -1
		for c in _cartes:
			if (c["rect"] as Rect2).has_point(event.position):
				s = int(c["index"])
		_survol = s
		mouse_default_cursor_shape = Control.CURSOR_POINTING_HAND if s >= 0 and Game.stage_est_debloque(s) else Control.CURSOR_ARROW
	elif event is InputEventMouseButton and event.pressed and event.button_index == MOUSE_BUTTON_LEFT:
		for c in _cartes:
			if (c["rect"] as Rect2).has_point(event.position):
				var idx := int(c["index"])
				if Game.stage_est_debloque(idx):
					Audio.jouer("clic")
					stage_choisi.emit(idx)
				else:
					Audio.jouer("retour", -6.0)
				return


func _unhandled_input(event: InputEvent) -> void:
	if event is InputEventKey and event.pressed and not event.echo \
			and (event.keycode == KEY_A or event.keycode == KEY_ESCAPE):
		Audio.jouer("retour")
		retour.emit()


func _draw() -> void:
	var w := size.x
	var h := size.y
	var f := ThemeDB.fallback_font
	draw_rect(Rect2(0, 0, w, h), Color(0.027, 0.043, 0.11))
	for x in range(0, int(w) + 1, 40):
		draw_line(Vector2(x, 0), Vector2(x, h), Color(0.043, 0.078, 0.173), 1.0)
	for y in range(0, int(h) + 1, 40):
		draw_line(Vector2(0, y), Vector2(w, y), Color(0.043, 0.078, 0.173), 1.0)

	draw_string(f, Vector2(104, 56), Loc.t("SEL_TITRE"), HORIZONTAL_ALIGNMENT_LEFT, -1, 32, Color(0.91, 0.96, 1.0))
	draw_string(f, Vector2(106, 86), Loc.t("SEL_SOUS_TITRE", [Save.nb_termines(), Worlds.nombre_stages()]),
			HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(0.62, 0.70, 0.85))
	draw_line(Vector2(40, 106), Vector2(w - 40, 106), Color(0.11, 0.2, 0.38), 1.0)
	draw_line(Vector2(40, 106), Vector2(150, 106), Color(0.13, 0.83, 0.93), 3.0)

	for i in 3:
		var m: Dictionary = Worlds.monde(i)
		var col: Color = m["couleur"]
		var n_termines := 0
		for j in 5:
			if Save.est_termine(str(Worlds.get_stage(i * 5 + j)["id"])):
				n_termines += 1
		var y := 160.0
		for c in _cartes:
			if int(c["index"]) == i * 5:
				y = (c["rect"] as Rect2).position.y
				break
		var nom := Loc.t("MONDE_%d_NOM" % (i + 1))
		if _portrait:
			var tx := 22.0
			var mx := 400.0
			var tn := 24
			while tn > 14 and f.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1, tn).x > mx:
				tn -= 1
			draw_string(f, Vector2(tx, y - 6), nom, HORIZONTAL_ALIGNMENT_LEFT, -1, tn, col)
			draw_string(f, Vector2(tx + f.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1, tn).x + 12, y - 8),
					Loc.t("MONDE_%d_SOUS" % (i + 1)), HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(0.62, 0.70, 0.85))
			draw_string(f, Vector2(w - 22 - 200, y - 7), Loc.t("SEL_MONDE_TERMINES", [n_termines]),
					HORIZONTAL_ALIGNMENT_RIGHT, 200, 13, Color(0.5, 0.58, 0.74))
			continue
		var t_nom := 26
		while t_nom > 14 and f.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1, t_nom).x > 148.0:
			t_nom -= 1
		draw_string(f, Vector2(52, y + 26), nom, HORIZONTAL_ALIGNMENT_LEFT, -1, t_nom, col)
		draw_string(f, Vector2(52, y + 50), Loc.t("MONDE_%d_SOUS" % (i + 1)), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0.62, 0.70, 0.85))
		draw_string(f, Vector2(52, y + 72), Loc.t("SEL_MONDE_TERMINES", [n_termines]), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.5, 0.58, 0.74))

	for c in _cartes:
		_dessiner_carte(c, f)

	draw_string(f, Vector2(0, h - 30), Loc.t("SEL_AIDE"), HORIZONTAL_ALIGNMENT_CENTER, w, 14, Color(0.5, 0.58, 0.74))


func _dessiner_carte(c: Dictionary, f: Font) -> void:
	var idx := int(c["index"])
	var r: Rect2 = c["rect"]
	var st: Dictionary = Worlds.get_stage(idx)
	var id: String = str(st["id"])
	var termine := Save.est_termine(id)
	var debloque := Game.stage_est_debloque(idx)
	var survol := _survol == idx and debloque

	var col_fond := Color(0.043, 0.067, 0.141)
	var col_bord := Color(0.15, 0.21, 0.36)
	var col_txt := Color(0.33, 0.39, 0.52)
	if termine:
		col_fond = Color(0.04, 0.133, 0.133) if not survol else Color(0.055, 0.18, 0.18)
		col_bord = Color(0.22, 0.96, 0.65) if not survol else Color(0.6, 1.0, 0.82)
		col_txt = Color(0.91, 0.96, 1.0)
	elif debloque:
		col_fond = Color(0.047, 0.078, 0.188) if not survol else Color(0.08, 0.14, 0.28)
		col_bord = Color(0.13, 0.83, 0.93) if not survol else Color(0.62, 0.95, 1.0)
		col_txt = Color(0.91, 0.96, 1.0)

	draw_style_box(Bouton._sb(col_fond, col_bord, 2, 12 if _portrait else 14), r)
	var cx := r.position.x + r.size.x * 0.5
	if _portrait:
		draw_string(f, r.position + Vector2(12, 28), id, HORIZONTAL_ALIGNMENT_LEFT, -1, 21, col_txt)
		if termine:
			draw_string(f, r.position + Vector2(12, 60), Progression.formater_temps_ms(Save.record_ms(id)),
					HORIZONTAL_ALIGNMENT_LEFT, -1, 15, Color(0.22, 0.96, 65.0 / 255.0))
			draw_string(f, r.position + Vector2(r.size.x - 98, 82), Loc.t("SEL_TERMINE"),
					HORIZONTAL_ALIGNMENT_RIGHT, 86, 9, Color(0.22, 0.96, 65.0 / 255.0))
		elif debloque:
			var pill_p := Rect2(r.position.x + 12, r.position.y + 62, 74, 24)
			draw_style_box(Bouton._sb(Color(1.0, 0.80, 0.36), Color(1.0, 0.94, 0.80), 0, 12), pill_p)
			draw_string(f, Vector2(pill_p.position.x, pill_p.position.y + 17), Loc.t("SEL_JOUER"),
					HORIZONTAL_ALIGNMENT_CENTER, pill_p.size.x, 12, Color(0.12, 0.08, 0.02))
		else:
			draw_texture_rect(_icone_cadenas, Rect2(cx - 17, r.position.y + 46, 34, 34), false, Color(1, 1, 1, 0.72))
		return
	draw_string(f, r.position + Vector2(14, 34), id, HORIZONTAL_ALIGNMENT_LEFT, -1, 24, col_txt)
	if termine:
		var rec := Save.record_ms(id)
		draw_string(f, r.position + Vector2(14, 78), Progression.formater_temps_ms(rec), HORIZONTAL_ALIGNMENT_LEFT, -1, 18, Color(0.22, 0.96, 0.65))
		draw_string(f, r.position + Vector2(r.size.x - 122, 96), Loc.t("SEL_TERMINE"), HORIZONTAL_ALIGNMENT_RIGHT, 110, 10, Color(0.22, 0.96, 0.65))
	elif debloque:
		var pill := Rect2(r.position.x + 14, r.position.y + 76, 84, 26)
		draw_style_box(Bouton._sb(Color(1.0, 0.80, 0.36), Color(1.0, 0.94, 0.80), 0, 13), pill)
		draw_string(f, Vector2(pill.position.x, pill.position.y + 18), Loc.t("SEL_JOUER"), HORIZONTAL_ALIGNMENT_CENTER, pill.size.x, 13, Color(0.12, 0.08, 0.02))
	else:
		draw_texture_rect(_icone_cadenas, Rect2(cx - 21, r.position.y + 58, 42, 42), false, Color(1, 1, 1, 0.72))
