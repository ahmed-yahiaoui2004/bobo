class_name Hud
extends Control
## HUD du jeu (planche 21 — « sans panneau ») :
## plus de grand fond bleu : icônes et textes flottent avec contour sombre + ombre (lisibilité sur tous fonds).
## Éléments : vies, jauge Flash / arme équipée (+ nom), compteur de cœurs, chrono, pause, icônes de vie du boss.

const ICONES := ["hud_vie_pleine", "hud_vie_vide", "hud_flash", "hud_cle", "hud_chrono", "hud_pause",
	"hud_arme_pistolet", "hud_arme_givre", "hud_arme_marteau"]
const RATIO_ICONE := 1.25  # icônes 80×80 (64 + 8 px de contour/ombre autour)
const COLS_ARMES := {"pistolet": Color(1.0, 0.84, 0.43), "givre": Color(0.55, 0.86, 1.0), "marteau": Color(1.0, 0.59, 0.27)}
const NOMS_ARMES := {"pistolet": "PISTOLET", "givre": "GIVRE", "marteau": "MARTEAU"}

var vies := 3
var vies_max := 3
var coeurs := 0
var coeurs_max := 0
var flash := 1.0
var temps := 0.0
var etat := "jeu"

# --- arme sélectionnée (chip paysage / 2e jauge empilée portrait ; le Flash a sa propre jauge) ---
var arme_affichee := ""     # "" = aucune ; sinon pistolet / givre / marteau
var arme_mode := "stage"    # "stage" = utilisations ; "boss" = secondes (1 min)
var arme_valeur := 0.0
var arme_max := 1.0
var arme_possedee := false  # une arme est disponible (pour changer avec X/Tab ou clic/tap)

# --- boss (icônes de vie seules, centrées sous le HUD) ---
var boss_actif := false
var boss_pv := 0.0
var boss_pv_max := 0.0
var boss_couleur := Color(1.0, 0.61, 0.81)

var _icones := {}
var _sb_jauge_fond: StyleBoxFlat
var _sb_jauge: StyleBoxFlat
var _sb_ombre: StyleBoxFlat
var _t := 0.0
var _arme_pop := 0.0
var _soin_pop := 0.0
var _boss_frappe := 0.0
var _arme_actif_prec := ""


func _ready() -> void:
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_process(true)
	for nom in ICONES:
		_icones[nom] = load("res://assets/ui/icones/%s.png" % nom)
	get_viewport().size_changed.connect(_adapter)

	_sb_jauge_fond = StyleBoxFlat.new()
	_sb_jauge_fond.bg_color = Color(0.055, 0.086, 0.165, 0.95)
	_sb_jauge_fond.set_corner_radius_all(8)
	_sb_jauge_fond.border_color = Color(0.016, 0.027, 0.063, 1.0)
	_sb_jauge_fond.set_border_width_all(3)

	_sb_jauge = StyleBoxFlat.new()
	_sb_jauge.set_corner_radius_all(4)

	_sb_ombre = StyleBoxFlat.new()
	_sb_ombre.bg_color = Color(0.008, 0.016, 0.031, 0.42)
	_sb_ombre.set_corner_radius_all(9)

	_adapter()


func _adapter() -> void:
	size = get_viewport_rect().size
	queue_redraw()


func maj(p_vies: int, p_vies_max: int, p_coeurs: int, p_coeurs_max: int, p_flash: float,
		p_temps: float, p_etat: String) -> void:
	if p_vies > vies:
		_soin_pop = 0.3
	vies = p_vies
	vies_max = p_vies_max
	coeurs = p_coeurs
	coeurs_max = p_coeurs_max
	flash = p_flash
	temps = p_temps
	etat = p_etat
	queue_redraw()


