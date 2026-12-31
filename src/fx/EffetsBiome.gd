class_name EffetsBiome
extends Node2D
## Particules purement visuelles, déclinées par monde (Forêt / Désert / Volcan) :
##   Forêt  : feuilles vertes + lucioles + poussière vert clair, anneau vert mousse
##   Désert : sable rose + grains dorés, anneau rose/prune
##   Volcan : braises orange + cendres + fissure rougeoyante, anneau orange feu
## Dessinées en coordonnées monde (top_level) : elles restent sur place quand le porteur bouge.
## Aucun effet sur le gameplay (positions, vitesses, hitbox et règles inchangées).

const PALETTES := {
	"foret": {
		"lueur": Color(0.47, 0.94, 0.67), "second": Color(0.38, 0.84, 0.51), "clair": Color(0.73, 1.0, 0.78),
		"poussiere": Color(0.67, 0.93, 0.75), "eclat": Color(0.55, 1.0, 0.71), "braise": Color(1.0, 0.84, 0.55),
	},
	"desert": {
		"lueur": Color(1.0, 0.55, 0.77), "second": Color(1.0, 0.81, 0.43), "clair": Color(1.0, 0.93, 0.71),
		"poussiere": Color(1.0, 0.77, 0.88), "eclat": Color(1.0, 0.69, 0.84), "braise": Color(1.0, 0.81, 0.43),
	},
	"volcan": {
		"lueur": Color(1.0, 0.59, 0.24), "second": Color(1.0, 0.85, 0.55), "clair": Color(1.0, 0.89, 0.64),
		"poussiere": Color(0.49, 0.41, 0.38), "eclat": Color(1.0, 0.69, 0.38), "braise": Color(1.0, 0.57, 0.24),
	},
}

var theme := "foret"

var _particules: Array[Dictionary] = []
var _anneaux: Array[Dictionary] = []
var _fissures: Array[Dictionary] = []
var _rng := RandomNumberGenerator.new()
var _t := 0.0
# orbite persistante du Gardien (4 particules + anneau au sol qui respirent avec lui)
var _orbite_active := false
var _orbite_centre := Vector2.ZERO
var _orbite_phase := 0.0
var _orbite_souffle := 0.5


func _ready() -> void:
	top_level = true
	position = Vector2.ZERO
	_rng.seed = 20261231
	set_process(true)


func definir_theme(nouveau: String) -> void:
	theme = nouveau if PALETTES.has(nouveau) else "foret"


func effacer() -> void:
	_particules.clear()
	_anneaux.clear()
	_fissures.clear()
	_orbite_active = false
	queue_redraw()


## Nombre d'éléments actifs (pour les tests / l'autotest).
func nombre() -> int:
	return _particules.size() + _anneaux.size() + _fissures.size() + (4 if _orbite_active else 0)


func _pal() -> Dictionary:
	return PALETTES.get(theme, PALETTES["foret"])


func _ajouter(type: String, pos: Vector2, vel: Vector2, vie: float, taille: float, couleur: Color,
		alpha: float = 1.0, frein: float = 1.6, rot: float = 0.0, angle: float = 0.0) -> void:
	_particules.append({
		"type": type, "pos": pos, "vel": vel, "vie": vie, "duree": vie, "taille": taille,
		"couleur": couleur, "alpha": alpha, "frein": frein, "rot": rot, "angle": angle,
	})


func _direction_arriere(direction: Vector2i) -> Vector2:
	var arriere := Vector2(-float(direction.x), -float(direction.y))
	return arriere.normalized() if arriere != Vector2.ZERO else Vector2.RIGHT


