# -*- coding: utf-8 -*-
"""Maquette (proposition) — PC Espace = Flash / Entrée = arme, mobile arme auto quand on vise un ennemi,
modes de difficulté (Facile / Moyen / Difficile / Impossible) et effets de mouvement des boss.
Génère docs/designs/26-commandes-difficulte-boss.png
Usage : python tools/gen_mockups_maj_commandes_difficulte.py
"""
import os

from PIL import Image, ImageDraw

import gen_mockups_marche as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs", "26-commandes-difficulte-boss.png")
font = gm.font
TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)
AMB = (255, 199, 87)
CYAN = (0, 229, 255)
VERT = (140, 236, 176)
ROUGE = (255, 110, 110)
VIOLET = (190, 160, 255)


def keycap(d, x, y, w, h, label, col=(36, 52, 92), txt=(236, 244, 255), size=13):
    d.rounded_rectangle([x, y + 4, x + w, y + h + 4], radius=9, fill=(6, 10, 22))
    d.rounded_rectangle([x, y, x + w, y + h], radius=9, fill=col, outline=(90, 120, 170), width=2)
    d.line([(x + 8, y + h - 7), (x + w - 8, y + h - 7)], fill=(16, 24, 48), width=2)
    d.text((x + w / 2, y + h / 2 + 1), label, font=font(size), fill=txt, anchor="mm")


def fleche(d, x, y, w=34, col=(120, 160, 220)):
    d.line([(x, y), (x + w - 9, y)], fill=col, width=3)
    d.polygon([(x + w, y), (x + w - 11, y - 6), (x + w - 11, y + 6)], fill=col)


def badge(d, x, y, n, col):
    d.ellipse([x, y, x + 30, y + 30], fill=(12, 18, 36), outline=col, width=2)
    d.text((x + 15, y + 16), str(n), font=font(14), fill=col, anchor="mm")


def ligne_effet(d, x, y, col, kind):
    """Petit aperçu d'une traînée de particules derrière le boss."""
    d.ellipse([x, y, x + 220, y + 64], fill=(12, 18, 36), outline=(40, 54, 92), width=1)
    # boss simplifié
    bx, by = x + 172, y + 32
    if kind == "foret":
        d.rounded_rectangle([bx - 17, by - 17, bx + 17, by + 17], radius=9, fill=(40, 96, 66), outline=(120, 230, 160), width=2)
        d.ellipse([bx - 7, by - 5, bx - 1, by + 1], fill=(220, 255, 230))
        d.ellipse([bx + 1, by - 5, bx + 7, by + 1], fill=(220, 255, 230))
    elif kind == "desert":
        d.rounded_rectangle([bx - 17, by - 17, bx + 17, by + 17], radius=9, fill=(70, 32, 66), outline=(255, 110, 180), width=2)
        d.arc([bx - 20, by - 24, bx + 20, by + 4], 200, 340, fill=(255, 200, 90), width=3)
        d.ellipse([bx - 7, by - 3, bx - 1, by + 3], fill=(255, 230, 245))
        d.ellipse([bx + 1, by - 3, bx + 7, by + 3], fill=(255, 230, 245))
    else:
        d.rounded_rectangle([bx - 17, by - 17, bx + 17, by + 17], radius=9, fill=(84, 38, 24), outline=(255, 130, 60), width=2)
        d.polygon([(bx - 11, by - 17), (bx - 5, by - 28), (bx, by - 17), (bx + 5, by - 28), (bx + 11, by - 17)], fill=(255, 150, 70))
        d.ellipse([bx - 7, by - 3, bx - 1, by + 3], fill=(255, 230, 200))
        d.ellipse([bx + 1, by - 3, bx + 7, by + 3], fill=(255, 230, 200))
    # traînée
    if kind == "foret":
        for k, (dx, dy, r) in enumerate(((120, 26, 3), (100, 40, 2.4), (82, 22, 2.8), (60, 38, 2.2), (42, 26, 2.4))):
            d.ellipse([x + dx - r, y + dy - r, x + dx + r, y + dy + r], fill=(120, 230, 160) if k % 2 == 0 else (255, 236, 140))
        d.arc([x + 28, y + 10, x + 170, y + 54], 200, 340, fill=(120, 230, 160), width=2)
    elif kind == "desert":
        for k in range(9):
            dx = 34 + k * 13
            dy = 24 + (k * 7) % 22
            d.ellipse([x + dx, y + dy, x + dx + 3, y + dy + 3], fill=(255, 206, 110))
        for k in range(3):
            d.arc([x + 36 + k * 34, y + 38 - k * 3, x + 96 + k * 34, y + 52 + k * 3], 195, 345, fill=(255, 150, 200), width=2)
    else:
        for k in range(8):
            dx = 34 + k * 15
            dy = 22 + (k * 11) % 26
            if k % 2 == 0:
                d.ellipse([x + dx, y + dy, x + dx + 4, y + dy + 4], fill=(255, 140, 60))
            else:
                d.rectangle([x + dx, y + dy, x + dx + 3, y + dy + 3], fill=(160, 150, 150))
        d.arc([x + 28, y + 12, x + 172, y + 58], 200, 340, fill=(255, 130, 60), width=2)


