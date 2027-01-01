extends Node
## Autoload Game — état global, progression (déblocage, records), réglages et actions d'entrée.

signal reglages_changes

var index_stage_courant := 0
var dernier_resultat := {}
var forcer_tactile := false

var langue := "fr"
var volume_musique := 0.6
var volume_sfx := 0.8
var plein_ecran := false
var mode_tactile := "auto"  # "auto" | "on" | "off"
var secousses := true
var difficulte := "moyen"  # "facile" | "moyen" | "difficile" | "impossible"
const DIFFICULTES := ["facile", "moyen", "difficile", "impossible"]


func _ready() -> void:
	_assurer_actions()
	charger_reglages()


# ---------------------------------------------------------------------------
#  Réglages
# ---------------------------------------------------------------------------
func charger_reglages() -> void:
	var r: Dictionary = Save.donnees.get("reglages", {})
	langue = str(r.get("langue", ""))
	if langue == "":
		langue = Loc.detecter_langue_os()
	volume_musique = clampf(float(r.get("volume_musique", 0.6)), 0.0, 1.0)
	volume_sfx = clampf(float(r.get("volume_sfx", 0.8)), 0.0, 1.0)
	plein_ecran = bool(r.get("plein_ecran", false))
	mode_tactile = str(r.get("tactile", "auto"))
	secousses = bool(r.get("secousses", true))
	difficulte = str(r.get("difficulte", "moyen"))
	if difficulte not in DIFFICULTES:
		difficulte = "moyen"
	var env_langue := OS.get_environment("BOBO_LANGUE").to_lower()
	if env_langue in ["fr", "en"]:
		langue = env_langue
	_appliquer_reglages()


func _appliquer_reglages() -> void:
	Loc.definir_langue(langue)
	Audio.appliquer_volumes(volume_musique, volume_sfx)
	_appliquer_plein_ecran()
	reglages_changes.emit()


func _appliquer_plein_ecran() -> void:
	if DisplayServer.get_name() == "headless":
		return
	var mode := DisplayServer.window_get_mode()
	if plein_ecran and mode != DisplayServer.WINDOW_MODE_FULLSCREEN:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_FULLSCREEN)
	elif (not plein_ecran) and mode == DisplayServer.WINDOW_MODE_FULLSCREEN:
		DisplayServer.window_set_mode(DisplayServer.WINDOW_MODE_WINDOWED)


func definir_langue(code: String) -> void:
	langue = code
	Save.definir_reglage("langue", langue)
	_appliquer_reglages()


func basculer_langue() -> void:
	definir_langue("en" if langue == "fr" else "fr")


func definir_volume_musique(v: float) -> void:
	volume_musique = clampf(v, 0.0, 1.0)
	Save.definir_reglage("volume_musique", volume_musique)
	_appliquer_reglages()


func definir_volume_sfx(v: float) -> void:
	volume_sfx = clampf(v, 0.0, 1.0)
	Save.definir_reglage("volume_sfx", volume_sfx)
	_appliquer_reglages()


func basculer_plein_ecran() -> void:
	plein_ecran = not plein_ecran
	Save.definir_reglage("plein_ecran", plein_ecran)
	_appliquer_reglages()


func cycler_tactile() -> void:
	var ordre := ["auto", "on", "off"]
	mode_tactile = ordre[(ordre.find(mode_tactile) + 1) % ordre.size()]
	Save.definir_reglage("tactile", mode_tactile)
	_appliquer_reglages()


func basculer_secousses() -> void:
	secousses = not secousses
	Save.definir_reglage("secousses", secousses)
	_appliquer_reglages()


func cycler_difficulte() -> void:
	difficulte = DIFFICULTES[(DIFFICULTES.find(difficulte) + 1) % DIFFICULTES.size()]
	Save.definir_reglage("difficulte", difficulte)
	_appliquer_reglages()


## Règles de la difficulté choisie : vies max, PV du boss, vitesse des ennemis (base 1,0).
func reglages_difficulte() -> Dictionary:
	match difficulte:
		"facile":
			return {"vies": 5, "boss_pv": 10, "vitesse": 0.85}
		"difficile":
			return {"vies": 3, "boss_pv": 12, "vitesse": 1.15}
		"impossible":
			return {"vies": 1, "boss_pv": 10, "vitesse": 1.25}
		_:
			return {"vies": 3, "boss_pv": 10, "vitesse": 1.0}