# ---------------------------------------------------------------------------
#  Bobo : contact de pas (fort) et passage (léger)
# ---------------------------------------------------------------------------
func contact_pas(pos: Vector2, direction: Vector2i) -> void:
	var pal := _pal()
	var arriere := _direction_arriere(direction)
	var base := pos + arriere * 16.0 + Vector2(0.0, 14.0)
	# poussière derrière le pied arrière
	for i in 3:
		var t := float(i) / 2.0
		_ajouter("halo", base + arriere * (4.0 + 14.0 * t) + Vector2(_rng.randf_range(-3.0, 3.0), -2.0 - 4.0 * t),
				arriere * _rng.randf_range(18.0, 40.0) + Vector2(_rng.randf_range(-8.0, 8.0), _rng.randf_range(-24.0, -9.0)),
				0.30 + 0.10 * t, _rng.randf_range(4.0, 5.6) * (1.0 - 0.15 * t), pal["poussiere"], 0.50, 0.7)
	# anneau lumineux au sol (comme dans la planche 14)
	_anneaux.append({"pos": pos + Vector2(0.0, 18.0), "age": 0.0, "duree": 0.26, "rayon": 15.0,
			"couleur": pal["lueur"], "alpha": 0.55})
	match theme:
		"foret":
			for i in 3:
				var col: Color = [pal["lueur"], pal["second"], pal["clair"]][i % 3]
				_ajouter("feuille", base + arriere * (4.0 + 7.0 * i) + Vector2(_rng.randf_range(-3.0, 3.0), -5.0 - 5.0 * i),
						arriere * _rng.randf_range(16.0, 36.0) + Vector2(_rng.randf_range(-10.0, 10.0), _rng.randf_range(-42.0, -20.0)),
						0.50 + 0.08 * i, 3.6 - 0.35 * i, col, 0.95, 1.1, _rng.randf_range(-5.0, 5.0), _rng.randf_range(0.0, PI))
			_ajouter("luciole", base + arriere * 14.0 + Vector2(0.0, -16.0), Vector2(_rng.randf_range(-6.0, 6.0), -22.0),
					0.50, 1.9, pal["lueur"], 0.9, 0.8)
		"desert":
			for i in 2:
				var col2: Color = pal["second"] if i == 0 else pal["clair"]
				_ajouter("etincelle", base + arriere * (6.0 + 10.0 * i) + Vector2(0.0, -8.0 - 5.0 * i),
						arriere * _rng.randf_range(14.0, 28.0) + Vector2(0.0, _rng.randf_range(-30.0, -16.0)),
						0.40 + 0.08 * i, 3.2 - 0.5 * i, col2, 0.95, 1.0)
		"volcan":
			for i in 3:
				_ajouter("braise", base + arriere * (4.0 + 6.0 * i) + Vector2(_rng.randf_range(-4.0, 4.0), -4.0 - 4.0 * i),
						arriere * _rng.randf_range(10.0, 30.0) + Vector2(_rng.randf_range(-8.0, 8.0), _rng.randf_range(-46.0, -22.0)),
						0.42 + 0.07 * i, 2.3 - 0.25 * i, pal["braise"], 0.95, 0.8)
			_ajouter("halo", base + arriere * 12.0 + Vector2(0.0, -2.0), arriere * 14.0 + Vector2(0.0, -8.0),
					0.34, 4.6, pal["poussiere"], 0.40, 0.7)
			# fissure de lave sous le pas : s'allume au contact puis s'éteint
			var pts := PackedVector2Array()
			var ox := pos.x
			var oy := pos.y + 17.0
			pts.append(Vector2(ox - 17.0, oy + 2.0))
			pts.append(Vector2(ox - 9.0, oy - 0.5))
			pts.append(Vector2(ox - 2.0, oy + 2.5))
			pts.append(Vector2(ox + 6.0, oy - 1.0))
			pts.append(Vector2(ox + 16.0, oy + 1.5))
			_fissures.append({"points": pts, "age": 0.0, "duree": 0.30, "alpha": 0.92})


