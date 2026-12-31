# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — ANIMATIONS DES ENNEMIS déclinées PAR MONDE (Forêt / Désert / Volcan).
Mêmes animations de base que la planche 12 (flottement, respiration, éclat d'alerte, repos grisé) ;
chaque monde ajoute ses particules : feuilles + lucioles / sable rose + grains dorés / braises + cendres.
Exemples AVANT toute modification du code de jeu. Génère docs/designs/15-animations-ennemis-par-monde.png
Usage : python tools/gen_mockups_ennemis_mondes.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import art_themes as at
import gen_mockups_marche as gm
import gen_mockups_marche_mondes as gmm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")

TEXT = (232, 245, 255)
MUTED = (150, 168, 200)
DESC = (168, 184, 214)

CELL = 118
SPR = 98
CELL_DETAIL = 160
SPR_DETAIL = 134

font = gm.font

LUEUR = {"foret": (87, 214, 138), "desert": (255, 110, 171), "volcan": (255, 133, 61)}
ECLAT = {"foret": (140, 255, 180), "desert": (255, 176, 214), "volcan": (255, 176, 96)}

MONDES = {
    "foret": dict(
        titre="MONDE 1 · AUBE — Forêt",
        accent_txt=(140, 236, 176),
        desc=("Traînée de petites feuilles vertes + lucioles autour de l'ennemi quand il se déplace. "
              "À l'alerte du Chasseur : éclat vert et feuilles qui giclent. Le Gardien fait tourner des feuilles autour de lui."),
        puces=["feuilles vertes + lucioles", "éclat d'alerte vert", "orbite de feuilles (Gardien)"],
    ),
    "desert": dict(
        titre="MONDE 2 · CRÉPUSCULE — Désert",
        accent_txt=(255, 156, 206),
        desc=("Traînée de sable rose + grains dorés qui scintillent. "
              "À l'alerte du Chasseur : éclat rose/or et grains dorés en étoile. Le Gardien fait tourner des grains dorés."),
        puces=["sable rose + grains dorés", "éclat d'alerte rose/or", "orbite de grains dorés (Gardien)"],
    ),
    "volcan": dict(
        titre="MONDE 3 · ÉCLIPSE — Volcan",
        accent_txt=(255, 166, 96),
        desc=("Traînée de braises orange + petites cendres. "
              "À l'alerte du Chasseur : éclat orange et braises qui giclent. Le Gardien fait tourner des braises."),
        puces=["braises orange + cendres", "éclat d'alerte orange", "orbite de braises (Gardien)"],
    ),
}

# Particules : (dx, dy, taille) dans le repère du sprite (u = taille / 98)
TRAIL = {
    "foret": [(30, -16, 3.6, 25, (120, 240, 170), 0.92), (40, -6, 3.0, -30, (96, 214, 130), 0.85),
              (26, -24, 2.8, 60, (186, 255, 200), 0.80), (44, -22, 2.6, 10, (120, 240, 170), 0.65)],
    "desert": [(27, -10, 5.0, 0.34), (37, -4, 3.8, 0.24), (31, -20, 2.6, 0.90), (43, -14, 2.0, 0.72)],
    "volcan": [(30, -12, 2.1, 0.92), (40, -21, 1.7, 0.78), (36, -3, 1.5, 0.70), (27, -5, 4.6, 0.30)],
}
BURST = [(-32, -24), (34, -26), (-38, 0), (40, -6), (-24, 22), (28, 20), (2, -40), (20, -38), (-16, -34)]


def _griser(img):
    g = ImageEnhance.Color(img).enhance(0.16)
    return ImageEnhance.Brightness(g).enhance(0.72)


def _particule(cell, theme, x, y, size, u, idx=0, alpha=1.0, orbite=False):
    """Une particule du biome : feuille / luciole (forêt), sable / grain doré (désert), braise / cendre (volcan)."""
    if theme == "foret":
        if orbite:
            col, ang = ((120, 240, 170), (60, -30, 20, -55))[idx % 4]
            gmm._feuille(cell, x, y, size * u, ang, col, alpha)
        else:
            spec = TRAIL["foret"][idx % 4]
            gmm._feuille(cell, x, y, spec[2] * u, spec[3] + (0 if alpha >= 0.9 else 35), spec[4], spec[5] * alpha)
            if idx == 3:
                gmm._luciole(cell, x + 5 * u, y - 6 * u, 1.5 * u, 0.85 * alpha)
    elif theme == "desert":
        if orbite:
            gmm._etincelle(cell, x, y, size * u, (255, 214, 130) if idx % 2 == 0 else (255, 170, 210), alpha)
        else:
            spec = TRAIL["desert"][idx % 4]
            if idx % 2 == 0 and idx < 2:
                gm._halo(cell, x, y, spec[2] * u, (255, 196, 224), spec[3] * alpha, blur=spec[2] * 0.55 * u)
            else:
                gmm._etincelle(cell, x, y, spec[2] * u, (255, 206, 110) if idx == 2 else (255, 236, 180),
                               spec[3] * alpha)
    else:
        if orbite:
            gmm._braise(cell, x, y, size * u, alpha)
        else:
            spec = TRAIL["volcan"][idx % 4]
            if idx == 3:
                gm._halo(cell, x, y, spec[2] * u, (126, 104, 98), spec[3] * alpha, blur=spec[2] * 0.55 * u)
            else:
                gmm._braise(cell, x, y, spec[2] * u, spec[3] * alpha)


def vignette_ennemi(theme, kind, frame, etat, c=CELL, s=SPR):
    """etat : 'move' (Patrouilleur/Chasseur), 'alerte' (Chasseur repère Bobo), 'repos' (Chasseur),
    'gardien' (respiration du Gardien)."""
    u = s / 98.0
    cell = gmm._fond_monde(c, theme)
    cx, cy = c / 2.0, c * 0.47
    base = at.render_ennemi_theme(theme, kind, frame, s)
    w, h = base.size

    # --- transformations (purement visuelles) ---
    sx = sy = 1.0
    dy = 0.0
    rot = 0.0
    if etat == "move":
        dy = -1.8 * u if frame == 1 else 0.0
        rot = -1.5 if frame == 1 else 0.0
    elif etat == "alerte":
        sx = sy = 1.06
    elif etat == "gardien":
        if frame == 0:
            sx = sy = 0.98
        else:
            sx = sy = 1.055
    nw, nh = max(4, int(round(w * sx))), max(4, int(round(h * sy)))
    im = base.resize((nw, nh), Image.LANCZOS)
    if abs(rot) > 0.01:
        im = im.rotate(rot, resample=Image.BICUBIC, center=(nw / 2.0, nh / 2.0))
    px = cx - nw / 2.0
    py = cy - nh / 2.0 + dy

    # --- halo d'ambiance derrière l'ennemi ---
    if etat == "move":
        ha = 0.34 if frame == 0 else 0.50
        gm._halo(cell, cx, cy + 2 * u, 34 * u, LUEUR[theme], ha, blur=15 * u)
    elif etat == "alerte":
        gm._halo(cell, cx, cy, 42 * u, ECLAT[theme], 0.88, blur=17 * u)
    elif etat == "gardien":
        ha = 0.36 if frame == 0 else 0.64
        gm._halo(cell, cx, cy + 2 * u, 38 * u, LUEUR[theme], ha, blur=16 * u)
    # (repos : halo éteint)

    # --- effets du biome derrière l'ennemi ---
    if etat == "move":
        for i, spec in enumerate(TRAIL[theme]):
            if theme == "foret":
                dx, dyy, r, ang_extra, col, a = spec
                gmm._feuille(cell, cx + dx * u, cy + dyy * u, r * u, ang_extra, col, a)
                if i == 3:
                    gmm._luciole(cell, cx + (dx + 6) * u, cy + (dyy - 4) * u, 1.5 * u, 0.85)
            elif theme == "desert":
                dx, dyy, r, a = spec
                if i < 2:
                    gm._halo(cell, cx + dx * u, cy + dyy * u, r * u, (255, 196, 224), a, blur=r * 0.55 * u)
                else:
                    gmm._etincelle(cell, cx + dx * u, cy + dyy * u, r * u,
                                   (255, 206, 110) if i == 2 else (255, 236, 180), a)
            else:
                dx, dyy, r, a = spec
                if i == 3:
                    gm._halo(cell, cx + dx * u, cy + dyy * u, r * u, (126, 104, 98), a, blur=r * 0.55 * u)
                else:
                    gmm._braise(cell, cx + dx * u, cy + dyy * u, r * u, a)
    elif etat == "gardien":
        gm._anneau(cell, cx, cy + 34 * u, (30 if frame == 0 else 34) * u, 10 * u,
                   0.30 if frame == 0 else 0.52, color=LUEUR[theme], width=2)
        # 4 particules en orbite autour du Gardien
        base_ang = frame * 45.0
        for k in range(4):
            a = math.radians(base_ang + k * 90.0)
            ox = cx + math.cos(a) * 36 * u
            oy = cy + math.sin(a) * 15 * u - 4 * u
            if theme == "foret":
                gmm._feuille(cell, ox, oy, 3.0 * u, (50, -25, 30, -60)[k], (120, 240, 170) if k % 2 == 0 else (186, 255, 200), 0.92)
            elif theme == "desert":
                gmm._etincelle(cell, ox, oy, 2.4 * u, (255, 214, 130) if k % 2 == 0 else (255, 170, 210), 0.92)
            else:
                gmm._braise(cell, ox, oy, 1.9 * u, 0.92)
    elif etat == "alerte":
        for k, (dx, dyy) in enumerate(BURST):
            ox, oy = cx + dx * u, cy + dyy * u
            if theme == "foret":
                r = (3.8, 3.4, 3.2, 3.0, 2.8, 2.6, 3.4, 3.0, 2.6)[k]
                gmm._feuille(cell, ox, oy, r * u, (20, -40, 65, -15, 80, 30, -60, 45, 5)[k],
                             ((120, 240, 170), (96, 214, 130), (186, 255, 200))[k % 3], 0.95)
            elif theme == "desert":
                r = (3.0, 2.8, 2.8, 2.6, 2.4, 2.4, 2.8, 2.6, 2.2)[k]
                gmm._etincelle(cell, ox, oy, r * u, (255, 206, 110) if k % 2 == 0 else (255, 236, 180), 0.95)
            else:
                r = (2.4, 2.2, 2.2, 2.1, 2.0, 2.0, 2.2, 2.0, 1.8)[k]
                gmm._braise(cell, ox, oy, r * u, 0.95)

    # --- l'ennemi ---
    if etat == "repos":
        im2 = _griser(im)
        gm._coller(cell, im2, px, py)
    else:
        gm._coller(cell, im, px, py)

    d = ImageDraw.Draw(cell)
    if etat == "alerte":
        # « ! » jaune au-dessus de la tête
        f = font(max(16, int(round(30 * u))))
        tx, ty = cx, cy - 42 * u
        d.text((tx, ty), "!", font=f, fill=(255, 226, 120), anchor="mm", stroke_width=max(2, int(round(3 * u))),
               stroke_fill=(56, 20, 5))
    elif etat == "repos":
        f = font(max(11, int(round(14 * u))))
        d.text((cx + 26 * u, cy - 30 * u), "z z", font=f, fill=(160, 170, 198), anchor="mm")

    gmm._masque_arrondi(cell, radius=12)
    return cell.convert("RGB")


def composer():
    W = 1080
    GAUCHE = 300
    HAUT = 122
    LIGNE_H = CELL + 34 + 16

    ordre = ["foret", "desert", "volcan"]
    plan = [
        ("patrouilleur", 0, "move", "Patrouilleur A"),
        ("patrouilleur", 1, "move", "Patrouilleur B"),
        ("chasseur", 0, "alerte", "Chasseur alerte"),
        ("chasseur", 1, "repos", "Chasseur repos"),
        ("gardien", 0, "gardien", "Gardien inspire"),
        ("gardien", 1, "gardien", "Gardien expire"),
    ]
    lignes = []
    for th in ordre:
        frames = [(vignette_ennemi(th, kind, fr, etat), cap) for kind, fr, etat, cap in plan]
        lignes.append((th, frames))

    details = []
    for th in ordre:
        details.append((vignette_ennemi(th, "chasseur", 0, "alerte", c=CELL_DETAIL, s=SPR_DETAIL),
                        {"foret": "Forêt — alerte : feuilles + éclat vert",
                         "desert": "Désert — alerte : grains dorés + éclat rose",
                         "volcan": "Volcan — alerte : braises + éclat orange"}[th]))

    H = HAUT + len(ordre) * LIGNE_H + CELL_DETAIL + 34 + 16 + 8
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((24, 44), "BOBO  ·  Animations des ennemis déclinées par monde — Forêt / Désert / Volcan (exemples avant intégration)",
           font=font(19), fill=TEXT, anchor="ls")
    d.text((24, 78), "Mêmes animations que la planche 12 (flottement 0,9 s, respiration 1,3 s, éclat d'alerte + « ! », repos grisé 5 s) ; chaque monde a ses particules de biome · aucun changement de gameplay",
           font=font(12), fill=MUTED, anchor="ls")

    y = HAUT
    for th, frames in lignes:
        m = MONDES[th]
        tn = 15
        while tn > 11 and d.textlength(m["titre"], font=font(tn)) > 252:
            tn -= 1
        d.text((24, y + 18), m["titre"], font=font(tn), fill=m["accent_txt"], anchor="ls")
        mots, lignes_txt, cur = m["desc"].split(), [], ""
        for mo in mots:
            test = (cur + " " + mo).strip()
            if d.textlength(test, font=font(11.5, False)) > 250 and cur:
                lignes_txt.append(cur)
                cur = mo
            else:
                cur = test
        if cur:
            lignes_txt.append(cur)
        for li, l in enumerate(lignes_txt[:5]):
            d.text((24, y + 42 + li * 14.5), l, font=font(11.5, False), fill=DESC, anchor="ls")
        for k, b in enumerate(m["puces"]):
            d.ellipse([24, y + 120 + k * 15, 30, y + 126 + k * 15], fill=LUEUR[th])
            d.text((38, y + 129 + k * 15), b, font=font(11, False), fill=MUTED, anchor="ls")
        x = GAUCHE
        for img, cap in frames:
            sheet.paste(img, (x, y))
            fc = font(11.5, False)
            fs = 11
            while fs > 8 and d.textlength(cap, font=font(fs, False)) > CELL - 2:
                fs -= 0.5
                fc = font(fs, False)
            d.text((x + img.width / 2, y + img.height + 13), cap, font=fc, fill=MUTED, anchor="mm")
            x += img.width + 8
        y += LIGNE_H

    # détail
    tdet = "Gros plan — alerte du Chasseur"
    td = 15
    while td > 11 and d.textlength(tdet, font=font(td)) > 252:
        td -= 1
    d.text((24, y + 18), tdet, font=font(td), fill=TEXT, anchor="ls")
    mots, lignes_txt, cur = ("L'éclat dure 0,8 s : halo renforcé + « ! » jaune + particules du biome qui giclent tout autour."
                             ).split(), [], ""
    for mo in mots:
        test = (cur + " " + mo).strip()
        if d.textlength(test, font=font(11.5, False)) > 250 and cur:
            lignes_txt.append(cur)
            cur = mo
        else:
            cur = test
    if cur:
        lignes_txt.append(cur)
    for li, l in enumerate(lignes_txt[:4]):
        d.text((24, y + 42 + li * 14.5), l, font=font(11.5, False), fill=DESC, anchor="ls")
    x = GAUCHE
    for img, cap in details:
        sheet.paste(img, (x, y))
        fs = 11.5
        while fs > 8.5 and d.textlength(cap, font=font(fs, False)) > img.width - 4:
            fs -= 0.5
        d.text((x + img.width / 2, y + img.height + 13), cap, font=font(fs, False), fill=MUTED, anchor="mm")
        x += img.width + 16

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "15-animations-ennemis-par-monde.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
