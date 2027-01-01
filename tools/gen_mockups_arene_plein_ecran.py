# -*- coding: utf-8 -*-
"""Maquette (proposition) — ARÈNE PLEIN ÉCRAN : zoom « couverture » + caméra qui suit Bobo,
la salle garde exactement sa taille (Forêt 13×9, Désert 15×11, Volcan 17×11), aucune tuile en plus.
Génère docs/designs/28-arene-plein-ecran.png
Usage : python tools/gen_mockups_arene_plein_ecran.py
"""
import os

from PIL import Image, ImageDraw

import gen_mockups_marche as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs", "28-arene-plein-ecran.png")
font = gm.font
TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)
AMB = (255, 199, 87)
CYAN = (0, 229, 255)
VERT = (140, 236, 176)
ROSE = (255, 130, 190)
ORANGE = (255, 150, 70)


def dessiner_arene(d, x, y, fw, fh, cols, rows, piliers, blocs, portail, bobo, boss, col, theme):
    """Vue fenêtre 16:9 remplie par l'arène (zoom couverture, bords coupés)."""
    w, h = cols * 64.0, rows * 64.0
    zoom = max(fw / w, fh / h)
    vw, vh = fw / zoom, fh / zoom
    cx = w * 0.5
    # exemple en plein combat : Bobo est remonté de 2 cases (la caméra le suit)
    bobo = (bobo[0], max(boss[1] + 2, rows - 4))
    cy = ((boss[1] + 0.5) * 64.0 + (bobo[1] + 0.5) * 64.0) * 0.5
    if vw <= w:
        cx = min(max(cx, vw * 0.5), w - vw * 0.5)
    if vh <= h:
        cy = min(max(cy, vh * 0.5), h - vh * 0.5)
    x0, y0 = cx - vw * 0.5, cy - vh * 0.5

    def sx(wx):
        return x + (wx - x0) * zoom

    def sy(wy):
        return y + (wy - y0) * zoom

    fond = {"foret": (12, 30, 24), "desert": (30, 14, 32), "volcan": (32, 12, 10)}[theme]
    sol1 = {"foret": (40, 96, 64), "desert": (112, 44, 66), "volcan": (96, 38, 26)}[theme]
    sol2 = {"foret": (34, 84, 56), "desert": (96, 36, 58), "volcan": (82, 32, 22)}[theme]
    mur = {"foret": (26, 48, 38), "desert": (54, 28, 48), "volcan": (52, 22, 16)}[theme]
    d.rectangle([x, y, x + fw - 1, y + fh - 1], fill=fond)
    for gy in range(rows):
        for gx in range(cols):
            px0, py0 = sx(gx * 64.0), sy(gy * 64.0)
            px1, py1 = sx((gx + 1) * 64.0), sy((gy + 1) * 64.0)
            if px1 < x or px0 > x + fw or py1 < y or py0 > y + fh:
                continue
            pos = (gx, gy)
            bord = (gx in (0, cols - 1)) or (gy in (0, rows - 1))
            if bord or pos in piliers or pos in blocs:
                fill = mur
                if pos in piliers:
                    fill = (54, 40, 24) if theme == "volcan" else ((38, 42, 56) if theme == "desert" else (28, 62, 42))
                elif pos in blocs:
                    fill = (104, 74, 40) if theme == "desert" else ((104, 44, 28) if theme == "volcan" else (44, 90, 60))
                outline = col if (pos in piliers or pos in blocs) else (58, 72, 96)
            else:
                fill = sol1 if (gx + gy) % 2 == 0 else sol2
                outline = (70, 124, 92) if theme == "foret" else ((140, 74, 96) if theme == "desert" else (120, 64, 46))
            d.rectangle([px0, py0, px1 - 1, py1 - 1], fill=fill, outline=outline, width=1)

    def marque(cell, kind):
        cxw, cyw = (cell[0] + 0.5) * 64.0, (cell[1] + 0.5) * 64.0
        px, py = sx(cxw), sy(cyw)
        if kind == "portail":
            d.ellipse([px - 9, py - 9, px + 9, py + 9], outline=CYAN, width=3)
        elif kind == "bobo":
            d.ellipse([px - 10, py - 11, px + 10, py + 11], fill=(235, 248, 255), outline=(0, 160, 200), width=2)
        else:
            d.rounded_rectangle([px - 18, py - 18, px + 18, py + 18], radius=10, fill=col, outline=(255, 255, 255), width=2)
            d.ellipse([px - 9, py - 7, px - 2, py], fill=(20, 24, 30))
            d.ellipse([px + 2, py - 7, px + 9, py], fill=(20, 24, 30))

    marque(portail, "portail")
    marque(bobo, "bobo")
    marque(boss, "boss")
    # HUD minimal par-dessus
    d.rectangle([x, y, x + fw - 1, y + 15], fill=(8, 12, 24))
    d.text((x + 8, y + 8), "\u2665\u2665\u2665", font=font(7), fill=(220, 245, 255), anchor="lm")
    d.rectangle([x + 44, y + 5, x + 86, y + 9], fill=AMB)
    n = 10
    x0p = x + fw / 2 - (n - 1) * 4.5
    for k in range(n):
        d.polygon([(x0p + k * 9, y + 19), (x0p + k * 9 + 3, y + 23), (x0p + k * 9, y + 27), (x0p + k * 9 - 3, y + 23)], fill=col)
    d.rectangle([x, y, x + fw - 1, y + fh - 1], outline=(90, 120, 170), width=2)