func passage_pas(pos: Vector2, direction: Vector2i) -> void:
	var pal := _pal()
	var arriere := _direction_arriere(direction)
	var base := pos + arriere * 12.0 + Vector2(0.0, 14.0)
	_ajouter("halo", base + arriere * 6.0 + Vector2(0.0, -3.0), arriere * 20.0 + Vector2(0.0, -10.0),
			0.30, 4.2, pal["poussiere"], 0.30, 0.7)
	_anneaux.append({"pos": pos + Vector2(0.0, 18.0), "age": 0.0, "duree": 0.22, "rayon": 18.0,
			"couleur": pal["lueur"], "alpha": 0.22})
	match theme:
		"foret":
			_ajouter("feuille", base + arriere * 10.0 + Vector2(0.0, -10.0),
					arriere * _rng.randf_range(14.0, 28.0) + Vector2(0.0, _rng.randf_range(-30.0, -16.0)),
					0.42, 3.0, pal["lueur"], 0.72, 1.1, _rng.randf_range(-4.0, 4.0), _rng.randf_range(0.0, PI))
			if _rng.randf() < 0.6:
				_ajouter("luciole", base + arriere * 15.0 + Vector2(0.0, -14.0), Vector2(0.0, -18.0),
						0.42, 1.6, pal["lueur"], 0.75, 0.8)
		"desert":
			_ajouter("etincelle", base + arriere * 10.0 + Vector2(0.0, -10.0),
					arriere * 18.0 + Vector2(0.0, -22.0), 0.36, 2.4, pal["second"], 0.80, 1.0)
		"volcan":
			_ajouter("braise", base + arriere * 8.0 + Vector2(0.0, -8.0),
					arriere * 16.0 + Vector2(0.0, -34.0), 0.38, 1.9, pal["braise"], 0.80, 0.8)


# ---------------------------------------------------------------------------
#  Ennemis : traînée de déplacement, éclat d'alerte, orbite du Gardien
# ---------------------------------------------------------------------------
func trainee_ennemi(pos: Vector2, deplacement: Vector2) -> void:
	var pal := _pal()
	var dir := deplacement.normalized() if deplacement.length() > 0.01 else Vector2.RIGHT
	var arriere := -dir
	var base := pos + arriere * 18.0 + Vector2(_rng.randf_range(-5.0, 5.0), _rng.randf_range(-10.0, 8.0))
	match theme:
		"foret":
			if _rng.randf() < 0.32:
				_ajouter("luciole", base, arriere * _rng.randf_range(6.0, 16.0) + Vector2(0.0, _rng.randf_range(-18.0, -8.0)),
						0.55, 1.6, pal["lueur"], 0.85, 0.6)
			else:
				var col: Color = [pal["lueur"], pal["second"], pal["clair"]][_rng.randi_range(0, 2)]
				_ajouter("feuille", base, arriere * _rng.randf_range(12.0, 26.0) + Vector2(0.0, _rng.randf_range(-26.0, -12.0)),
						0.48, _rng.randf_range(2.6, 3.8), col, 0.92, 1.0, _rng.randf_range(-5.0, 5.0), _rng.randf_range(0.0, PI))
		"desert":
			if _rng.randf() < 0.40:
				_ajouter("etincelle", base, arriere * _rng.randf_range(10.0, 20.0) + Vector2(0.0, _rng.randf_range(-22.0, -10.0)),
						0.42, 2.3, pal["second"] if _rng.randf() < 0.5 else pal["clair"], 0.9, 0.9)
			else:
				_ajouter("halo", base, arriere * _rng.randf_range(12.0, 26.0) + Vector2(0.0, _rng.randf_range(-12.0, -2.0)),
						0.36, _rng.randf_range(3.6, 5.0), pal["poussiere"], 0.34, 0.8)
		"volcan":
			if _rng.randf() < 0.28:
				_ajouter("halo", base, arriere * 12.0 + Vector2(0.0, -8.0), 0.34, 4.4, pal["poussiere"], 0.32, 0.7)
			else:
				_ajouter("braise", base, arriere * _rng.randf_range(8.0, 20.0) + Vector2(_rng.randf_range(-6.0, 6.0), _rng.randf_range(-34.0, -16.0)),
						0.42, _rng.randf_range(1.5, 2.2), pal["braise"], 0.92, 0.8)


