class_name EffetsJeu
extends Node2D
## Effets purement visuels (dessin procédural, coordonnées monde) : armes obtenues / perdues,
## cœurs de soin ramassés / apparus / expirés, ombre éliminée, boss touché / vaincu, rayons et ondes.

var _fx: Array[Dictionary] = []
var _rng := RandomNumberGenerator.new()


func _ready() -> void:
	top_level = true
	position = Vector2.ZERO
	_rng.seed = 987654


func effacer() -> void:
	_fx.clear()
	queue_redraw()


func nombre() -> int:
	return _fx.size()


func _ajouter(kind: String, pos: Vector2, duree: float, couleur: Color, p: Dictionary = {}) -> void:
	p["kind"] = kind
	p["pos"] = pos
	p["age"] = 0.0
	p["duree"] = maxf(0.05, duree)
	p["couleur"] = couleur
	_fx.append(p)


func _etincelles(pos: Vector2, couleur: Color, n: int, vitesse: float, taille: float, duree: float,
		depart: float = 10.0, kind: String = "losange") -> void:
	for k in n:
		var a := TAU * float(k) / float(n) + _rng.randf_range(-0.22, 0.22)
		var v := Vector2(cos(a), sin(a)) * _rng.randf_range(vitesse * 0.65, vitesse)
		_ajouter(kind, pos + Vector2(cos(a), sin(a)) * depart, duree * _rng.randf_range(0.8, 1.1), couleur,
				{"vel": v, "taille": taille * _rng.randf_range(0.75, 1.15), "rot": a,
				"rot_v": _rng.randf_range(-3.0, 3.0)})


func _process(delta: float) -> void:
	if _fx.is_empty():
		return
	var i := _fx.size() - 1
	while i >= 0:
		var e: Dictionary = _fx[i]
		e["age"] = float(e["age"]) + delta
		if float(e["age"]) >= float(e["duree"]):
			_fx.remove_at(i)
		else:
			if e.has("vel"):
				e["pos"] = Vector2(e["pos"]) + Vector2(e["vel"]) * delta
				e["vel"] = Vector2(e["vel"]) * maxf(0.0, 1.0 - 2.4 * delta)
			if e.has("rot"):
				e["rot"] = float(e["rot"]) + float(e.get("rot_v", 0.0)) * delta
		i -= 1
	queue_redraw()


# ---------------------------------------------------------------------------
#  API des effets
# ---------------------------------------------------------------------------
func onde(pos: Vector2, couleur: Color, r0: float, r1: float, duree: float = 0.35, alpha: float = 0.8, ratio: float = 0.82) -> void:
	_ajouter("anneau", pos, duree, couleur, {"r0": r0, "r1": r1, "a0": alpha, "ratio": ratio})


func halo(pos: Vector2, couleur: Color, rayon: float, duree: float = 0.3, alpha: float = 0.5) -> void:
	_ajouter("halo", pos, duree, couleur, {"taille": rayon, "a0": alpha})


func rayon(pos: Vector2, dir: Vector2i, longueur: float, couleur: Color) -> void:
	_ajouter("rayon", pos, 0.22, couleur, {"dir": Vector2(dir).normalized(), "longueur": longueur, "a0": 0.95})


func cone(pos: Vector2, dir: Vector2i, portee: float, couleur: Color) -> void:
	_ajouter("cone", pos, 0.35, couleur, {"dir": Vector2(dir).normalized(), "portee": portee, "a0": 0.45})
	_etincelles(pos + Vector2(dir) * portee * 0.55, couleur.lightened(0.35), 6, 70.0, 3.0, 0.35, 10.0, "etoile")


func impact(pos: Vector2, couleur: Color, rayon: float) -> void:
	halo(pos, couleur, rayon * 0.45, 0.3, 0.45)
	onde(pos, couleur, 12.0, rayon, 0.4, 0.9)
	_ajouter("star", pos, 0.25, Color(1.0, 0.95, 0.8), {"r0": 10.0, "r1": rayon * 0.5, "n": 6})