## Arme sélectionnée (activée par Entrée sur PC, automatiquement sur mobile quand on vise un ennemi) ; le Flash reste à part.
func maj_arme(p_kind: String, p_mode: String, p_valeur: float, p_max: float, p_possede: bool) -> void:
	if p_kind != "" and p_kind != _arme_actif_prec:
		_arme_pop = 0.2
	_arme_actif_prec = p_kind
	arme_affichee = p_kind
	arme_mode = p_mode
	arme_valeur = p_valeur
	arme_max = maxf(0.01, p_max)
	arme_possedee = p_possede


func maj_boss(p_actif: bool, p_pv: float, p_pv_max: float, p_couleur: Color) -> void:
	if p_actif and boss_actif and p_pv < boss_pv - 0.001:
		_boss_frappe = 0.28
	boss_actif = p_actif
	boss_pv = p_pv
	boss_pv_max = p_pv_max
	boss_couleur = p_couleur


## Zone cliquable / tactile de l'arme (pour changer d'arme) — vide si aucune arme possédée.
func zone_arme() -> Rect2:
	if not arme_possedee:
		return Rect2()
	if size.y > size.x:
		return Rect2(116, 12, 146, 50)
	return Rect2(552, 12, 362, 50)


func _process(delta: float) -> void:
	_t += delta
	if _arme_pop > 0.0:
		_arme_pop = maxf(0.0, _arme_pop - delta)
	if _soin_pop > 0.0:
		_soin_pop = maxf(0.0, _soin_pop - delta)
	if _boss_frappe > 0.0:
		_boss_frappe = maxf(0.0, _boss_frappe - delta)
	queue_redraw()


static func formater_temps(t: float) -> String:
	var total := int(t)
	return "%02d:%02d" % [total / 60, total % 60]


# ---------------------------------------------------------------------------
#  Aides de dessin (contour sombre + ombre douce)
# ---------------------------------------------------------------------------
func _icone(nom: String, x: float, y: float, taille: float, alpha: float = 1.0, echelle: float = 1.0) -> void:
	var tex: Texture2D = _icones.get(nom)
	if tex == null:
		return
	var s := taille * RATIO_ICONE * echelle
	var cx := x + taille * 0.5
	var cy := y + taille * 0.5
	draw_texture_rect(tex, Rect2(cx - s * 0.5, cy - s * 0.5, s, s), false, Color(1, 1, 1, alpha))


func _texte(pos: Vector2, txt: String, taille: int, couleur: Color, alignement: int = HORIZONTAL_ALIGNMENT_LEFT,
		largeur: float = -1.0, alpha: float = 1.0) -> void:
	var f := ThemeDB.fallback_font
	draw_string(f, pos + Vector2(1.5, 2.0), txt, alignement, largeur, taille, Color(0.008, 0.016, 0.031, 0.6 * alpha))
	draw_string_outline(f, pos, txt, alignement, largeur, taille, 3, Color(0.016, 0.027, 0.063, alpha))
	draw_string(f, pos, txt, alignement, largeur, taille, Color(couleur.r, couleur.g, couleur.b, alpha))


func _jauge(x: float, y: float, w: float, h: float, frac: float, couleur: Color) -> void:
	draw_style_box(_sb_ombre, Rect2(x - 1.5, y + 1.0, w + 3.0, h + 3.0))
	draw_style_box(_sb_jauge_fond, Rect2(x, y, w, h))
	var remp := int((w - 6.0) * clampf(frac, 0.0, 1.0))
	if remp > 4:
		_sb_jauge.bg_color = couleur
		_sb_jauge.set_corner_radius_all(int(minf((h - 6.0) * 0.5, 5.0)))
		draw_style_box(_sb_jauge, Rect2(x + 3.0, y + 3.0, remp, h - 6.0))


