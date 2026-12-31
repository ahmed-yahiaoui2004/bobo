class_name Hud
extends Control
## HUD du jeu (J4) : vies, jauge Flash, cœurs X/Y, chrono, pause.

const ICONES := ["vie_pleine", "vie_vide", "flash", "coeur", "chrono", "pause"]

var vies := 3
var vies_max := 3
var coeurs := 0
var coeurs_max := 0
var flash := 1.0
var temps := 0.0
var etat := "jeu"

var _icones := {}
var _sb_barre: StyleBoxFlat
var _sb_jauge_fond: StyleBoxFlat
var _sb_jauge: StyleBoxFlat


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	for nom in ICONES:
		_icones[nom] = load("res://assets/ui/icones/%s.png" % nom)
	get_viewport().size_changed.connect(_adapter)

	_sb_barre = StyleBoxFlat.new()
	_sb_barre.bg_color = Color(0.027, 0.043, 0.11, 0.86)
	_sb_barre.set_corner_radius_all(16)
	_sb_barre.border_color = Color(0.11, 0.20, 0.38, 1.0)
	_sb_barre.set_border_width_all(2)

	_sb_jauge_fond = StyleBoxFlat.new()
	_sb_jauge_fond.bg_color = Color(0.063, 0.102, 0.204, 1.0)
	_sb_jauge_fond.set_corner_radius_all(8)
	_sb_jauge_fond.border_color = Color(0.204, 0.29, 0.48, 1.0)
	_sb_jauge_fond.set_border_width_all(2)

	_sb_jauge = StyleBoxFlat.new()
	_sb_jauge.set_corner_radius_all(5)
	_adapter()


func _adapter() -> void:
	size = get_viewport_rect().size
	queue_redraw()


func maj(p_vies: int, p_vies_max: int, p_coeurs: int, p_coeurs_max: int, p_flash: float,
		p_temps: float, p_etat: String) -> void:
	vies = p_vies
	vies_max = p_vies_max
	coeurs = p_coeurs
	coeurs_max = p_coeurs_max
	flash = p_flash
	temps = p_temps
	etat = p_etat
	queue_redraw()


static func formater_temps(t: float) -> String:
	var total := int(t)
	return "%02d:%02d" % [total / 60, total % 60]


func _draw() -> void:
	_dessiner_barre()


func _dessiner_barre() -> void:
	if size.y > size.x:
		_dessiner_barre_portrait()
		return
	var w := size.x
	var f := ThemeDB.fallback_font
	# barre compacte (52 px de haut)
	draw_style_box(_sb_barre, Rect2(20, 10, w - 40, 52))

	# vies
	for i in vies_max:
		var tex: Texture2D = _icones["vie_pleine"] if i < vies else _icones["vie_vide"]
		draw_texture_rect(tex, Rect2(36 + i * 34, 21, 30, 30), false)

	# flash
	draw_texture_rect(_icones["flash"], Rect2(214, 21, 30, 30), false)
	draw_string(f, Vector2(250, 26), Loc.t("HUD_FLASH"), HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(1.0, 0.80, 0.42))
	draw_style_box(_sb_jauge_fond, Rect2(250, 30, 124, 16))
	var rempli := int(118.0 * clampf(flash, 0.0, 1.0))
	if rempli > 5:
		_sb_jauge.bg_color = Color(1.0, 0.78, 0.34) if flash > 0.2 else Color(1.0, 0.36, 0.48)
		draw_style_box(_sb_jauge, Rect2(253, 33, rempli, 10))

	# cœurs de lumière
	draw_texture_rect(_icones["coeur"], Rect2(404, 19, 34, 34), false)
	draw_string(f, Vector2(442, 45), "%d / %d" % [coeurs, coeurs_max], HORIZONTAL_ALIGNMENT_LEFT, -1, 23, Color(0.91, 0.96, 1.0))

	# chrono
	draw_texture_rect(_icones["chrono"], Rect2(920, 21, 30, 30), false)
	draw_string(f, Vector2(956, 45), formater_temps(temps), HORIZONTAL_ALIGNMENT_LEFT, -1, 23, Color(0.91, 0.96, 1.0))

	# pause (pastille, active en J7)
	var px := w - 56.0
	draw_circle(Vector2(px, 36), 19.0, Color(0.04, 0.07, 0.16, 0.92))
	draw_arc(Vector2(px, 36), 19.0, 0.0, TAU, 28, Color(0.0, 0.72, 0.84), 2.2)
	draw_texture_rect(_icones["pause"], Rect2(px - 12, 24, 24, 24), false)


