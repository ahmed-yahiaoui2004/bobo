# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — écran « Sélection des stages » en portrait mobile : 4 variantes A/B/C/D.
Génère docs/designs/08-selection-mobile-variantes.png (+ 4 PNG individuels).
Usage : python tools/gen_mockups_selection.py
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = r"C:\Windows\Fonts"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "docs", "designs")

SW, SH = 720, 1280  # résolution logique (portrait)

BG = (7, 11, 28)
GRID = (11, 20, 44)
PANEL = (11, 17, 38)
TEXT = (232, 245, 255)
MUTED = (140, 160, 195)
DIM = (95, 110, 145)
LINE = (30, 44, 80)
CYAN = (0, 229, 255)
AMBER = (255, 200, 87)
GREEN = (56, 245, 165)
NAVY = (11, 18, 48)
WORLDS = [
    dict(nom="AUBE", sous="Monde 1", col=(255, 199, 87),
         desc="Premiers pas dans le noir : labyrinthes courts et ombres rares."),
    dict(nom="CRÉPUSCULE", sous="Monde 2", col=(255, 92, 194),
         desc="Les ombres se multiplient : gardiens et engrenages."),
    dict(nom="ÉCLIPSE", sous="Monde 3", col=(163, 133, 255),
         desc="Course contre l'ombre : faisceaux laser et vitesse accrue."),
]
HEARTS = [3, 3, 3, 4, 4, 4, 4, 5, 5, 5, 5, 5, 5, 6, 6]
# état de démo : 1-1, 1-2, 1-3 terminés ; 1-4 et 2-1 jouables ; le reste verrouillé
DONE = {0: "00:54.14", 1: "00:24.11", 2: "00:31.50"}
PLAY = {3, 5}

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


def blend(c1, c2, a):
    return tuple(int(round(c1[i] * (1 - a) + c2[i] * a)) for i in range(3))


def etat(idx):
    if idx in DONE:
        return "done"
    if idx in PLAY:
        return "play"
    return "lock"


def sid(idx):
    return f"{idx // 5 + 1}-{idx % 5 + 1}"


def fond(w=SW, h=SH):
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, w + 1, 40):
        d.line([(x, 0), (x, h)], fill=GRID, width=1)
    for y in range(0, h + 1, 40):
        d.line([(0, y), (w, y)], fill=GRID, width=1)
    return img, d


def en_tete(d, titre="SÉLECTION DES STAGES", sous="3 stages terminés sur 15  ·  records enregistrés localement"):
    d.rounded_rectangle([36, 26, 88, 78], radius=14, fill=(14, 22, 46), outline=(0, 184, 212), width=2)
    f = font(26)
    d.text((62, 52), "←", font=f, fill=(204, 240, 255), anchor="mm")
    d.text((104, 56), titre, font=font(32), fill=TEXT, anchor="ls")
    d.text((106, 86), sous, font=font(15, False), fill=MUTED, anchor="ls")
    d.line([(40, 106), (SW - 40, 106)], fill=LINE, width=1)
    d.line([(40, 106), (150, 106)], fill=CYAN, width=3)


def pied(d):
    d.text((SW / 2, SH - 30), "Un stage terminé débloque le suivant  ·  3 stages terminés sur 5 ouvrent le monde suivant",
           font=font(14, False), fill=blend(BG, MUTED, 0.72), anchor="ms")


def coeur(d, cx, cy, s, col):
    pts = []
    for k in range(40):
        t = math.pi + k * math.tau / 39.0
        x = 16 * math.sin(t) ** 3
        y = -(13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s / 32.0, cy + y * s / 32.0))
    d.polygon(pts, fill=col)


