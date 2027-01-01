class_name EcranSelection
extends Control
## Écran de sélection des stages : 3 mondes × 5 cartes (terminé + record / jouable / verrouillé).

signal stage_choisi(index: int)
signal retour

var _btn_retour: Bouton
var _cartes: Array = []
var _entetes_y: Array = []  # ordonnées des en-têtes de monde (portrait uniquement, variante C)
var _survol := -1
var _portrait := false
var _icone_cadenas: Texture2D
var _icone_coeur: Texture2D


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_STOP
	_icone_cadenas = load("res://assets/ui/icones/cadenas.png")
	_icone_coeur = load("res://assets/ui/icones/cle.png")  # clé requise (remplace le cœur)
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
	_entetes_y.clear()
	var w := size.x
	var h := size.y
	if _portrait:
		# Portrait (largeur logique 720) — variante C « grille lumineuse » :
		# pour chaque monde : barre d'accent + nom + 5 pastilles de progression + description,
		# puis 5 cartes à liseré d'état (vert terminé / cyan jouable / gris verrouillé).
		# Les 3 blocs sont répartis régulièrement sur la hauteur disponible (plus de grands vides).
		var y_haut := 122.0
		var y_bas := h - 64.0
		var ch := 196.0
		var bloc_h := 60.0 + 18.0 + 8.0 + ch  # en-tête + écart + cartes + marge basse = 282
		var espace := (y_bas - y_haut - 3.0 * bloc_h) / 4.0
		var gap := 8.0
		var cw := (w - 32.0 - 4.0 * gap) / 5.0
		for i in 3:
			var yb := y_haut + espace + i * (bloc_h + espace)
			_entetes_y.append(yb)
			for j in 5:
				_cartes.append({"index": i * 5 + j, "rect": Rect2(16.0 + j * (cw + gap), yb + 68.0, cw, ch)})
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
		if _portrait and i < _entetes_y.size():
			_dessiner_entete_c(i, float(_entetes_y[i]), col, f)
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


## En-tête de monde du mode portrait (variante C « grille lumineuse ») :
## barre d'accent couleur du monde, nom + « Monde n », 5 pastilles d'état (une par stage :
## vert = terminé, ambre = jouable, gris = verrouillé) et description du monde.
func _dessiner_entete_c(i: int, yb: float, col: Color, f: Font) -> void:
	draw_style_box(Bouton._sb(col, col, 0, 3), Rect2(18, yb, 7, 46))
	var nom := Loc.t("MONDE_%d_NOM" % (i + 1))
	var tn := 28
	while tn > 16 and f.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1, tn).x > 330.0:
		tn -= 1
	draw_string(f, Vector2(38, yb + 31), nom, HORIZONTAL_ALIGNMENT_LEFT, -1, tn, col)
	var l_nom: float = f.get_string_size(nom, HORIZONTAL_ALIGNMENT_LEFT, -1, tn).x
	draw_string(f, Vector2(38 + l_nom + 10, yb + 30), Loc.t("MONDE_%d_SOUS" % (i + 1)),
			HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(0.62, 0.70, 0.85))
	for j in 5:
		var idx := i * 5 + j
		var px := size.x - 20.0 - (5 - j) * 22.0 + 4.0
		var c := Color(0.18, 0.26, 0.43)
		if Save.est_termine(str(Worlds.get_stage(idx)["id"])):
			c = Color(0.22, 0.96, 0.65)
		elif Game.stage_est_debloque(idx):
			c = Color(1.0, 0.78, 0.34)
		draw_style_box(Bouton._sb(c, c, 0, 4), Rect2(px, yb + 16, 16, 16))
	draw_string(f, Vector2(38, yb + 56), Loc.t("MONDE_%d_DESC" % (i + 1)),
			HORIZONTAL_ALIGNMENT_LEFT, -1, 13, Color(0.63, 0.69, 0.82))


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

	var cx := r.position.x + r.size.x * 0.5
	if _portrait:
		# Variante C « grille lumineuse » : contour teinté couleur du monde, liseré d'état en haut,
		# numéro + cœurs requis, état au centre (temps + TERMINÉ / pastille JOUER / cadenas).
		var col_monde: Color = Worlds.monde(int(st["monde"]))["couleur"]
		var bord_monde := Color(0.027, 0.043, 0.11).lerp(col_monde, 0.35)
		var fond := Color(0.043, 0.067, 0.141)
		var liser := Color(0.17, 0.235, 0.39)
		var txt := Color(0.33, 0.39, 0.52)
		if termine:
			fond = Color(0.04, 0.133, 0.133) if not survol else Color(0.06, 0.19, 0.19)
			liser = Color(0.22, 0.96, 0.65)
			txt = Color(0.91, 0.96, 1.0)
		elif debloque:
			fond = Color(0.047, 0.086, 0.196) if not survol else Color(0.08, 0.14, 0.28)
			liser = Color(0.0, 0.9, 1.0)
			txt = Color(0.91, 0.96, 1.0)
		draw_style_box(Bouton._sb(fond, bord_monde, 2, 16), r)
		draw_style_box(Bouton._sb(liser, liser, 0, 2), Rect2(r.position.x + 12, r.position.y + 11, r.size.x - 24, 5))
		draw_string(f, r.position + Vector2(13, 46), id, HORIZONTAL_ALIGNMENT_LEFT, -1, 26, txt)
		if _icone_coeur != null:
			draw_texture_rect(_icone_coeur, Rect2(r.position.x + 13.5, r.position.y + 58.5, 15, 15), false,
					Color(1.0, 0.80, 0.36, 0.9 if (termine or debloque) else 0.35))
		draw_string(f, r.position + Vector2(33, 72), str(int(st.get("coeurs", 3))), HORIZONTAL_ALIGNMENT_LEFT, -1, 13,
				Color(0.72, 0.80, 0.92) if (termine or debloque) else Color(0.42, 0.49, 0.64))
		var my := r.position.y + 126.0
		if termine:
			draw_string(f, Vector2(r.position.x, my + 5), Progression.formater_temps_ms(Save.record_ms(id)),
					HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 15, Color(0.22, 0.96, 0.65))
			draw_string(f, Vector2(r.position.x, r.position.y + r.size.y - 16), Loc.t("SEL_TERMINE"),
					HORIZONTAL_ALIGNMENT_CENTER, r.size.x, 10, Color(0.22, 0.96, 0.65))
		elif debloque:
			var pill_p := Rect2(r.position.x + 12, my - 17, r.size.x - 24, 34)
			draw_style_box(Bouton._sb(Color(1.0, 0.78, 0.34), Color(1.0, 0.94, 0.80), 0, 17), pill_p)
			draw_string(f, Vector2(pill_p.position.x, pill_p.position.y + 22), Loc.t("SEL_JOUER"),
					HORIZONTAL_ALIGNMENT_CENTER, pill_p.size.x, 14, Color(0.043, 0.07, 0.19))
		else:
			draw_texture_rect(_icone_cadenas, Rect2(cx - 19, my - 19, 38, 38), false, Color(1, 1, 1, 0.72))
		return
	draw_style_box(Bouton._sb(col_fond, col_bord, 2, 14), r)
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
