# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — EFFETS d'obtention / disparition : armes, cœurs de soin, ombres, boss.
Exemples AVANT toute intégration dans le jeu. Génère docs/designs/22-effets-armes-coeurs.png
Usage : python tools/gen_mockups_effets_armes.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

import art
import art_themes as at
import gen_mockups_armes_boss as garm
import gen_mockups_boss as gb
import gen_mockups_marche as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")
OBJ = os.path.join(ROOT, "assets", "sprites", "objets")
UI = os.path.join(ROOT, "assets", "ui", "icones")

TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)

OR = (255, 214, 110)
GLACE = (140, 220, 255)
ORANGE = (255, 150, 70)
SOIN = (150, 240, 170)
IVOIRE = (255, 246, 220)
BLANC = (255, 255, 255)

font = gm.font
CELL = 132


# ---------------------------------------------------------------------------
#  Aides de dessin
# ---------------------------------------------------------------------------
def _fond():
    im = Image.new("RGBA", (CELL, CELL), (12, 18, 36, 255))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, CELL - 1, CELL - 1], radius=14, outline=(32, 44, 78), width=2)
    return im


def _glow(im, cx, cy, r, col, alpha):
    if alpha <= 0.01 or r <= 0.5:
        return
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=col + (int(255 * min(1.0, alpha)),))
    lay = lay.filter(ImageFilter.GaussianBlur(max(1.0, r * 0.45)))
    im.alpha_composite(lay)


def _ring(im, cx, cy, rx, ry, col, alpha, width=2, blur=0.8):
    if alpha <= 0.01:
        return
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=col + (int(255 * min(1.0, alpha)),), width=width)
    if blur:
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
    im.alpha_composite(lay)


def _losange(im, x, y, r, col, alpha=1.0, rot=0.0):
    if alpha <= 0.01 or r <= 0.3:
        return
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    pts = []
    for k in range(4):
        a = rot + k * math.pi / 2
        pts.append((x + math.cos(a) * r, y + math.sin(a) * r * 0.72))
    d.polygon(pts, fill=col + (int(255 * min(1.0, alpha)),))
    im.alpha_composite(lay)


def _etoile(im, x, y, r, col, alpha=1.0, n=4):
    if alpha <= 0.01:
        return
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    a = int(255 * min(1.0, alpha))
    for k in range(n):
        ang = k * math.pi / n
        d.line([(x - math.cos(ang) * r, y - math.sin(ang) * r), (x + math.cos(ang) * r, y + math.sin(ang) * r)],
               fill=col + (a,), width=2)
    im.alpha_composite(lay)


