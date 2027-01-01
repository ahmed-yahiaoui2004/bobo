# -*- coding: utf-8 -*-
"""Maquettes — HUD SANS PANNEAU : plus de grand panneau bleu, plus de cadre/nom de boss, contour + ombre pour la lisibilité.
Exemples AVANT toute intégration dans le jeu. Génère docs/designs/21-hud-sans-panneau.png
Usage : python tools/gen_mockups_hud_sans_panneau.py
"""
import os

from PIL import Image, ImageDraw, ImageFilter

import gen_mockups_armes_boss as garm
import gen_mockups_marche as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")
CAP = os.path.join(ROOT, "docs", "captures")

TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)
AMB = (255, 199, 87)
AMB_TXT = (255, 204, 107)
ROUGE = (255, 90, 110)
COLS = {"pistolet": (255, 214, 110), "givre": (140, 220, 255), "marteau": (255, 150, 70)}
NOMS = {"pistolet": "PISTOLET", "givre": "GIVRE", "marteau": "MARTEAU"}
MAX_STAGE = {"pistolet": 2, "givre": 1, "marteau": 1}
ACC = {"foret": (140, 236, 176), "desert": (255, 156, 206), "volcan": (255, 166, 96)}
OMBRE = (4, 7, 16)

font = gm.font
_icones = {}


def icone_png(nom):
    if nom not in _icones:
        _icones[nom] = Image.open(os.path.join(ROOT, "assets", "ui", "icones", nom + ".png")).convert("RGBA")
    return _icones[nom]


# ---------------------------------------------------------------------------
#  Éléments avec contour sombre + ombre portée douce (lisibilité sur tous fonds)
# ---------------------------------------------------------------------------
def pose_icone(im, src, x, y, size, contour=2, ombre=True):
    """Colle une icône (nom de PNG ou Image RGBA) avec contour sombre ~2 px + ombre douce."""
    base = icone_png(src) if isinstance(src, str) else src
    ic = base.resize((int(round(size)), int(round(size))), Image.LANCZOS)
    a = ic.getchannel("A")
    if contour > 0:
        a_out = a.filter(ImageFilter.MaxFilter(2 * contour + 1)).filter(ImageFilter.GaussianBlur(0.6))
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        col = Image.new("RGBA", ic.size, OMBRE + (255,))
        col.putalpha(a_out.point(lambda v: int(v * 0.92)))
        lay.alpha_composite(col, (int(round(x - contour)), int(round(y - 1))))
        im.alpha_composite(lay)
    if ombre:
        a_sh = a.filter(ImageFilter.GaussianBlur(2.2)).point(lambda v: int(v * 0.55))
        lay2 = Image.new("RGBA", im.size, (0, 0, 0, 0))
        col2 = Image.new("RGBA", ic.size, (2, 4, 10, 255))
        col2.putalpha(a_sh)
        lay2.alpha_composite(col2, (int(round(x + 1)), int(round(y + 2))))
        im.alpha_composite(lay2)
    im.alpha_composite(ic, (int(round(x)), int(round(y))))


def texte(im, xy, txt, fnt, fill, anchor="lm", contour=2, ombre=True):
    """Texte avec contour sombre + ombre douce (lisible sur fond clair comme sombre)."""
    if ombre:
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        dl = ImageDraw.Draw(lay)
        dl.text((xy[0] + 1.5, xy[1] + 2), txt, font=fnt, fill=(2, 4, 10, 210), anchor=anchor,
                stroke_width=contour, stroke_fill=(2, 4, 10, 210))
        lay = lay.filter(ImageFilter.GaussianBlur(1.3))
        im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    d.text(xy, txt, font=fnt, fill=fill, anchor=anchor, stroke_width=contour, stroke_fill=OMBRE + (255,))


