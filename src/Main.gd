extends Node2D
## BOBO — chef d'orchestre : écrans (Titre, Sélection, Intro de monde, Jeu, Pause, Réglages, Résultats, Fin/Crédits),
## progression et musiques.
## Variables d'environnement (débogage / captures / autotests) :
##   BOBO_CAPTURE=chemin.png         capture l'écran puis quitte
##   BOBO_STAGE=1..15 (+ BOBO_SEED)  lance directement un stage officiel
##   BOBO_ARENE=1                    lance directement l'arène de boss (stage x-5, 1-5 par défaut ; avec BOBO_STAGE pour choisir le monde)
##   BOBO_ECRAN=titre|selection|intro|jeu|pause|reglages|reussi|echoue|credits|fin
##   BOBO_DIFFICULTE=facile|moyen|difficile|impossible   force la difficulté (captures / tests)
##   BOBO_TACTILE=1                  force les contrôles tactiles
##   BOBO_FENETRE=720x1280           taille de fenêtre au démarrage (ex. « 720x1280 » pour tester le portrait)
##   BOBO_MARCHE=droite|gauche|haut|bas (+ BOBO_DELAI) fait marcher Bobo avant une capture
##   BOBO_LANGUE=fr|en               force la langue
##   BOBO_PERF=1                     mesure des FPS (stage 3-5) + 20 changements de stage (fuites) puis quitte
##   BOBO_AUTOTEST / _4 / _5 / _6    autotests fenêtre (J3 / J4 / J5 / J6)
##   BOBO_AUTOTEST7                  autotest parcours des écrans (J7)

const SaveScriptJ7 = preload("res://src/autoload/Save.gd")
const BASE_PAYSAGE := Vector2i(1280, 720)
const BASE_PORTRAIT := Vector2i(720, 1280)

var _ecran: Control = null
var _stage: Stage = null
var _pause: EcranPause = null
var _reglages: EcranReglages = null
var _resultat: EcranResultat = null
var _couche_overlays: CanvasLayer = null
var _voile: ColorRect = null
var _tween_voile: Tween = null
var _reglages_depuis_pause := false
var _index_courant := 0
var _debug: Label = null


func _ready() -> void:
	process_mode = Node.PROCESS_MODE_ALWAYS
	_preparer_fenetre()
	# Les overlays (pause, réglages, résultat) vivent au-dessus du HUD (CanvasLayer du stage, layer 1).
	_couche_overlays = CanvasLayer.new()
	_couche_overlays.name = "Overlays"
	_couche_overlays.layer = 20
	add_child(_couche_overlays)
	# Voile de transition (fondu au noir) au-dessus de tout.
	var couche_voile := CanvasLayer.new()
	couche_voile.name = "Transitions"
	couche_voile.layer = 30
	add_child(couche_voile)
	_voile = ColorRect.new()
	_voile.name = "Voile"
	_voile.color = Color(0.02, 0.03, 0.08, 1.0)
	_voile.mouse_filter = Control.MOUSE_FILTER_IGNORE
	_voile.set_anchors_preset(Control.PRESET_FULL_RECT)
	couche_voile.add_child(_voile)
	_voile.size = get_viewport_rect().size
	get_viewport().size_changed.connect(func(): _voile.size = get_viewport_rect().size)
	# Débogage / captures : forcer la difficulté (facile | moyen | difficile | impossible)
	var diff_env := OS.get_environment("BOBO_DIFFICULTE").to_lower()
	if diff_env in Game.DIFFICULTES:
		Game.difficulte = diff_env
	if OS.get_environment("BOBO_PERF") != "":
		_lancer_perf()
		return
	if OS.get_environment("BOBO_AUTOTEST7") != "":
		_autotest_j7()
		_capture_auto()
		return
	if _autotest_demande():
		_lancer_autotest()
		_capture_auto()
		return
	var ecran_env := OS.get_environment("BOBO_ECRAN")
	var stage_env := OS.get_environment("BOBO_STAGE")
	var graine := 0
	if OS.get_environment("BOBO_SEED") != "":
		graine = int(OS.get_environment("BOBO_SEED"))
	var arene_env := OS.get_environment("BOBO_ARENE") != ""
	if stage_env != "":
		_demarrer_stage(clampi(int(stage_env) - 1, 0, Worlds.nombre_stages() - 1), graine)
	elif arene_env:
		_demarrer_stage(4, graine)  # 1-5 : boss de fin du monde 1 (ou BOBO_STAGE pour un autre monde)
	elif ecran_env != "":
		_debug_ecran(ecran_env)
	else:
		aller_titre()
	_capture_auto()
	if _stage != null and arene_env and OS.get_environment("BOBO_CAPTURE") == "":
		_sauter_arene_boss()


func _autotest_demande() -> bool:
	for cle in ["BOBO_AUTOTEST", "BOBO_AUTOTEST4", "BOBO_AUTOTEST5", "BOBO_AUTOTEST6", "BOBO_AUTOTEST8"]:
		if OS.get_environment(cle) != "":
			return true
	return false


# ---------------------------------------------------------------------------
#  Fenêtre : taille de test + orientation (paysage 1280×720 / portrait 720×1280)
# ---------------------------------------------------------------------------
func _preparer_fenetre() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var f := OS.get_environment("BOBO_FENETRE").to_lower()
	if f.find("x") > 0:
		var m := f.split("x")
		if m.size() == 2 and int(m[0]) > 0 and int(m[1]) > 0:
			get_window().size = Vector2i(int(m[0]), int(m[1]))
	get_window().size_changed.connect(_adapter_orientation)
	_adapter_orientation()


## Choisit la résolution de base (paysage 1280×720 ou portrait 720×1280) selon la forme de la fenêtre.
## Le mode d'étirement « canvas_items / expand » étend ensuite le côté le plus long (ex. 720×1560 sur un
## téléphone 20:9 en portrait) : les écrans se centrent sur la largeur et occupent la hauteur disponible.
func _adapter_orientation() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var w := get_window()
	if w == null:
		return
	var fen := w.size
	var portrait := fen.y > fen.x
	var cible := BASE_PORTRAIT if portrait else BASE_PAYSAGE
	if w.content_scale_size != cible:
		w.content_scale_size = cible


func est_portrait() -> bool:
	var r := get_viewport_rect().size
	return r.y > r.x


# ---------------------------------------------------------------------------
#  Transitions (fondu au noir à chaque changement d'écran / de stage)
# ---------------------------------------------------------------------------
func _lancer_fondu() -> void:
	if _voile == null:
		return
	if _tween_voile != null and _tween_voile.is_valid():
		_tween_voile.kill()
	_voile.size = get_viewport_rect().size
	_voile.color = Color(0.02, 0.03, 0.08, 1.0)
	_tween_voile = create_tween()
	_tween_voile.set_pause_mode(Tween.TWEEN_PAUSE_PROCESS)
	_tween_voile.tween_property(_voile, "color:a", 0.0, 0.28).set_trans(Tween.TRANS_SINE).set_ease(Tween.EASE_OUT)


# ---------------------------------------------------------------------------
#  Navigation entre écrans
# ---------------------------------------------------------------------------
func _liberer_ecran() -> void:
	if _ecran != null and is_instance_valid(_ecran):
		_ecran.queue_free()
	_ecran = null


func _liberer_stage() -> void:
	if _stage != null and is_instance_valid(_stage):
		_stage.queue_free()
	_stage = null
	if _pause != null and is_instance_valid(_pause):
		_pause.queue_free()
	_pause = null
	if _resultat != null and is_instance_valid(_resultat):
		_resultat.queue_free()
	_resultat = null
	get_tree().paused = false


## Curseur de la souris : masqué pendant le jeu (le menu s'ouvre avec Échap ou le bouton Pause),
## visible dans tous les écrans et menus (titre, sélection, pause, réglages, résultats, crédits).
func _curseur_visible(visible_: bool) -> void:
	if DisplayServer.get_name() == "headless":
		return
	Input.set_mouse_mode(Input.MOUSE_MODE_VISIBLE if visible_ else Input.MOUSE_MODE_HIDDEN)


func _montrer_ecran(ecran: Control) -> void:
	_liberer_ecran()
	ecran.process_mode = Node.PROCESS_MODE_ALWAYS
	_ecran = ecran
	add_child(ecran)
	_curseur_visible(true)
	_lancer_fondu()


func aller_titre() -> void:
	_liberer_stage()
	var e := EcranTitre.new()
	e.jouer.connect(aller_selection)
	e.reglages.connect(func(): ouvrir_reglages(false))
	e.credits.connect(func(): afficher_credits(false))
	e.quitter.connect(func(): get_tree().quit())
	_montrer_ecran(e)
	Audio.jouer_musique("musique_menu")


func aller_selection() -> void:
	_liberer_stage()
	var e := EcranSelection.new()
	e.stage_choisi.connect(_sur_stage_choisi)
	e.retour.connect(aller_titre)
	_montrer_ecran(e)
	Audio.jouer_musique("musique_menu")


func _sur_stage_choisi(index: int) -> void:
	var st: Dictionary = Worlds.get_stage(index)
	if int(st["numero"]) == 1:
		_afficher_intro(int(st["monde"]))
	else:
		_demarrer_stage(index, 0)


func _afficher_intro(monde_id: int) -> void:
	var e := EcranIntroMonde.new()
	e.monde_id = monde_id
	e.continuer.connect(func(): _demarrer_stage(monde_id * 5, 0))
	e.retour.connect(aller_selection)
	_montrer_ecran(e)


func _demarrer_stage(index: int, graine: int = 0) -> void:
	_liberer_ecran()
	_liberer_stage()
	_index_courant = index
	Game.index_stage_courant = index
	var st: Dictionary = Worlds.get_stage(index)
	_stage = Stage.new()
	_stage.name = "Stage"
	_stage.process_mode = Node.PROCESS_MODE_PAUSABLE
	_stage.config = Worlds.config_pour(index, graine)
	_stage.stage_reussi.connect(_sur_reussi)
	_stage.stage_echoue.connect(_sur_echoue)
	_stage.pause_demandee.connect(ouvrir_pause)
	add_child(_stage)
	Audio.jouer_musique(str(Worlds.monde(int(st["monde"]))["musique"]))
	_curseur_visible(false)  # curseur masqué pendant le jeu ; Échap (ou le bouton Pause) ouvre le menu
	_lancer_fondu()


## Masque les contrôles tactiles du stage (sinon ils interceptent les clics destinés à l'écran de résultat).
func _masquer_tactile_stage() -> void:
	if _stage != null and is_instance_valid(_stage) and _stage._tactile != null:
		_stage._tactile.visible = false