## Variante portrait (largeur logique 720) : une seule barre compacte de 52 px, comme en paysage,
## avec seulement les vies, la jauge Flash, les cœurs, le chrono et le bouton Pause.
func _dessiner_barre_portrait() -> void:
	var w := size.x
	var f := ThemeDB.fallback_font
	draw_style_box(_sb_barre, Rect2(12, 10, w - 24, 52))

	# vies
	for i in vies_max:
		var tex: Texture2D = _icones["vie_pleine"] if i < vies else _icones["vie_vide"]
		draw_texture_rect(tex, Rect2(24 + i * 30, 23, 26, 26), false)

	# flash (icône + libellé + jauge)
	draw_texture_rect(_icones["flash"], Rect2(124, 20, 26, 26), false)
	draw_string(f, Vector2(154, 27), Loc.t("HUD_FLASH"), HORIZONTAL_ALIGNMENT_LEFT, -1, 9, Color(1.0, 0.80, 0.42))
	draw_style_box(_sb_jauge_fond, Rect2(154, 32, 92, 14))
	var rempli := int(86.0 * clampf(flash, 0.0, 1.0))
	if rempli > 5:
		_sb_jauge.bg_color = Color(1.0, 0.78, 0.34) if flash > 0.2 else Color(1.0, 0.36, 0.48)
		draw_style_box(_sb_jauge, Rect2(157, 35, rempli, 8))

	# cœurs de lumière
	draw_texture_rect(_icones["coeur"], Rect2(272, 22, 28, 28), false)
	draw_string(f, Vector2(306, 45), "%d / %d" % [coeurs, coeurs_max], HORIZONTAL_ALIGNMENT_LEFT, -1, 21, Color(0.91, 0.96, 1.0))

	# chrono
	draw_texture_rect(_icones["chrono"], Rect2(424, 23, 26, 26), false)
	draw_string(f, Vector2(456, 45), formater_temps(temps), HORIZONTAL_ALIGNMENT_LEFT, -1, 21, Color(0.91, 0.96, 1.0))

	# pause
	var px := w - 56.0
	draw_circle(Vector2(px, 36), 19.0, Color(0.04, 0.07, 0.16, 0.92))
	draw_arc(Vector2(px, 36), 19.0, 0.0, TAU, 28, Color(0.0, 0.72, 0.84), 2.2)
	draw_texture_rect(_icones["pause"], Rect2(px - 12, 24, 24, 24), false)


func _dessiner_overlay(reussi: bool) -> void:
	var w := size.x
	var h := size.y
	var f := ThemeDB.fallback_font
	draw_rect(Rect2(0, 0, w, h), Color(0.02, 0.03, 0.08, 0.55))
	var pw := 600.0
	var ph := 210.0
	var x := w * 0.5 - pw * 0.5
	var y := h * 0.5 - ph * 0.5 - 16.0
	var col := Color(0.22, 0.96, 0.65) if reussi else Color(1.0, 0.36, 0.48)

	var sb := StyleBoxFlat.new()
	sb.bg_color = Color(0.027, 0.055, 0.115, 0.97)
	sb.set_corner_radius_all(18)
	sb.border_color = col
	sb.set_border_width_all(3)
	draw_style_box(sb, Rect2(x, y, pw, ph))

	var titre := "MISSION ACCOMPLIE" if reussi else "ÉCLIPSE TOTALE"
	draw_string(f, Vector2(x, y + 66), titre, HORIZONTAL_ALIGNMENT_CENTER, pw, 36, col)
	if reussi:
		draw_string(f, Vector2(x, y + 112),
				"Stage réussi en %s  ·  Cœurs : %d / %d" % [formater_temps(temps), coeurs, coeurs_max],
				HORIZONTAL_ALIGNMENT_CENTER, pw, 18, Color(1.0, 0.80, 0.42))
		draw_string(f, Vector2(x, y + 166), "Entrée ou clic : labyrinthe suivant",
				HORIZONTAL_ALIGNMENT_CENTER, pw, 17, Color(0.68, 0.76, 0.92))
	else:
		draw_string(f, Vector2(x, y + 112), "Bobo a perdu toutes ses vies…",
				HORIZONTAL_ALIGNMENT_CENTER, pw, 18, Color(0.85, 0.9, 1.0))
		draw_string(f, Vector2(x, y + 166), "Entrée ou clic : réessayer (nouveau labyrinthe)",
				HORIZONTAL_ALIGNMENT_CENTER, pw, 17, Color(0.68, 0.76, 0.92))