func explosion_alerte(pos: Vector2) -> void:
	var pal := _pal()
	_anneaux.append({"pos": pos + Vector2(0.0, 14.0), "age": 0.0, "duree": 0.40, "rayon": 18.0,
			"couleur": pal["eclat"], "alpha": 0.65})
	for k in 9:
		var a := TAU * float(k) / 9.0 + _rng.randf_range(-0.18, 0.18)
		var dir := Vector2(cos(a), sin(a))
		var depart := pos + dir * 16.0
		var vel := dir * _rng.randf_range(48.0, 78.0)
		match theme:
			"foret":
				var col: Color = [pal["lueur"], pal["second"], pal["clair"]][k % 3]
				_ajouter("feuille", depart, vel, 0.55, _rng.randf_range(2.8, 3.8), col, 0.95, 1.3,
						_rng.randf_range(-6.0, 6.0), _rng.randf_range(0.0, PI))
			"desert":
				_ajouter("etincelle", depart, vel, 0.50, _rng.randf_range(2.0, 2.8),
						pal["second"] if k % 2 == 0 else pal["clair"], 0.95, 1.4)
			"volcan":
				_ajouter("braise", depart, vel, 0.52, _rng.randf_range(1.7, 2.4), pal["braise"], 0.95, 1.2)


func orbite(centre_sol: Vector2, phase: float, souffle: float) -> void:
	_orbite_active = true
	_orbite_centre = centre_sol
	_orbite_phase = phase
	_orbite_souffle = clampf(souffle, 0.0, 1.0)


func orbite_arret() -> void:
	if _orbite_active:
		_orbite_active = false
		queue_redraw()


# ---------------------------------------------------------------------------
#  Mise à jour + dessin procédural
# ---------------------------------------------------------------------------
func _process(delta: float) -> void:
	_t += delta
	if _particules.is_empty() and _anneaux.is_empty() and _fissures.is_empty() and not _orbite_active:
		return
	var i := _particules.size() - 1
	while i >= 0:
		var p: Dictionary = _particules[i]
		p["vie"] = float(p["vie"]) - delta
		if float(p["vie"]) <= 0.0:
			_particules.remove_at(i)
		else:
			var v: Vector2 = p["vel"]
			p["pos"] = Vector2(p["pos"]) + v * delta
			p["vel"] = v * maxf(0.0, 1.0 - float(p["frein"]) * delta)
			p["angle"] = float(p["angle"]) + float(p["rot"]) * delta
		i -= 1
	i = _anneaux.size() - 1
	while i >= 0:
		var r: Dictionary = _anneaux[i]
		r["age"] = float(r["age"]) + delta
		if float(r["age"]) >= float(r["duree"]):
			_anneaux.remove_at(i)
		i -= 1
	i = _fissures.size() - 1
	while i >= 0:
		var f: Dictionary = _fissures[i]
		f["age"] = float(f["age"]) + delta
		if float(f["age"]) >= float(f["duree"]):
			_fissures.remove_at(i)
		i -= 1
	queue_redraw()


func _ellipse_points(centre: Vector2, rx: float, ry: float, n: int = 28) -> PackedVector2Array:
	var pts := PackedVector2Array()
	for k in n + 1:
		var a := TAU * float(k) / float(n)
		pts.append(centre + Vector2(cos(a) * rx, sin(a) * ry))
	return pts


func _feuille_points(centre: Vector2, r: float, angle: float) -> PackedVector2Array:
	var pts := PackedVector2Array()
	var ca := cos(angle)
	var sa := sin(angle)
	for k in 12:
		var t := TAU * float(k) / 12.0
		var ex := cos(t) * r * 1.7
		var ey := sin(t) * r * 0.72
		pts.append(centre + Vector2(ex * ca - ey * sa, ex * sa + ey * ca))
	return pts


func _dessiner_feuille(centre: Vector2, r: float, angle: float, c: Color) -> void:
	draw_colored_polygon(_feuille_points(centre, r, angle), c)
	var dir := Vector2(cos(angle), sin(angle))
	draw_line(centre - dir * r * 1.15, centre + dir * r * 1.15, Color(0.93, 1.0, 0.91, c.a * 0.75), 1.0, true)


