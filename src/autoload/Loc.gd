extends Node
## Autoload Loc — localisation FR / EN (fichiers locales/fr.lang et locales/en.lang, format « cle,texte »).

const LANGUES := ["fr", "en"]

var langue := "fr"
var _textes := {"fr": {}, "en": {}}


func _ready() -> void:
	charger()


## (Re)charge les deux fichiers de langue depuis le disque (idempotent).
func charger() -> void:
	_textes = {"fr": {}, "en": {}}
	for code in LANGUES:
		_charger(code)
	langue = detecter_langue_os()


func _charger(code: String) -> void:
	var chemin := "res://locales/%s.lang" % code
	var f := FileAccess.open(chemin, FileAccess.READ)
	if f == null:
		return
	while not f.eof_reached():
		var ligne := f.get_line().strip_edges()
		if ligne == "" or ligne.begins_with("#"):
			continue
		var i := ligne.find(",")
		if i <= 0:
			continue
		var cle := ligne.substr(0, i).strip_edges()
		var texte := ligne.substr(i + 1).strip_edges()
		_textes[code][cle] = texte
	f.close()


static func detecter_langue_os() -> String:
	var l := OS.get_locale_language().to_lower()
	return "fr" if l == "fr" else "en"


func definir_langue(code: String) -> void:
	if _textes.has(code):
		langue = code


## Traduit une clé ; remplace les %s / %d / %% par « args » si fournis.
func t(cle: String, args: Array = []) -> String:
	var dictionnaire: Dictionary = _textes.get(langue, {})
	var texte: String = str(dictionnaire.get(cle, cle))
	if not args.is_empty():
		texte = texte % args
	return texte


func cles(code: String = "") -> Array:
	var c := code if code != "" else langue
	return (_textes.get(c, {}) as Dictionary).keys()