def cadenas(d, cx, cy, h, col):
    w = h * 0.82
    # anse
    d.arc([cx - w * 0.30, cy - h * 0.56, cx + w * 0.30, cy + h * 0.12], 180, 360, fill=col, width=max(2, int(h * 0.11)))
    d.line([(cx - w * 0.30, cy - h * 0.24), (cx - w * 0.30, cy - h * 0.06)], fill=col, width=max(2, int(h * 0.11)))
    d.line([(cx + w * 0.30, cy - h * 0.24), (cx + w * 0.30, cy - h * 0.06)], fill=col, width=max(2, int(h * 0.11)))
    # corps
    d.rounded_rectangle([cx - w * 0.5, cy - h * 0.10, cx + w * 0.5, cy + h * 0.5], radius=max(3, int(h * 0.14)), fill=col)
    d.ellipse([cx - h * 0.08, cy + h * 0.08, cx + h * 0.08, cy + h * 0.24], fill=BG)
    d.line([(cx, cy + h * 0.2), (cx, cy + h * 0.36)], fill=BG, width=max(2, int(h * 0.07)))


def coche(d, cx, cy, s, col, w=3):
    d.line([(cx - s, cy), (cx - s * 0.25, cy + s * 0.72), (cx + s, cy - s * 0.72)], fill=col, width=w, joint="curve")


def play_tri(d, cx, cy, s, col):
    d.polygon([(cx - s * 0.55, cy - s), (cx + s * 0.8, cy), (cx - s * 0.55, cy + s)], fill=col)


def nb_termines(i):
    return sum(1 for j in range(5) if (i * 5 + j) in DONE)


# ---------------------------------------------------------------------------
#  Variante A — Panneaux « monde » + cartes hautes (design actuel, Session 27)
# ---------------------------------------------------------------------------
def variante_a():
    img, d = fond()
    en_tete(d)
    y_haut, y_bas, ecart = 122.0, SH - 64.0, 18.0
    pan_h = (y_bas - y_haut - 2 * ecart) / 3.0
    for i in range(3):
        w = WORLDS[i]
        col = w["col"]
        px, py, pw = 16.0, y_haut + i * (pan_h + ecart), SW - 32.0
        d.rounded_rectangle([px, py, px + pw, py + pan_h], radius=20, fill=blend(BG, col, 0.085), outline=blend(BG, col, 0.45), width=2)
        d.text((px + 18, py + 36), w["nom"], font=font(27), fill=col, anchor="ls")
        ln = d.textlength(w["nom"], font=font(27))
        d.text((px + 18 + ln + 10, py + 35), w["sous"], font=font(13, False), fill=MUTED, anchor="ls")
        d.text((px + pw - 18, py + 35), f"{nb_termines(i)} / 5 terminés", font=font(13, False), fill=MUTED, anchor="rs")
        d.text((px + 18, py + 59), w["desc"], font=font(13, False), fill=(160, 175, 210), anchor="ls")
        d.line([(px + 18, py + 71), (px + pw - 18, py + 71)], fill=blend(BG, col, 0.30), width=2)
        interieur, gap = 14.0, 8.0
        cw = (pw - 2 * interieur - 4 * gap) / 5.0
        haut = 82.0
        ch = pan_h - haut - 16.0
        for j in range(5):
            idx = i * 5 + j
            x, y = px + interieur + j * (cw + gap), py + haut
            e = etat(idx)
            if e == "done":
                bgc, bord = (10, 34, 34), GREEN
            elif e == "play":
                bgc, bord = (12, 20, 48), CYAN
            else:
                bgc, bord = (11, 17, 36), (38, 54, 92)
            txtc = TEXT if e != "lock" else (84, 100, 133)
            d.rounded_rectangle([x, y, x + cw, y + ch], radius=16, fill=bgc, outline=bord, width=2)
            d.text((x + 12, y + 34), sid(idx), font=font(26), fill=txtc, anchor="ls")
            coeur(d, x + 19.5, y + 52.5, 15, blend(bgc, AMBER, 0.9 if e != "lock" else 0.35))
            d.text((x + 31, y + 58), str(HEARTS[idx]), font=font(13, False), fill=blend(bgc, (185, 205, 235), 0.8), anchor="ls")
            d.line([(x + 10, y + 68), (x + cw - 10, y + 68)], fill=blend(bgc, bord, 0.28), width=1)
            my = y + ch * 0.57
            if e == "done":
                d.text((x + cw / 2, my + 5), DONE[idx], font=font(15), fill=GREEN, anchor="ms")
                d.text((x + cw / 2, y + ch - 18), "TERMINÉ", font=font(10), fill=GREEN, anchor="ms")
            elif e == "play":
                d.rounded_rectangle([x + 12, my - 17, x + cw - 12, my + 17], radius=17, fill=AMBER, outline=(255, 240, 204), width=0)
                d.text((x + cw / 2, my), "JOUER", font=font(14), fill=NAVY, anchor="mm")
            else:
                cadenas(d, x + cw / 2, my, 40, blend(bgc, (255, 255, 255), 0.62))
    pied(d)
    return img


