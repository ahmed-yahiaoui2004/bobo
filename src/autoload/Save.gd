extends Node
## Autoload Save — sauvegarde locale (user://save.json), lecture tolérante, écriture via fichier temporaire.

const CHEMIN_DEFAUT := "user://save.json"

var chemin_fichier := CHEMIN_DEFAUT
var donnees: Dictionary = {}


func _ready() -> void:
	charger()


func charger() -> void:
	donnees = Progression.donnees_par_defaut()
	if not FileAccess.file_exists(chemin_fichier):
		return
	var f := FileAccess.open(chemin_fichier, FileAccess.READ)
	if f == null:
		return
	var texte := f.get_as_text()
	f.close()
	var lu = JSON.parse_string(texte)
	donnees = Progression.fusion_tolerante(lu)


func sauvegarder() -> void:
	var tmp := chemin_fichier + ".tmp"
	var f := FileAccess.open(tmp, FileAccess.WRITE)
	if f == null:
		return
	f.store_string(JSON.stringify(donnees, "\t"))
	f.close()
	# remplacement quasi atomique : on renomme le fichier temporaire sur le fichier final
	if FileAccess.file_exists(chemin_fichier):
		DirAccess.remove_absolute(chemin_fichier)
	var err := DirAccess.rename_absolute(tmp, chemin_fichier)
	if err != OK:
		var f2 := FileAccess.open(chemin_fichier, FileAccess.WRITE)
		if f2 != null:
			f2.store_string(JSON.stringify(donnees, "\t"))
			f2.close()


func est_termine(id: String) -> bool:
	return Progression.est_termine(donnees, id)


func record_ms(id: String) -> int:
	return Progression.record_ms(donnees, id)


func nb_termines() -> int:
	return Progression.nb_termines(donnees)


## Enregistre un résultat (temps en secondes) et sauvegarde. Retourne true si nouveau record.
func enregistrer_resultat(id: String, temps_s: float) -> bool:
	var nouveau := Progression.enregistrer_resultat(donnees, id, temps_s)
	sauvegarder()
	return nouveau


func reglage(cle: String, defaut = null):
	return donnees.get("reglages", {}).get(cle, defaut)


func definir_reglage(cle: String, valeur) -> void:
	donnees["reglages"][cle] = valeur
	sauvegarder()