func _losange(cx: float, cy: float, r: float, couleur: Color, plein: bool, alpha: float = 1.0, demi: bool = false) -> void:
	# ombre douce
	draw_colored_polygon(PackedVector2Array([Vector2(cx, cy - r - 2.4), Vector2(cx + r + 2.4, cy),
			Vector2(cx, cy + r + 2.4), Vector2(cx - r - 2.4, cy)]), Color(0.008, 0.016, 0.031, 0.5 * alpha))
	var pts := PackedVector2Array([Vector2(cx, cy - r), Vector2(cx + r, cy), Vector2(cx, cy + r), Vector2(cx - r, cy)])
	draw_colored_polygon(pts, Color(0.02, 0.03, 0.06, alpha))
	if plein:
		var pts2 := PackedVector2Array([Vector2(cx, cy - r + 2.0), Vector2(cx + r - 2.0, cy), Vector2(cx, cy + r - 2.0),
				Vector2(cx - r + 2.0, cy)])
		draw_colored_polygon(pts2, Color(couleur.r, couleur.g, couleur.b, alpha))
		draw_colored_polygon(PackedVector2Array([Vector2(cx - r * 0.32, cy - r * 0.34), Vector2(cx + r * 0.32, cy - r * 0.34),
				Vector2(cx, cy + r * 0.22)]), Color(1, 1, 1, alpha))
	else:
		var pts3 := PackedVector2Array([Vector2(cx, cy - r + 2.2), Vector2(cx + r - 2.2, cy), Vector2(cx, cy + r - 2.2),
				Vector2(cx - r + 2.2, cy), Vector2(cx, cy - r + 2.2)])
		draw_polyline(pts3, Color(couleur.r, couleur.g, couleur.b, 0.9 * alpha), 1.8, true)
		if demi:
			# demi-PV : moitié gauche du losange remplie
			draw_colored_polygon(PackedVector2Array([Vector2(cx, cy - r + 2.0), Vector2(cx, cy),
					Vector2(cx, cy + r - 2.0), Vector2(cx - r + 2.0, cy)]), Color(couleur.r, couleur.g, couleur.b, alpha))


func _pause(px: float, py: float) -> void:
	draw_circle(Vector2(px, py + 2.5), 21.0, Color(0.008, 0.016, 0.031, 0.35))
	draw_circle(Vector2(px, py), 19.0, Color(0.04, 0.07, 0.16, 0.95))
	draw_arc(Vector2(px, py), 19.0, 0.0, TAU, 28, Color(0.0, 0.72, 0.84), 2.2, true)
	_icone("hud_pause", px - 12.0, py - 12.0, 24.0)


func _echelle_pop() -> float:
	if _arme_pop <= 0.0:
		return 1.0
	var k: float = clampf(1.0 - _arme_pop / 0.2, 0.0, 1.0)
	if k < 0.5:
		return lerpf(0.72, 1.16, k * 2.0)
	return lerpf(1.16, 1.0, (k - 0.5) * 2.0)


func _pips_boss(cx: float, cy: float, pv: float, pv_max: float, r: float, gap: float) -> void:
	var total := float(pv_max - 1.0) * gap
	var x0 := cx - total * 0.5
	for k in int(round(pv_max)):
		var px := x0 + float(k) * gap
		var v := clampf(pv - float(k), 0.0, 1.0)
		_losange(px, cy, r, boss_couleur, v >= 0.999, 1.0, v >= 0.49 and v < 0.999)
	# étincelles sur l'icône qui vient d'éclater
	if _boss_frappe > 0.0 and pv < pv_max - 0.001:
		var a: float = clampf(_boss_frappe / 0.28, 0.0, 1.0)
		var idx := clampi(int(floor(pv)), 0, int(round(pv_max)) - 1)
		var kx := x0 + float(idx) * gap
		for j in 4:
			var ang := PI * 0.25 + float(j) * PI * 0.5
			var v := Vector2(cos(ang), sin(ang))
			draw_line(Vector2(kx, cy) + v * r * 0.4, Vector2(kx, cy) + v * (r + 7.0 * a),
					Color(1.0, 0.97, 0.88, a), 2.2, true)


