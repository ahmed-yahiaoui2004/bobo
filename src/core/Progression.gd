class_name Progression
extends RefCounted
## Règles de progression et de records (logique pure, testable en headless).
##  - un stage terminé débloque le stage suivant (même monde) ;
##  - le premier stage d'un monde s'ouvre avec 3 stages terminés sur 5 dans le monde précédent ;
##  - record = meilleur temps (ms) par stage.


static func donnees_par_defaut() -> Dictionary:
	return {
		"version": 1,
		"stages_termines": [],
		"records": {},
		"reglages": {
			"langue": "",
			"volume_musique": 0.6,
			"volume_sfx": 0.8,
			"plein_ecran": false,
			"tactile": "auto",
			"secousses": true,
		},
	}


## Fusion tolérante d'un JSON relu (types vérifiés, valeurs bornées).
static func fusion_tolerante(lu) -> Dictionary:
	var d := donnees_par_defaut()
	if typeof(lu) != TYPE_DICTIONARY:
		return d
	if lu.has("stages_termines") and lu["stages_termines"] is Array:
		for x in lu["stages_termines"]:
			if typeof(x) == TYPE_STRING and not d["stages_termines"].has(x):
				d["stages_termines"].append(x)
	if lu.has("records") and lu["records"] is Dictionary:
		for k in lu["records"].keys():
			var v = lu["records"][k]
			if (typeof(v) == TYPE_INT or typeof(v) == TYPE_FLOAT) and float(v) > 0.0:
				d["records"][str(k)] = int(v)
	if lu.has("reglages") and lu["reglages"] is Dictionary:
		var r: Dictionary = lu["reglages"]
		if r.has("langue") and typeof(r["langue"]) == TYPE_STRING and str(r["langue"]) in ["fr", "en", ""]:
			d["reglages"]["langue"] = str(r["langue"])
		if r.has("volume_musique") and (typeof(r["volume_musique"]) in [TYPE_INT, TYPE_FLOAT]):
			d["reglages"]["volume_musique"] = clampf(float(r["volume_musique"]), 0.0, 1.0)
		if r.has("volume_sfx") and (typeof(r["volume_sfx"]) in [TYPE_INT, TYPE_FLOAT]):
			d["reglages"]["volume_sfx"] = clampf(float(r["volume_sfx"]), 0.0, 1.0)
		if r.has("plein_ecran") and typeof(r["plein_ecran"]) == TYPE_BOOL:
			d["reglages"]["plein_ecran"] = bool(r["plein_ecran"])
		if r.has("tactile") and typeof(r["tactile"]) == TYPE_STRING and str(r["tactile"]) in ["auto", "on", "off"]:
			d["reglages"]["tactile"] = str(r["tactile"])
		if r.has("secousses") and typeof(r["secousses"]) == TYPE_BOOL:
			d["reglages"]["secousses"] = bool(r["secousses"])
	return d


static func est_termine(donnees: Dictionary, id: String) -> bool:
	return (donnees.get("stages_termines", []) as Array).has(id)


static func nb_termines(donnees: Dictionary) -> int:
	return (donnees.get("stages_termines", []) as Array).size()


static func record_ms(donnees: Dictionary, id: String) -> int:
	var r: Dictionary = donnees.get("records", {})
	return int(r.get(id, 0))


## Enregistre une victoire : ajoute le stage aux terminés et met à jour le record.
## Retourne true si c'est un nouveau record (ou le premier temps).
static func enregistrer_resultat(donnees: Dictionary, id: String, temps_s: float) -> bool:
	var temps_ms := int(round(maxf(0.001, temps_s) * 1000.0))
	if not (donnees["stages_termines"] as Array).has(id):
		donnees["stages_termines"].append(id)
	var ancien := record_ms(donnees, id)
	if ancien <= 0 or temps_ms < ancien:
		donnees["records"][id] = temps_ms
		return true
	return false


## Déblocage d'un stage (index global 0..14) d'après les données sauvegardées.
static func est_debloque(donnees: Dictionary, index: int) -> bool:
	if index <= 0:
		return true
	var stages: Array = Worlds.stages()
	if index >= stages.size():
		return false
	var st: Dictionary = stages[index]
	if int(st["numero"]) == 1:
		# premier stage d'un monde : 3 stages terminés sur 5 dans le monde précédent
		var precedent := int(st["monde"]) - 1
		if precedent < 0:
			return true
		var n := 0
		for i in Worlds.index_monde(precedent):
			if est_termine(donnees, str(stages[i]["id"])):
				n += 1
		return n >= 3
	# sinon : le stage précédent du même monde doit être terminé
	return est_termine(donnees, str(stages[index - 1]["id"]))


static func formater_temps_ms(ms: int) -> String:
	if ms <= 0:
		return "--:--"
	var total := ms / 1000
	var centiemes := (ms % 1000) / 10
	return "%02d:%02d.%02d" % [total / 60, total % 60, centiemes]