func _sur_reussi(temps: float, _coeurs: int) -> void:
	if _resultat != null and is_instance_valid(_resultat):
		return
	_masquer_tactile_stage()
	var vies_restantes: int = _stage.vies if _stage != null else 0
	var info: Dictionary = Game.enregistrer_victoire(_index_courant, temps, vies_restantes)
	var r := EcranResultat.new()
	r.reussi = true
	r.infos = info
	r.index = _index_courant
	r.dernier = Game.index_suivant(_index_courant) < 0
	r.vies_max = _stage.vies_max if _stage != null else Stage.VIES_MAX
	r.suivant.connect(_sur_resultat_suivant)
	r.rejouer.connect(func(): _demarrer_stage(_index_courant, 0))
	r.menu.connect(aller_selection)
	_resultat = r
	_couche_overlays.add_child(r)
	_curseur_visible(true)


func _sur_resultat_suivant() -> void:
	if Game.index_suivant(_index_courant) < 0:
		afficher_credits(true)
	else:
		_demarrer_stage(_index_courant + 1, 0)


func _sur_echoue() -> void:
	if _resultat != null and is_instance_valid(_resultat):
		return
	_masquer_tactile_stage()
	var r := EcranResultat.new()
	r.reussi = false
	r.index = _index_courant
	r.vies_max = _stage.vies_max if _stage != null else Stage.VIES_MAX
	r.infos = {"id": str(Worlds.get_stage(_index_courant)["id"]), "temps_ms": 0, "record": false, "record_ms": 0, "vies": 0}
	r.reessayer.connect(func(): _demarrer_stage(_index_courant, 0))
	r.menu.connect(aller_selection)
	_resultat = r
	_couche_overlays.add_child(r)
	_curseur_visible(true)


# --- Pause -----------------------------------------------------------------
func ouvrir_pause() -> void:
	if _stage == null or not is_instance_valid(_stage) or _stage.etat != "jeu":
		return
	if _pause != null and is_instance_valid(_pause):
		return
	if _resultat != null and is_instance_valid(_resultat):
		return
	get_tree().paused = true
	var p := EcranPause.new()
	p.reprendre.connect(fermer_pause)
	p.recommencer.connect(func(): fermer_pause(); _demarrer_stage(_index_courant, 0))
	p.reglages.connect(func(): _reglages_depuis_pause = true; _pause.visible = false; ouvrir_reglages(true))
	p.menu.connect(func(): fermer_pause(); aller_selection())
	_pause = p
	_couche_overlays.add_child(p)
	_curseur_visible(true)  # le curseur revient pour cliquer dans le menu


func fermer_pause() -> void:
	if _pause != null and is_instance_valid(_pause):
		_pause.queue_free()
	_pause = null
	get_tree().paused = false
	# retour au jeu (pas d'écran de résultat par-dessus) → le curseur disparaît de nouveau
	var en_jeu: bool = _stage != null and is_instance_valid(_stage) and _stage.etat == "jeu" \
		and (_resultat == null or not is_instance_valid(_resultat))
	_curseur_visible(not en_jeu)


# --- Réglages --------------------------------------------------------------
func ouvrir_reglages(depuis_pause: bool) -> void:
	if _reglages != null and is_instance_valid(_reglages):
		return
	_reglages_depuis_pause = depuis_pause
	var r := EcranReglages.new()
	r.fermer.connect(fermer_reglages)
	r.tout_rafraichir.connect(_rafraichir_ecrans)
	_reglages = r
	_couche_overlays.add_child(r)
	_rafraichir_ecrans()


func fermer_reglages() -> void:
	if _reglages != null and is_instance_valid(_reglages):
		_reglages.queue_free()
	_reglages = null
	if _reglages_depuis_pause and _pause != null and is_instance_valid(_pause):
		_pause.visible = true
	_reglages_depuis_pause = false
	_rafraichir_ecrans()


func _rafraichir_ecrans() -> void:
	if _ecran != null and is_instance_valid(_ecran) and _ecran.has_method("_rafraichir_textes"):
		_ecran._rafraichir_textes()
	if _pause != null and is_instance_valid(_pause):
		_pause._rafraichir_textes()
	if _resultat != null and is_instance_valid(_resultat):
		_resultat._rafraichir_textes()
	if _reglages != null and is_instance_valid(_reglages):
		_reglages._rafraichir_textes()


# --- Fin / crédits ---------------------------------------------------------
func afficher_credits(final: bool) -> void:
	_liberer_stage()
	var c := EcranCredits.new()
	c.final = final
	c.fermer.connect(aller_titre)
	_montrer_ecran(c)
	if final:
		Audio.jouer_musique("musique_menu")


# ---------------------------------------------------------------------------
#  Débogage / captures / autotests
# ---------------------------------------------------------------------------
func _debug_ecran(nom: String) -> void:
	await get_tree().process_frame
	# Les captures de débogage travaillent sur une sauvegarde jetable (ne touchent pas user://save.json).
	Save.chemin_fichier = "user://save_debug.json"
	Save.donnees = Progression.donnees_par_defaut()
	match nom:
		"titre":
			aller_titre()
		"selection":
			Save.donnees["stages_termines"] = ["1-1", "1-2", "1-3"]
			Save.donnees["records"] = {"1-1": 18234, "1-2": 24110, "1-3": 31502}
			aller_selection()
		"intro":
			_afficher_intro(1)
		"jeu":
			_demarrer_stage(4, 8)
		"pause":
			_demarrer_stage(4, 8)
			await get_tree().create_timer(0.6).timeout
			ouvrir_pause()
		"reglages":
			aller_titre()
			await get_tree().process_frame
			ouvrir_reglages(false)
		"reussi":
			Save.donnees["stages_termines"] = ["1-1", "1-2", "1-3", "1-4"]
			Save.donnees["records"] = {"1-1": 18234, "1-2": 24110, "1-3": 31502, "1-4": 40120}
			_demarrer_stage(4, 8)
			await get_tree().create_timer(0.6).timeout
			_sur_reussi(86.4, 4)
		"echoue":
			_demarrer_stage(4, 8)
			await get_tree().create_timer(0.6).timeout
			_sur_echoue()
		"credits":
			afficher_credits(false)
		"fin":
			Save.donnees["stages_termines"] = ["1-1", "1-2", "1-3", "1-4", "1-5", "2-1", "2-2",
				"2-3", "2-4", "2-5", "3-1", "3-2", "3-3", "3-4", "3-5"]
			afficher_credits(true)


## Lancement direct dans l'arène de boss (BOBO_ARENE=1) : saute la phase 1 du stage x-5.
func _sauter_arene_boss() -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	if _stage != null and is_instance_valid(_stage):
		_stage._demarrer_arene()
		print("Arene de boss : lancement direct (stage %s)" % str(Worlds.get_stage(_index_courant).get("id", "?")))


func _capture_auto() -> void:
	var chemin := OS.get_environment("BOBO_CAPTURE")
	if chemin == "":
		return
	for i in 8:
		await get_tree().process_frame
	# Débogage / captures : arène de boss (+ arme, vies, cœur de soin) avant la capture
	if _stage != null and OS.get_environment("BOBO_ARENE") != "":
		_stage._demarrer_arene()
		if OS.get_environment("BOBO_VIE") != "":
			_stage.vies = clampi(int(OS.get_environment("BOBO_VIE")), 1, _stage.vies_max)
		if OS.get_environment("BOBO_POUVOIR") != "":
			_stage._obtenir_arme(OS.get_environment("BOBO_POUVOIR"), _stage._bobo.position)
		if OS.get_environment("BOBO_SOIN") != "":
			_stage._spawn_coeur_soin()
		if OS.get_environment("BOBO_BOSS_PV") != "" and _stage._boss != null:
			_stage._boss.pv = clampf(float(OS.get_environment("BOBO_BOSS_PV")), 1.0, _stage._boss.pv_max)
			_stage._boss_pv = _stage._boss.pv
		await get_tree().create_timer(0.95).timeout
		# Débogage : BOBO_BOSS_HIT=1 frappe le boss une fois (effet « touché » + invocation + cœur d'arme) avant la capture
		if OS.get_environment("BOBO_BOSS_HIT") != "" and _stage._boss != null and is_instance_valid(_stage._boss):
			_stage._frapper_boss(1, "flash")
			await get_tree().create_timer(0.12).timeout
		# Débogage : BOBO_BOSS_TIR=1 fait tirer le boss juste avant la capture (arme du monde)
		if OS.get_environment("BOBO_BOSS_TIR") != "" and _stage._boss != null and is_instance_valid(_stage._boss):
			_stage._boss.invulnerable = 0.0
			_stage._boss.etourdi = 0.0
			_stage._boss.gele = 0.0
			_stage._boss._tir_temps = 0.05
	elif _stage != null and OS.get_environment("BOBO_POUVOIR") != "":
		_stage._obtenir_arme(OS.get_environment("BOBO_POUVOIR"), _stage._bobo.position)
	# Débogage : BOBO_MARCHE=droite|gauche|haut|bas fait marcher Bobo avant la capture
	# (BOBO_DELAI = durée en secondes, 0,6 par défaut) pour photographier la marche et ses effets.
	var marcher := OS.get_environment("BOBO_MARCHE")
	if marcher != "" and _stage != null and _stage._bobo != null:
		await _faire_marcher_bobo(marcher)
	else:
		await get_tree().create_timer(0.6).timeout
	await RenderingServer.frame_post_draw
	var img := get_viewport().get_texture().get_image()
	img.save_png(chemin)
	print("Capture enregistree : ", chemin)
	get_tree().quit()


## Débogage / captures : fait marcher Bobo « delai » secondes (change de direction s'il rencontre un mur).
func _faire_marcher_bobo(marcher: String) -> void:
	var b: Robot = _stage._bobo
	var d := Vector2i(1, 0)
	match marcher:
		"gauche": d = Vector2i(-1, 0)
		"haut": d = Vector2i(0, -1)
		"bas": d = Vector2i(0, 1)
	var delai := 0.6
	if OS.get_environment("BOBO_DELAI") != "":
		delai = maxf(0.05, float(OS.get_environment("BOBO_DELAI")))
	var essais := [d, Vector2i(d.y, -d.x), -d, Vector2i(-d.y, d.x)]
	var t := 0.0
	var k := 0
	while t < delai:
		await get_tree().process_frame
		t += get_process_delta_time()
		if not b.en_mouvement:
			for j in essais.size():
				b.demander_direction(essais[(k + j) % essais.size()])
				if b.en_mouvement:
					k = (k + j) % essais.size()
					break