func _chip_paysage(x: float, alpha: float) -> void:
	var col: Color = COLS_ARMES.get(arme_affichee, Color.WHITE)
	var ech := _echelle_pop()
	_icone("hud_arme_" + arme_affichee, x, 21.0, 30.0, alpha, ech)
	var nom: String = NOMS_ARMES.get(arme_affichee, arme_affichee.to_upper())
	_texte(Vector2(x + 42.0, 30.0), nom, 14, Color(0.91, 0.96, 1.0), HORIZONTAL_ALIGNMENT_LEFT, -1.0, alpha)
	if arme_mode == "boss":
		var sec := int(ceil(maxf(0.0, arme_valeur)))
		var c2 := col
		if arme_valeur <= 10.0:
			c2 = Color(1.0, 0.35, 0.43)
			if fmod(_t, 0.5) < 0.25:
				c2.a = 0.55
		_texte(Vector2(x, 31.0), "%d:%02d" % [sec / 60, sec % 60], 22, c2, HORIZONTAL_ALIGNMENT_RIGHT, 338.0, alpha)
		_jauge(x + 42.0, 37.0, 286.0, 8.0, arme_valeur / 60.0, col)
	else:
		var n := int(round(arme_valeur))
		var lib := "%d utilisation%s restante%s" % [n, "" if n <= 1 else "s", "" if n <= 1 else "s"]
		_texte(Vector2(x + 42.0, 46.0), lib, 10, Color(0.66, 0.72, 0.85), HORIZONTAL_ALIGNMENT_LEFT, -1.0, alpha)
		var total := int(round(arme_max))
		for k in total:
			_losange(x + 338.0 - float(k) * 22.0, 38.0, 8.0, COLS_ARMES.get(arme_affichee, Color.WHITE), k < n, alpha)


# ---------------------------------------------------------------------------
#  Dessin
# ---------------------------------------------------------------------------
func _draw() -> void:
	if size.y > size.x:
		_dessiner_portrait()
	else:
		_dessiner_paysage()


func _dessiner_paysage() -> void:
	var w := size.x
	# --- vies ---
	for i in vies_max:
		_icone("hud_vie_pleine" if i < vies else "hud_vie_vide", 36.0 + i * 34.0, 21.0, 30.0)
	if _soin_pop > 0.0 and vies > 0:
		var a := clampf(_soin_pop / 0.3, 0.0, 1.0)
		draw_arc(Vector2(36.0 + float(vies - 1) * 34.0 + 15.0, 36.0), 20.0 + 7.0 * (1.0 - a), 0.0, TAU, 24,
				Color(0.55, 0.93, 0.69, a * 0.85), 3.0, true)
	# --- arme de base : FLASH (icône + nom + jauge) ---
	_icone("hud_flash", 214.0, 21.0, 30.0)
	_texte(Vector2(250.0, 26.0), "FLASH", 9, Color(1.0, 0.80, 0.42))
	_jauge(250.0, 30.0, 124.0, 16.0, flash, Color(1.0, 0.78, 0.34) if flash > 0.2 else Color(1.0, 0.36, 0.48))
	# --- compteur de clés (clés à collecter pour ouvrir le portail) ---
	_icone("hud_cle", 404.0, 19.0, 34.0)
	_texte(Vector2(442.0, 45.0), "%d / %d" % [coeurs, coeurs_max], 23, Color(0.91, 0.96, 1.0))
	# --- arme sélectionnée (chip, sans panneau) ---
	if arme_affichee != "":
		_chip_paysage(560.0, 1.0)
	# --- chrono ---
	_icone("hud_chrono", 920.0, 21.0, 30.0)
	_texte(Vector2(956.0, 45.0), formater_temps(temps), 23, Color(0.91, 0.96, 1.0))
	# --- pause (cercle + zone tactile conservés) ---
	_pause(w - 56.0, 36.0)
	# --- boss : uniquement ses icônes de vie, centrées sous le HUD ---
	if boss_actif and boss_pv_max > 0:
		_pips_boss(w * 0.5, 81.0, boss_pv, boss_pv_max, 9.0, 24.0)