def composer():
    W = 1080
    M = 20
    H = 870
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((M, 42), "BOBO  ·  Commandes, difficulté & effets de mouvement des boss — proposition avant intégration", font=font(19), fill=TEXT, anchor="ls")
    d.text((M, 72), "Valide ce que tu veux garder (réponds « ok je valide » ou précise ce qui change). Aucun code de jeu modifié pour l'instant.", font=font(11.5, False), fill=MUTED, anchor="ls")

    # ---------------- 1) Commandes ----------------
    y = 98
    d.text((M, y), "1 · Commandes (plus de double appui pour l'arme)", font=font(15), fill=TEXT, anchor="ls")
    # PC
    d.rounded_rectangle([M, y + 20, W // 2 - 10, y + 150], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((M + 16, y + 42), "PC / manette", font=font(13.5), fill=CYAN, anchor="ls")
    keycap(d, M + 18, y + 60, 108, 38, "ESPACE")
    fleche(d, M + 134, y + 79, 26)
    d.text((M + 170, y + 71), "FLASH", font=font(15), fill=AMB, anchor="ls")
    d.text((M + 170, y + 90), "1 appui = Flash immédiat", font=font(10, False), fill=DESC, anchor="ls")
    keycap(d, M + 18, y + 106, 108, 34, "ENTRÉE", size=12)
    fleche(d, M + 134, y + 123, 26)
    d.text((M + 170, y + 114), "ARME SPÉCIALE", font=font(14), fill=VERT, anchor="ls")
    d.text((M + 170, y + 132), "1 appui = arme équipée (sans Flash)", font=font(10, False), fill=DESC, anchor="ls")
    # Mobile
    x2 = W // 2 + 10
    d.rounded_rectangle([x2, y + 20, W - M, y + 150], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((x2 + 16, y + 42), "Mobile (tactile)", font=font(13.5), fill=CYAN, anchor="ls")
    d.text((x2 + 16, y + 66), "• Joystick = déplacer + viser", font=font(11), fill=TEXT, anchor="ls")
    d.text((x2 + 16, y + 88), "• Double-tap = Flash (différé 0,40 s)", font=font(11), fill=AMB, anchor="ls")
    d.text((x2 + 16, y + 110), "• Arme spéciale = AUTOMATIQUE quand Bobo vise un ennemi / le boss", font=font(10.5), fill=VERT, anchor="ls")
    d.text((x2 + 16, y + 128), "  à portée de l'arme (Pistolet droit, Givre cône, Marteau autour) et prête.", font=font(10.5, False), fill=DESC, anchor="ls")
    d.text((x2 + 16, y + 142), "  Plus de triple-tap.", font=font(9.5, False), fill=MUTED, anchor="ls")

    # ---------------- 2) Difficulté ----------------
    y2 = y + 172
    d.text((M, y2), "2 · Réglages > Difficulté (choix enregistré dans la sauvegarde, appliqué au stage suivant)", font=font(15), fill=TEXT, anchor="ls")
    cols = [("Mode", 120), ("Vies", 76), ("Boss (PV)", 100), ("Ennemis", 104), ("Boss : coups pour -1 PV", 420)]
    x = M
    hy = y2 + 20
    d.rounded_rectangle([M, hy, W - M, hy + 34], radius=8, fill=(20, 30, 58), outline=(50, 68, 110), width=1)
    for nom, larg in cols:
        d.text((x + 12, hy + 18), nom, font=font(11), fill=DESC, anchor="lm")
        x += larg
    modes = [
        ("FACILE", VERT, "5", "8", "×0,85", "1 Flash ou 1 arme = -1 PV"),
        ("MOYEN (défaut)", CYAN, "3", "10", "×1,00", "1 Flash ou 1 arme = -1 PV (actuel)"),
        ("DIFFICILE", AMB, "3", "12", "×1,15", "1 Flash ou 1 arme = -1 PV"),
        ("IMPOSSIBLE", ROUGE, "1", "10", "×1,25", "Forêt : 3 Flash ou 2 arme · Désert : 4 Flash ou 3 arme · Volcan : 5 Flash ou 4 arme"),
    ]
    ry = hy + 38
    for i, (nom, col, vies, pv, vit, coups) in enumerate(modes):
        d.rounded_rectangle([M, ry, W - M, ry + 42], radius=8, fill=(12, 18, 36) if i % 2 == 0 else (14, 21, 42), outline=(40, 54, 92), width=1)
        x = M
        fill = col
        d.rounded_rectangle([M + 10, ry + 10, M + 18, ry + 32], radius=3, fill=col)
        vals = [nom, vies, pv, vit, coups]
        for k, ((_, larg), val) in enumerate(zip(cols, vals)):
            d.text((x + 26 if k == 0 else x + 12, ry + 22), val, font=font(11 if k != 4 else 9.5), fill=fill if k == 0 else TEXT, anchor="lm")
            x += larg
        ry += 46
    d.text((M, ry + 6), "Impossible : « après chaque monde, ajouter » → +1 Flash et +1 arme par PV à chaque monde (Forêt 3/2, Désert 4/3, Volcan 5/4). Les dégâts infligés à Bobo restent 1 vie par contact / projectile.", font=font(10, False), fill=MUTED, anchor="ls")
    d.text((M, ry + 22), "Facile : 5 vies max (cœurs de soin plafonnés à 5) ; Difficile/Impossible : 3 / 1 vie max (pas de soin au-dessus du max).", font=font(10, False), fill=MUTED, anchor="ls")

    # ---------------- 3) Effets de mouvement des boss ----------------
    y3 = ry + 42
    d.text((M, y3), "3 · Effets de mouvement des boss (en plus du rebond / balancement déjà ajouté)", font=font(15), fill=TEXT, anchor="ls")
    cartes = [
        ("foret", "Forêt", "Traînée de feuilles + lucioles, anneau vert au sol à chaque pas", VERT),
        ("desert", "Désert", "Traînée de sable + grains dorés, ondulations roses au sol", (255, 130, 190)),
        ("volcan", "Volcan", "Traînée de braises + cendres, fissure / anneau de lave au sol", AMB),
    ]
    for i, (kind, titre, sous, col) in enumerate(cartes):
        x = M + i * 348
        d.rounded_rectangle([x, y3 + 20, x + 328, y3 + 176], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
        d.text((x + 14, y3 + 42), titre, font=font(13.5), fill=col, anchor="ls")
        ligne_effet(d, x + 12, y3 + 54, col, kind)
        mots, ligne, lignes = sous.split(), "", []
        for m in mots:
            test = (ligne + " " + m).strip()
            if d.textlength(test, font=font(10, False)) > 296:
                lignes.append(ligne)
                ligne = m
            else:
                ligne = test
        if ligne:
            lignes.append(ligne)
        for k, l in enumerate(lignes[:2]):
            d.text((x + 14, y3 + 138 + k * 15), l, font=font(10, False), fill=DESC, anchor="ls")
    d.text((M, y3 + 192), "Aussi : petite gerbe de particules à l'apparition et à chaque pas ; rien qui change les dégâts ou les hitbox.", font=font(10, False), fill=MUTED, anchor="ls")

    # ---------------- Footer ----------------
    yf = y3 + 210
    d.rounded_rectangle([M, yf, W - M, yf + 76], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((M + 18, yf + 22), "À valider", font=font(14), fill=TEXT, anchor="ls")
    d.text((M + 18, yf + 42), "1) Espace = Flash, Entrée = arme sur PC ; mobile = arme automatique quand on vise un ennemi.  2) Tableau des 4 difficultés ci-dessus (Moyen par défaut).", font=font(10.5, False), fill=DESC, anchor="ls")
    d.text((M + 18, yf + 58), "3) Règle Impossible des boss (Forêt 3 Flash / 2 arme, +1 par monde).  4) Traînées et effets de mouvement par monde pour les boss.", font=font(10.5, False), fill=DESC, anchor="ls")

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    sheet.save(OUT)
    return OUT


def main():
    print("Planche generee :", composer())


if __name__ == "__main__":
    main()