# ---------------------------------------------------------------------------
#  Test de performance (BOBO_PERF=1) : FPS sur le stage le plus lourd + fuites
# ---------------------------------------------------------------------------
func _lancer_perf() -> void:
	Save.chemin_fichier = "user://save_perf.json"
	Save.donnees = Progression.donnees_par_defaut()
	await get_tree().process_frame
	await get_tree().process_frame

	# 1) FPS sur le stage le plus lourd : 3-5 (45×33, 6 cœurs, ennemis + renforts + tous les obstacles)
	_demarrer_stage(14, 1234)
	await get_tree().create_timer(1.2).timeout
	var frames := 0
	var dt_max := 0.0
	var t0 := Time.get_ticks_usec()
	var duree_us := 6_000_000
	while Time.get_ticks_usec() - t0 < duree_us:
		await get_tree().process_frame
		frames += 1
		dt_max = maxf(dt_max, get_process_delta_time())
	var total := float(Time.get_ticks_usec() - t0) / 1_000_000.0
	var fps := float(frames) / total
	print("PERF stage 3-5 : %.1f FPS moyen · %.1f ms/frame · %d frames en %.2f s · pire frame %.1f ms" % [
		fps, 1000.0 / maxf(fps, 0.001), frames, total, dt_max * 1000.0])
	print("PERF stage 3-5 : ennemis=%d coeurs=%d taille=%s" % [_stage._ennemis.size(), _stage.coeurs_total, str(_stage.grille.largeur) + "x" + str(_stage.grille.hauteur)])

	# 2) 20 changements de stage (les 15 stages + 5 rejoués) : nœuds, orphelins, mémoire
	var n0: int = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	var o0: int = int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	var m0: int = int(Performance.get_monitor(Performance.MEMORY_STATIC))
	for i in 20:
		_demarrer_stage(i % 15, 100 + i)
		await get_tree().process_frame
		await get_tree().process_frame
		await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	var n1: int = int(Performance.get_monitor(Performance.OBJECT_NODE_COUNT))
	var o1: int = int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	var m1: int = int(Performance.get_monitor(Performance.MEMORY_STATIC))
	print("PERF 20 changements de stage : noeuds %d -> %d · orphelins %d -> %d · memoire statique %.1f -> %.1f Mo (delta %.2f Mo)" % [
		n0, n1, o0, o1, m0 / 1048576.0, m1 / 1048576.0, (m1 - m0) / 1048576.0])
	# Encore 20 changements pour voir si la mémoire dérive linéairement
	for i in 20:
		_demarrer_stage(i % 15, 200 + i)
		await get_tree().process_frame
		await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	var m2: int = int(Performance.get_monitor(Performance.MEMORY_STATIC))
	var o2: int = int(Performance.get_monitor(Performance.OBJECT_ORPHAN_NODE_COUNT))
	print("PERF apres 40 changements de stage : orphelins %d · memoire statique %.1f Mo (delta %.2f Mo depuis 20)" % [
		o2, m2 / 1048576.0, (m2 - m1) / 1048576.0])
	DirAccess.remove_absolute("user://save_perf.json")
	get_tree().quit(0)


# ===========================================================================
#  AUTOTESTS (fenêtre Godot) — J3, J4, J5, J6
# ===========================================================================
func _lancer_autotest() -> void:
	Game.difficulte = "moyen"
	_stage = Stage.new()
	_stage.name = "Stage"
	_stage.process_mode = Node.PROCESS_MODE_PAUSABLE
	_stage.config = _config_depuis_env()
	add_child(_stage)
	_ajouter_aide()
	if OS.get_environment("BOBO_AUTOTEST8") != "":
		_autotest_j8()
	elif OS.get_environment("BOBO_AUTOTEST6") != "":
		_autotest_j6()
	elif OS.get_environment("BOBO_AUTOTEST5") != "":
		_autotest_j5()
	elif OS.get_environment("BOBO_AUTOTEST4") != "":
		_autotest_j4()
	else:
		_autotest()


func _config_depuis_env() -> Dictionary:
	var cfg := {"taille": Vector2i(21, 15), "coeurs": 3, "boucles": 0.04, "seed": 0,
		"ennemis": {"patrouilleur": 2, "chasseur": 1, "gardien": 1},
		"renforts": ["patrouilleur", "chasseur"],
		"obstacles": {"pointes": 2, "lasers": 1, "blocs": 1, "portes": 1},
		"coef_vitesse": 1.0}
	var graine := OS.get_environment("BOBO_SEED")
	if graine != "":
		cfg["seed"] = int(graine)
	var taille := OS.get_environment("BOBO_TAILLE")
	if taille.find("x") > 0:
		var morceaux := taille.split("x")
		cfg["taille"] = Vector2i(int(morceaux[0]), int(morceaux[1]))
	if OS.get_environment("BOBO_AUTOTEST8") != "":
		# J8 : stage court avec boss de fin de monde (arène) et armes activées
		cfg = {"taille": Vector2i(21, 15), "coeurs": 1, "boucles": 0.0, "seed": 5, "monde": 0,
			"boss": true, "armes": true, "ennemis": {}, "renforts": [],
			"obstacles": {"pointes": 0, "lasers": 0, "blocs": 0, "portes": 0}, "coef_vitesse": 1.0}
		return cfg
	if OS.get_environment("BOBO_AUTOTEST") != "" or OS.get_environment("BOBO_AUTOTEST4") != "" \
			or OS.get_environment("BOBO_AUTOTEST5") != "" or OS.get_environment("BOBO_AUTOTEST6") != "":
		# autotests J3–J6 : pas de cœur d'arme aléatoire (déterminisme des tests)
		cfg["armes"] = false
	if OS.get_environment("BOBO_AUTOTEST") != "" or OS.get_environment("BOBO_AUTOTEST4") != "" \
			or OS.get_environment("BOBO_AUTOTEST5") != "":
		cfg["ennemis"] = {}
		cfg["renforts"] = []
		cfg["obstacles"] = {"pointes": 0, "lasers": 0, "blocs": 0, "portes": 0}
	if OS.get_environment("BOBO_AUTOTEST5") != "":
		cfg["taille"] = Vector2i(15, 11)
		if graine == "":
			cfg["seed"] = 8
		cfg["ennemis"] = {"patrouilleur": 1, "chasseur": 1, "gardien": 1}
		cfg["renforts"] = ["patrouilleur"]
	if OS.get_environment("BOBO_AUTOTEST6") != "":
		cfg["taille"] = Vector2i(25, 17)
		if graine == "":
			cfg["seed"] = 8
		cfg["coeurs"] = 3
		cfg["ennemis"] = {}
		cfg["renforts"] = []
		cfg["obstacles"] = {"pointes": 3, "lasers": 3, "blocs": 2, "portes": 2}
	return cfg


func _ajouter_aide() -> void:
	var couche := CanvasLayer.new()
	couche.name = "AideDebug"
	add_child(couche)
	_debug = Label.new()
	_debug.position = Vector2(24, 104)
	_debug.text = "AUTOTEST"
	_debug.add_theme_color_override("font_color", Color(0.62, 0.72, 0.9))
	_debug.add_theme_font_size_override("font_size", 14)
	couche.add_child(_debug)


# --- Autotest J3 : déplacement (tap-to-move A* + clavier) -------------------
func _autotest() -> void:
	await get_tree().process_frame
	var bobo: Robot = _stage._bobo
	var ok1 := false
	var longueur := 0
	var duree := 0.0
	if bobo != null:
		var chemin: Array[Vector2i] = Pathfinder.astar(_stage.grille, bobo.cellule, _stage.sortie)
		longueur = chemin.size() - 1
		bobo.suivre_chemin(chemin)
		while bobo.cellule != _stage.sortie and duree < 90.0:
			await get_tree().process_frame
			duree += get_process_delta_time()
		ok1 = bobo.cellule == _stage.sortie and longueur > 0
	print("AUTOTEST 1 tap-to-move : %s (%d pas, %.2f s)" % ["OK" if ok1 else "ECHEC", longueur, duree])

	var ok2 := false
	if bobo != null:
		var voisins: Array[Vector2i] = _stage.grille.voisins_ouverts(bobo.cellule)
		if not voisins.is_empty():
			var d: Vector2i = voisins[0] - bobo.cellule
			var action := "move_right" if d.x > 0 else ("move_left" if d.x < 0 else ("move_down" if d.y > 0 else "move_up"))
			var avant := bobo.cellule
			Input.action_press(action)
			var t := 0.0
			while bobo.cellule == avant and t < 1.0:
				await get_tree().process_frame
				t += get_process_delta_time()
			Input.action_release(action)
			while bobo.en_mouvement:
				await get_tree().process_frame
			ok2 = bobo.cellule != avant and _stage.grille.est_ouvert(bobo.cellule)
	print("AUTOTEST 2 clavier : %s (case %s)" % ["OK" if ok2 else "ECHEC", str(bobo.cellule) if bobo != null else "?"])
	print("AUTOTEST RESULTAT : %s" % ("OK" if ok1 and ok2 else "ECHEC"))
	get_tree().quit(0 if ok1 and ok2 else 1)


# --- Autotest J4 : flash (recharge), cœurs, portail, sortie, vies/échec
func _autotest_j4() -> void:
	await get_tree().process_frame
	var stage: Stage = _stage
	var bobo: Robot = stage._bobo
	var ok := true

	stage._declencher_flash()
	var fl1: bool = stage.flash_dispo == 0.0
	await get_tree().create_timer(Stage.FLASH_RECHARGE + 0.4).timeout
	var fl2: bool = stage.flash_dispo >= 1.0
	print("AUTOTEST J4 flash : %s" % ("OK" if fl1 and fl2 else "ECHEC"))
	ok = ok and fl1 and fl2

	var garde := 0
	while not stage.coeurs.is_empty() and garde < 8:
		garde += 1
		var cible: Vector2i = stage.coeurs[0]
		var chemin: Array[Vector2i] = Pathfinder.astar(stage.grille, bobo.cellule, cible)
		bobo.suivre_chemin(chemin)
		var t := 0.0
		while (bobo.cellule != cible or bobo.en_mouvement) and t < 40.0:
			await get_tree().process_frame
			t += get_process_delta_time()
		await get_tree().process_frame
	var collectes: int = stage.coeurs_total - stage.coeurs_restants
	var portail_ouvert: bool = stage._portail.ouvert and stage.coeurs_restants == 0
	print("AUTOTEST J4 coeurs : %s (%d/%d, portail ouvert=%s)" % ["OK" if portail_ouvert and collectes == stage.coeurs_total else "ECHEC",
			collectes, stage.coeurs_total, str(portail_ouvert)])
	ok = ok and portail_ouvert and collectes == stage.coeurs_total

	var chemin2: Array[Vector2i] = Pathfinder.astar(stage.grille, bobo.cellule, stage.sortie)
	bobo.suivre_chemin(chemin2)
	var t2 := 0.0
	while stage.etat == "jeu" and t2 < 60.0:
		await get_tree().process_frame
		t2 += get_process_delta_time()
	var reussi: bool = stage.etat == "reussi"
	print("AUTOTEST J4 sortie : %s (etat=%s, temps=%.2f s)" % ["OK" if reussi else "ECHEC", stage.etat, stage.temps])
	ok = ok and reussi

	stage.regenerer(77)
	await get_tree().process_frame
	for i in 3:
		stage.invulnerable = 0.0
		stage.blesser(Vector2i.ZERO)
		await get_tree().process_frame
	var echoue: bool = stage.vies == 0 and stage.etat == "echoue"
	print("AUTOTEST J4 vies/echec : %s (vies=%d, etat=%s)" % ["OK" if echoue else "ECHEC", stage.vies, stage.etat])
	ok = ok and echoue

	print("AUTOTEST J4 RESULTAT : %s" % ("OK" if ok else "ECHEC"))
	get_tree().quit(0 if ok else 1)