func _dessiner_portrait() -> void:
	var w := size.x
	# --- vies (resserrées à 5 en Facile pour ne pas toucher l'emplacement Flash) ---
	var x_vie := 24.0
	var pas_vie := 30.0
	var taille_vie := 26.0
	if vies_max > 3:
		x_vie = 14.0
		pas_vie = 21.0
		taille_vie = 20.0
	for i in vies_max:
		_icone("hud_vie_pleine" if i < vies else "hud_vie_vide", x_vie + i * pas_vie, 26.0 if vies_max > 3 else 23.0, taille_vie)
	if _soin_pop > 0.0 and vies > 0:
		var a := clampf(_soin_pop / 0.3, 0.0, 1.0)
		draw_arc(Vector2(x_vie + float(vies - 1) * pas_vie + taille_vie * 0.5, 36.0), 18.0 + 6.0 * (1.0 - a), 0.0, TAU, 24,
				Color(0.55, 0.93, 0.69, a * 0.85), 3.0, true)
	# --- pouvoir : FLASH seul, ou deux jauges empilées FLASH + ARME sélectionnée ---
	if arme_affichee == "":
		_icone("hud_flash", 124.0, 20.0, 26.0)
		_texte(Vector2(154.0, 27.0), "FLASH", 9, Color(1.0, 0.80, 0.42))
		_jauge(154.0, 32.0, 92.0, 14.0, flash, Color(1.0, 0.78, 0.34) if flash > 0.2 else Color(1.0, 0.36, 0.48))
	else:
		var col: Color = COLS_ARMES.get(arme_affichee, Color.WHITE)
		var col_flash := Color(1.0, 0.78, 0.34) if flash > 0.2 else Color(1.0, 0.36, 0.48)
		# rangée 1 : FLASH
		_icone("hud_flash", 121.0, 13.0, 18.0)
		_texte(Vector2(144.0, 21.0), "FLASH", 8, Color(1.0, 0.80, 0.42))
		_jauge(144.0, 24.0, 102.0, 9.0, flash, col_flash)
		# rangée 2 : ARME sélectionnée (nom + chrono / ×N + jauge)
		_icone("hud_arme_" + arme_affichee, 121.0, 34.0, 18.0, 1.0, _echelle_pop())
		var lib := ""
		var frac := 0.0
		var col_j := col
		if arme_mode == "boss":
			var sec := int(ceil(maxf(0.0, arme_valeur)))
			lib = "%s %d:%02d" % [NOMS_ARMES.get(arme_affichee, ""), sec / 60, sec % 60]
			frac = arme_valeur / 60.0
			if arme_valeur <= 10.0:
				col_j = Color(1.0, 0.35, 0.43)
		else:
			lib = "%s ×%d" % [NOMS_ARMES.get(arme_affichee, ""), int(round(arme_valeur))]
			frac = arme_valeur / arme_max
		_texte(Vector2(144.0, 42.0), lib, 8, col)
		_jauge(144.0, 45.0, 102.0, 9.0, frac, col_j)
	# --- compteur de clés ---
	_icone("hud_cle", 272.0, 22.0, 28.0)
	_texte(Vector2(306.0, 45.0), "%d / %d" % [coeurs, coeurs_max], 21, Color(0.91, 0.96, 1.0))
	# --- chrono ---
	_icone("hud_chrono", 424.0, 23.0, 26.0)
	_texte(Vector2(456.0, 45.0), formater_temps(temps), 21, Color(0.91, 0.96, 1.0))
	# --- pause ---
	_pause(w - 56.0, 36.0)
	# --- boss : icônes de vie seules, centrées sous le HUD ---
	if boss_actif and boss_pv_max > 0:
		_pips_boss(w * 0.5, 81.0, boss_pv, boss_pv_max, 8.0, 22.0)