func arme_obtenue(pos: Vector2, couleur: Color) -> void:
	onde(pos + Vector2(0, 10), couleur, 14.0, 54.0, 0.36, 0.9)
	halo(pos, couleur, 46.0, 0.34, 0.55)
	_etincelles(pos, couleur, 10, 130.0, 4.0, 0.38)
	_etincelles(pos, Color(1.0, 0.97, 0.85), 4, 70.0, 2.6, 0.25, 8.0, "etoile")


func arme_fin(pos: Vector2, couleur: Color) -> void:
	halo(pos, Color(1, 1, 1), 34.0, 0.22, 0.65)
	onde(pos + Vector2(0, 8), Color(1.0, 0.8, 0.42), 10.0, 36.0, 0.3, 0.55)
	_etincelles(pos, couleur, 8, 110.0, 3.6, 0.36, 14.0)
	_ajouter("texte", pos + Vector2(0, -16), 0.45, Color(1.0, 0.8, 0.42), {"txt": "FLASH", "taille": 13, "dy": 30.0})


func soin_ramasse(pos: Vector2) -> void:
	onde(pos + Vector2(0, 10), Color(0.59, 0.94, 0.67), 12.0, 44.0, 0.45, 0.9)
	halo(pos, Color(0.59, 0.94, 0.67), 40.0, 0.4, 0.5)
	_etincelles(pos, Color(0.75, 1.0, 0.8), 6, 90.0, 3.2, 0.45, 12.0, "etoile")
	_ajouter("texte", pos + Vector2(0, -18), 0.5, Color(0.68, 1.0, 0.74), {"txt": "+1", "taille": 20, "dy": 36.0})


func coeur_apparait(pos: Vector2) -> void:
	halo(pos, Color(1.0, 0.86, 0.48), 30.0, 0.25, 0.55)
	onde(pos, Color(1.0, 0.92, 0.65), 26.0, 6.0, 0.25, 0.7, 1.0)


func coeur_expire(pos: Vector2) -> void:
	_etincelles(pos, Color(1.0, 0.88, 0.55), 3, 40.0, 2.6, 0.3, 6.0, "etoile")


func ombre_eliminee(pos: Vector2, theme: String) -> void:
	var col_biome: Color = {"foret": Color(0.38, 0.84, 0.51), "desert": Color(1.0, 0.81, 0.43),
			"volcan": Color(1.0, 0.59, 0.24)}.get(theme, Color(0.6, 0.8, 1.0))
	halo(pos, Color(1, 1, 1), 24.0, 0.18, 0.7)
	onde(pos, Color(0.62, 0.86, 1.0), 14.0, 46.0, 0.3, 0.75)
	_etincelles(pos, Color(0.75, 0.93, 1.0), 7, 100.0, 3.2, 0.32, 10.0, "etoile")
	_etincelles(pos, col_biome, 6, 80.0, 3.0, 0.34, 12.0)


func boss_touche(pos: Vector2, couleur: Color) -> void:
	halo(pos, Color(1, 1, 1), 30.0, 0.2, 0.7)
	_ajouter("star", pos, 0.28, Color(1.0, 0.97, 0.88), {"r0": 12.0, "r1": 46.0, "n": 5})
	onde(pos, couleur, 18.0, 56.0, 0.32, 0.8)
	_etincelles(pos, Color(1.0, 0.95, 0.78), 6, 90.0, 3.0, 0.32, 12.0, "etoile")