# --- Autotest J5 : Patrouilleur, Chasseur, Gardien, Flash, escalade, contact
func _autotest_j5() -> void:
	await get_tree().process_frame
	await get_tree().create_timer(0.3).timeout
	var stage: Stage = _stage
	var bobo: Robot = stage._bobo
	var ok := true

	var pat: Sentinel = null
	var chas: Chasseur = null
	var gard: Gardien = null
	for e in stage._ennemis:
		if e is Patrouilleur and pat == null:
			pat = e
		elif e is Chasseur and chas == null:
			chas = e
		elif e is Gardien and gard == null:
			gard = e

	var g_ok: bool = gard != null and stage.grille.est_ouvert(gard.coeur_cellule) \
			and Pathfinder.distance_manhattan(gard.cellule, gard.coeur_cellule) <= 4
	print("AUTOTEST J5 gardien (presence + garde) : %s" % ("OK" if g_ok else "ECHEC"))
	ok = ok and g_ok

	var p_ok := pat != null
	if pat != null:
		var avant: Vector2i = pat.cellule
		var t := 0.0
		while pat.cellule == avant and t < 3.0:
			await get_tree().process_frame
			t += get_process_delta_time()
		p_ok = pat.cellule != avant and stage.grille.est_ouvert(pat.cellule)
	print("AUTOTEST J5 patrouilleur : %s" % ("OK" if p_ok else "ECHEC"))
	ok = ok and p_ok

	stage.invulnerable = 500.0
	var c_ok := chas != null
	if chas != null:
		var cible: Vector2i = _case_proche_couloir(stage, chas.cellule, 2, 3)
		_teleporter_bobo(bobo, cible)
		var t := 0.0
		while chas.etat != "poursuite" and t < 3.0:
			await get_tree().process_frame
			t += get_process_delta_time()
		var detecte: bool = chas.etat == "poursuite"
		var loin: Vector2i = _case_eloignee_de(stage, chas.cellule, 7)
		_teleporter_bobo(bobo, loin)
		var t2 := 0.0
		while chas.etat == "poursuite" and t2 < 7.0:
			await get_tree().process_frame
			t2 += get_process_delta_time()
		var abandon: bool = chas.etat == "patrouille"
		c_ok = detecte and abandon
		print("AUTOTEST J5 chasseur : %s (detecte=%s, abandon=%s en %.1f s)" % ["OK" if c_ok else "ECHEC", str(detecte), str(abandon), t2])
	ok = ok and c_ok

	# Chasseur : poursuit un bon moment (POURSUITE_MAX) puis lâche prise et se repose (REPOS) —
	# « il suit mais pas toujours ». Pendant le repos, aucune détection même au contact.
	var r_ok := false
	if chas != null:
		stage.invulnerable = 500.0
		chas._repos = 0.0
		var cible2: Vector2i = _case_proche_couloir(stage, chas.cellule, 2, 3)
		_teleporter_bobo(bobo, cible2)
		var t3 := 0.0
		while chas.etat != "poursuite" and t3 < 3.0:
			await get_tree().process_frame
			t3 += get_process_delta_time()
		var poursuit: bool = chas.etat == "poursuite"
		chas._temps_poursuite = Chasseur.POURSUITE_MAX - 0.3
		var t4 := 0.0
		while chas.etat == "poursuite" and t4 < 2.0:
			await get_tree().process_frame
			t4 += get_process_delta_time()
		var lache: bool = chas.etat == "patrouille" and chas.est_en_repos()
		_teleporter_bobo(bobo, chas.cellule)
		await get_tree().process_frame
		await get_tree().process_frame
		var aveugle: bool = (not chas.detecte_bobo()) and chas.etat == "patrouille"
		chas._repos = 0.0
		r_ok = poursuit and lache and aveugle
		print("AUTOTEST J5 chasseur (poursuite max %.0f s puis repos %.0f s, aveugle au repos) : %s (poursuit=%s lache=%s aveugle=%s)" % [
			Chasseur.POURSUITE_MAX, Chasseur.REPOS, "OK" if r_ok else "ECHEC", str(poursuit), str(lache), str(aveugle)])
	ok = ok and r_ok

	var f_ok := false
	if pat != null:
		var couloir: Array[Vector2i] = _couloir_droit(stage, bobo.cellule, 3)
		if couloir.size() < 3:
			# la position actuelle de Bobo n'a pas de couloir droit de 3 cases : on en cherche une
			for cel in stage.grille.cellules_ouvertes():
				if _couloir_droit(stage, cel, 3).size() >= 3:
					_teleporter_bobo(bobo, cel)
					couloir = _couloir_droit(stage, cel, 3)
					break
		if couloir.size() >= 3:
			pat.etourdi = 0.0
			pat.en_mouvement = false
			pat.precedente = Vector2i(-1, -1)
			pat.cellule = couloir[1]
			pat.position = Sentinel.centre_px(couloir[1])
			stage.flash_dispo = 1.0
			stage._declencher_flash()
			await get_tree().process_frame
			await get_tree().process_frame
			f_ok = pat.etourdi > 0.0 and pat.cellule == couloir[2]
		print("AUTOTEST J5 flash : %s (etourdi=%.1f s, cellule=%s)" % ["OK" if f_ok else "ECHEC", pat.etourdi, str(pat.cellule)])
	ok = ok and f_ok

	var e_ok := false
	if not stage.coeurs.is_empty():
		var n_avant: int = stage._ennemis.size()
		var v_avant: float = stage.vitesse_ennemis
		var cible_coeur: Vector2i = stage.coeurs[0]
		_teleporter_bobo(bobo, cible_coeur)
		await get_tree().process_frame
		await get_tree().process_frame
		var n_apres: int = stage._ennemis.size()
		if n_apres == n_avant + 1 and stage.vitesse_ennemis > v_avant:
			var renfort: Sentinel = stage._ennemis[n_apres - 1]
			var dist_bobo: Dictionary = Pathfinder.bfs_distances(stage.grille, bobo.cellule)
			e_ok = dist_bobo.get(renfort.cellule, 0) >= 5
		print("AUTOTEST J5 escalade : %s (ennemis %d -> %d, vitesse x%.2f)" % ["OK" if e_ok else "ECHEC", n_avant, n_apres, stage.vitesse_ennemis])
	ok = ok and e_ok

	stage.regenerer(77)
	await get_tree().process_frame
	await get_tree().process_frame
	bobo = stage._bobo
	stage.invulnerable = 0.0
	var proie: Sentinel = stage._ennemis[0]
	bobo.arreter()
	bobo.en_mouvement = false
	bobo.cellule = proie.cellule
	bobo.position = proie.position
	var vies_avant: int = stage.vies
	var t3 := 0.0
	while stage.vies == vies_avant and t3 < 1.0:
		await get_tree().process_frame
		t3 += get_process_delta_time()
	var contact_ok: bool = stage.vies == vies_avant - 1
	print("AUTOTEST J5 contact : %s (vies %d -> %d)" % ["OK" if contact_ok else "ECHEC", vies_avant, stage.vies])
	ok = ok and contact_ok

	print("AUTOTEST J5 RESULTAT : %s" % ("OK" if ok else "ECHEC"))
	get_tree().quit(0 if ok else 1)


# --- Autotest J6 : pointes, laser, bloc mobile, porte + levier ---------------
func _autotest_j6() -> void:
	await get_tree().process_frame
	await get_tree().process_frame
	var stage: Stage = _stage
	var ok := true
	var essais := 0
	while essais < 15 and (stage._pointes.is_empty() or stage._lasers.is_empty() or stage._blocs.is_empty() or stage._portes.is_empty()):
		essais += 1
		stage.regenerer(100 + essais)
		await get_tree().process_frame
		await get_tree().process_frame
	var bobo: Robot = stage._bobo
	stage.invulnerable = 400.0
	print("AUTOTEST J6 obstacles places : pointes=%d lasers=%d blocs=%d portes=%d leviers=%d" % [
		stage._pointes.size(), stage._lasers.size(), stage._blocs.size(), stage._portes.size(), stage._leviers.size()])

	var s_ok := false
	if not stage._pointes.is_empty():
		var sp: Spikes = stage._pointes[0]
		stage.invulnerable = 0.0
		var garde := 0
		while sp.etat != "sorti" and garde < 300:
			await get_tree().process_frame
			garde += 1
		_teleporter_bobo(bobo, sp.cellule)
		var v0: int = stage.vies
		await get_tree().process_frame
		await get_tree().process_frame
		s_ok = stage.vies == v0 - 1
		print("AUTOTEST J6 pointes : %s (etat=%s, vies %d -> %d)" % ["OK" if s_ok else "ECHEC", sp.etat, v0, stage.vies])
	ok = ok and s_ok

	var l_ok := false
	if not stage._lasers.is_empty():
		var la: Laser = stage._lasers[0]
		stage.invulnerable = 0.0
		var garde2 := 0
		while not la.allume and garde2 < 300:
			await get_tree().process_frame
			garde2 += 1
		_teleporter_bobo(bobo, la.cellule)
		var v0: int = stage.vies
		await get_tree().process_frame
		await get_tree().process_frame
		l_ok = stage.vies == v0 - 1
		print("AUTOTEST J6 laser : %s (allume=%s, vies %d -> %d)" % ["OK" if l_ok else "ECHEC", str(la.allume), v0, stage.vies])
	ok = ok and l_ok

	var b_ok := false
	if not stage._blocs.is_empty():
		var mb: MovingBlock = stage._blocs[0]
		var occ: Array[Vector2i] = mb.cases_occupees()
		var bloque_ok := true
		for c in occ:
			if not stage.est_bloquee(c):
				bloque_ok = false
		var chemin_ok := true
		var cellules: Array[Vector2i] = stage.grille.cellules_ouvertes()
		var dep: Vector2i = cellules[0]
		var arr: Vector2i = cellules[cellules.size() / 2]
		var ch: Array[Vector2i] = Pathfinder.astar(stage.grille, dep, arr, stage.cases_bloquees())
		for c in ch:
			if stage.cases_bloquees().has(c):
				chemin_ok = false
		b_ok = bloque_ok and chemin_ok
		print("AUTOTEST J6 bloc mobile : %s (cases bloquees=%s, A* evite=%s)" % ["OK" if b_ok else "ECHEC", str(bloque_ok), str(chemin_ok)])
	ok = ok and b_ok

	var p_ok := false
	if not stage._portes.is_empty() and not stage._leviers.is_empty():
		var porte: Door = stage._portes[0]
		var lev: Lever = stage._leviers[0]
		var fermee_bloquee: bool = not porte.ouverte and stage.est_bloquee(porte.cellule)
		stage.invulnerable = 400.0
		_teleporter_bobo(bobo, lev.cellule)
		await get_tree().process_frame
		await get_tree().process_frame
		var ouverte: bool = porte.ouverte and not stage.est_bloquee(porte.cellule) and lev.actif
		p_ok = fermee_bloquee and ouverte
		print("AUTOTEST J6 porte + levier : %s (fermee bloquante=%s, levier ouvre=%s)" % ["OK" if p_ok else "ECHEC", str(fermee_bloquee), str(ouverte)])
	ok = ok and p_ok

	print("AUTOTEST J6 RESULTAT : %s" % ("OK" if ok else "ECHEC"))
	get_tree().quit(0 if ok else 1)