def composer():
    W, M, H = 1120, 20, 800
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((M, 40), "BOBO  ·  Arène de boss PLEIN ÉCRAN (proposition avant code)", font=font(20), fill=TEXT, anchor="ls")
    d.text((M, 68), "La salle garde exactement sa taille (Forêt 13×9, Désert 15×11, Volcan 17×11), aucune tuile en plus : seul le zoom/cadrage change pour remplir toute la fenêtre.", font=font(11, False), fill=MUTED, anchor="ls")

    fw, fh = 346, 195
    scenes = [
        ("FORÊT · 13×9", VERT, "foret", 13, 9,
         {(2, 2), (10, 2), (2, 6), (10, 6)}, set(), (6, 8), (6, 7), (6, 1)),
        ("DÉSERT · 15×11", ROSE, "desert", 15, 11,
         {(3, 4), (11, 4), (3, 6), (11, 6)}, {(6, 3), (8, 3)}, (7, 10), (7, 9), (7, 2)),
        ("VOLCAN · 17×11", ORANGE, "volcan", 17, 11,
         {(2, 3), (14, 3), (2, 7), (14, 7), (5, 5), (11, 5)}, {(6, 4), (10, 4)}, (8, 10), (8, 9), (8, 2)),
    ]
    for i, (titre, col, theme, cols, rows, piliers, blocs, portail, bobo, boss) in enumerate(scenes):
        px = M + i * 360
        py = 100
        d.text((px, py - 8), titre, font=font(12), fill=col, anchor="ls")
        dessiner_arene(d, px, py, fw, fh, cols, rows, piliers, blocs, portail, bobo, boss, col, theme)
        z1280 = max(1280.0 / (cols * 64.0), 720.0 / (rows * 64.0))
        d.text((px, py + fh + 26), "Remplit 100 %% de la fenêtre (zoom %.2f× en 1280×720)" % z1280, font=font(10), fill=TEXT, anchor="ls")
        d.text((px, py + fh + 42), "Aperçu en plein combat : la caméra suit Bobo (remonté de 2 cases),", font=font(8.5, False), fill=DESC, anchor="ls")
        d.text((px, py + fh + 55), "le boss est visible en haut ; le portail arrive en reculant.", font=font(8.5, False), fill=DESC, anchor="ls")

    y = 390
    d.rounded_rectangle([M, y, W - M, y + 196], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((M + 18, y + 24), "Comment ça marche", font=font(14), fill=TEXT, anchor="ls")
    lignes = [
        "• Aujourd'hui l'arène est entièrement visible (zoom 1,07× en Forêt paysage) → il reste des bandes sur les côtés.",
        "• Proposition : zoom « couverture » = la salle occupe toute la fenêtre (aucune bande, aucun fond autour).",
        "   Forêt : 13×9 → 1280×886 affichés, on voit la zone de combat (murs de bordure coupés en haut/bas).",
        "   Désert : 15×11 → 1280×939 ; Volcan : 17×11 → 1280×828. La salle garde sa taille réelle, rien n'est ajouté.",
        "• Cadrage : la caméra suit Bobo (comme dans les stages) ; le boss est visible quand Bobo approche du haut,",
        "   le portail quand il redescend après la victoire.",
        "• HUD et losanges du boss restent par-dessus, comme maintenant. Aucun autre changement (jeu, boss, dégâts, commandes).",
    ]
    for i, l in enumerate(lignes):
        d.text((M + 22, y + 48 + i * 19), l, font=font(10.5, False), fill=DESC, anchor="ls")

    y2 = y + 212
    d.rounded_rectangle([M, y2, W - M, y2 + 150], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((M + 18, y2 + 24), "À valider", font=font(14), fill=TEXT, anchor="ls")
    d.text((M + 18, y2 + 48), "1) Zoom couverture : l'arène remplit toute la fenêtre, plus aucune bande vide sur les côtés (paysage et portrait).", font=font(11), fill=DESC, anchor="ls")
    d.text((M + 18, y2 + 68), "2) Murs de bordure de l'arène partiellement coupés par le cadrage quand la fenêtre est plus large que la salle (on cadre le combat).", font=font(11), fill=DESC, anchor="ls")
    d.text((M + 18, y2 + 88), "3) Taille de la salle inchangée (13×9 / 15×11 / 17×11), aucune tuile en plus, aucun autre changement de gameplay.", font=font(11), fill=DESC, anchor="ls")
    d.text((M + 18, y2 + 114), "Réponds « ok je valide » pour que j'intègre, ou dis-moi si tu préfères un autre cadrage.", font=font(10.5, False), fill=AMB, anchor="ls")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.save(OUT)
    return OUT


def main():
    print("Planche generee :", composer())


if __name__ == "__main__":
    main()
