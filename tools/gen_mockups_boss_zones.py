# -*- coding: utf-8 -*-
"""Maquette (proposition) — Dégâts du boss en Facile (demi-PV), armes replacées toutes les 2 min,
et 3 arènes de boss différentes (taille, nombre de cases, obstacles, zoom).
Génère docs/designs/27-boss-degats-zones.png
Usage : python tools/gen_mockups_boss_zones.py
"""
import os

from PIL import Image, ImageDraw

import gen_mockups_marche as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs", "27-boss-degats-zones.png")
font = gm.font
TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)
AMB = (255, 199, 87)
CYAN = (0, 229, 255)
VERT = (140, 236, 176)
ROSE = (255, 130, 190)
ROUGE = (255, 110, 110)
ORANGE = (255, 150, 70)


def schema_arene(d, x, y, cols, rows, murs, piliers, blocs, portail, bobo, boss, zoom, theme_col, titre):
    """Dessine une grille d'arène (cases 24 px) + légende."""
    cell = 24
    ox, oy = x + 10, y + 46
    w, h = cols * cell, rows * cell
    d.rounded_rectangle([x, y, x + w + 20, y + h + 104], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((x + 12, y + 18), titre, font=font(12), fill=theme_col, anchor="ls")
    d.text((x + 12, y + 34), "%dx%d · %d cases intérieures · zoom %.2f" % (cols, rows, (cols - 2) * (rows - 2), zoom), font=font(9.5), fill=TEXT, anchor="ls")
    for gy in range(rows):
        for gx in range(cols):
            cx = ox + gx * cell
            cy = oy + gy * cell
            pos = (gx, gy)
            if pos in murs:
                col = (44, 52, 72)
                border = (82, 94, 120)
            elif pos in piliers:
                col = (80, 54, 36) if theme_col == ORANGE else ((66, 70, 86) if theme_col == CYAN else (36, 78, 54))
                border = theme_col
            elif pos in blocs:
                col = (104, 74, 40) if theme_col == ROSE else ((104, 44, 28) if theme_col == ORANGE else (44, 90, 60))
                border = ROSE if theme_col == ROSE else ((255, 110, 60) if theme_col == ORANGE else VERT)
            else:
                col = (16, 26, 44)
                border = (34, 48, 78)
            d.rectangle([cx, cy, cx + cell - 1, cy + cell - 1], fill=col, outline=border)
            if pos == portail:
                d.ellipse([cx + 4, cy + 4, cx + cell - 5, cy + cell - 5], outline=CYAN, width=2)
            elif pos == bobo:
                d.ellipse([cx + 5, cy + 4, cx + cell - 6, cy + cell - 5], fill=(230, 245, 255))
            elif pos == boss:
                d.rectangle([cx + 5, cy + 4, cx + cell - 6, cy + cell - 5], fill=theme_col)
    # légende
    ly = oy + h + 12
    d.text((x + 12, ly), "· piliers (murs)   · blocs (obstacle)   · portail   · Bobo   · boss", font=font(9.5, False), fill=DESC, anchor="ls")
    d.text((x + 12, ly + 15), "10 PV chacun (demi-losange = 0,5 PV).", font=font(9.5, False), fill=MUTED, anchor="ls")


def composer():
    W, M, H = 1220, 20, 980
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((M, 40), "BOBO  ·  Dégâts des boss en Facile, armes toutes les 2 min & 3 arènes différentes — proposition", font=font(19), fill=TEXT, anchor="ls")
    d.text((M, 68), "À valider avant intégration (maquette seule, aucun code de jeu modifié pour l'instant).", font=font(11, False), fill=MUTED, anchor="ls")

    # ---------------- 1) Dégâts en Facile ----------------
    y = 92
    d.text((M, y), "1 · Difficulté FACILE : dégâts des boss (total 10 PV chacun ; demi-losange au HUD pour 0,5 PV)", font=font(14.5), fill=TEXT, anchor="ls")
    cols = [("Boss", 230), ("Flash", 160), ("Pistolet / autres armes", 300), ("Total", 80), ("Exemple", 260)]
    hy = y + 18
    d.rounded_rectangle([M, hy, W - M, hy + 32], radius=8, fill=(20, 30, 58), outline=(50, 68, 110), width=1)
    xx = M
    for nom, larg in cols:
        d.text((xx + 12, hy + 16), nom, font=font(10.5), fill=DESC, anchor="lm")
        xx += larg
    lignes = [
        ("Boss 1 · Forêt (Gardien Sylvestre)", VERT, "1 Flash = -0,5 PV", "Pistolet = -1 PV", "10 PV"),
        ("Boss 2 · Désert (Gardien du Crépuscule)", ROSE, "2 Flash = -0,5 PV", "Pistolet + autres armes = -1 PV", "10 PV"),
        ("Boss 3 · Volcan (Colosse de Lave)", ORANGE, "3 Flash = -0,5 PV", "Autres armes = -0,5 PV", "10 PV"),
    ]
    ry = hy + 36
    exemples = ["Flash 1× = -0,5 · Pistolet = -1", "2 Flash = -0,5 · Pistolet = -1", "3 Flash = -0,5 · Pistolet = -0,5"]
    for i, (nom, col, fl, ar, tot) in enumerate(lignes):
        d.rounded_rectangle([M, ry, W - M, ry + 40], radius=8, fill=(12, 18, 36) if i % 2 == 0 else (14, 21, 42), outline=(40, 54, 92), width=1)
        d.rounded_rectangle([M + 10, ry + 10, M + 17, ry + 30], radius=3, fill=col)
        d.text((M + 28, ry + 20), nom, font=font(11), fill=col, anchor="lm")
        d.text((M + cols[0][1] + 12, ry + 20), fl, font=font(11), fill=TEXT, anchor="lm")
        d.text((M + cols[0][1] + cols[1][1] + 12, ry + 20), ar, font=font(11), fill=TEXT, anchor="lm")
        d.text((M + cols[0][1] + cols[1][1] + cols[2][1] + 12, ry + 20), tot, font=font(11), fill=AMB, anchor="lm")
        d.text((M + cols[0][1] + cols[1][1] + cols[2][1] + cols[3][1] + 12, ry + 20), exemples[i], font=font(9.5, False), fill=DESC, anchor="lm")
        ry += 44
    d.text((M, ry + 4), "Autres difficultés inchangées : Moyen (3 vies, 10 PV, 1 coup = 1 PV) · Difficile (12 PV, 1 coup = 1 PV) · Impossible (1 vie, 10 PV, multi-coups 3/2, 4/3, 5/4).", font=font(9.5, False), fill=MUTED, anchor="ls")

    # ---------------- 2) Armes toutes les 2 min ----------------
    y2 = ry + 30
    d.text((M, y2), "2 · Armes : un nouveau pickup d'arme apparaît toutes les 2 min", font=font(14.5), fill=TEXT, anchor="ls")
    d.rounded_rectangle([M, y2 + 16, W - M, y2 + 86], radius=12, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.line([(M + 40, y2 + 54), (W - M - 40, y2 + 54)], fill=(60, 80, 130), width=3)
    for k, (t_lab, sous) in enumerate((("0:00", "début"), ("0:15", "1er pickup (stages)"), ("2:00", "nouveau pickup"), ("4:00", "encore un"), ("6:00", "etc."))):
        px = M + 40 + k * ((W - 2 * M - 80) // 4)
        d.ellipse([px - 7, y2 + 47, px + 7, y2 + 61], fill=(10, 14, 30), outline=AMB, width=3)
        d.text((px, y2 + 34), t_lab, font=font(11), fill=AMB, anchor="mm")
        d.text((px, y2 + 74), sous, font=font(9.5, False), fill=DESC, anchor="mm")
    d.text((M, y2 + 100), "Stages : le pickup d'arme (Éclair doré / Nuage de givre / Orbe de choc) est replacé à une case libre aléatoire toutes les 120 s (en plus du 1er vers 15 s), reste 20 s.", font=font(9.5, False), fill=MUTED, anchor="ls")
    d.text((M, y2 + 115), "Arène de boss : en plus des pickups lâchés par le boss, un pickup d'arme du monde réapparaît toutes les 120 s s'il n'y en a pas déjà un au sol (durée 1 min).", font=font(9.5, False), fill=MUTED, anchor="ls")

    # ---------------- 3) Arènes différentes ----------------
    y3 = y2 + 140
    d.text((M, y3), "3 · Chaque boss a sa propre zone : taille, nombre de cases et obstacles différents", font=font(14.5), fill=TEXT, anchor="ls")
    # Forêt 13×9
    piliers_f = {(2, 2), (10, 2), (2, 6), (10, 6)}
    murs_f = {(x, 0) for x in range(13)} | {(x, 8) for x in range(13)} | {(0, y) for y in range(9)} | {(12, y) for y in range(9)} | {(6, 8)}
    schema_arene(d, M, y3 + 18, 13, 9, murs_f, piliers_f, set(), (6, 8), (6, 7), (6, 1), 0.85, VERT, "FORÊT · Clairière Sylvestre")
    # Désert 15×11
    piliers_d = {(3, 4), (11, 4), (3, 6), (11, 6)}
    blocs_d = {(6, 3), (8, 3)}
    murs_d = {(x, 0) for x in range(15)} | {(x, 10) for x in range(15)} | {(0, y) for y in range(11)} | {(14, y) for y in range(11)} | {(7, 10)}
    schema_arene(d, M + 350, y3 + 18, 15, 11, murs_d, piliers_d, blocs_d, (7, 10), (7, 9), (7, 2), 0.75, ROSE, "DÉSERT · Arène du Crépuscule")
    # Volcan 17×11
    piliers_v = {(2, 3), (14, 3), (2, 7), (14, 7), (5, 5), (11, 5)}
    blocs_v = {(6, 4), (10, 4)}
    murs_v = {(x, 0) for x in range(17)} | {(x, 10) for x in range(17)} | {(0, y) for y in range(11)} | {(16, y) for y in range(11)} | {(8, 10)}
    schema_arene(d, M + 750, y3 + 18, 17, 11, murs_v, piliers_v, blocs_v, (8, 10), (8, 9), (8, 2), 0.66, ORANGE, "VOLCAN · Cratère du Colosse")

    # ---------------- Footer ----------------
    yf = y3 + 404
    d.rounded_rectangle([M, yf, W - M, yf + 90], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((M + 18, yf + 22), "À valider", font=font(13.5), fill=TEXT, anchor="ls")
    d.text((M + 18, yf + 42), "1) En Facile : Boss 1 Flash -0,5 / Pistolet -1 · Boss 2 2 Flash = -0,5 / armes -1 · Boss 3 3 Flash = -0,5 / armes -0,5 ; 10 PV avec demi-losanges au HUD.", font=font(10, False), fill=DESC, anchor="ls")
    d.text((M + 18, yf + 58), "2) Pickups d'armes replacés toutes les 2 min (stages + arène).  3) Arènes Forêt 13×9, Désert 15×11, Volcan 17×11 avec obstacles propres à chaque boss.", font=font(10, False), fill=DESC, anchor="ls")
    d.text((M + 18, yf + 74), "Réponds « ok je valide » ou indique ce que tu veux changer (tailles, obstacles, vitesse, règles des autres difficultés).", font=font(10, False), fill=MUTED, anchor="ls")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.save(OUT)
    return OUT


def main():
    print("Planche generee :", composer())


if __name__ == "__main__":
    main()