# ---------------------------------------------------------------------------
#  Variante B — Onglets de monde + grand monde + liste de 5 grandes lignes
# ---------------------------------------------------------------------------
def variante_b():
    img, d = fond()
    en_tete(d)
    actif = 0
    tw = (SW - 32 - 2 * 10) / 3.0
    for i in range(3):
        w = WORLDS[i]
        col = w["col"]
        x = 16 + i * (tw + 10)
        if i == actif:
            d.rounded_rectangle([x, 122, x + tw, 176], radius=16, fill=blend(BG, col, 0.22), outline=col, width=2)
            d.text((x + tw / 2, 149), w["nom"], font=font(17), fill=col, anchor="mm")
        else:
            d.rounded_rectangle([x, 122, x + tw, 176], radius=16, fill=(10, 15, 33), outline=(32, 45, 80), width=2)
            d.text((x + tw / 2, 149), w["nom"], font=font(15), fill=(120, 135, 165), anchor="mm")
    w0 = WORLDS[0]
    col = w0["col"]
    d.text((20, 246), w0["nom"], font=font(56), fill=col, anchor="ls")
    d.text((SW - 20, 220), "3 / 5 terminés", font=font(15), fill=(200, 215, 235), anchor="rs")
    for k in range(5):
        x = SW - 20 - (5 - k) * 30 + 6
        d.rounded_rectangle([x, 228, x + 24, 238], radius=5, fill=GREEN if k < 3 else (30, 42, 70))
    d.text((20, 280), w0["desc"], font=font(16, False), fill=(170, 185, 215), anchor="ls")
    d.line([(16, 298), (SW - 16, 298)], fill=LINE, width=2)
    top, h, gap = 314.0, 128.0, 14.0
    for j in range(5):
        idx = j
        y = top + j * (h + gap)
        e = etat(idx)
        if e == "done":
            bgc, bord = (9, 30, 31), GREEN
        elif e == "play":
            bgc, bord = (12, 22, 50), CYAN
        else:
            bgc, bord = (10, 15, 33), (30, 42, 74)
        d.rounded_rectangle([16, y, SW - 16, y + h], radius=18, fill=bgc, outline=bord, width=3 if e == "play" else 2)
        # badge numéro
        bcol = col if e != "lock" else (60, 74, 108)
        d.rounded_rectangle([36, y + 20, 124, y + 108], radius=16, fill=blend(BG, bcol, 0.16), outline=bcol, width=2)
        d.text((80, y + 64), sid(idx), font=font(28), fill=TEXT if e != "lock" else (110, 125, 160), anchor="mm")
        # texte milieu
        d.text((146, y + 52), f"Stage {j + 1}", font=font(21), fill=TEXT if e != "lock" else (120, 135, 160), anchor="ls")
        coeur(d, 155, y + 82, 16, blend(bgc, AMBER, 0.9 if e != "lock" else 0.35))
        d.text((168, y + 88), f"{HEARTS[idx]} cœurs requis", font=font(14, False), fill=MUTED, anchor="ls")
        # droite : état
        if e == "done":
            d.text((SW - 36, y + 58), DONE[idx], font=font(24), fill=GREEN, anchor="rs")
            wt = d.textlength("TERMINÉ", font=font(12))
            d.text((SW - 36, y + 92), "TERMINÉ", font=font(12), fill=GREEN, anchor="rs")
            coche(d, SW - 36 - wt - 15, y + 88, 6, GREEN, 3)
        elif e == "play":
            d.rounded_rectangle([SW - 36 - 172, y + 42, SW - 36, y + 88], radius=23, fill=AMBER, outline=(255, 240, 204), width=0)
            play_tri(d, SW - 36 - 134, y + 65, 9, NAVY)
            d.text((SW - 36 - 56, y + 64), "JOUER", font=font(18), fill=NAVY, anchor="mm")
        else:
            cadenas(d, SW - 66, y + 62, 34, (110, 125, 160))
            d.text((SW - 36, y + 96), "Verrouillé", font=font(12, False), fill=DIM, anchor="rs")
    # aperçu du monde suivant
    yb = 1044.0
    d.rounded_rectangle([16, yb, SW - 16, yb + 138], radius=18, fill=(9, 13, 30), outline=(28, 40, 72), width=2)
    d.text((36, yb + 30), "MONDE SUIVANT", font=font(12), fill=DIM, anchor="ls")
    d.text((36, yb + 68), WORLDS[1]["nom"], font=font(26), fill=WORLDS[1]["col"], anchor="ls")
    d.text((36, yb + 96), WORLDS[1]["desc"], font=font(13, False), fill=MUTED, anchor="ls")
    d.text((SW - 36, yb + 100), "3 stages terminés sur 5 requis", font=font(13), fill=(200, 215, 235), anchor="rs")
    cadenas(d, SW - 56, yb + 58, 34, WORLDS[1]["col"])
    pied(d)
    return img


