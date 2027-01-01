# -*- coding: utf-8 -*-
"""
BOBO — Export des assets définitifs (sprites PNG) dans assets/ à partir de art.py.
Tous les visuels ont été validés (designs 01 → 06 + logo A).
Usage : python tools/gen_assets.py
"""
import os

import art
import art_themes as at

BASE = os.path.dirname(os.path.abspath(__file__))
ASSETS = os.path.abspath(os.path.join(BASE, "..", "assets"))
TUILE = 64

_compte = {"fichiers": 0}


def _sauver(img, *parties):
    chemin = os.path.join(ASSETS, *parties)
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    img.save(chemin)
    _compte["fichiers"] += 1
    return chemin


def exporter_bobo():
    """Bobo : 4 directions × 5 poses = 20 sprites 64 × 64."""
    for direction in art.DIRECTIONS:
        for pose in art.POSES:
            _sauver(art.render_bobo(direction, pose, TUILE), "sprites", "bobo",
                    f"bobo_{direction}_{pose}.png")


def exporter_ennemis():
    """Ennemis : 3 types × 2 images A/B = 6 sprites 64 × 64."""
    for kind in art.ENEMY_KINDS:
        for frame, suffixe in ((0, "a"), (1, "b")):
            _sauver(art.render_enemy(kind, frame, TUILE), "sprites", "ennemis",
                    f"{kind}_{suffixe}.png")


def exporter_objets():
    """Objets : cœurs, portail, pointes, laser, bloc, porte, levier (64 × 64)."""
    o = ("sprites", "objets")
    _sauver(art.render_core(0, TUILE), *o, "coeur_a.png")
    _sauver(art.render_core(1, TUILE), *o, "coeur_b.png")
    _sauver(art.render_exit("locked", 0, TUILE), *o, "portail_verrouille.png")
    _sauver(art.render_exit("open", 0, TUILE), *o, "portail_ouvert_a.png")
    _sauver(art.render_exit("open", 1, TUILE), *o, "portail_ouvert_b.png")
    _sauver(art.render_spikes("repos", 0, TUILE), *o, "pointes_repos.png")
    _sauver(art.render_spikes("alerte", 0, TUILE), *o, "pointes_alerte_a.png")
    _sauver(art.render_spikes("alerte", 1, TUILE), *o, "pointes_alerte_b.png")
    _sauver(art.render_spikes("sorti", 0, TUILE), *o, "pointes_sorti.png")
    _sauver(art.render_laser(True, 0, TUILE), *o, "laser_allume_a.png")
    _sauver(art.render_laser(True, 1, TUILE), *o, "laser_allume_b.png")
    _sauver(art.render_laser(False, 0, TUILE), *o, "laser_eteint.png")
    _sauver(art.render_block("h", TUILE), *o, "bloc_horizontal.png")
    _sauver(art.render_block("v", TUILE), *o, "bloc_vertical.png")
    _sauver(art.render_door(False, TUILE), *o, "porte_fermee.png")
    _sauver(art.render_door(True, TUILE), *o, "porte_ouverte.png")
    _sauver(art.render_lever(False, TUILE), *o, "levier_repos.png")
    _sauver(art.render_lever(True, TUILE), *o, "levier_active.png")


def exporter_tuiles():
    """Décor : 5 sols + 4 murs (64 × 64) de base + 3 environnements de monde (forêt, désert, volcan)."""
    for i in range(5):
        _sauver(art.render_floor(i, TUILE), "sprites", "tuiles", f"sol_{i}.png")
    for i in range(4):
        _sauver(art.render_wall(i, TUILE), "sprites", "tuiles", f"mur_{i}.png")
    for theme in ("foret", "desert", "volcan"):
        for i in range(5):
            _sauver(art.render_floor_theme(theme, i, TUILE), "sprites", "tuiles", theme, f"sol_{i}.png")
        for i in range(4):
            _sauver(art.render_wall_theme(theme, i, TUILE), "sprites", "tuiles", theme, f"mur_{i}.png")


ICONES = ("vie_pleine", "vie_vide", "flash", "coeur", "chrono", "pause", "cadenas",
          "son", "son_off", "reglages", "langue", "plein_ecran", "retour")


def exporter_ui():
    """Logo (concept A), icône d'application et icônes du HUD."""
    for nom in ICONES:
        _sauver(art.render_icon(nom, 64), "ui", "icones", f"{nom}.png")
    _sauver(art.render_logo_lockup(720, 210, "dark", True), "ui", "logo_sombre.png")
    _sauver(art.render_logo_lockup(480, 130, "light", False), "ui", "logo_clair.png")
    _sauver(art.render_logo_lockup(360, 92, "dark", False), "ui", "logo_compact.png")
    _sauver(art.render_logo_symbol("A", 256, "color"), "ui", "logo_symbole.png")
    _sauver(art.render_app_icon(512), "ui", "app_icon.png")
    _sauver(art.render_app_icon(128), "ui", "icon.png")
    # boutons de téléchargement (README / releases) — identité BOBO : pilule dégradée + icône
    b = "boutons"
    _sauver(art.render_bouton_telecharger("TÉLÉCHARGER", "WINDOWS · 111 MO"), "ui", b, "bouton_telecharger_windows_fr.png")
    _sauver(art.render_bouton_telecharger("DOWNLOAD", "WINDOWS · 111 MB"), "ui", b, "bouton_telecharger_windows_en.png")
    _sauver(art.render_bouton_telecharger("TÉLÉCHARGER", "ANDROID · APK"), "ui", b, "bouton_telecharger_android_fr.png")
    _sauver(art.render_bouton_telecharger("DOWNLOAD", "ANDROID · APK"), "ui", b, "bouton_telecharger_android_en.png")