func boss_vaincu(pos: Vector2, couleur: Color) -> void:
	halo(pos, Color(1, 1, 1), 60.0, 0.5, 0.7)
	for i in 3:
		onde(pos, couleur if i % 2 == 0 else Color(1.0, 0.95, 0.85), 20.0 + i * 12.0, 80.0 + i * 30.0,
				0.5 + i * 0.12, 0.85 - i * 0.15)
	_ajouter("star", pos, 0.45, Color(1.0, 0.97, 0.88), {"r0": 18.0, "r1": 80.0, "n": 8})
	_etincelles(pos, Color(1.0, 0.92, 0.72), 14, 150.0, 4.4, 0.55, 12.0)
	_etincelles(pos, couleur, 10, 110.0, 3.6, 0.6, 18.0, "etoile")
	_ajouter("texte", pos + Vector2(0, -24), 0.7, Color(1.0, 0.92, 0.72), {"txt": "VAINCU !", "taille": 18, "dy": 38.0})


## Traînée et anneau au sol quand le boss se déplace (thème : foret / desert / volcan).
func sillage_boss(pos: Vector2, theme: String) -> void:
	var c1 := Color(0.55, 0.93, 0.69)
	var c2 := Color(1.0, 0.95, 0.72)
	var ring := Color(0.55, 0.93, 0.69)
	var kind := "losange"
	match theme:
		"desert":
			c1 = Color(1.0, 0.78, 0.42)
			c2 = Color(1.0, 0.55, 0.78)
			ring = Color(1.0, 0.55, 0.78)
			kind = "etoile"
		"volcan":
			c1 = Color(1.0, 0.56, 0.24)
			c2 = Color(0.62, 0.58, 0.58)
			ring = Color(1.0, 0.5, 0.22)
	_ajouter("anneau", pos, 0.42, ring, {"r0": 10.0, "r1": 36.0, "a0": 0.45, "ratio": 0.55})
	var n := 5 if theme != "volcan" else 6
	for k in n:
		var a := _rng.randf_range(0.0, TAU)
		var off := Vector2(cos(a), sin(a)) * _rng.randf_range(4.0, 20.0)
		var vel := Vector2(cos(a), sin(a)) * _rng.randf_range(12.0, 36.0) + Vector2(0.0, -10.0)
		var col := c1 if k % 2 == 0 else c2
		_ajouter(kind, pos + off, _rng.randf_range(0.32, 0.55), col,
				{"vel": vel, "taille": _rng.randf_range(2.0, 4.2), "rot": _rng.randf_range(0.0, TAU), "rot_v": _rng.randf_range(-3.0, 3.0)})


## Gerbe d'apparition du boss (anneau + halo + particules du monde).
func apparition_boss(pos: Vector2, theme: String) -> void:
	var ring := Color(0.55, 0.93, 0.69)
	if theme == "desert":
		ring = Color(1.0, 0.55, 0.78)
	elif theme == "volcan":
		ring = Color(1.0, 0.5, 0.22)
	_ajouter("anneau", pos, 0.55, ring, {"r0": 16.0, "r1": 82.0, "a0": 0.8, "ratio": 0.8})
	halo(pos, ring, 56.0, 0.5, 0.55)
	sillage_boss(pos, theme)


# ---------------------------------------------------------------------------
#  Dessin
# ---------------------------------------------------------------------------
func _ellipse(centre: Vector2, rx: float, ry: float, n: int = 28) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for k in n + 1:
		var a := TAU * float(k) / float(n)
		pts.append(centre + Vector2(cos(a) * rx, sin(a) * ry))
	return pts


