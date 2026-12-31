class_name Patrouilleur
extends Sentinel
## Patrouilleur : l'ombre errante des couloirs. Marche aléatoirement (sans demi-tour immédiat),
## tourne aux intersections. Comportement de base de Sentinel.


func _init() -> void:
	type_ennemi = "patrouilleur"
	vitesse = 2.9