def jauge(im, x, y, w, h, frac, col, r=None):
    """Petite jauge (fond sombre + bord sombre + remplissage coloré), sans panneau autour."""
    r = h // 2 if r is None else r
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    dl.rounded_rectangle([x - 1, y - 1, x + w + 1, y + h + 2], radius=r + 1, fill=(2, 4, 10, 170))
    lay = lay.filter(ImageFilter.GaussianBlur(1.6))
    im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([x, y, x + w, y + h], radius=r, fill=(14, 22, 42), outline=OMBRE, width=2)
    remp = int((w - 6) * max(0.0, min(1.0, frac)))
    if remp > 3:
        d.rounded_rectangle([x + 3, y + 3, x + 3 + remp, y + h - 3], radius=max(1, r - 2), fill=col)


def _diamant(d, cx, cy, r, col, plein=True, contour=2):
    pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    if plein:
        d.polygon(pts, fill=OMBRE)
        pts2 = [(cx, cy - r + contour), (cx + r - contour, cy), (cx, cy + r - contour), (cx - r + contour, cy)]
        d.polygon(pts2, fill=col)
        d.polygon([(cx - r * 0.32, cy - r * 0.34), (cx + r * 0.32, cy - r * 0.34), (cx, cy + r * 0.22)], fill=(255, 255, 255))
    else:
        d.polygon(pts, fill=OMBRE)
        pts2 = [(cx, cy - r + contour), (cx + r - contour, cy), (cx, cy + r - contour), (cx - r + contour, cy)]
        d.polygon(pts2, fill=(10, 15, 28))


def pips_boss(im, cx, y, pv, pv_max, col, r=9.0, gap=24.0, sc=1.0):
    """Icônes de vie du boss : losanges pleins (PV restants) / vides, centrés — sans cadre ni nom."""
    r = r * sc
    gap = gap * sc
    total = (pv_max - 1) * gap
    x0 = cx - total / 2.0
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    for k in range(pv_max):
        px = x0 + k * gap
        dl.ellipse([px - r * 1.15, y + 2 - r * 1.15, px + r * 1.15, y + 4 + r * 1.15], fill=(2, 4, 10, 150))
    lay = lay.filter(ImageFilter.GaussianBlur(2.4))
    im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    for k in range(pv_max):
        px = x0 + k * gap
        if k < pv:  # les PV restants sont à gauche
            _diamant(d, px, y, r, col, plein=True, contour=max(2, int(round(2.2 * sc))))
        else:
            _diamant(d, px, y, r, col, plein=False, contour=max(2, int(round(2.2 * sc))))
            # liseré couleur du boss autour du losange vide
            pts = [(px, y - r + 3), (px + r - 3, y), (px, y + r - 3), (px - r + 3, y)]
            d.line(pts + [pts[0]], fill=col + (235,), width=max(1, int(round(1.6 * sc))))


def _fleche_gauche(d, x, y, s):
    d.polygon([(x, y), (x + s, y - s * 0.62), (x + s, y + s * 0.62)], fill=OMBRE)
    d.polygon([(x + 1.5, y), (x + s - 2, y - s * 0.42), (x + s - 2, y + s * 0.42)], fill=COLS["pistolet"])


def _fleche_cycle(d, x, y, s, col):
    """Petite icône « changer d'arme » (deux flèches en cercle) sans fond."""
    d.arc([x - s, y - s, x + s, y + s], 200, 330, fill=OMBRE, width=4)
    d.arc([x - s, y - s, x + s, y + s], 20, 150, fill=OMBRE, width=4)
    d.arc([x - s, y - s, x + s, y + s], 200, 330, fill=col, width=2)
    d.arc([x - s, y - s, x + s, y + s], 20, 150, fill=col, width=2)