func _draw() -> void:
	for e in _fx:
		var k: float = clampf(float(e["age"]) / float(e["duree"]), 0.0, 1.0)
		var c: Color = e["couleur"]
		var pos: Vector2 = e["pos"]
		match String(e["kind"]):
			"anneau":
				var r := lerpf(float(e["r0"]), float(e["r1"]), 1.0 - pow(1.0 - k, 2.0))
				var a := float(e["a0"]) * (1.0 - k)
				c.a = a
				draw_polyline(_ellipse(pos, r, r * float(e["ratio"])), c, 3.0, true)
			"halo":
				var r2: float = float(e["taille"]) * (0.7 + 0.5 * k)
				var a2: float = float(e["a0"]) * (1.0 - k)
				draw_circle(pos, r2, Color(c.r, c.g, c.b, a2 * 0.32))
				draw_circle(pos, r2 * 0.55, Color(c.r, c.g, c.b, a2 * 0.6))
			"losange":
				var r3: float = float(e["taille"]) * (0.65 + 0.35 * (1.0 - k))
				var rot: float = float(e.get("rot", 0.0))
				var pts := PackedVector2Array()
				for j in 4:
					var ang := rot + j * PI * 0.5
					pts.append(pos + Vector2(cos(ang) * r3, sin(ang) * r3 * 0.8))
				draw_colored_polygon(pts, Color(c.r, c.g, c.b, 1.0 - k))
			"etoile":
				var r4: float = float(e["taille"]) * (0.7 + 0.5 * (1.0 - k))
				var rot2: float = float(e.get("rot", 0.0))
				var a4 := 1.0 - k
				for j in 3:
					var ang2 := rot2 + j * PI / 3.0
					var v := Vector2(cos(ang2), sin(ang2)) * r4 * 1.6
					draw_line(pos - v, pos + v, Color(c.r, c.g, c.b, a4), 2.2, true)
				draw_circle(pos, r4 * 0.45, Color(1, 1, 1, a4 * 0.9))
			"star":
				var r5 := lerpf(float(e["r0"]), float(e["r1"]), k)
				var n: int = int(e["n"])
				var a5 := 1.0 - k
				for j in n:
					var ang3 := TAU * float(j) / float(n)
					var v2 := Vector2(cos(ang3), sin(ang3)) * r5
					draw_line(pos, pos + v2, Color(c.r, c.g, c.b, a5), 3.0, true)
					draw_line(pos + v2 * 0.55, pos + v2 * 0.9, Color(1, 1, 1, a5 * 0.7), 1.6, true)
			"rayon":
				var d: Vector2 = e["dir"]
				var lon: float = float(e["longueur"])
				var a6: float = float(e["a0"]) * (1.0 - k * 0.9)
				draw_line(pos + d * 18.0, pos + d * lon, Color(c.r, c.g, c.b, a6 * 0.35), 12.0, true)
				draw_line(pos + d * 18.0, pos + d * lon, Color(c.r, c.g, c.b, a6), 4.0, true)
				draw_line(pos + d * 24.0, pos + d * lon, Color(1, 1, 1, a6 * 0.85), 1.6, true)
			"cone":
				var d2: Vector2 = e["dir"]
				var p: Vector2 = Vector2(-d2.y, d2.x)
				var lon2: float = float(e["portee"]) * (0.85 + 0.15 * (1.0 - k))
				var demi := lon2 * 0.46
				var a7: float = float(e["a0"]) * (1.0 - k)
				var pts2 := PackedVector2Array([pos, pos + d2 * lon2 + p * demi, pos + d2 * lon2 - p * demi])
				draw_colored_polygon(pts2, Color(c.r, c.g, c.b, a7 * 0.55))
				draw_polyline(PackedVector2Array([pts2[0], pts2[1], pts2[2], pts2[0]]), Color(c.r + 0.25, c.g + 0.15, c.b + 0.1, minf(1.0, a7 * 1.4)), 2.0, true)
			"texte":
				var txt: String = str(e.get("txt", ""))
				var f := ThemeDB.fallback_font
				var ts: int = int(e.get("taille", 16))
				var encre := Color(c.r, c.g, c.b, 1.0 - k)
				var y := pos.y - float(e.get("dy", 32.0)) * k
				var largeur := f.get_string_size(txt, HORIZONTAL_ALIGNMENT_LEFT, -1, ts).x
				var p3 := Vector2(pos.x - largeur * 0.5, y)
				draw_string_outline(f, p3, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, ts, 3, Color(0.02, 0.03, 0.06, 1.0 - k))
				draw_string(f, p3, txt, HORIZONTAL_ALIGNMENT_LEFT, -1, ts, encre)
