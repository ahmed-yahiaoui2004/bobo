extends Node
## Autoload Audio — effets sonores (pool de lecteurs), musiques en boucle, volumes globaux.
## Tous les sons sont générés par tools/gen_audio.py (dossier assets/audio/).

const DOSSIER_SFX := "res://assets/audio/sfx/"
const DOSSIER_MUSIQUE := "res://assets/audio/music/"
const NB_LECTEURS := 10
const NOMS_SFX := ["clic", "retour", "survol", "coeur", "cle_ramassee", "toutes_cles", "portail_ouvre",
	"sortie_prise", "flash", "flash_pret", "degat", "defaite",
	"ennemi_etourdi", "ennemi_apparait", "ennemi_alerte", "pointes_alerte", "pointes_sortie",
	"laser", "levier", "porte_ouvre", "bloc", "victoire",
	"pas_foret_a", "pas_foret_b", "pas_desert_a", "pas_desert_b", "pas_volcan_a", "pas_volcan_b",
	"arme_obtenue", "arme_fin", "tir_pistolet", "souffle_givre", "onde_marteau",
	"boss_apparition", "boss_touche", "boss_invocation", "boss_vaincu"]

var sons_actifs := true
var volume_sfx_db := 0.0
var volume_musique_db := -10.0

var _sfx := {}
var _lecteurs: Array[AudioStreamPlayer] = []
var _index := 0
var _musique: AudioStreamPlayer
var _musique_nom := ""
var _vol_sfx := 0.8
var _vol_musique := 0.6


func _ready() -> void:
	for nom in NOMS_SFX:
		var flux = load(DOSSIER_SFX + nom + ".wav")
		if flux != null:
			_sfx[nom] = flux
	for i in NB_LECTEURS:
		var p := AudioStreamPlayer.new()
		p.name = "Sfx%d" % i
		add_child(p)
		_lecteurs.append(p)
	_musique = AudioStreamPlayer.new()
	_musique.name = "Musique"
	add_child(_musique)


## Applique les volumes linéaires 0..1 (musique, effets) ; 0 = muet.
func appliquer_volumes(musique_01: float, sfx_01: float) -> void:
	_vol_musique = clampf(musique_01, 0.0, 1.0)
	_vol_sfx = clampf(sfx_01, 0.0, 1.0)
	sons_actifs = _vol_sfx > 0.001
	volume_sfx_db = linear_to_db(maxf(0.0001, _vol_sfx))
	volume_musique_db = linear_to_db(maxf(0.0001, _vol_musique)) - 4.0
	if _musique != null:
		_musique.volume_db = volume_musique_db if _vol_musique > 0.001 else -80.0


## Joue un effet sonore (plusieurs sons peuvent se superposer). pitch : hauteur (1.0 = normale, ex. 0,96..1,04 pour varier).
func jouer(nom: String, decalage_db: float = 0.0, pitch: float = 1.0) -> void:
	if not sons_actifs or not _sfx.has(nom):
		return
	var p := _lecteurs[_index]
	_index = (_index + 1) % NB_LECTEURS
	p.stream = _sfx[nom]
	p.volume_db = volume_sfx_db + decalage_db
	p.pitch_scale = clampf(pitch, 0.5, 2.0)
	p.play()


## Lance une musique en boucle (« musique_menu », « musique_monde1 » …).
func jouer_musique(nom: String) -> void:
	if _musique_nom == nom and _musique.playing:
		return
	var flux = load(DOSSIER_MUSIQUE + nom + ".wav")
	if flux == null:
		return
	if flux is AudioStreamWAV:
		flux.loop_mode = AudioStreamWAV.LOOP_FORWARD
		flux.loop_begin = 0
		flux.loop_end = int(flux.get_length() * flux.mix_rate)
	_musique.stream = flux
	_musique.volume_db = volume_musique_db if _vol_musique > 0.001 else -80.0
	_musique_nom = nom
	_musique.play()


func arreter_musique() -> void:
	_musique.stop()
	_musique_nom = ""


func musique_en_cours() -> String:
	return _musique_nom if _musique.playing else ""