func _draw() -> void:
	# --- anneaux au sol ---
	for r in _anneaux:
		var k: float = clampf(float(r["age"]) / float(r["duree"]), 0.0, 1.0)
		var rx: float = float(r["rayon"]) * (1.0 + 0.6 * k)
		var ry: float = rx * 0.34
		var c: Color = r["couleur"]
		c.a = float(r["alpha"]) * (1.0 - k)
		draw_polyline(_ellipse_points(r["pos"], rx, ry), c, 2.0, true)
	# --- fissures de lave (volcan) ---
	for f in _fissures:
		var k2: float = clampf(float(f["age"]) / float(f["duree"]), 0.0, 1.0)
		var pts: PackedVector2Array = f["points"]
		var a: float = float(f["alpha"]) * (1.0 - k2)
		draw_polyline(pts, Color(1.0, 0.46, 0.17, a * 0.35), 6.0, true)
		draw_polyline(pts, Color(1.0, 0.46, 0.17, a), 2.6, true)
		draw_polyline(pts, Color(1.0, 0.84, 0.55, minf(1.0, a * 1.1)), 1.0, true)
	# --- orbite du Gardien ---
	if _orbite_active:
		var pal := _pal()
		var rx2 := 30.0 + 4.0 * _orbite_souffle
		var anneau: Color = pal["lueur"]
		anneau.a = 0.30 + 0.22 * _orbite_souffle
		draw_polyline(_ellipse_points(_orbite_centre, rx2, rx2 * 0.34), anneau, 2.0, true)
		for k3 in 4:
			var ang := _orbite_phase + float(k3) * PI * 0.5
			var p := _orbite_centre + Vector2(cos(ang) * 36.0, sin(ang) * 15.0 - 4.0)
			match theme:
				"foret":
					_dessiner_feuille(p, 3.0, [0.9, -0.45, 0.35, -1.0][k3], Color(pal["lueur"] if k3 % 2 == 0 else pal["clair"], 0.92))
				"desert":
					var col: Color = pal["second"] if k3 % 2 == 0 else pal["lueur"]
					col.a = 0.92
					draw_line(p - Vector2(3.4, 0.0), p + Vector2(3.4, 0.0), col, 1.4, true)
					draw_line(p - Vector2(0.0, 3.4), p + Vector2(0.0, 3.4), col, 1.4, true)
					draw_circle(p, 1.5, Color(1.0, 0.98, 0.92, 0.92))
				"volcan":
					var col2: Color = pal["braise"]
					col2.a = 0.92
					draw_circle(p, 3.4, Color(col2.r, col2.g, col2.b, 0.25))
					draw_circle(p, 1.9, col2)
					draw_circle(p, 1.0, Color(1.0, 0.89, 0.64, 0.92))
	# --- particules ---
	for p2 in _particules:
		var k4: float = clampf(float(p2["vie"]) / float(p2["duree"]), 0.0, 1.0)
		var pos: Vector2 = p2["pos"]
		var taille: float = p2["taille"]
		var c2: Color = p2["couleur"]
		var a2: float = float(p2["alpha"]) * k4
		match String(p2["type"]):
			"halo":
				draw_circle(pos, taille * 1.7, Color(c2.r, c2.g, c2.b, a2 * 0.30))
				draw_circle(pos, taille, Color(c2.r, c2.g, c2.b, a2 * 0.85))
			"feuille":
				c2.a = a2
				_dessiner_feuille(pos, taille, float(p2["angle"]), c2)
			"etincelle":
				var r2 := taille * (0.6 + 0.4 * k4)
				draw_line(pos - Vector2(r2, 0.0), pos + Vector2(r2, 0.0), Color(c2.r, c2.g, c2.b, a2), 1.4, true)
				draw_line(pos - Vector2(0.0, r2), pos + Vector2(0.0, r2), Color(c2.r, c2.g, c2.b, a2), 1.4, true)
				draw_circle(pos, r2 * 0.42, Color(1.0, 0.98, 0.92, a2))
			"braise":
				draw_circle(pos, taille * 2.2, Color(c2.r, c2.g, c2.b, a2 * 0.26))
				draw_circle(pos, taille, Color(c2.r, c2.g, c2.b, a2))
				draw_circle(pos, taille * 0.48, Color(1.0, 0.89, 0.64, a2))
			"luciole":
				draw_circle(pos, taille * 3.0, Color(c2.r, c2.g, c2.b, a2 * 0.22))
				draw_circle(pos, taille * 1.5, Color(c2.r, c2.g, c2.b, a2 * 0.45))
				draw_circle(pos, taille, Color(0.84, 1.0, 0.89, minf(1.0, a2 * 1.1)))