# ---------------------------------------------------------------------------
#  Variante C — Grille lumineuse : ruban de couleur + 5 pastilles + cartes à liseré
# ---------------------------------------------------------------------------
def variante_c():
    img, d = fond()
    en_tete(d)
    y_haut, y_bas = 122.0, SH - 64.0
    ch = 196.0
    bloc_h = 60.0 + 18.0 + 8.0 + ch
    espace = (y_bas - y_haut - 3 * bloc_h) / 4.0
    for i in range(3):
        w = WORLDS[i]
        col = w["col"]
        yb = y_haut + espace + i * (bloc_h + espace)
        # barre d'accent + nom + sous-titre + pips + description
        d.rounded_rectangle([18, yb, 25, yb + 46], radius=3, fill=col)
        d.text((38, yb + 31), w["nom"], font=font(28), fill=col, anchor="ls")
        ln = d.textlength(w["nom"], font=font(28))
        d.text((38 + ln + 10, yb + 30), w["sous"], font=font(13, False), fill=MUTED, anchor="ls")
        # 5 pastilles d'état (une par stage)
        for j in range(5):
            e = etat(i * 5 + j)
            x = SW - 20 - (5 - j) * 22 + 4
            c = GREEN if e == "done" else (AMBER if e == "play" else (30, 44, 74))
            d.rounded_rectangle([x, yb + 16, x + 16, yb + 32], radius=4, fill=c)
        d.text((38, yb + 56), w["desc"], font=font(13, False), fill=(160, 175, 210), anchor="ls")
        # cartes
        gap = 8.0
        cw = (SW - 32 - 4 * gap) / 5.0
        for j in range(5):
            idx = i * 5 + j
            x, y = 16 + j * (cw + gap), yb + 68
            e = etat(idx)
            if e == "done":
                bgc, bord, liser = (10, 34, 34), GREEN, GREEN
            elif e == "play":
                bgc, bord, liser = (12, 22, 50), CYAN, CYAN
            else:
                bgc, bord, liser = (11, 17, 36), (36, 50, 88), (44, 60, 100)
            txtc = TEXT if e != "lock" else (84, 100, 133)
            d.rounded_rectangle([x, y, x + cw, y + ch], radius=16, fill=bgc, outline=blend(BG, col, 0.35), width=2)
            # liseré d'état en haut
            d.rounded_rectangle([x + 12, y + 11, x + cw - 12, y + 16], radius=2, fill=liser)
            d.text((x + 13, y + 46), sid(idx), font=font(26), fill=txtc, anchor="ls")
            coeur(d, x + 21, y + 66, 15, blend(bgc, AMBER, 0.9 if e != "lock" else 0.35))
            d.text((x + 33, y + 72), str(HEARTS[idx]), font=font(13, False), fill=blend(bgc, (185, 205, 235), 0.8), anchor="ls")
            my = y + 126
            if e == "done":
                d.text((x + cw / 2, my + 5), DONE[idx], font=font(15), fill=GREEN, anchor="ms")
                d.text((x + cw / 2, y + ch - 16), "TERMINÉ", font=font(10), fill=GREEN, anchor="ms")
            elif e == "play":
                d.rounded_rectangle([x + 12, my - 17, x + cw - 12, my + 17], radius=17, fill=AMBER, outline=(255, 240, 204), width=0)
                d.text((x + cw / 2, my), "JOUER", font=font(14), fill=NAVY, anchor="mm")
            else:
                cadenas(d, x + cw / 2, my, 38, blend(bgc, (255, 255, 255), 0.62))
    pied(d)
    return img