# --- Autotest J7 : parcours complet des écrans (titre → sélection → intro → jeu →
#     pause → réglages → victoire → défaite → sélection → fin), langue, sauvegarde ---
func _etat_ok(b: bool) -> String:
	return "OK" if b else "ECHEC"


## Curseur attendu : masqué pendant le jeu, visible dans les menus (toujours vrai en headless).
func _curseur_attendu_ok(visible_: bool) -> bool:
	if DisplayServer.get_name() == "headless":
		return true
	var attendu := Input.MOUSE_MODE_VISIBLE if visible_ else Input.MOUSE_MODE_HIDDEN
	return Input.mouse_mode == attendu


func _autotest_j7() -> void:
	Game.difficulte = "moyen"
	await get_tree().process_frame
	Save.chemin_fichier = "user://test_autotest7.json"
	Save.donnees = Progression.donnees_par_defaut()
	Game.charger_reglages()
	var ok := true
	var r := false

	aller_titre()
	await get_tree().process_frame
	r = _ecran is EcranTitre and Audio.musique_en_cours() == "musique_menu"
	print("AUTOTEST J7 titre : %s" % _etat_ok(r)); ok = ok and r

	aller_selection()
	await get_tree().process_frame
	r = _ecran is EcranSelection and Game.stage_est_debloque(0) and not Game.stage_est_debloque(1) \
		and not Game.stage_est_debloque(5) and not Game.stage_est_debloque(10)
	print("AUTOTEST J7 selection (verrous initiaux) : %s" % _etat_ok(r)); ok = ok and r

	_sur_stage_choisi(0)
	await get_tree().process_frame
	r = _ecran is EcranIntroMonde and (_ecran as EcranIntroMonde).monde_id == 0
	print("AUTOTEST J7 intro monde 1 : %s" % _etat_ok(r)); ok = ok and r

	_demarrer_stage(0, 8)
	await get_tree().process_frame
	await get_tree().process_frame
	r = _stage != null and _stage.etat == "jeu" and int(_stage.config["seed"]) == 8 \
		and Audio.musique_en_cours() == "musique_monde1"
	print("AUTOTEST J7 lancement stage 1-1 : %s" % _etat_ok(r)); ok = ok and r

	r = _curseur_attendu_ok(false)
	print("AUTOTEST J7 curseur masque en jeu : %s" % _etat_ok(r)); ok = ok and r

	# touche du menu : A (= action « pause ») ; Échap ne déclenche plus « pause »
	var ev_a := InputEventKey.new()
	ev_a.keycode = KEY_A
	ev_a.pressed = true
	var ev_esc := InputEventKey.new()
	ev_esc.keycode = KEY_ESCAPE
	ev_esc.pressed = true
	r = InputMap.event_is_action(ev_a, "pause") and not InputMap.event_is_action(ev_esc, "pause")
	print("AUTOTEST J7 touche A = pause (Echap retire) : %s" % _etat_ok(r)); ok = ok and r

	# pause par clic sur la pastille ronde du HUD (haut droite).
	# En headless les clics injectés ne sont pas distribués par le serveur d'affichage : on vérifie alors
	# seulement la zone cliquable (_dans_bouton_pause) ; le clic complet est testé en fenêtré.
	var w_vp: float = get_viewport_rect().size.x
	var clic_ok := true
	if DisplayServer.get_name() != "headless":
		var clic := InputEventMouseButton.new()
		clic.button_index = MOUSE_BUTTON_LEFT
		clic.pressed = true
		clic.position = Vector2(w_vp - 56.0, 36.0)
		clic.global_position = clic.position
		Input.parse_input_event(clic)
		await get_tree().process_frame
		await get_tree().process_frame
		clic_ok = get_tree().paused and _pause != null and _pause.visible and _curseur_attendu_ok(true)
		var rel := InputEventMouseButton.new()
		rel.button_index = MOUSE_BUTTON_LEFT
		rel.pressed = false
		rel.position = clic.position
		rel.global_position = clic.position
		fermer_pause()
		await get_tree().process_frame
		Input.parse_input_event(rel)
		await get_tree().process_frame
	else:
		clic_ok = _stage._dans_bouton_pause(Vector2(w_vp - 56.0, 36.0)) \
			and _stage._dans_bouton_pause(Vector2(w_vp - 62.0, 48.0)) \
			and not _stage._dans_bouton_pause(Vector2(w_vp - 56.0, 86.0)) \
			and not _stage._dans_bouton_pause(Vector2(400.0, 300.0))

	# pause par la touche « pause » (Échap / P / Start)
	Input.action_press("pause")
	await get_tree().process_frame
	await get_tree().process_frame
	var touche_ok: bool = get_tree().paused and _pause != null and _pause.visible and _curseur_attendu_ok(true)
	Input.action_release("pause")
	fermer_pause()
	await get_tree().process_frame
	r = clic_ok and touche_ok and not get_tree().paused and _curseur_attendu_ok(false)
	print("AUTOTEST J7 pause par clic sur le bouton HUD + touche pause : %s" % _etat_ok(r)); ok = ok and r

	ouvrir_pause()
	await get_tree().process_frame
	r = get_tree().paused and _pause != null and _pause.visible and not _stage.can_process() and _pause.can_process() \
		and _curseur_attendu_ok(true)
	print("AUTOTEST J7 pause (jeu fige) : %s" % _etat_ok(r)); ok = ok and r

	_pause.reglages.emit()
	await get_tree().process_frame
	r = _reglages != null and not _pause.visible and get_tree().paused
	print("AUTOTEST J7 reglages depuis pause : %s" % _etat_ok(r)); ok = ok and r

	Game.definir_langue("en")
	await get_tree().process_frame
	var txt_en: bool = Loc.t("TITRE_JOUER") == "PLAY" and _reglages.visible
	_rafraichir_ecrans()
	Game.definir_langue("fr")
	await get_tree().process_frame
	r = txt_en and Loc.t("TITRE_JOUER") == "JOUER"
	print("AUTOTEST J7 langue FR / EN : %s" % _etat_ok(r)); ok = ok and r

	fermer_reglages()
	await get_tree().process_frame
	r = _reglages == null and _pause != null and _pause.visible and get_tree().paused
	print("AUTOTEST J7 retour reglages -> pause : %s" % _etat_ok(r)); ok = ok and r

	fermer_pause()
	await get_tree().process_frame
	r = _pause == null and not get_tree().paused and _stage.is_processing() and _curseur_attendu_ok(false)
	print("AUTOTEST J7 reprise du jeu (curseur masque) : %s" % _etat_ok(r)); ok = ok and r

	_sur_reussi(42.5, 3)
	await get_tree().process_frame
	r = _resultat != null and _resultat.reussi and _resultat.visible \
		and Save.est_termine("1-1") and Save.record_ms("1-1") == 42500 and Game.stage_est_debloque(1) \
		and bool(Game.dernier_resultat.get("record", false)) and _curseur_attendu_ok(true) \
		and (_stage._tactile == null or not _stage._tactile.visible)
	print("AUTOTEST J7 victoire 1-1 (record + deblocage 1-2 + curseur visible + tactile masque) : %s" % _etat_ok(r)); ok = ok and r

	# Clic sur le bouton SUIVANT de l'écran « Mission accomplie » (en fenêtré : vrai clic souris injecté ;
	# en headless les clics ne sont pas distribués → appel direct).
	if DisplayServer.get_name() != "headless":
		var centre_suivant: Vector2 = (_resultat._btn_principal as Control).get_global_rect().get_center()
		var appui := InputEventMouseButton.new()
		appui.button_index = MOUSE_BUTTON_LEFT
		appui.pressed = true
		appui.position = centre_suivant
		appui.global_position = centre_suivant
		Input.parse_input_event(appui)
		await get_tree().process_frame
		await get_tree().process_frame
		var lache := InputEventMouseButton.new()
		lache.button_index = MOUSE_BUTTON_LEFT
		lache.pressed = false
		lache.position = centre_suivant
		lache.global_position = centre_suivant
		Input.parse_input_event(lache)
		await get_tree().process_frame
		await get_tree().process_frame
		await get_tree().process_frame
	else:
		_sur_resultat_suivant()
		await get_tree().process_frame
		await get_tree().process_frame
	r = _stage != null and _index_courant == 1 and _resultat == null and _stage.etat == "jeu" \
		and Audio.musique_en_cours() == "musique_monde1" and _curseur_attendu_ok(false)
	print("AUTOTEST J7 enchainement vers 1-2 (clic sur SUIVANT) : %s" % _etat_ok(r)); ok = ok and r

	_sur_echoue()
	await get_tree().process_frame
	r = _resultat != null and not _resultat.reussi and _resultat.visible and _curseur_attendu_ok(true)
	print("AUTOTEST J7 ecran echec : %s" % _etat_ok(r)); ok = ok and r

	_resultat.reessayer.emit()
	await get_tree().process_frame
	await get_tree().process_frame
	r = _resultat == null and _stage != null and _index_courant == 1 and _stage.etat == "jeu"
	print("AUTOTEST J7 reessayer : %s" % _etat_ok(r)); ok = ok and r

	_sur_echoue()
	await get_tree().process_frame
	_resultat.menu.emit()
	await get_tree().process_frame
	await get_tree().process_frame
	r = _ecran is EcranSelection and _stage == null and _resultat == null
	print("AUTOTEST J7 retour selection : %s" % _etat_ok(r)); ok = ok and r

	# 3 stages du monde 1 terminés → 2-1 doit s'ouvrir, pas 2-2
	Save.enregistrer_resultat("1-2", 30.0)
	Save.enregistrer_resultat("1-4", 30.0)
	r = Game.stage_est_debloque(5) and not Game.stage_est_debloque(6) and not Game.stage_est_debloque(10)
	print("AUTOTEST J7 3/5 ouvre le monde 2 (2-1 oui, 2-2 non) : %s" % _etat_ok(r)); ok = ok and r

	_sur_stage_choisi(5)
	await get_tree().process_frame
	r = _ecran is EcranIntroMonde and (_ecran as EcranIntroMonde).monde_id == 1
	print("AUTOTEST J7 intro monde 2 : %s" % _etat_ok(r)); ok = ok and r
	(_ecran as EcranIntroMonde).continuer.emit()
	await get_tree().process_frame
	await get_tree().process_frame
	r = _stage != null and _index_courant == 5 and Audio.musique_en_cours() == "musique_monde2"
	print("AUTOTEST J7 monde 2 (musique + stage 2-1) : %s" % _etat_ok(r)); ok = ok and r

	_demarrer_stage(14, 0)
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	_sur_reussi(120.0, 2)
	await get_tree().process_frame
	r = _resultat != null and _resultat.dernier and _index_courant == 14
	print("AUTOTEST J7 dernier stage 3-5 (bouton TERMINER) : %s" % _etat_ok(r)); ok = ok and r

	_sur_resultat_suivant()
	await get_tree().process_frame
	await get_tree().process_frame
	r = _ecran is EcranCredits and (_ecran as EcranCredits).final and _stage == null
	print("AUTOTEST J7 fin / credits : %s" % _etat_ok(r)); ok = ok and r

	(_ecran as EcranCredits).fermer.emit()
	await get_tree().process_frame
	r = _ecran is EcranTitre
	print("AUTOTEST J7 retour titre depuis credits : %s" % _etat_ok(r)); ok = ok and r

	# sauvegarde relue depuis le disque
	var save_relu = SaveScriptJ7.new()
	save_relu.chemin_fichier = "user://test_autotest7.json"
	save_relu.charger()
	r = save_relu.est_termine("3-5") and save_relu.record_ms("1-1") == 42500 and save_relu.nb_termines() == 4
	save_relu.free()
	print("AUTOTEST J7 sauvegarde sur disque : %s" % _etat_ok(r)); ok = ok and r

	# Écran de résultat après une vraie victoire (_reussir) : la touche Entrée doit enchaîner vers le stage suivant
	# (l'ancien Stage consommait Entrée pour régénérer le labyrinthe, l'écran de résultat ne la recevait jamais).
	_demarrer_stage(0, 8)
	await get_tree().process_frame
	await get_tree().process_frame
	_stage._reussir()
	await get_tree().process_frame
	var reussi_reel: bool = _resultat != null and _resultat.reussi and _stage.etat == "reussi"
	var appui_entree := InputEventKey.new()
	appui_entree.keycode = KEY_ENTER
	appui_entree.physical_keycode = KEY_ENTER
	appui_entree.pressed = true
	Input.parse_input_event(appui_entree)
	await get_tree().process_frame
	var lache_entree := InputEventKey.new()
	lache_entree.keycode = KEY_ENTER
	lache_entree.physical_keycode = KEY_ENTER
	lache_entree.pressed = false
	Input.parse_input_event(lache_entree)
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	r = reussi_reel and _index_courant == 1 and _resultat == null and _stage != null and _stage.etat == "jeu"
	print("AUTOTEST J7 resultat reel + touche Entree -> stage suivant : %s" % _etat_ok(r)); ok = ok and r

	DirAccess.remove_absolute("user://test_autotest7.json")
	DirAccess.remove_absolute("user://test_autotest7.json.tmp")
	print("AUTOTEST J7 RESULTAT : %s" % _etat_ok(ok))
	get_tree().quit(0 if ok else 1)


