class_name EcranSelection
extends Control
## Écran de sélection des stages : 3 mondes × 5 cartes (terminé + record / jouable / verrouillé).

signal stage_choisi(index: int)
signal retour

var _btn_retour: Bouton
var _cartes: Array = []
var _panneaux: Array = []  # rectangles des 3 panneaux « monde » (portrait uniquement)
var _survol := -1
var _portrait := false
var _icone_cadenas: Texture2D
var _icone_coeur: Texture2D


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_icone_cadenas = load("res://assets/ui/icones/cadenas.png")
	_icone_coeur = load("res://assets/ui/icones/coeur.png")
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
	_panneaux.clear()
	var w := size.x
	var h := size.y
	if _portrait:
		# Portrait (largeur logique 720) : 3 panneaux « monde » empilés qui remplissent l'écran
		# (hauteur max 360 px, centrés verticalement s'il reste de la place sur les écrans très hauts).
		# Chaque panneau : en-tête (nom, « Monde n », « x / 5 terminés »), description, 5 cartes hautes.
		var mx := 16.0
		var y_haut := 122.0
		var y_bas := h - 64.0
		var ecart := 18.0
		var pan_h := minf(360.0, (y_bas - y_haut - 2.0 * ecart) / 3.0)
		var total := 3.0 * pan_h + 2.0 * ecart
		var y0 := y_haut + maxf(0.0, (y_bas - y_haut - total) * 0.5)
		for i in 3:
			var pr := Rect2(mx, y0 + i * (pan_h + ecart), w - 2.0 * mx, pan_h)
			_panneaux.append(pr)
			var interieur := 14.0
			var gap := 8.0
			var cw_p := (pr.size.x - 2.0 * interieur - 4.0 * gap) / 5.0
			var haut_cartes := 82.0
			var ch_p := pr.size.y - haut_cartes - 16.0
			for j in 5:
				_cartes.append({"index": i * 5 + j,
					"rect": Rect2(pr.position.x + interieur + j * (cw_p + gap), pr.position.y + haut_cartes, cw_p, ch_p)})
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
		if _portrait and i < _panneaux.size():
			_dessiner_panneau_monde(i, _panneaux[i], col, f)
			continue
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
		var t_nom := 26
		while t_nom > 14 and f.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1, t_nom).x > 148.0:
			t_nom -= 1
		draw_string(f, Vector2(52, y + 26), nom, HORIZONTAL_ALIGNMENT_LEFT, -1, t_nom, col)
		draw_string(f, Vector2(52, y + 50), Loc.t("MONDE_%d_SOUS" % (i + 1)), HORIZONTAL_ALIGNMENT_LEFT, -1, 14, Color(0.62, 0.70, 0.85))
		draw_string(f, Vector2(52, y + 72), Loc.t("SEL_MONDE_TERMINES", [n_termines]), HORIZONTAL_ALIGNMENT_LEFT, -1, 12, Color(0.5, 0.58, 0.74))

	for c in _cartes:
		_dessiner_carte(c, f)

	draw_string(f, Vector2(0, h - 30), Loc.t("SEL_AIDE"), HORIZONTAL_ALIGNMENT_CENTER, w, 14, Color(0.5, 0.58, 0.74))


## Panneau « monde » du mode portrait : fond teinté aux couleurs du monde, en-tête, description, séparateur.
func _dessiner_panneau_monde(i: int, pr: Rect2, col: Color, f: Font) -> void:
	var n_termines := 0
	for j in 5:
		if Save.est_termine(str(Worlds.get_stage(i * 5 + j)["id"])):
			n_termines += 1
	draw_style_box(Bouton._sb(Color(col.r, col.g, col.b, 0.085), Color(col.r, col.g, col.b, 0.45), 2, 20), pr)
	var px := pr.position.x
	var py := pr.position.y
	var nom := Loc.t("MONDE_%d_NOM" % (i + 1))
	var tn := 27
	while tn > 16 and f.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1, tn).x > 300.0:
		tn -= 1
	draw_string(f, Vector2(px + 18, py + 36), nom, HORIZONTAL_ALIGNMENT_LEFT, -1, tn, col)
	var l_nom: float = f.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1, tn).x
	draw_string(f, Vector2(px + 18 + l_nom + 10, py + 35), Loc.t("MONDE_%d_SOUS" % (i + 1)),
			HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(0.62, 0.70, 0.85))
	draw_string(f, Vector2(px + pr.size.x - 218, py + 35), Loc.t("SEL_MONDE_TERMINES", [n_termines]),
			HORIZONTAL_ALIGNMENT_RIGHT, 200, 13, Color(0.62, 0.70, 0.85))
	draw_string(f, Vector2(px + 18, py + 59), Loc.t("MONDE_%d_DESC" % (i + 1)),
			HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(0.60, 0.68, 0.84))
	draw_line(Vector2(px + 18, py + 71), Vector2(px + pr.size.x - 18, py + 71), Color(col.r, col.g, col.b, 0.30), 1.5)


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

	draw_style_box(Bouton._sb(col_fond, col_bord, 2, 16 if _portrait else 14), r)
	var cx := r.position.x + r.size.x * 0.5
	if _portrait:
		# carte haute (portrait) : numéro + nombre de cœurs en haut, état au centre, libellé en bas
		draw_string(f, r.position + Vector2(12, 34), id, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, col_txt)
		if _icone_coeur != null:
			draw_texture_rect(_icone_coeur, Rect2(r.position.x + 12, r.position.y + 45, 15, 15), false,
					Color(1, 1, 1, 0.75 if termine else 0.9))
		draw_string(f, r.position + Vector2(31, 58), str(int(st.get("coeurs", 3))),
				HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(0.72, 0.80, 0.93))
		draw_line(Vector2(r.position.x + 10, r.position.y + 68), Vector2(r.position.x + r.size.x - 10, r.position.y + 68),
				Color(col_bord.r, col_bord.g, col_bord.b, 0.28), 1.0)
		var my := r.position.y + r.size.y * 0.57
		if termine:
			draw_string(f, Vector2(r.position.x, my + 5), Progression.formater_temps_ms(Save.record_ms(id)),
					HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 15, Color(0.22, 0.96, 0.65))
			draw_string(f, Vector2(r.position.x, r.position.y + r.size.y - 18), Loc.t("SEL_TERMINE"),
					HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 10, Color(0.22, 0.96, 0.65))
		elif debloque:
			var pill_p := Rect2(r.position.x + 12, my - 17, r.size.x - 24, 34)
			draw_style_box(Bouton._sb(Color(1.0, 0.80, 0.36), Color(1.0, 0.94, 0.80), 0, 17), pill_p)
			draw_string(f, Vector2(pill_p.position.x, pill_p.position.y + 22), Loc.t("SEL_JOUER"),
					HORIZONTAL_ALIGNMENT_CENTER, pill_p.size.x, 14, Color(0.12, 0.08, 0.02))
		else:
			draw_texture_rect(_icone_cadenas, Rect2(cx - 20, my - 20, 40, 40), false, Color(1, 1, 1, 0.72))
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