def _arme_landscape(im, x, kind, mode, valeur, w=330, dy=0):
    """Arme en paysage sans panneau : icône + nom + jauge (temps ou utilisations) + pépites, avec contour/ombre."""
    col = COLS[kind]
    if mode == "boss" and valeur <= 10:
        col = ROUGE
    ic = garm.icone(kind, 30, COLS[kind])
    # contour sombre de l'icône d'arme
    a = ic.getchannel("A")
    a_out = a.filter(ImageFilter.MaxFilter(5))
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    c = Image.new("RGBA", ic.size, OMBRE + (255,))
    c.putalpha(a_out.point(lambda v: int(v * 0.92)))
    lay.alpha_composite(c, (x - 2, 21 + dy))
    im.alpha_composite(lay)
    im.alpha_composite(ic, (x, 23 + dy))
    tx = x + 40
    texte(im, (tx, 26 + dy), NOMS[kind], font(12.5), TEXT, "lm")
    if mode == "stage":
        total = MAX_STAGE[kind]
        reste = int(valeur)
        texte(im, (tx, 42 + dy), "%d utilisation%s restante%s" % (reste, "" if reste <= 1 else "s", "" if reste <= 1 else "s"),
              font(9, False), DESC, "lm", contour=1)
        for k in range(total):
            cx = x + w - 12 - k * 22
            lay2 = Image.new("RGBA", im.size, (0, 0, 0, 0))
            dl2 = ImageDraw.Draw(lay2)
            dl2.ellipse([cx - 9, 36 + dy - 9, cx + 9, 36 + dy + 10], fill=(2, 4, 10, 150))
            lay2 = lay2.filter(ImageFilter.GaussianBlur(1.8))
            im.alpha_composite(lay2)
            _diamant(ImageDraw.Draw(im), cx, 37 + dy, 8, COLS[kind], plein=k < reste, contour=2)
    else:
        sec = int(round(valeur))
        texte(im, (x + w - 10, 28 + dy), "%d:%02d" % (sec // 60, sec % 60), font(19), col, "rm")
        jauge(im, tx, 37 + dy, max(40, x + w - 10 - tx), 7, float(valeur) / 60.0, col, r=3)
    return x + w


# ---------------------------------------------------------------------------
#  HUD paysage / portrait SANS panneau
# ---------------------------------------------------------------------------
def hud_paysage(arme=None, boss=None, vies=3, vies_max=3, coeurs=2, coeurs_max=4, flash=0.72, temps=52.0, boss_pv=None):
    W = 1280
    H = 104 if boss is not None else 76
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    # vies (mêmes positions/tailles)
    for i in range(vies_max):
        pose_icone(im, "vie_pleine" if i < vies else "vie_vide", 36 + i * 34, 21, 30)
    # icône d'arme (FLASH), nom, jauge
    pose_icone(im, "flash", 214, 21, 30)
    texte(im, (250, 22), "FLASH", font(9), AMB_TXT, "lm")
    jauge(im, 250, 30, 124, 16, flash, AMB if flash > 0.2 else ROUGE)
    # compteur de cœurs jaunes
    pose_icone(im, "coeur", 404, 19, 34)
    texte(im, (442, 37), "%d / %d" % (coeurs, coeurs_max), font(22), (232, 245, 255), "lm")
    # arme obtenue (sans panneau)
    if arme is not None:
        _arme_landscape(im, 560, arme[0], arme[1], arme[2], w=330)
    # chrono
    pose_icone(im, "chrono", 920, 21, 30)
    texte(im, (956, 37), "%02d:%02d" % (int(temps) // 60, int(temps) % 60), font(22), (232, 245, 255), "lm")
    # bouton pause : on GARDE son cercle + zone tactile, avec une ombre douce derrière
    px = W - 56
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    dl.ellipse([px - 22, 36 - 20, px + 22, 36 + 24], fill=(2, 4, 10, 150))
    lay = lay.filter(ImageFilter.GaussianBlur(3.0))
    im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    d.ellipse([px - 19, 36 - 19, px + 19, 36 + 19], fill=(10, 18, 41), outline=(0, 184, 214), width=2)
    pose_icone(im, "pause", px - 12, 24, 24)
    # barre du boss : uniquement ses icônes de vie, centrées sous le HUD
    if boss is not None:
        pv, pv_max, acc = boss
        pips_boss(im, 640, 81, pv, pv_max, acc)
    return im


def hud_portrait(arme=None, boss=None, vies=3, vies_max=3, coeurs=2, coeurs_max=4, flash=0.72, temps=52.0):
    W = 720
    H = 104 if boss is not None else 76
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    for i in range(vies_max):
        pose_icone(im, "vie_pleine" if i < vies else "vie_vide", 24 + i * 30, 23, 26)
    # emplacement du pouvoir actif (FLASH ou arme) : icône + nom + jauge
    if arme is None:
        pose_icone(im, "flash", 124, 20, 26)
        texte(im, (154, 24), "FLASH", font(9), AMB_TXT, "lm")
        col_j, frac = AMB if flash > 0.2 else ROUGE, flash
    else:
        kind, mode, valeur = arme
        col_j = COLS[kind]
        ic = garm.icone(kind, 26, COLS[kind])
        a = ic.getchannel("A")
        a_out = a.filter(ImageFilter.MaxFilter(5))
        lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
        c = Image.new("RGBA", ic.size, OMBRE + (255,))
        c.putalpha(a_out.point(lambda v: int(v * 0.92)))
        lay.alpha_composite(c, (122, 19))
        im.alpha_composite(lay)
        im.alpha_composite(ic, (124, 20))
        if mode == "stage":
            lib = "%s ×%d" % (NOMS[kind], int(valeur))
            frac = float(valeur) / MAX_STAGE[kind]
        else:
            lib = "%s %d:%02d" % (NOMS[kind], int(valeur) // 60, int(valeur) % 60)
            frac = float(valeur) / 60.0
            if valeur <= 10:
                col_j = ROUGE
        texte(im, (154, 24), lib, font(8.5), col_j, "lm", contour=1)
    jauge(im, 154, 32, 92, 14, frac, col_j)
    # cœurs jaunes
    pose_icone(im, "coeur", 272, 22, 28)
    texte(im, (306, 37), "%d / %d" % (coeurs, coeurs_max), font(21), (232, 245, 255), "lm")
    # chrono
    pose_icone(im, "chrono", 424, 23, 26)
    texte(im, (456, 37), "%02d:%02d" % (int(temps) // 60, int(temps) % 60), font(21), (232, 245, 255), "lm")
    # pause (cercle conservé)
    px = W - 56
    lay = Image.new("RGBA", im.size, (0, 0, 0, 0))
    dl = ImageDraw.Draw(lay)
    dl.ellipse([px - 22, 36 - 20, px + 22, 36 + 24], fill=(2, 4, 10, 150))
    lay = lay.filter(ImageFilter.GaussianBlur(3.0))
    im.alpha_composite(lay)
    d = ImageDraw.Draw(im)
    d.ellipse([px - 19, 36 - 19, px + 19, 36 + 19], fill=(10, 18, 41), outline=(0, 184, 214), width=2)
    pose_icone(im, "pause", px - 12, 24, 24)
    if boss is not None:
        pv, pv_max, acc = boss
        pips_boss(im, 360, 81, pv, pv_max, acc, r=8.0, gap=22.0, sc=0.92)
    return im


def _scene_landscape(src, h_src, hud, w_out=1240):
    bg = Image.open(os.path.join(CAP, src)).convert("RGB").crop((0, 76, 1280, 76 + h_src))
    full = Image.new("RGBA", (1280, h_src), (0, 0, 0, 255))
    full.paste(bg, (0, 0))
    full.alpha_composite(hud, (0, 0))
    return full.resize((w_out, int(round(h_src * w_out / 1280.0))), Image.LANCZOS).convert("RGB")


def _scene_portrait(src, box, hud, w_out=612):
    bg = Image.open(os.path.join(CAP, src)).convert("RGB")
    crop = bg.crop(box)
    full = Image.new("RGBA", crop.size, (0, 0, 0, 255))
    full.paste(crop, (0, 0))
    full.alpha_composite(hud, (0, 0))
    return full.resize((w_out, int(round(crop.height * w_out / 720.0))), Image.LANCZOS).convert("RGB")


def _panneau_lisibilite(w, h, fond):
    """Mini panneau de démo : éléments du HUD posés sur un fond donné (clair ou sombre)."""
    im = Image.new("RGBA", (w, h), fond + (255,))
    # rangée 1 : vie + cœur + compteur + chrono + pause
    pose_icone(im, "vie_pleine", 12, 10, 26)
    pose_icone(im, "coeur", 44, 8, 28)
    texte(im, (78, 23), "2 / 4", font(19), (240, 248, 255), "lm")
    pose_icone(im, "chrono", w - 196, 11, 26)
    texte(im, (w - 166, 23), "00:52", font(19), (240, 248, 255), "lm")
    px = w - 42
    d = ImageDraw.Draw(im)
    d.ellipse([px - 17, 24 - 17, px + 17, 24 + 17], fill=(10, 18, 41), outline=(0, 184, 214), width=2)
    pose_icone(im, "pause", px - 11, 13, 22)
    # rangée 2 : flash + jauge + arme (chrono) + pips du boss
    pose_icone(im, "flash", 12, 58, 24)
    texte(im, (42, 61), "FLASH", font(9), AMB_TXT, "lm", contour=1)
    jauge(im, 42, 69, 84, 13, 0.7, AMB)
    _arme_landscape(im, 146, "pistolet", "boss", 47, w=152, dy=44)
    pips_boss(im, w - 50, 84, 2, 4, (255, 156, 206), r=8.0, gap=18.0, sc=0.9)
    d2 = ImageDraw.Draw(im)
    d2.rounded_rectangle([0, 0, w - 1, h - 1], radius=12, outline=(40, 54, 92), width=2)
    return im.convert("RGB")


def composer():
    W = 1280
    M = 20
    y = 108
    FOND = (10, 14, 30)

    hud1 = hud_paysage(vies=3, coeurs=2, coeurs_max=4, flash=0.72, temps=52.0)
    img1 = _scene_landscape("env_foret.png", 224, hud1)
    hud2 = hud_paysage(arme=("pistolet", "boss", 47), boss=(2, 4, ACC["desert"]), vies=2, coeurs=0, coeurs_max=0, flash=0.55, temps=31.0)
    img2 = _scene_landscape("env_desert.png", 250, hud2)
    hud3 = hud_portrait(arme=("pistolet", "stage", 1), vies=3, coeurs=1, coeurs_max=4, flash=0.8, temps=74.0)
    img3 = _scene_portrait("j8_jeu_portrait.png", (0, 76, 720, 76 + 222), hud3)
    hud4 = hud_portrait(arme=("marteau", "boss", 30), boss=(3, 5, ACC["volcan"]), vies=2, coeurs=0, coeurs_max=0, flash=0.6, temps=18.0)
    img4 = _scene_portrait("env_volcan.png", (280, 76, 1000, 76 + 222), hud4)

    y += 26 + img1.height + 28
    y_port = 0
    # calcul de la hauteur totale
    y_port = y + 0
    y += 0
    y_after_port = 0
    y_total = 108
    y_total += 26 + img1.height + 28
    y_total += 26 + img2.height + 28
    y_total += 26 + img3.height + 30
    y_total += 26 + 118 + 26
    y_foot = y_total
    FOOT_H = 150
    H = y_foot + FOOT_H + 16

    sheet = Image.new("RGB", (W, H), FOND)
    d = ImageDraw.Draw(sheet)
    d.text((M, 42), "BOBO  ·  HUD sans panneau — proposition (paysage + portrait, stages normaux + arènes de boss)",
           font=font(23), fill=TEXT, anchor="ls")
    d.text((M, 70), "Panneau bleu supprimé · éléments conservés aux mêmes positions/tailles · barre du boss = uniquement ses icônes de vie (pleines / vides) centrées",
           font=font(12), fill=MUTED, anchor="ls")
    d.text((M, 88), "Lisibilité : contour sombre ~2 px + ombre portée douce sur toutes les icônes, jauges et textes · aucune logique, dégâts, chrono ni commande modifiés",
           font=font(12), fill=MUTED, anchor="ls")

    yy = 108
    d.text((M, yy + 14), "1 · Stage normal — paysage (1280×720) : plus de panneau bleu", font=font(15), fill=(255, 214, 110), anchor="ls")
    d.text((M + 520, yy + 14), "cœurs de vie · FLASH + jauge · cœurs 2/4 · chrono 00:52 · pause (cercle conservé)", font=font(10.5, False), fill=MUTED, anchor="ls")
    sheet.paste(img1, (M, yy + 26))
    yy += 26 + img1.height + 28
    d.text((M, yy + 14), "2 · Arène de boss — paysage : arme obtenue (PISTOLET 0:47) + icônes de vie du boss seules (2/4), centrées", font=font(15), fill=(255, 166, 96), anchor="ls")
    d.text((M + 760, yy + 14), "ni cadre orange, ni fond, ni nom du boss", font=font(10.5, False), fill=MUTED, anchor="ls")
    sheet.paste(img2, (M, yy + 26))
    yy += 26 + img2.height + 28

    d.text((M, yy + 14), "3 · Stage normal — portrait (720×1280)", font=font(15), fill=(255, 214, 110), anchor="ls")
    d.text((648, yy + 14), "4 · Arène de boss — portrait", font=font(15), fill=(255, 166, 96), anchor="ls")
    sheet.paste(img3, (M, yy + 26))
    sheet.paste(img4, (648, yy + 26))
    d.text((M, yy + 26 + img3.height + 7), "« PISTOLET ×1 » dans l'emplacement FLASH (icône + nom + jauge) ; à la fin → FLASH", font=font(10.5, False), fill=MUTED, anchor="ls")
    d.text((648, yy + 26 + img4.height + 7), "« MARTEAU 0:30 » + 5 icônes de vie du boss (3 pleines, 2 vides) centrées dessous", font=font(10.5, False), fill=MUTED, anchor="ls")
    yy += 26 + img3.height + 30

    # --- lisibilité sur 3 fonds ---
    d.text((M, yy + 14), "5 · Lisibilité — mêmes éléments posés sur 3 fonds (sombre / vert clair éclairé / orange volcan)", font=font(15), fill=TEXT, anchor="ls")
    fonds = [((16, 22, 44), "fond sombre (nuit)"), ((64, 150, 96), "vert clair (forêt éclairée)"), ((196, 120, 52), "orange clair (volcan éclairé)")]
    pan_w = 404
    for i, (col, lab) in enumerate(fonds):
        px = M + i * (pan_w + 14)
        pan = _panneau_lisibilite(pan_w, 118, col)
        sheet.paste(pan, (px, yy + 26))
        d.text((px + 4, yy + 26 + 118 + 14), lab + " — contour sombre + ombre douce", font=font(10.5, False), fill=MUTED, anchor="ls")
    yy += 26 + 118 + 26

    # --- règles ---
    d.rounded_rectangle([M, y_foot, W - M, y_foot + FOOT_H], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((M + 20, y_foot + 22), "Règles de la modification (à valider)", font=font(15), fill=TEXT, anchor="ls")
    puces = [
        "Panneau du joueur : suppression du grand fond bleu arrondi et de sa bordure ; restent aux mêmes positions et tailles les cœurs de vie, l'icône d'arme + nom + jauge, le compteur de cœurs jaunes, le chrono et le bouton pause (cercle + zone tactile).",
        "Barre du boss : suppression du cadre orange, de son fond et du nom du boss ; seules les icônes de vie du boss (pleines = PV restants, vides = PV perdus) restent, centrées sous le HUD.",
        "Lisibilité : contour sombre (~2 px) + ombre portée douce (décalage ~2 px, flou ~2 px) sur icônes, jauges et textes — testé sur fond sombre, vert clair et orange clair.",
        "Aucun changement de logique, de dégâts, de chronos ni de commandes. Maquette seule : aucun code de jeu modifié pour l'instant.",
    ]
    for i, p in enumerate(puces):
        d.text((M + 24, y_foot + 46 + i * 19), "•  " + p, font=font(10.5, False), fill=DESC, anchor="ls")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "21-hud-sans-panneau.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