# --- Aides des autotests ----------------------------------------------------
func _teleporter_bobo(bobo: Robot, c: Vector2i) -> void:
	bobo.arreter()
	bobo.en_mouvement = false
	bobo.cellule = c
	bobo.position = Robot.centre_px(c)


func _couloir_droit(stage: Stage, depart: Vector2i, longueur: int) -> Array[Vector2i]:
	for d in [Vector2i(1, 0), Vector2i(-1, 0), Vector2i(0, 1), Vector2i(0, -1)]:
		var cells: Array[Vector2i] = []
		var okk := true
		for k in range(1, longueur + 1):
			var c: Vector2i = depart + d * k
			if not stage.grille.est_ouvert(c):
				okk = false
				break
			cells.append(c)
		if okk:
			return cells
	return []


func _case_proche_couloir(stage: Stage, source: Vector2i, dmin: int, dmax: int) -> Vector2i:
	var dist: Dictionary = Pathfinder.bfs_distances(stage.grille, source)
	var cands: Array[Vector2i] = []
	for c in dist.keys():
		if dist[c] >= dmin and dist[c] <= dmax:
			var man: int = Pathfinder.distance_manhattan(c, source)
			if man <= 2 or Chasseur.ligne_de_vue(stage.grille, c, source):
				cands.append(c)
	if cands.is_empty():
		for c in dist.keys():
			if dist[c] >= dmin and dist[c] <= dmax:
				cands.append(c)
	return cands[0] if not cands.is_empty() else source


func _case_eloignee_de(stage: Stage, source: Vector2i, dist_min: int) -> Vector2i:
	var dist: Dictionary = Pathfinder.bfs_distances(stage.grille, source)
	var meilleure := source
	var dmax := -1
	for c in dist.keys():
		if dist[c] >= dist_min and dist[c] > dmax and not stage.coeurs.has(c) and c != stage.sortie:
			dmax = dist[c]
			meilleure = c
	return meilleure