# ---------------------------------------------------------------------------
#  Variante D — Parcours de médaillons reliés (chemin de progression)
# ---------------------------------------------------------------------------
def variante_d():
    img, d = fond()
    en_tete(d)
    y_haut, y_bas, ecart = 122.0, SH - 64.0, 18.0
    pan_h = (y_bas - y_haut - 2 * ecart) / 3.0
    for i in range(3):
        w = WORLDS[i]
        col = w["col"]
        px, py, pw = 16.0, y_haut + i * (pan_h + ecart), SW - 32.0
        d.rounded_rectangle([px, py, px + pw, py + pan_h], radius=20, fill=blend(BG, col, 0.07), outline=blend(BG, col, 0.42), width=2)
        d.text((px + 18, py + 36), w["nom"], font=font(27), fill=col, anchor="ls")
        ln = d.textlength(w["nom"], font=font(27))
        d.text((px + 18 + ln + 10, py + 35), w["sous"], font=font(13, False), fill=MUTED, anchor="ls")
        d.text((px + pw - 18, py + 35), f"{nb_termines(i)} / 5 terminés", font=font(13, False), fill=MUTED, anchor="rs")
        d.text((px + 18, py + 59), w["desc"], font=font(13, False), fill=(160, 175, 210), anchor="ls")
        d.line([(px + 18, py + 71), (px + pw - 18, py + 71)], fill=blend(BG, col, 0.30), width=2)
        yp = py + 192.0
        r = 44.0
        cxs = [px + 84 + j * ((pw - 168) / 4.0) for j in range(5)]
        # segments du chemin
        for j in range(4):
            e1 = etat(i * 5 + j)
            e2 = etat(i * 5 + j + 1)
            if e1 == "done" and e2 == "done":
                seg, wd = GREEN, 6
            elif e1 == "done" and e2 == "play":
                seg, wd = AMBER, 6
            else:
                seg, wd = (32, 46, 82), 5
            d.line([(cxs[j] + r * 0.55, yp), (cxs[j + 1] - r * 0.55, yp)], fill=seg, width=wd)
        for j in range(5):
            idx = i * 5 + j
            e = etat(idx)
            cx = cxs[j]
            if e == "done":
                d.ellipse([cx - r, yp - r, cx + r, yp + r], fill=(10, 34, 34), outline=GREEN, width=4)
                d.text((cx, yp - 4), sid(idx), font=font(21), fill=TEXT, anchor="ms")
                coche(d, cx, yp + 17, 8, GREEN, 3)
                d.text((cx, yp + r + 28), DONE[idx], font=font(13), fill=GREEN, anchor="ms")
            elif e == "play":
                d.ellipse([cx - r - 5, yp - r - 5, cx + r + 5, yp + r + 5], outline=blend(BG, AMBER, 0.35), width=2)
                d.ellipse([cx - r, yp - r, cx + r, yp + r], fill=(22, 26, 50), outline=AMBER, width=4)
                d.text((cx, yp - 4), sid(idx), font=font(21), fill=TEXT, anchor="ms")
                play_tri(d, cx - 1, yp + 18, 8, AMBER)
                d.text((cx, yp + r + 28), "JOUER", font=font(13), fill=AMBER, anchor="ms")
            else:
                d.ellipse([cx - r, yp - r, cx + r, yp + r], fill=(10, 15, 33), outline=(36, 50, 88), width=3)
                d.text((cx, yp - 6), sid(idx), font=font(21), fill=(95, 110, 145), anchor="ms")
                cadenas(d, cx, yp + 20, 20, (95, 110, 145))
        # petit libellé du nombre de cœurs sous le chemin (côté gauche du panneau)
    pied(d)
    return img