func tactile_visible() -> bool:
	if forcer_tactile or mode_tactile == "on":
		return true
	if mode_tactile == "off":
		return false
	return DisplayServer.is_touchscreen_available() or OS.get_environment("BOBO_TACTILE") != ""


# ---------------------------------------------------------------------------
#  Progression (règles dans Progression.gd)
# ---------------------------------------------------------------------------
func stage_est_termine(index: int) -> bool:
	return Save.est_termine(str(Worlds.get_stage(index)["id"]))


func stage_est_debloque(index: int) -> bool:
	return Progression.est_debloque(Save.donnees, index)


func nb_stages_termines() -> int:
	return Save.nb_termines()


## Enregistre une victoire (record, stage terminé) et retourne le détail pour l'écran de résultat.
func enregistrer_victoire(index: int, temps_s: float, vies_restantes: int) -> Dictionary:
	var id: String = str(Worlds.get_stage(index)["id"])
	var precedent := Save.record_ms(id)
	var nouveau := Save.enregistrer_resultat(id, temps_s)
	dernier_resultat = {
		"id": id, "temps_ms": int(round(temps_s * 1000.0)), "record": nouveau,
		"record_ms": Save.record_ms(id), "precedent_ms": precedent, "vies": vies_restantes,
	}
	return dernier_resultat


func index_suivant(index: int) -> int:
	var n := index + 1
	return n if n < Worlds.nombre_stages() else -1


# ---------------------------------------------------------------------------
#  Actions d'entrée (clavier / manette)
# ---------------------------------------------------------------------------
func _assurer_actions() -> void:
	_action_deplacement("move_up", [KEY_UP], [KEY_W], [JOY_BUTTON_DPAD_UP], JOY_AXIS_LEFT_Y, -1.0)
	_action_deplacement("move_down", [KEY_DOWN], [KEY_S], [JOY_BUTTON_DPAD_DOWN], JOY_AXIS_LEFT_Y, 1.0)
	_action_deplacement("move_left", [KEY_LEFT], [KEY_A], [JOY_BUTTON_DPAD_LEFT], JOY_AXIS_LEFT_X, -1.0)
	_action_deplacement("move_right", [KEY_RIGHT], [KEY_D], [JOY_BUTTON_DPAD_RIGHT], JOY_AXIS_LEFT_X, 1.0)
	_action_touche("flash", [KEY_SPACE, KEY_E], [JOY_BUTTON_A])
	# Arme spéciale : touche Entrée au clavier, bouton X à la manette (mobile : automatique quand Bobo vise un ennemi).
	_action_touche("arme_speciale", [KEY_ENTER, KEY_KP_ENTER], [JOY_BUTTON_X])
	# Changer d'arme (Flash <-> arme obtenue) : X ou Tab au clavier, LB/RB à la manette, clic / tap sur l'icône du HUD.
	_action_touche("arme_suivante", [KEY_X, KEY_TAB], [JOY_BUTTON_RIGHT_SHOULDER, JOY_BUTTON_LEFT_SHOULDER])
	# Menu de pause : touche A du clavier (demande utilisateur, remplace Échap) ; P et Start restent en secours.
	# Échap n'ouvre plus le menu en jeu (il reste accepté dans les écrans pour « retour / fermer »).
	_action_touche("pause", [KEY_A, KEY_P], [JOY_BUTTON_START])


func _action_deplacement(nom: String, codes: Array, physiques: Array, boutons: Array, axe: int, valeur_axe: float) -> void:
	if InputMap.has_action(nom):
		InputMap.erase_action(nom)
	InputMap.add_action(nom, 0.3)
	for k in codes:
		var e := InputEventKey.new()
		e.keycode = k
		InputMap.action_add_event(nom, e)
	for k in physiques:
		var e2 := InputEventKey.new()
		e2.physical_keycode = k
		InputMap.action_add_event(nom, e2)
	for b in boutons:
		var jb := InputEventJoypadButton.new()
		jb.button_index = b
		InputMap.action_add_event(nom, jb)
	var jm := InputEventJoypadMotion.new()
	jm.axis = axe
	jm.axis_value = valeur_axe
	InputMap.action_add_event(nom, jm)


func _action_touche(nom: String, codes: Array, boutons: Array) -> void:
	if InputMap.has_action(nom):
		InputMap.erase_action(nom)
	InputMap.add_action(nom, 0.3)
	for k in codes:
		var e := InputEventKey.new()
		e.keycode = k
		InputMap.action_add_event(nom, e)
	for b in boutons:
		var jb := InputEventJoypadButton.new()
		jb.button_index = b
		InputMap.action_add_event(nom, jb)
