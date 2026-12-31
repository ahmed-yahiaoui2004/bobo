# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — ANIMATIONS proposées pour les ennemis et les obstacles (film-strips).
Exemples AVANT toute modification du code de jeu. Génère docs/designs/12-animations-ennemis-obstacles.png
Usage : python tools/gen_mockups_animations.py
"""
import os
from PIL import Image, ImageDraw, ImageEnhance, ImageFont

import art_themes as at

FONT_DIR = r"C:\Windows\Fonts"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")

TH = "volcan"                      # thème de démonstration de la planche
EGE = (255, 133, 61)               # lueur des ennemis (volcan)
DANGER = (255, 100, 120)           # lueur danger (pointes / laser)
AMB = (255, 200, 90)
TEXT = (232, 245, 255)
MUTED = (150, 168, 200)
DIM = (100, 114, 148)
CELL = 112
SPR = 104

_fonts = {}


def font(size, bold=True):
    key = (round(size), bold)
    if key not in _fonts:
        name = "segoeuib.ttf" if bold else "segoeui.ttf"
        try:
            _fonts[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), int(round(size)))
        except Exception:
            _fonts[key] = ImageFont.load_default()
    return _fonts[key]


def _bright(img, k):
    if k == 1.0:
        return img
    rgb = ImageEnhance.Brightness(img.convert("RGB")).enhance(k).convert("RGBA")
    rgb.putalpha(img.getchannel("A"))
    return rgb


def _alpha(img, a):
    if a >= 1.0:
        return img
    out = img.copy()
    out.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    return out


def vignette(img, dy=0, scale=1.0, glow=None, glow_r=64, glow_s=0.45, bright=1.0, alpha=1.0, badge="", badge_col=AMB):
    """Vignette 112×112 : fond sombre, halo éventuel, sprite (décalage vertical / échelle / luminosité / opacité), badge texte."""
    c = Image.new("RGBA", (CELL, CELL), (12, 17, 36, 255))
    if glow is not None and glow_s > 0.0:
        at.halo(c, CELL // 2, CELL // 2 + 4, glow_r, glow, glow_s, 1.9)
    im = _bright(img, bright)
    im = _alpha(im, alpha)
    if scale != 1.0:
        s = max(4, int(round(im.width * scale)))
        im = im.resize((s, s), Image.LANCZOS)
    c.alpha_composite(im, ((CELL - im.width) // 2, (CELL - im.height) // 2 + dy))
    d = ImageDraw.Draw(c)
    if badge:
        d.text((CELL - 8, 6), badge, font=font(17), fill=badge_col, anchor="ra")
    d.rounded_rectangle([0, 0, CELL - 1, CELL - 1], radius=12, outline=(34, 46, 82), width=2)
    return c.convert("RGB")


# --- sprites sources (128 px pour la netteté de la planche) ------------------
def enn(kind, frame):
    return at.render_ennemi_theme(TH, kind, frame, SPR)


def pointes(state, frame=0):
    return at.render_pointes_theme(TH, state, frame, SPR)


def laser(on, frame=0):
    return at.render_laser_theme(TH, on, frame, SPR)


def bloc():
    return at.render_bloc_theme(TH, True, SPR)


def porte(open_):
    return at.render_porte_theme(TH, open_, SPR)


def levier(on):
    return at.render_levier_theme(TH, on, SPR)


ROWS = []


def row(nom, desc, frames):
    ROWS.append((nom, desc, frames))


# 1) Patrouilleur : flottement en boucle (0,9 s) + halo qui respire
row("Patrouilleur — flottement",
    "Il « lévite » : monte et descend de 2–3 px en boucle (0,9 s), son antenne suit, son halo respire (0,35 → 0,6).",
    [(vignette(enn("patrouilleur", f), dy=dy, glow=EGE, glow_r=66, glow_s=gs), cap) for f, dy, gs, cap in
     ((0, 0, 0.35, "0,00 s"), (1, -2, 0.48, "0,22 s"), (0, 0, 0.60, "0,45 s"), (1, 2, 0.44, "0,68 s"))])

# 2) Chasseur : flottement + œil qui pulse, éclat quand il repère Bobo, éteint au repos
row("Chasseur — flottement, alerte, repos",
    "Flottement comme le Patrouilleur. Quand il repère Bobo : éclat bref (halo ×2, « ! » au-dessus). Pendant son repos (5 s) : halo éteint, teinté grisâtre.",
    [(vignette(enn("chasseur", 0), glow=EGE, glow_r=64, glow_s=0.40), "patrouille"),
     (vignette(enn("chasseur", 1), dy=-2, glow=EGE, glow_r=64, glow_s=0.52), "flottement"),
     (vignette(enn("chasseur", 0), dy=-1, glow=(255, 170, 90), glow_r=74, glow_s=0.95, badge="!", badge_col=(255, 226, 120)), "repère Bobo : éclat"),
     (vignette(enn("chasseur", 1), glow=EGE, glow_r=40, glow_s=0.25, bright=0.66, badge="z z", badge_col=(150, 160, 190)), "repos : halo éteint")])

# 3) Gardien : respiration lourde + cœur qui pulse
row("Gardien — respiration + cœur",
    "Il enfle et se contracte légèrement (échelle 1,00 → 1,06, 1,3 s) ; le losange de poitrine et le halo pulsent plus fort.",
    [(vignette(enn("gardien", 0), scale=0.98, glow=EGE, glow_r=72, glow_s=0.38), "0,0 s"),
     (vignette(enn("gardien", 1), scale=1.05, glow=EGE, glow_r=78, glow_s=0.62), "0,4 s"),
     (vignette(enn("gardien", 1), scale=1.07, glow=(255, 170, 90), glow_r=82, glow_s=0.70, bright=1.15), "0,65 s"),
     (vignette(enn("gardien", 0), scale=1.0, glow=EGE, glow_r=72, glow_s=0.42), "1,1 s")])

# 4) Apparition d'un renfort (déjà en jeu, on la garde)
row("Apparition d'un ennemi (renfort)",
    "Comme aujourd'hui : grossit de 0,2× à 1× en 0,6 s avec fondu (halo inclus). On la conserve telle quelle.",
    [(vignette(enn("patrouilleur", 0), scale=0.3, alpha=0.35, glow=EGE, glow_r=40, glow_s=0.3), "0,0 s"),
     (vignette(enn("patrouilleur", 0), scale=0.65, alpha=0.7, glow=EGE, glow_r=56, glow_s=0.4), "0,3 s"),
     (vignette(enn("patrouilleur", 1), scale=1.0, alpha=1.0, glow=EGE, glow_r=66, glow_s=0.45), "0,6 s")])

# 5) Pointes : repos → alerte clignotante → sortie → repos
row("Pointes — cycle complet",
    "Repos (lames rentrées) → pré-alerte 0,5 s (pointes à mi-course + clignotement ambre A/B) → sortie 0,6 s (halo corail + étincelles) → repos.",
    [(vignette(pointes("repos"), glow=None), "repos"),
     (vignette(pointes("alerte", 0), glow=AMB, glow_r=60, glow_s=0.30), "alerte A"),
     (vignette(pointes("alerte", 1), glow=(255, 220, 130), glow_r=62, glow_s=0.55, bright=1.1), "alerte B (clignote)"),
     (vignette(pointes("sorti"), glow=DANGER, glow_r=68, glow_s=0.55, bright=1.08), "sorti"),
     (vignette(pointes("repos"), glow=None, bright=0.9), "repos")])

# 6) Laser : extinction → allumage → faisceau qui scintille → extinction
row("Laser — allumage / scintillement",
    "Éteint (lentille sombre) → allumé : faisceau visible + halo corail → scintillement des tirets (A/B en alternance) → éteint.",
    [(vignette(laser(False), glow=None), "éteint"),
     (vignette(laser(True, 0), glow=DANGER, glow_r=58, glow_s=0.50), "allumé A"),
     (vignette(laser(True, 1), glow=DANGER, glow_r=62, glow_s=0.68, bright=1.08), "allumé B"),
     (vignette(laser(True, 0), glow=DANGER, glow_r=58, glow_s=0.50), "allumé A"),
     (vignette(laser(False), glow=None), "éteint")])

# 7) Bloc mobile : chevrons qui « défilent »
row("Bloc mobile — chevrons qui défilent",
    "Les chevrons s'illuminent tour à tour dans le sens du déplacement (pulsation 0,6 s) ; petite lueur qui respire.",
    [(vignette(bloc(), glow=EGE, glow_r=66, glow_s=0.30, bright=1.0), "0,00 s"),
     (vignette(bloc(), glow=EGE, glow_r=66, glow_s=0.42, bright=1.14), "0,15 s"),
     (vignette(bloc(), glow=EGE, glow_r=66, glow_s=0.50, bright=1.28), "0,30 s"),
     (vignette(bloc(), glow=EGE, glow_r=66, glow_s=0.42, bright=1.14), "0,45 s")])

# 8) Porte : barreaux qui pulsent, ouverture en fondu
row("Porte — barreaux qui pulsent, ouverture",
    "Fermée : les barreaux d'énergie pulsent doucement (A/B). À l'ouverture par le levier : éclat puis fondu des barreaux (0,3 s) → porte ouverte.",
    [(vignette(porte(False), glow=EGE, glow_r=64, glow_s=0.32), "fermée A"),
     (vignette(porte(False), glow=EGE, glow_r=64, glow_s=0.50, bright=1.12), "fermée B"),
     (vignette(porte(False), glow=(255, 220, 140), glow_r=70, glow_s=0.80, bright=1.35, alpha=0.6), "ouverture (fondu)"),
     (vignette(porte(True), glow=EGE, glow_r=56, glow_s=0.22), "ouverte")])

# 9) Levier : bascule animée + halo
row("Levier — bascule animée",
    "Au contact : la poignée bascule de gauche à droite en 0,15 s (interpolation), le bouton s'allume et le halo ambre pulse.",
    [(vignette(levier(False), glow=None), "repos"),
     (vignette(levier(True), glow=AMB, glow_r=56, glow_s=0.35, bright=1.08), "bascule 0,15 s"),
     (vignette(levier(True), glow=AMB, glow_r=66, glow_s=0.62), "activé (halo)")])


def composer():
    W = 1004
    gauche = 304
    haut = 118
    ligne_h = CELL + 30 + 16
    H = haut + len(ROWS) * ligne_h + 10
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((24, 44), "BOBO  ·  Animations proposées — ennemis & obstacles (exemples avant intégration)", font=font(22), fill=TEXT, anchor="ls")
    d.text((24, 78), "Film-strips image par image · aucun changement de gameplay (vitesses, hitbox, règles identiques) · intensité « marquée » ; variante « sobre » = moitiés d'amplitude.",
           font=font(12.5, False), fill=MUTED, anchor="ls")
    for r, (nom, desc, frames) in enumerate(ROWS):
        y = haut + r * ligne_h
        tn = 15
        while tn > 11 and d.textlength(nom, font=font(tn)) > 262:
            tn -= 1
        d.text((24, y + 18), nom, font=font(tn), fill=TEXT, anchor="ls")
        # description sur plusieurs lignes
        mots, lignes, cur = desc.split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(11.5, False)) > 250 and cur:
                lignes.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            lignes.append(cur)
        for li, l in enumerate(lignes[:5]):
            d.text((24, y + 42 + li * 14.5), l, font=font(11.5, False), fill=(168, 184, 214), anchor="ls")
        for j, (img, cap) in enumerate(frames):
            x = gauche + j * (CELL + 14)
            sheet.paste(img, (x, y))
            d.text((x + CELL / 2, y + CELL + 13), cap, font=font(11.5, False), fill=MUTED, anchor="mm")
    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "12-animations-ennemis-obstacles.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