def exporter_fx():
    """Textures d'effets (lumières radiales pour PointLight2D)."""
    _sauver(art.render_light_texture(512, 1.15), "sprites", "fx", "lumiere_radiale.png")
    _sauver(art.render_light_texture(256, 1.55), "sprites", "fx", "lumiere_flash.png")
    _sauver(art.render_halo_alpha(512, 1.5), "sprites", "fx", "halo_alpha.png")
    _sauver(art.render_vignette(512, 2.4), "sprites", "fx", "vignette.png")


def exporter_themes():
    """Ennemis & obstacles déclinés par monde (forêt / désert / volcan) — Sprites 64 × 64.
    ennemis/<theme>/<kind>_{a,b}.png (3 × 3 × 2 = 18) + objets/<theme>/… (3 × 13 = 39)."""
    for theme in at.THEMES_ORDER:
        for kind in ("patrouilleur", "chasseur", "gardien"):
            for frame, suffixe in ((0, "a"), (1, "b")):
                _sauver(at.render_ennemi_theme(theme, kind, frame, TUILE), "sprites", "ennemis", theme,
                        f"{kind}_{suffixe}.png")
        o = ("sprites", "objets", theme)
        _sauver(at.render_pointes_theme(theme, "repos", 0, TUILE), *o, "pointes_repos.png")
        _sauver(at.render_pointes_theme(theme, "alerte", 0, TUILE), *o, "pointes_alerte_a.png")
        _sauver(at.render_pointes_theme(theme, "alerte", 1, TUILE), *o, "pointes_alerte_b.png")
        _sauver(at.render_pointes_theme(theme, "sorti", 0, TUILE), *o, "pointes_sorti.png")
        _sauver(at.render_laser_theme(theme, True, 0, TUILE), *o, "laser_allume_a.png")
        _sauver(at.render_laser_theme(theme, True, 1, TUILE), *o, "laser_allume_b.png")
        _sauver(at.render_laser_theme(theme, False, 0, TUILE), *o, "laser_eteint.png")
        _sauver(at.render_bloc_theme(theme, True, TUILE), *o, "bloc_horizontal.png")
        _sauver(at.render_bloc_theme(theme, False, TUILE), *o, "bloc_vertical.png")
        _sauver(at.render_porte_theme(theme, False, TUILE), *o, "porte_fermee.png")
        _sauver(at.render_porte_theme(theme, True, TUILE), *o, "porte_ouverte.png")
        _sauver(at.render_levier_theme(theme, False, TUILE), *o, "levier_repos.png")
        _sauver(at.render_levier_theme(theme, True, TUILE), *o, "levier_active.png")


def exporter_boss():
    """Boss de fin de monde (Forêt / Désert / Volcan) : 2 images A/B (128×128)."""
    for theme in at.THEMES_ORDER:
        for frame, suffixe in ((0, "a"), (1, "b")):
            _sauver(at.render_boss_theme(theme, frame, TUILE * 2), "sprites", "boss", f"{theme}_{suffixe}.png")


def exporter_hud():
    """Icônes du HUD avec contour + ombre (lisibilité) et cœurs d'armes (pickups)."""
    for nom in ("vie_pleine", "vie_vide", "flash", "coeur", "chrono", "pause"):
        ic = art.render_icon(nom, 64)
        _sauver(art.contour_ombre(ic, padding=8, contour=3, blur=2.2), "ui", "icones", f"hud_{nom}.png")
    for kind in ("pistolet", "givre", "marteau"):
        ic = at.render_icone_arme(kind, 64)
        _sauver(art.contour_ombre(ic, padding=8, contour=3, blur=2.2), "ui", "icones", f"hud_arme_{kind}.png")
        for frame, suffixe in ((0, "a"), (1, "b")):
            _sauver(at.render_pickup_arme(kind, frame, TUILE), "sprites", "objets", f"arme_{kind}_{suffixe}.png")
    # clés à collecter (pour ouvrir le portail) : 3 mondes × 2 images + icône HUD / sélection
    for theme in ("foret", "desert", "volcan"):
        for frame, suffixe in ((0, "a"), (1, "b")):
            _sauver(at.render_cle_theme(theme, frame, TUILE), "sprites", "objets", "cles", f"cle_{theme}_{suffixe}.png")
    cle_hud = at.render_cle_theme("hud", 0, 64)
    _sauver(cle_hud, "ui", "icones", "cle.png")
    _sauver(art.contour_ombre(cle_hud, padding=8, contour=3, blur=2.2), "ui", "icones", "hud_cle.png")


def main():
    exporter_bobo()
    exporter_ennemis()
    exporter_objets()
    exporter_tuiles()
    exporter_ui()
    exporter_fx()
    exporter_themes()
    exporter_boss()
    exporter_hud()
    print(f"Assets exportes : {_compte['fichiers']} fichiers PNG dans {ASSETS}")


if __name__ == "__main__":
    main()