# --- Autotest J8 : clés, arène de boss, cœurs de soin, armes (Flash séparé), HUD ---
func _autotest_j8() -> void:
	await get_tree().process_frame
	await get_tree().create_timer(0.3).timeout
	var stage: Stage = _stage
	var bobo: Robot = stage._bobo
	var ok := true
	var r := false

	# 0) Clés : ramasser toutes les clés du stage ouvre le portail
	var cle_ok := false
	if not stage.coeurs.is_empty():
		_teleporter_bobo(bobo, stage.coeurs[0])
		await get_tree().process_frame
		await get_tree().process_frame
		cle_ok = stage.coeurs_restants == 0 and stage._portail != null and stage._portail.ouvert
	r = cle_ok
	print("AUTOTEST J8 cles : ramasser les cles ouvre le portail : %s" % _etat_ok(r)); ok = ok and r

	# 1) Stage normal : cœur d'arme (Éclair doré -> Pistolet au monde 1) au bout de 15 s -> 2 utilisations
	stage._t_coeur_arme = Stage.COEUR_ARME_DELAI - 0.15
	await get_tree().create_timer(0.35).timeout
	var coeur_arme: CoeurBonus = null
	for c in stage._coeurs_bonus:
		if is_instance_valid(c) and c.type == "arme":
			coeur_arme = c
	r = coeur_arme != null and coeur_arme.kind == "pistolet" and stage.grille.est_ouvert(coeur_arme.cellule)
	print("AUTOTEST J8 stage : pickup d'arme aleatoire (Pistolet) : %s" % _etat_ok(r)); ok = ok and r
	if coeur_arme != null:
		_teleporter_bobo(bobo, coeur_arme.cellule)
		await get_tree().process_frame
		await get_tree().process_frame
	r = stage._arme_equipee == "pistolet" and stage._arme_charges == 2 and stage._arme_kind == "pistolet"
	print("AUTOTEST J8 stage : arme obtenue = Pistolet x2 utilisations : %s" % _etat_ok(r)); ok = ok and r

	# 1b) Stage normal : nouveau pickup d'arme toutes les 2 min (120 s)
	stage._t_coeur_arme = Stage.COEUR_ARME_INTERVALLE - 0.12
	await get_tree().create_timer(0.28).timeout
	var arme_re = false
	for c in stage._coeurs_bonus:
		if is_instance_valid(c) and c.type == "arme":
			arme_re = true
	r = stage._coeur_arme_fait and arme_re
	print("AUTOTEST J8 stage : nouveau pickup d'arme apres 2 min (120 s) : %s" % _etat_ok(r)); ok = ok and r
	for c in stage._coeurs_bonus.duplicate():
		if is_instance_valid(c) and c.type == "arme":
			stage._coeurs_bonus.erase(c)
			c.queue_free()

	# 2) Commandes PC : Espace = Flash immédiat, Entrée = arme spéciale immédiate (sans Flash)
	var ev_space := false
	var ev_enter := false
	for evt in InputMap.action_get_events("flash"):
		if evt is InputEventKey and (evt as InputEventKey).keycode == KEY_SPACE:
			ev_space = true
	for evt2 in InputMap.action_get_events("arme_speciale"):
		if evt2 is InputEventKey and (evt2 as InputEventKey).keycode == KEY_ENTER:
			ev_enter = true
	stage.flash_dispo = 1.0
	stage._recharges["pistolet"] = 1.0
	stage._arme_charges = 2
	stage._declencher_flash()
	await get_tree().process_frame
	var flash_ok: bool = stage.flash_dispo < 0.1 and stage._arme_charges == 2 and stage._recharges["pistolet"] >= 0.99
	stage.flash_dispo = 1.0
	stage._declencher_arme()
	await get_tree().process_frame
	r = ev_space and ev_enter and flash_ok and stage._arme_charges == 1 and stage._recharges["pistolet"] < 0.1 and stage.flash_dispo >= 0.99
	print("AUTOTEST J8 commandes : Espace = Flash immediat, Entree = arme sans Flash : %s" % _etat_ok(r)); ok = ok and r

	# 2b) Mobile : double-tap = Flash immédiat (l'arme est automatique quand on vise un ennemi)
	if stage._tactile != null:
		var tact: TouchControls = stage._tactile
		var etait_visible: bool = tact.visible
		tact.visible = true
		var ev := InputEventMouseButton.new()
		ev.button_index = MOUSE_BUTTON_LEFT
		ev.pressed = true
		ev.position = Vector2(320, 420)
		stage.flash_dispo = 1.0
		stage._recharges["pistolet"] = 1.0
		stage._arme_charges = 2
		tact._input(ev)
		await get_tree().create_timer(0.06).timeout
		tact._input(ev)
		await get_tree().create_timer(0.10).timeout
		r = stage.flash_dispo < 0.1 and stage._arme_charges == 2
		print("AUTOTEST J8 mobile : double-tap = Flash immediat : %s" % _etat_ok(r)); ok = ok and r
		tact.visible = etait_visible
		await get_tree().process_frame
		await get_tree().process_frame
		stage.flash_dispo = 1.0
	# changement d'arme : 1 seule arme possédée -> reste sélectionnée (plus de bascule vers Flash)
	stage._changer_arme()
	r = stage._arme_equipee == "pistolet"
	print("AUTOTEST J8 arme : selection = armes possedeeseulement : %s" % _etat_ok(r)); ok = ok and r
	r = stage._hud.arme_possedee and stage._hud.arme_affichee == "pistolet" and stage._hud.zone_arme().size.x > 0.0
	print("AUTOTEST J8 HUD : arme possedee + zone cliquable/tactile : %s" % _etat_ok(r)); ok = ok and r

	# 3) Transition : portail de x-5 (boss=true) -> arène de boss 15×11 + caméra 0,75
	_teleporter_bobo(bobo, stage.sortie)
	await get_tree().process_frame
	await get_tree().process_frame
	r = stage._mode_arene and stage._boss != null and stage._boss.pv == 10 and stage._boss_pv_max == 10 \
		and stage.grille.largeur == 13 and stage.grille.hauteur == 9 \
		and stage.grille.est_ouvert(Vector2i(6, 7)) and not stage.grille.est_ouvert(Vector2i(2, 2)) \
		and is_equal_approx(stage._camera.zoom.x, stage._zoom_arene_pour_taille(stage.get_viewport_rect().size)) and stage._camera.zoom.x > 0.85 and stage.sortie == Vector2i(6, 8) \
		and float(stage.grille.largeur * Stage.TAILLE_CASE) * stage._camera.zoom.x >= stage.get_viewport_rect().size.x - 0.5 \
		and float(stage.grille.hauteur * Stage.TAILLE_CASE) * stage._camera.zoom.y >= stage.get_viewport_rect().size.y - 0.5 \
		and stage._arme_equipee == ""
	print("AUTOTEST J8 boss : arene Foret 13x9 (77 cases) + zoom couverture plein ecran + boss 10 PV : %s" % _etat_ok(r)); ok = ok and r


	# 3b) Modes de difficulté : règles (vies, PV boss, vitesse)
	var diff_ok := true
	Game.difficulte = "facile"; diff_ok = diff_ok and Game.reglages_difficulte()["vies"] == 5 and Game.reglages_difficulte()["boss_pv"] == 10 and is_equal_approx(float(Game.reglages_difficulte()["vitesse"]), 0.85)
	Game.difficulte = "moyen"; diff_ok = diff_ok and Game.reglages_difficulte()["vies"] == 3 and Game.reglages_difficulte()["boss_pv"] == 10 and is_equal_approx(float(Game.reglages_difficulte()["vitesse"]), 1.0)
	Game.difficulte = "difficile"; diff_ok = diff_ok and Game.reglages_difficulte()["vies"] == 3 and Game.reglages_difficulte()["boss_pv"] == 12 and is_equal_approx(float(Game.reglages_difficulte()["vitesse"]), 1.15)
	Game.difficulte = "impossible"; diff_ok = diff_ok and Game.reglages_difficulte()["vies"] == 1 and Game.reglages_difficulte()["boss_pv"] == 10 and is_equal_approx(float(Game.reglages_difficulte()["vitesse"]), 1.25)
	Game.difficulte = "moyen"
	print("AUTOTEST J8 difficulte : Facile/Moyen/Difficile/Impossible (vies, PV boss, vitesse) : %s" % _etat_ok(diff_ok)); ok = ok and diff_ok
	var arenes_ok: bool = int(Stage.ARENES_BOSS["foret"]["l"]) == 13 and int(Stage.ARENES_BOSS["foret"]["h"]) == 9 \
		and int(Stage.ARENES_BOSS["desert"]["l"]) == 15 and int(Stage.ARENES_BOSS["desert"]["h"]) == 11 \
		and int(Stage.ARENES_BOSS["volcan"]["l"]) == 17 and int(Stage.ARENES_BOSS["volcan"]["h"]) == 11 \
		and (Stage.ARENES_BOSS["desert"]["blocs"] as Array).size() == 2 and (Stage.ARENES_BOSS["volcan"]["piliers"] as Array).size() == 6
	print("AUTOTEST J8 arenes : Foret 13x9 / Desert 15x11 / Volcan 17x11 + obstacles propres : %s" % _etat_ok(arenes_ok)); ok = ok and arenes_ok

	# 3c) Impossible : 3 Flash pour -1 PV au monde 1 (et 2 coups d'arme)
	var boss: Boss = stage._boss
	boss.apparition = 0.0
	boss.scale = Vector2.ONE
	boss.modulate = Color.WHITE
	boss.invulnerable = 0.0
	boss.etourdi = 0.0
	boss.gele = 0.0
	boss.en_mouvement = false
	boss.cellule = Vector2i(6, 4)
	boss.position = Boss.centre_px(Vector2i(6, 4))
	_teleporter_bobo(bobo, Vector2i(6, 6))
	stage._boss_flash_requis = 3
	stage._boss_arme_requis = 2
	stage._boss_flash_degats = 1.0
	stage._boss_arme_degats = 1.0
	stage._boss_coups_flash = 0
	stage._boss_coups_arme = 0
	var pv_imp: float = boss.pv
	stage._frapper_boss(1, "flash")
	stage._frapper_boss(1, "flash")
	var apres_2_flash: float = boss.pv
	boss.invulnerable = 0.0
	stage._frapper_boss(1, "flash")
	var apres_3_flash: float = boss.pv
	boss.invulnerable = 0.0
	stage._frapper_boss(1, "pistolet")
	var apres_1_arme: float = boss.pv
	boss.invulnerable = 0.0
	stage._frapper_boss(1, "pistolet")
	var apres_2_armes: float = boss.pv
	r = apres_2_flash == pv_imp and apres_3_flash == pv_imp - 1 and apres_1_arme == pv_imp - 1 and apres_2_armes == pv_imp - 2
	print("AUTOTEST J8 Impossible : 3 Flash ou 2 armes pour -1 PV : %s (pv %.1f -> %.1f -> %.1f)" % [_etat_ok(r), pv_imp, apres_3_flash, apres_2_armes]); ok = ok and r
	stage._boss_flash_requis = 1
	stage._boss_arme_requis = 1
	stage._boss_flash_degats = 0.5
	stage._boss_arme_degats = 1.0
	boss.invulnerable = 0.0
	boss.etourdi = 0.0
	boss.gele = 0.0
	boss._flash = 0.0
	boss.pv = 10
	boss.pv_max = 10
	stage._boss_pv = 10
	stage._boss_pv_max = 10
	# 3d) Facile : dégâts par boss (demi-PV)
	boss.pv = 10.0
	boss.pv_max = 10.0
	stage._boss_pv = 10.0
	boss.invulnerable = 0.0
	stage._boss_flash_requis = 1
	stage._boss_flash_degats = 0.5
	stage._boss_arme_requis = 1
	stage._boss_arme_degats = 1.0
	stage._boss_coups_flash = 0
	stage._frapper_boss(1.0, "flash")
	var f1_pv: float = boss.pv
	boss.invulnerable = 0.0
	stage._frapper_boss(1.0, "pistolet")
	var f1_pv2: float = boss.pv
	# Désert : 2 Flash = -0,5 ; arme = -1
	boss.pv = 10.0
	boss.invulnerable = 0.0
	stage._boss_flash_requis = 2
	stage._boss_flash_degats = 0.5
	stage._boss_arme_requis = 1
	stage._boss_arme_degats = 1.0
	stage._boss_coups_flash = 0
	stage._frapper_boss(1.0, "flash")
	var f2_apres1: float = boss.pv
	boss.invulnerable = 0.0
	stage._frapper_boss(1.0, "flash")
	var f2_apres2: float = boss.pv
	boss.invulnerable = 0.0
	stage._frapper_boss(1.0, "pistolet")
	var f2_arme: float = boss.pv
	# Volcan : 3 Flash = -0,5 ; arme = -0,5
	boss.pv = 10.0
	boss.invulnerable = 0.0
	stage._boss_flash_requis = 3
	stage._boss_flash_degats = 0.5
	stage._boss_arme_requis = 1
	stage._boss_arme_degats = 0.5
	stage._boss_coups_flash = 0
	stage._frapper_boss(1.0, "flash")
	stage._frapper_boss(1.0, "flash")
	var f3_apres2: float = boss.pv
	stage._frapper_boss(1.0, "flash")
	var f3_apres3: float = boss.pv
	boss.invulnerable = 0.0
	stage._frapper_boss(1.0, "pistolet")
	var f3_arme: float = boss.pv
	r = is_equal_approx(f1_pv, 9.5) and is_equal_approx(f1_pv2, 8.5) and is_equal_approx(f2_apres1, 10.0) and is_equal_approx(f2_apres2, 9.5) and is_equal_approx(f2_arme, 8.5) and is_equal_approx(f3_apres2, 10.0) and is_equal_approx(f3_apres3, 9.5) and is_equal_approx(f3_arme, 9.0)
	print("AUTOTEST J8 Facile : Foret Flash -0,5/Pistolet -1 ; Desert 2 Flash=-0,5/armes -1 ; Volcan 3 Flash=-0,5/armes -0,5 : %s" % _etat_ok(r)); ok = ok and r
	stage._boss_flash_requis = 1
	stage._boss_flash_degats = 0.5
	stage._boss_arme_requis = 1
	stage._boss_arme_degats = 1.0
	stage._boss_coups_flash = 0
	stage._boss_coups_arme = 0
	boss.pv = 10.0
	boss.pv_max = 10.0
	stage._boss_pv = 10.0
	boss.invulnerable = 0.0
	await get_tree().create_timer(0.75).timeout

	# 4) Cœur de soin : apparition aléatoire + ramassage = +1 vie
	stage.vies = 2
	stage._t_coeur_soin = Stage.COEUR_SOIN_INTERVALLE - 0.15
	var t_att := 0.0
	while stage._nb_coeurs_bonus("soin") == 0 and t_att < 1.0:
		await get_tree().process_frame
		t_att += get_process_delta_time()
	var soin: CoeurBonus = null
	for c in stage._coeurs_bonus:
		if is_instance_valid(c) and c.type == "soin":
			soin = c
			break
	var soin_spawn: bool = soin != null
	if soin != null:
		_teleporter_bobo(bobo, soin.cellule)
		await get_tree().process_frame
		await get_tree().process_frame
	r = soin_spawn and stage.vies == 3 and stage._nb_coeurs_bonus("soin") == 0
	print("AUTOTEST J8 coeurs : soin aleatoire ramasse -> +1 vie : %s" % _etat_ok(r)); ok = ok and r
	stage.vies = 3

	# 5) Flash sur le boss : -1 PV, invulnérable 2 s, aucune ombre (le boss est seul) + 1 pickup d'arme lâché
	boss.apparition = 0.0
	boss.scale = Vector2.ONE
	boss.modulate = Color.WHITE
	boss.invulnerable = 0.0
	boss.etourdi = 0.0
	boss.gele = 0.0
	boss.en_mouvement = false
	boss.cellule = Vector2i(6, 4)
	boss.position = Boss.centre_px(Vector2i(6, 4))
	_teleporter_bobo(bobo, Vector2i(6, 6))
	stage.flash_dispo = 1.0
	stage._declencher_flash()
	await get_tree().process_frame
	await get_tree().process_frame
	var arme_au_sol := false
	for c in stage._coeurs_bonus:
		if is_instance_valid(c) and c.type == "arme":
			arme_au_sol = c.kind == "pistolet"
	var ombres_ok := 0
	for e in stage._ennemis:
		if is_instance_valid(e):
			ombres_ok += 1
	r = is_equal_approx(boss.pv, 9.5) and boss.invulnerable > 0.0 and ombres_ok == 0 and arme_au_sol
	print("AUTOTEST J8 boss (Moyen) : Flash = -0,5 PV + invulnerable + aucune ombre + pickup d'arme : %s (pv=%.1f, ombres=%d)" % [_etat_ok(r), boss.pv, ombres_ok]); ok = ok and r
	stage.flash_dispo = 1.0
	stage._declencher_flash()
	await get_tree().process_frame
	r = is_equal_approx(boss.pv, 9.5)
	print("AUTOTEST J8 boss : invulnerable 2 s apres le coup (2e Flash sans effet) : %s" % _etat_ok(r)); ok = ok and r

	# 5b) Le boss tire avec l'arme de son monde (Pistolet au monde 1)
	boss.invulnerable = 0.0
	boss.etourdi = 0.0
	boss.gele = 0.0
	boss._tir_temps = 0.05
	stage.vies = 3
	stage.invulnerable = 0.0
	_teleporter_bobo(bobo, Vector2i(6, 6))
	var t_tir := 0.0
	while get_tree().get_nodes_in_group("projectiles_boss").is_empty() and t_tir < 1.0:
		await get_tree().process_frame
		t_tir += get_process_delta_time()
	r = boss.arme_boss == "pistolet" and not get_tree().get_nodes_in_group("projectiles_boss").is_empty()
	print("AUTOTEST J8 boss : le boss tire avec son arme (Pistolet) : %s" % _etat_ok(r)); ok = ok and r
	# un projectile du boss qui touche Bobo enlève 1 vie
	stage._nettoyer_projectiles_boss()
	await get_tree().process_frame
	stage.vies = 3
	stage.invulnerable = 0.0
	bobo.bloque = false
	var proj_test := ProjectileBoss.new()
	proj_test.initialiser(stage, "pistolet", bobo.position, Vector2.RIGHT, 0.0, 2.0)
	stage.add_child(proj_test)
	await get_tree().process_frame
	await get_tree().process_frame
	r = stage.vies == 2 and stage.invulnerable > 0.0
	print("AUTOTEST J8 boss : projectile du boss blesse Bobo (-1 vie) : %s" % _etat_ok(r)); ok = ok and r
	stage.vies = 3
	stage.invulnerable = 0.0
	stage._nettoyer_projectiles_boss()
	await get_tree().process_frame
	_teleporter_bobo(bobo, Vector2i(6, 6))
	boss.invulnerable = 2.0  # remis comme après le Flash pour la suite du test

	# 5c) Une seule arme au sol à la fois : un nouveau drop du boss remplace l'ancien pickup
	stage._drop_arme_boss()
	stage._drop_arme_boss()
	await get_tree().process_frame
	r = stage._nb_coeurs_bonus("arme") == 1
	print("AUTOTEST J8 boss : une seule arme au sol (le drop remplace l'ancien) : %s" % _etat_ok(r)); ok = ok and r

	# 6) Pickup d'arme du boss : ramassé -> Pistolet 1 min (chrono)
	var coeur_b: CoeurBonus = null
	for c in stage._coeurs_bonus:
		if is_instance_valid(c) and c.type == "arme":
			coeur_b = c
			break
	var coeur_b_ok: bool = coeur_b != null
	if coeur_b != null:
		_teleporter_bobo(bobo, coeur_b.cellule)
		await get_tree().process_frame
		await get_tree().process_frame
	r = coeur_b_ok and stage._arme_equipee == "pistolet" and stage._arme_kind == "pistolet" and stage._arme_charges == 2 and stage._hud.arme_mode == "boss" and not is_instance_valid(stage._hud.get_node_or_null("ChronoArme"))
	print("AUTOTEST J8 arme boss : pickup -> Pistolet x2 utilisations, HUD compact sans chrono : %s (charges=%d)" % [_etat_ok(r), stage._arme_charges]); ok = ok and r

	# 6b) Mobile : l'arme spéciale s'active automatiquement quand Bobo vise le boss à portée
	# 6b) Arme spéciale automatique (PC et mobile) quand Bobo vise le boss à portée
	# PC : tactile masqué, l'auto-arme part quand même
	if stage._tactile != null:
		stage._tactile.visible = false
	boss.invulnerable = 0.0
	boss.etourdi = 0.0
	boss.gele = 0.0
	boss.apparition = 0.0
	boss.en_mouvement = false
	boss.cellule = Vector2i(6, 4)
	boss.position = Boss.centre_px(Vector2i(6, 4))
	_teleporter_bobo(bobo, Vector2i(6, 6))
	bobo._direction = "up"
	var pv_avant_auto: float = boss.pv
	stage._arme_equipee = "pistolet"
	stage._recharges["pistolet"] = 1.0
	stage._boss_coups_flash = 0
	stage._boss_coups_arme = 0
	stage._boss_arme_requis = 1
	stage._auto_arme()
	await get_tree().process_frame
	await get_tree().process_frame
	r = boss.pv == pv_avant_auto - 1 and stage._recharges["pistolet"] < 0.1 and stage._arme_charges == 1
	print("AUTOTEST J8 PC : arme automatique quand Bobo vise le boss (sans touche) : %s" % _etat_ok(r)); ok = ok and r
	boss.invulnerable = 0.0
	boss.etourdi = 0.0
	boss._flash = 0.0
	boss.pv = 10
	boss.pv_max = 10
	stage._boss_pv = 10
	stage._boss_pv_max = 10
	boss.cellule = Vector2i(6, 4)
	boss.position = Boss.centre_px(Vector2i(6, 4))

	# 7) Une seule arme à la fois : ramasser une autre remplace l'arme en cours (comme en stage)
	stage._obtenir_arme("givre", bobo.position)
	r = stage._arme_kind == "givre" and stage._arme_equipee == "givre" and stage._arme_charges == 1
	print("AUTOTEST J8 arme : une autre arme remplace l'arme en cours (Givre x1) : %s" % _etat_ok(r)); ok = ok and r
	stage._obtenir_arme("pistolet", bobo.position)

	# 8) Pistolet sur le boss : -1 PV à distance (sans consommer la recharge du Flash)
	boss.invulnerable = 0.0
	boss.etourdi = 0.0
	boss.en_mouvement = false
	boss.cellule = Vector2i(6, 4)
	boss.position = Boss.centre_px(Vector2i(6, 4))
	_teleporter_bobo(bobo, Vector2i(6, 6))
	bobo._direction = "up"
	stage._recharges["pistolet"] = 1.0
	stage.flash_dispo = 1.0
	var pv_avant_tir: float = boss.pv
	stage._declencher_arme()
	await get_tree().process_frame
	r = boss.pv == pv_avant_tir - 1 and stage.flash_dispo >= 0.99 and stage._recharges["pistolet"] < 0.1 and stage._arme_charges == 1
	print("AUTOTEST J8 Pistolet : tir droit sur le boss = -1 PV (Flash intact, reste 1 charge) : %s (pv=%.1f)" % [_etat_ok(r), boss.pv]); ok = ok and r

	# 9) Givre : 1 utilisation -> gèle le boss 2,5 s + fragile (coup suivant ×2), arme perdue, suivante après 5 s
	stage._obtenir_arme("givre", bobo.position)
	stage._recharges["givre"] = 1.0
	boss.invulnerable = 0.0
	boss.etourdi = 0.0
	boss.en_mouvement = false
	boss.cellule = Vector2i(6, 4)
	boss.position = Boss.centre_px(Vector2i(6, 4))
	_teleporter_bobo(bobo, Vector2i(6, 6))
	bobo._direction = "up"
	stage._declencher_arme()
	await get_tree().process_frame
	r = boss.gele > 2.0 and boss.fragile and stage._arme_kind == "" and stage._arme_charges == 0 and stage._attente_arme_suivante > 4.0
	print("AUTOTEST J8 Givre : boss gele 2,5 s + fragile, arme epuisee, suivante dans 5 s : %s (gele=%.1f)" % [_etat_ok(r), boss.gele]); ok = ok and r
	# pickup suivant après usage complet + 5 s (sol vide avant)
	stage._retirer_pickups_arme()
	await get_tree().process_frame
	stage._attente_arme_suivante = 0.10
	await get_tree().create_timer(0.25).timeout
	var arme_suivante_ok: bool = stage._nb_coeurs_bonus("arme") == 1
	print("AUTOTEST J8 arme boss : pickup suivant apres usage complet + 5 s : %s" % _etat_ok(arme_suivante_ok)); ok = ok and arme_suivante_ok
	# coup suivant ×2 (Flash) : le fragile double les dégâts
	boss.invulnerable = 0.0
	stage.flash_dispo = 1.0
	_teleporter_bobo(bobo, Vector2i(6, 6))
	boss.cellule = Vector2i(6, 4)
	boss.position = Boss.centre_px(Vector2i(6, 4))
	var pv_avant_fragile: float = boss.pv
	stage._declencher_flash()
	await get_tree().process_frame
	await get_tree().process_frame
	r = boss != null and is_equal_approx(boss.pv, pv_avant_fragile - 1.0)
	print("AUTOTEST J8 boss : fragile x2 -> Flash -0,5 x2 = -1 PV : %s (pv=%.1f)" % [_etat_ok(r), boss.pv if boss != null else 0.0]); ok = ok and r
	# fin du boss (10 PV) : coups successifs -> 0 PV + portail ouvert
	var garde_boss := 0
	while stage._boss != null and is_instance_valid(stage._boss) and garde_boss < 12:
		boss.invulnerable = 0.0
		boss.etourdi = 0.0
		boss.gele = 0.0
		boss.apparition = 0.0
		stage._frapper_boss(1, "test")
		garde_boss += 1
	await get_tree().process_frame
	await get_tree().process_frame
	r = stage._boss == null and stage._boss_pv == 0 and stage._portail != null and stage._portail.ouvert
	print("AUTOTEST J8 boss : 10 PV -> vaincu (0 PV) + portail ouvert : %s" % _etat_ok(r)); ok = ok and r
	var restantes := 0
	for e in stage._ennemis:
		if is_instance_valid(e):
			restantes += 1
	var projectiles := 0
	for pr in get_tree().get_nodes_in_group("projectiles_boss"):
		if is_instance_valid(pr):
			projectiles += 1
	r = restantes == 0 and projectiles == 0
	print("AUTOTEST J8 boss : aucun autre ennemi ni projectile apres la victoire : %s" % _etat_ok(r)); ok = ok and r

	# 10) Sortie : Bobo marche dans le portail -> stage réussi
	_teleporter_bobo(bobo, stage.sortie)
	await get_tree().process_frame
	await get_tree().process_frame
	await get_tree().process_frame
	r = stage.etat == "reussi"
	print("AUTOTEST J8 sortie : portail de l'arene -> stage reussi : %s" % _etat_ok(r)); ok = ok and r

	print("AUTOTEST J8 RESULTAT : %s" % _etat_ok(ok))
	get_tree().quit(0 if ok else 1)