def composer(variantes):
    """Assemble la planche : titre + 4 maquettes réduites (×0,5) + légendes."""
    tw, th = SW // 2, SH // 2  # 360 × 640
    gap = 24
    marge = 40
    legende_h = 118
    w = marge * 2 + 4 * tw + 3 * gap
    h = 132 + th + legende_h + 18
    sheet = Image.new("RGB", (w, h), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((marge, 58), "BOBO  ·  Sélection des stages — mobile portrait : 4 propositions", font=font(34), fill=TEXT, anchor="ls")
    d.text((marge, 94), "Choisis une variante (A, B, C ou D) : je l'intègre dans le jeu seulement après ton OK.",
           font=font(18, False), fill=(150, 168, 200), anchor="ls")
    for k, (img, titre, desc) in enumerate(variantes):
        x = marge + k * (tw + gap)
        y = 132
        d.rounded_rectangle([x - 6, y - 6, x + tw + 6, y + th + 6], radius=14, fill=(16, 22, 46), outline=(40, 56, 96), width=2)
        sheet.paste(img.resize((tw, th), Image.LANCZOS), (x, y))
        d.rounded_rectangle([x, y + th + 14, x + 46, y + th + 46], radius=10, fill=(255, 200, 87))
        d.text((x + 23, y + th + 30), titre[0], font=font(22), fill=NAVY, anchor="mm")
        d.text((x + 58, y + th + 31), titre[1:], font=font(20), fill=TEXT, anchor="lm")
        # description sur 2 lignes max
        mots = desc.split()
        lignes, cur = [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(14, False)) > tw - 4 and cur:
                lignes.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            lignes.append(cur)
        for li, ligne in enumerate(lignes[:2]):
            d.text((x + 2, y + th + 66 + li * 21), ligne, font=font(14, False), fill=(165, 180, 210), anchor="ls")
    os.makedirs(OUT_DIR, exist_ok=True)
    chemin = os.path.join(OUT_DIR, "08-selection-mobile-variantes.png")
    sheet.save(chemin)
    return chemin


def main():
    v = [(variante_a(), "A  Panneaux monde (actuel)", "Panneaux teintés par monde, cartes hautes. Confortable, proche de la version actuelle."),
         (variante_b(), "B  Onglets + grand monde + liste", "Onglets de monde en haut, grand titre coloré, liste de 5 grandes lignes faciles au doigt."),
         (variante_c(), "C  Grille lumineuse", "Sans panneaux : ruban de couleur, 5 pastilles de progression, cartes à liseré d'état."),
         (variante_d(), "D  Parcours de médaillons", "Chemin de médaillons reliés (étapes). Aspect carte / progression, très visuel.")]
    noms = ["08-selection-A.png", "08-selection-B.png", "08-selection-C.png", "08-selection-D.png"]
    for (img, _, _), n in zip(v, noms):
        img.save(os.path.join(OUT_DIR, n))
    chemin = composer(v)
    print("Planche generee :", chemin)
    print("Individuels :", ", ".join(noms))


if __name__ == "__main__":
    main()