def _bobo(im, pose="idle", direction="down", size=66, dy=0, dx=0, alpha=1.0):
    b = art.render_bobo(direction, pose, size).convert("RGBA")
    if alpha < 1.0:
        b.putalpha(b.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(b, (int((CELL - size) / 2 + dx), int((CELL - size) / 2 + dy - 2)))


def _sprite(im, chemin, size, dx=0, dy=0, alpha=1.0):
    s = Image.open(chemin).convert("RGBA").resize((size, size), Image.LANCZOS)
    if alpha < 1.0:
        s.putalpha(s.getchannel("A").point(lambda v: int(v * alpha)))
    im.alpha_composite(s, (int((CELL - size) / 2 + dx), int((CELL - size) / 2 + dy)))


_c = {"bobo": (66, 64)}  # centre approx du sprite Bobo dans la cellule


# ---------------------------------------------------------------------------
#  Rangées d'effets
# ---------------------------------------------------------------------------
def rangee_arme_obtenue(col=OR):
    out = []
    specs = [(14, 0.85, 20, 0.95, 0.55, 3.6), (24, 0.60, 32, 0.85, 0.40, 3.0),
             (34, 0.32, 44, 0.55, 0.24, 2.6), (42, 0.12, 54, 0.28, 0.10, 2.2)]
    for i, (rr, ra, sr, sa, ga, sr_r) in enumerate(specs):
        im = _fond()
        cx, cy = CELL / 2, CELL / 2 + 2
        _glow(im, cx, cy, 46 * (1.0 - 0.14 * i), col, ga)
        _ring(im, cx, cy + 18, rr, rr * 0.42, col, ra, width=3 if i < 2 else 2)
        for k in range(10):
            ang = k * math.tau / 10 + 0.35 * i
            _losange(im, cx + math.cos(ang) * sr, cy + math.sin(ang) * sr * 0.86, sr_r * (1.0 - 0.1 * i), col, sa, rot=ang)
        _bobo(im, "idle", "down", 66)
        if i == 0:
            _glow(im, cx, cy - 4, 24, IVOIRE, 0.55)
        out.append(im.convert("RGB"))
    return out


def rangee_arme_disparait(col=OR):
    out = []
    # éclats qui s'envolent + retour du Flash (petite icône qui monte)
    specs = [(0, 16, 0.95, 4.2, 0.9), (1, 30, 0.80, 3.6, 0.6), (2, 44, 0.45, 2.8, 0.15), (3, 58, 0.18, 2.0, 0.0)]
    for i, (_, sr, sa, r0, flash_a) in enumerate(specs):
        im = _fond()
        cx, cy = CELL / 2, CELL / 2 + 2
        if i == 0:
            _glow(im, cx, cy, 34, col, 0.55)
            _ring(im, cx, cy, 22, 22, BLANC, 0.7, width=2)
        for k in range(8):
            ang = k * math.tau / 8 + 0.2
            sx = cx + math.cos(ang) * (sr + 8)
            sy = cy + math.sin(ang) * (sr + 8) * 0.82
            _losange(im, sx, sy, r0 * (1.0 - 0.1 * i), col, sa, rot=ang + i * 0.5)
        _bobo(im, "idle", "down", 66)
        if i == 3:
            ic = garm.icone("flash", 30, (255, 204, 107))
            _glow(im, cx, 26, 18, (255, 204, 107), 0.35)
            im.alpha_composite(ic, (int(cx - 15), 10))
            d = ImageDraw.Draw(im)
            d.text((cx, 46), "FLASH", font=font(9), fill=(255, 204, 107), anchor="mm", stroke_width=2, stroke_fill=(4, 7, 16))
        out.append(im.convert("RGB"))
    return out


def rangee_changement():
    out = []
    specs = [
        (OR, 26, 0.75, GLACE, 12, 0.85),
        (OR, 40, 0.50, GLACE, 24, 0.65),
        (OR, 52, 0.25, GLACE, 36, 0.40),
        (OR, 62, 0.10, GLACE, 44, 0.18),
    ]
    for i, (c_old, sr_old, sa_old, c_new, sr_new, sa_new) in enumerate(specs):
        im = _fond()
        cx, cy = CELL / 2, CELL / 2 + 2
        _glow(im, cx, cy, 44 * (1.0 - 0.13 * i), c_new, 0.25 + 0.12 * i)
        for k in range(7):
            ang = k * math.tau / 7 + 0.3
            _losange(im, cx + math.cos(ang) * (sr_old + 6), cy + math.sin(ang) * (sr_old + 6) * 0.84, 3.4 - 0.3 * i, c_old, sa_old, rot=ang + i * 0.4)
        for k in range(9):
            ang = k * math.tau / 9 + 0.5 * i
            _etoile(im, cx + math.cos(ang) * sr_new, cy + math.sin(ang) * sr_new * 0.86, 3.2, c_new, sa_new, n=3)
        _ring(im, cx, cy + 18, sr_new * 0.8, sr_new * 0.34, c_new, sa_new, width=2)
        _bobo(im, "idle", "down", 66)
        out.append(im.convert("RGB"))
    return out


def rangee_coeur_soin():
    out = []
    for i in range(4):
        im = _fond()
        cx, cy = CELL / 2, CELL / 2 + 2
        if i == 0:
            _glow(im, cx, cy, 30, SOIN, 0.50)
            _ring(im, cx, cy + 18, 14, 6, SOIN, 0.85, width=3)
            _sprite(im, os.path.join(OBJ, "coeur_a.png"), 40, dy=-30)
        elif i == 1:
            _glow(im, cx, cy, 40, SOIN, 0.38)
            _ring(im, cx, cy + 18, 24, 10, SOIN, 0.60, width=2)
            _sprite(im, os.path.join(OBJ, "coeur_a.png"), 30, dy=-44, alpha=0.7)
            _etoile(im, cx - 28, cy - 18, 5, SOIN, 0.8, n=3)
            _etoile(im, cx + 28, cy - 14, 4, SOIN, 0.8, n=3)
        elif i == 2:
            _glow(im, cx, cy, 46, SOIN, 0.20)
            _ring(im, cx, cy + 18, 34, 14, SOIN, 0.32, width=2)
            for k in range(6):
                ang = k * math.tau / 6 + 0.4
                _etoile(im, cx + math.cos(ang) * 38, cy + math.sin(ang) * 34, 2.6, SOIN, 0.55, n=3)
            # cœurs de vie du HUD (le dernier se remplit)
            for k in range(3):
                ic = Image.open(os.path.join(UI, "vie_pleine.png")).convert("RGBA").resize((24, 24), Image.LANCZOS)
                im.alpha_composite(ic, (int(cx - 36 + k * 25), 8))
            _glow(im, cx + 14, 20, 14, SOIN, 0.55)
        else:
            _glow(im, cx, cy, 26, SOIN, 0.10)
            for k in range(3):
                ic = Image.open(os.path.join(UI, "vie_pleine.png")).convert("RGBA").resize((24, 24), Image.LANCZOS)
                im.alpha_composite(ic, (int(cx - 36 + k * 25), 8))
        _bobo(im, "idle", "down", 64)
        # « +1 » qui monte et s'efface
        if i in (1, 2, 3):
            dy = [0, -14, -24, -32][i]
            a = [0, 0.95, 0.65, 0.25][i]
            lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
            dl = ImageDraw.Draw(lay)
            dl.text((cx, cy + 10 + dy), "+1", font=font(19), fill=SOIN + (int(255 * a),), anchor="mm",
                    stroke_width=2, stroke_fill=(4, 7, 16, int(255 * min(1.0, a + 0.1))))
            im.alpha_composite(lay)
        out.append(im.convert("RGB"))
    return out


def rangee_coeur_apparait():
    out = []
    heart = os.path.join(OBJ, "coeur_a.png")
    # 0 apparition (halo + étincelle) · 1 flotte/pulse · 2 clignote (dernières secondes) · 3 s'éteint
    for i in range(4):
        im = _fond()
        cx, cy = CELL / 2, CELL / 2
        if i == 0:
            _glow(im, cx, cy, 34, (255, 220, 130), 0.55)
            _ring(im, cx, cy, 26, 26, (255, 236, 170), 0.6, width=2)
            _sprite(im, heart, 30, alpha=0.9)
            _etoile(im, cx, cy, 20, IVOIRE, 0.8, n=4)
        elif i == 1:
            _glow(im, cx, cy, 38, (255, 220, 130), 0.42)
            _ring(im, cx, cy, 30, 30, (255, 236, 170), 0.30, width=2)
            _sprite(im, heart, 44, dy=-2)
        elif i == 2:
            _glow(im, cx, cy, 26, (255, 220, 130), 0.22)
            _sprite(im, heart, 42, alpha=0.45)
            d = ImageDraw.Draw(im)
            d.text((cx, CELL - 18), "clignote", font=font(9, False), fill=MUTED, anchor="mm")
        else:
            _glow(im, cx, cy, 18, (255, 220, 130), 0.10)
            _sprite(im, heart, 28, alpha=0.22)
            for k in range(3):
                ang = -0.6 + k * 0.6
                _etoile(im, cx + math.sin(ang) * 18, cy - 14 - k * 4, 4, (255, 236, 170), 0.55, n=3)
        out.append(im.convert("RGB"))
    return out


def rangee_ombre_eliminee():
    out = []
    specs = [(0, 0.92, 14, 0.95), (1, 0.72, 26, 0.85), (2, 0.40, 36, 0.60), (3, 0.14, 46, 0.30)]
    for i, (_, alpha_e, sr, sa) in enumerate(specs):
        im = _fond()
        cx, cy = CELL / 2, CELL / 2 + 2
        _glow(im, cx, cy, 34, GLACE, 0.30 * (1 - 0.25 * i))
        _ring(im, cx, cy, 16 + sr * 0.7, (16 + sr * 0.7) * 0.8, GLACE, 0.55 * (1 - 0.22 * i), width=2)
        if i < 3:
            e = at.render_ennemi_theme("foret", "patrouilleur", 0, 60).convert("RGBA")
            e.putalpha(e.getchannel("A").point(lambda v: int(v * alpha_e)))
            im.alpha_composite(e, (int(cx - 30), int(cy - 32)))
        for k in range(7):
            ang = k * math.tau / 7 + 0.4
            _etoile(im, cx + math.cos(ang) * sr, cy + math.sin(ang) * sr * 0.86, 3.6 - 0.4 * i, (190, 240, 255), sa, n=3)
            if k % 2 == 0:
                _losange(im, cx + math.cos(ang + 0.5) * (sr + 6), cy + math.sin(ang + 0.5) * (sr + 6) * 0.84, 2.6, (120, 240, 170), sa * 0.8, rot=ang)
        if i == 0:
            _glow(im, cx, cy, 20, IVOIRE, 0.55)
            _etoile(im, cx, cy, 22, IVOIRE, 0.9, n=5)
        out.append(im.convert("RGB"))
    return out


def rangee_boss_touche():
    out = []
    for i in range(4):
        im = _fond()
        cx, cy = CELL / 2, CELL / 2 - 2
        boss = gb.render_boss("desert", 0, size=78).convert("RGBA")
        if i == 0:
            r, g, b, a = boss.split()
            rgb = Image.merge("RGB", (r, g, b))
            rgb = Image.blend(rgb, Image.new("RGB", boss.size, (255, 255, 255)), 0.45)
            boss = Image.merge("RGBA", (*rgb.split(), a))
        im.alpha_composite(boss, (int(cx - 39), int(cy - 40)))
        # pips du boss en bas : 4 au départ (2 pleins, 2 vides) → le 2e plein se vide au frame 2
        for k in range(4):
            px = cx - 33 + k * 22
            plein = k < (2 if i < 2 else 1)
            col = (255, 156, 206)
            pts = [(px, 116 - 7), (px + 7, 116), (px, 116 + 7), (px - 7, 116)]
            if plein:
                ImageDraw.Draw(im).polygon(pts, fill=col, outline=(4, 7, 16))
            else:
                ImageDraw.Draw(im).polygon(pts, fill=(12, 18, 34), outline=col)
        if i == 0:
            _etoile(im, cx + 16, cy - 8, 18, IVOIRE, 0.9, n=5)
            _glow(im, cx + 16, cy - 8, 16, IVOIRE, 0.6)
        elif i == 1:
            _ring(im, cx + 16, cy - 8, 26, 26, (255, 236, 170), 0.55, width=2)
            for k in range(6):
                ang = k * math.tau / 6
                _etoile(im, cx + 16 + math.cos(ang) * 24, cy - 8 + math.sin(ang) * 24, 3, (255, 220, 160), 0.7, n=3)
        elif i == 2:
            # le pip qui se casse (étincelles au-dessus du 2e losange)
            _etoile(im, cx - 11, 104, 10, IVOIRE, 0.85, n=4)
            _glow(im, cx - 11, 104, 10, IVOIRE, 0.4)
        else:
            for k in range(3):
                _etoile(im, cx - 11 + k * 7, 100 - k * 5, 3, (255, 220, 160), 0.4, n=3)
        out.append(im.convert("RGB"))
    return out


ROWS = [
    dict(titre="Arme obtenue (ex. Pistolet ; idem Givre / Marteau)",
         desc="Anneau de la couleur de l'arme qui s'étend autour de Bobo + 10 losanges-étincelles qui giclent + halo doré sur Bobo (0,35 s). HUD : le chip d'arme apparaît avec un pop (0,7× → 1,1× → 1,0× en 0,2 s) + éclat blanc.",
         frames=[("0 ms", None), ("80 ms", None), ("170 ms", None), ("280 ms", None)],
         imgs=rangee_arme_obtenue()),
    dict(titre="Arme disparaît (fin du temps ou des utilisations)",
         desc="Flash blanc bref + 8 éclats de la couleur de l'arme qui s'envolent et s'éteignent (0,35 s) ; l'icône FLASH remonte au-dessus de Bobo (retour au pouvoir de base). HUD : le chip se réduit et s'efface ; la jauge FLASH reprend sa place avec un petit pop.",
         frames=[("0 ms", None), ("90 ms", None), ("180 ms", None), ("300 ms", None)],
         imgs=rangee_arme_disparait()),
    dict(titre="Changement d'arme (ex. Pistolet → Givre)",
         desc="L'ancienne arme part en éclats courts (0,2 s) pendant que la nouvelle arrive : halo + 9 étoiles de givre + anneau bleu-blanc ; le chip HUD fait un pop de la nouvelle couleur.",
         frames=[("0 ms", None), ("70 ms", None), ("140 ms", None), ("220 ms", None)],
         imgs=rangee_changement()),
    dict(titre="Cœur de soin ramassé (+1 vie)",
         desc="Halo vert-ivoire + anneau au sol + 6 étoiles « + » ; un « +1 » monte au-dessus de Bobo et s'efface (0,5 s). HUD : le cœur de vie vide se remplit avec un pop + halo vert (0,25 s).",
         frames=[("0 ms", None), ("100 ms", None), ("200 ms", None), ("340 ms", None)],
         imgs=rangee_coeur_soin()),
    dict(titre="Cœur de soin : apparaît → clignote → s'éteint",
         desc="Apparition : halo + anneau bref et petite étoile (0,25 s). Ensuite il flotte (oscille de ±2 px) et pulse. Dans les 3 dernières secondes : clignote (opacité 45 %). S'il n'est pas pris : rétrécit et s'éteint avec 3 étincelles (0,3 s).",
         frames=[("apparaît", None), ("flotte / pulse", None), ("clignote", None), ("s'éteint", None)],
         imgs=rangee_coeur_apparait()),
    dict(titre="Ombre éliminée (Pistolet / Marteau)",
         desc="Éclat blanc + onde bleue + 7 étoiles + fragments de biome (feuilles / grains / braises) ; l'ombre blanchit et se dissout en 0,3 s. Même principe pour une ombre poussée dans un mur.",
         frames=[("0 ms", None), ("80 ms", None), ("170 ms", None), ("280 ms", None)],
         imgs=rangee_ombre_eliminee()),
    dict(titre="Boss touché (Flash / Pistolet / Marteau)",
         desc="Éclat à l'impact + onde + 6 étincelles ; le boss blanchit brièvement (déjà prévu). HUD : le losange de vie qui vient d'être perdu éclate en 4 étincelles puis reste vide (les PV restants restent à gauche).",
         frames=[("impact", None), ("onde", None), ("pip qui casse", None), ("repos", None)],
         imgs=rangee_boss_touche()),
]


def composer():
    W = 1080
    GAUCHE = 20
    X_FRAMES = 296
    GAP = 8
    LIGNE = CELL + 42
    HAUT = 118
    FOOT = 150
    H = HAUT + len(ROWS) * LIGNE + FOOT + 16

    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((GAUCHE, 42), "BOBO  ·  Effets d'obtention & de disparition — armes, cœurs, ombres, boss (exemples avant intégration)",
           font=font(20), fill=TEXT, anchor="ls")
    d.text((GAUCHE, 76), "Film-strips image par image · purement visuels (aucun changement de règles, dégâts, chronos ni commandes) · 'cols' : durée totale de chaque effet entre 0,2 et 0,5 s",
           font=font(11.5), fill=MUTED, anchor="ls")

    def _wrap(txt, fnt, larg, max_l=6):
        mots, out_l, cur = txt.split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=fnt) > larg and cur:
                out_l.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            out_l.append(cur)
        return out_l[:max_l]

    y = HAUT
    for r in ROWS:
        t_lignes = _wrap(r["titre"], font(13.5), 264, 2)
        for i, l in enumerate(t_lignes):
            d.text((GAUCHE, y + 13 + i * 16), l, font=font(13.5), fill=TEXT, anchor="ls")
        l2 = _wrap(r["desc"], font(10.5, False), 264, 8)
        y0 = y + 30 + len(t_lignes) * 16
        for i, l in enumerate(l2[:6]):
            d.text((GAUCHE, y0 + i * 13.5), l, font=font(10.5, False), fill=DESC, anchor="ls")
        for j, (img, (cap, _)) in enumerate(zip(r["imgs"], r["frames"])):
            x = X_FRAMES + j * (CELL + GAP)
            sheet.paste(img, (x, y + 8))
            d.text((x + CELL / 2, y + 8 + CELL + 12), cap, font=font(10.5, False), fill=MUTED, anchor="mm")
        y += LIGNE

    d.rounded_rectangle([GAUCHE, y + 2, W - GAUCHE, y + 2 + FOOT - 10], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((GAUCHE + 20, y + 24), "Notes proposées", font=font(15), fill=TEXT, anchor="ls")
    puces = [
        "Couleurs des effets : arme = sa couleur (Pistolet or, Givre bleu glacé, Marteau orange) ; cœur de soin = vert-ivoire ; ombre éliminée = bleu + particules du biome ; boss touché = blanc-ivoire.",
        "Sons : réutiliser les sons existants (coeur, flash_pret, clic) ; 2 nouveaux SFX courts proposés : « arme_obtenue » (arpège montant) et « arme_fin » (descente + éclat) — à valider.",
        "Tous ces effets sont dessinés en procédural (mêmes techniques que EffetsBiome : cercles, losanges, étoiles, halos) — 0 nouvel asset PNG nécessaire.",
        "Aucune règle modifiée : ce sont uniquement des retours visuels/sonores sur des événements déjà existants ou prévus (obtention d'arme, fin d'arme, soin, apparition/expiration d'un cœur, ombre éliminée, boss touché).",
        "Maquette seule : aucun code de jeu modifié pour l'instant (planches 17 à 22 en attente de validation).",
    ]
    for i, p in enumerate(puces):
        d.text((GAUCHE + 24, y + 48 + i * 19), "•  " + p, font=font(10.5, False), fill=DESC, anchor="ls")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "22-effets-armes-coeurs.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
