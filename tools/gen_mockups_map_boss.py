# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — MAPS / ARÈNES DE BOSS (Forêt / Désert / Volcan), version GRAND FORMAT 15×11.
Exemples AVANT toute intégration dans le jeu. Génère docs/designs/18-map-boss.png
Usage : python tools/gen_mockups_map_boss.py
"""
import os

from PIL import Image, ImageChops, ImageDraw, ImageEnhance

import art
import gen_mockups_boss as gb
import gen_mockups_marche as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")

TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)
ACC = {"foret": (140, 236, 176), "desert": (255, 156, 206), "volcan": (255, 166, 96)}
LV = {"foret": (120, 240, 170), "desert": (255, 140, 196), "volcan": (255, 150, 60)}

font = gm.font

COLS, ROWS = 15, 11
ZOOM_ARENE = 0.75          # caméra dézoomée dans l'arène (zoom 1 dans les 15 stages)
T = int(round(64 * ZOOM_ARENE))  # 48 px par case dans l'arène

ARENES = {
    "foret": dict(
        nom="Clairière des Racines",
        piliers=[(2, 2), (12, 2), (2, 8), (12, 8)],
        coeurs=[(4, 3), (10, 7)],
        pil_txt="4 souches-arbres bloquantes aux coins : (2,2) (12,2) (2,8) (12,8)",
        deco="mousse, racines et touffes au sol (non bloquant)",
        astuce="Grande clairière ouverte (9×5 au centre) : idéale pour découvrir le boss ; le Gardien Sylvestre est lent et laisse le temps de viser un Flash.",
    ),
    "desert": dict(
        nom="Arène des Dunes",
        piliers=[(3, 4), (11, 4), (3, 6), (11, 6)],
        coeurs=[(5, 3), (9, 8)],
        pil_txt="4 obélisques bloquants (2 paires latérales) : (3,4) (11,4) (3,6) (11,6)",
        deco="sable rose, ondulations et croissants au sol (non bloquant)",
        astuce="Grande piste centrale de 7 cases de large entre les obélisques ; les Chasseurs invoqués contournent par les couloirs latéraux.",
    ),
    "volcan": dict(
        nom="Cœur du Volcan",
        piliers=[(2, 3), (12, 3), (2, 7), (12, 7), (5, 5), (9, 5)],
        coeurs=[(4, 4), (10, 6)],
        pil_txt="6 pics de basalte : coins (2,3) (12,3) (2,7) (12,7) + intérieurs (5,5) (9,5)",
        deco="basalte et fissures de lave au sol (non bloquant)",
        astuce="Six pics forment 3 couloirs et un passage central de 3 cases : le centre reste dégagé pour le Flash (rayon 3,5 cases) face au Colosse de Lave.",
    ),
}

BOSS_START = (7, 2)
BOBO_START = (7, 9)
PORTAIL = (7, 10)


def rendre_arene(theme, piliers, coeurs=(), out_w=400):
    """Rendu « en jeu » de l'arène 15×11 à zoom 0,75 (tuiles du monde, murs, piliers, portail, boss, Bobo, lumière)."""
    w, h = COLS * T, ROWS * T
    img = Image.new("RGBA", (w, h), (8, 12, 22, 255))
    for y in range(ROWS):
        for x in range(COLS):
            bord = x in (0, COLS - 1) or y in (0, ROWS - 1)
            pil = (x, y) in piliers
            if bord or pil:
                t = art.render_wall_theme(theme, (x * 3 + y * 5) % 4, T).convert("RGBA")
            else:
                t = art.render_floor_theme(theme, (x * 3 + y * 5) % 5, T).convert("RGBA")
            img.paste(t, (x * T, y * T))
    rgb = ImageEnhance.Brightness(img.convert("RGB")).enhance(0.90)
    # lumières : lanterne chaude autour de Bobo + lueur du monde autour du boss
    couleur_boss = {"foret": (140, 230, 170), "desert": (255, 120, 170), "volcan": (255, 150, 80)}[theme]
    k = w / 64.0
    bx = (BOSS_START[0] + 0.5) * T / k
    by = (BOSS_START[1] + 0.5) * T / k
    bobx = (BOBO_START[0] + 0.5) * T / k
    bobyy = (BOBO_START[1] + 0.5) * T / k
    glow = art.radial_glow(w, k, [(bobx, bobyy, 27.0, (255, 214, 150), 125),
                                   (bx, by, 20.0, couleur_boss, 46)]).crop((0, 0, w, h))
    lumiere = Image.alpha_composite(Image.new("RGBA", (w, h), (0, 0, 0, 255)), glow).convert("RGB")
    rgb = ImageChops.screen(rgb, lumiere)
    img = rgb.convert("RGBA")
    # liseré du monde autour des piliers (pour bien les repérer sur le rendu)
    acc = {"foret": (120, 236, 170), "desert": (255, 120, 180), "volcan": (255, 150, 70)}[theme]
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    do = ImageDraw.Draw(ov)
    for (px_, py_) in piliers:
        do.rounded_rectangle([px_ * T + 3, py_ * T + 3, (px_ + 1) * T - 4, (py_ + 1) * T - 4], radius=6,
                             outline=acc + (210,), width=2)
    img.alpha_composite(ov)
    # portail (entrée puis sortie) au centre bas : cellule (7,10)
    port = Image.open(os.path.join(ROOT, "assets", "sprites", "objets", "portail_ouvert_a.png")).convert("RGBA")
    port = port.resize((T, T), Image.LANCZOS)
    img.alpha_composite(port, (PORTAIL[0] * T, PORTAIL[1] * T))
    # cœurs de secours (exemples de positions aléatoires) : halo doré + sprite cœur
    for (cx_, cy_) in coeurs:
        hx = int((cx_ + 0.5) * T - 23)
        hy = int((cy_ + 0.5) * T - 23)
        g = art.radial_glow(64, 1.0, [(32, 32, 30, (255, 220, 130), 120)]).resize((58, 58), Image.LANCZOS)
        img.alpha_composite(g, (hx - 6, hy - 6))
        heart = Image.open(os.path.join(ROOT, "assets", "sprites", "objets", "coeur_a.png")).convert("RGBA").resize((44, 44), Image.LANCZOS)
        img.alpha_composite(heart, (hx, hy))
    # boss au centre haut : cellule (7,2) — 120 px logiques × 0,75 ≈ 90 px
    bh = 88
    boss = gb.render_boss(theme, 0, size=bh)
    bpx = int((BOSS_START[0] + 0.5) * T - bh / 2)
    bpy = int((BOSS_START[1] + 0.5) * T - bh / 2) - 3
    img.alpha_composite(boss, (bpx, bpy))
    # Bobo en bas au centre : cellule (7,9) — 64 × 0,75 = 48 px
    bob = art.render_bobo("up", "idle", 46)
    img.alpha_composite(bob, (int((BOBO_START[0] + 0.5) * T - 23), int((BOBO_START[1] + 0.5) * T - 23)))
    return img.resize((out_w, int(round(out_w * h / w))), Image.LANCZOS).convert("RGB")


def schema(theme, piliers, coeurs=(), cell=17, pad=10):
    """Grille schématique 15×11 : murs, sol, piliers, départs Bobo / boss, portail."""
    w, h = COLS * cell + pad * 2, ROWS * cell + pad * 2
    img = Image.new("RGB", (w, h), (12, 18, 36))
    d = ImageDraw.Draw(img)
    acc = {"foret": (86, 214, 138), "desert": (255, 110, 170), "volcan": (255, 132, 62)}[theme]
    for y in range(ROWS):
        for x in range(COLS):
            px, py = pad + x * cell, pad + y * cell
            bord = x in (0, COLS - 1) or y in (0, ROWS - 1)
            pil = (x, y) in piliers
            if bord:
                fill, outline = (34, 46, 74), (64, 86, 130)
            elif pil:
                fill, outline = acc, (255, 255, 255)
            else:
                fill, outline = (18, 28, 50), (36, 52, 88)
            d.rectangle([px, py, px + cell - 1, py + cell - 1], fill=fill, outline=outline)

    def marqueur(pt, txt, col, fond=None):
        px, py = pad + pt[0] * cell, pad + pt[1] * cell
        if fond is not None:
            d.rectangle([px, py, px + cell - 1, py + cell - 1], fill=fond, outline=col)
        d.text((px + cell // 2, py + cell // 2 + 1), txt, font=font(10), fill=col, anchor="mm")

    for c in coeurs:
        marqueur(c, "C", (255, 224, 120), fond=(50, 42, 16))
    marqueur(BOSS_START, "B", (255, 226, 120), fond=(60, 44, 20))
    marqueur(BOBO_START, "b", (120, 236, 255), fond=(16, 40, 58))
    marqueur(PORTAIL, "P", (200, 255, 220), fond=(20, 60, 50))
    return img


def composer():
    W = 1080
    GAUCHE = 24
    X_ARENE = 276
    X_SCHEMA = 700
    LIGNE = 318
    HAUT = 118
    H_FOOT_PREVU = 220
    H = HAUT + 3 * LIGNE + H_FOOT_PREVU

    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((24, 44), "BOBO  ·  Arènes de boss — exemples de maps (Forêt / Désert / Volcan) — GRAND FORMAT 15×11",
           font=font(20), fill=TEXT, anchor="ls")
    d.text((24, 62), "Même salle 15×11 cases (13×9 intérieur + murs) dans les 3 mondes · 225 cases · caméra dézoomée à 0,75 dans l'arène :",
           font=font(11.5), fill=MUTED, anchor="ls")
    d.text((24, 78), "720×528 px à l'écran → entière visible en paysage (26,6×15 cases visibles) ET en portrait (15 cases de large pile = 720 px) · les 15 stages restent au zoom 1",
           font=font(11.5), fill=MUTED, anchor="ls")

    y = HAUT
    for th in ("foret", "desert", "volcan"):
        a = ARENES[th]
        acc = ACC[th]
        titre = {"foret": "MONDE 1 · AUBE — Forêt", "desert": "MONDE 2 · CRÉPUSCULE — Désert",
                 "volcan": "MONDE 3 · ÉCLIPSE — Volcan"}[th]
        d.text((GAUCHE, y + 14), titre, font=font(13), fill=acc, anchor="ls")
        d.text((GAUCHE, y + 36), a["nom"], font=font(16), fill=TEXT, anchor="ls")
        lignes = [("Grille 15×11 cases (13×9 intérieur + murs).", DESC),
                  (a["pil_txt"], DESC),
                  ("Boss au départ : (7,2) centre-haut.", DESC),
                  ("Bobo entre en (7,9), bas centre.", DESC),
                  ("Portail en (7,10) bas centre : entrée puis sortie.", DESC),
                  ("Cœurs de secours : positions ALÉATOIRES (exemples ci-contre) → +1 vie.", DESC),
                  ("Décor : " + a["deco"] + ".", MUTED)]
        yy = y + 60
        for txt, col in lignes:
            mots, l2, cur = txt.split(), [], ""
            for m in mots:
                test = (cur + " " + m).strip()
                if d.textlength(test, font=font(11, False)) > 238 and cur:
                    l2.append(cur)
                    cur = m
                else:
                    cur = test
            if cur:
                l2.append(cur)
            for l in l2[:3]:
                d.text((GAUCHE, yy), l, font=font(11, False), fill=col, anchor="ls")
                yy += 14.5
            yy += 2
        arene = rendre_arene(th, a["piliers"], a["coeurs"])
        sheet.paste(arene, (X_ARENE, y + 8))
        d.text((X_ARENE + 4, y + 8 + arene.height + 3),
               "Rendu en jeu à zoom 0,75 (éclairci pour lire la map ; en vrai : nuit + lanterne)", font=font(9.5, False), fill=MUTED, anchor="ls")
        sch = schema(th, a["piliers"], a["coeurs"])
        sheet.paste(sch, (X_SCHEMA, y + 8))
        leg = "Schéma 15×11 : b Bobo · B boss · P portail · C cœur aléat. · vif = pilier"
        fl = 9.5
        while fl > 7.5 and d.textlength(leg, font=font(fl, False)) > 356:
            fl -= 0.5
        d.text((X_SCHEMA + 2, y + 8 + sch.height + 10), leg, font=font(fl, False), fill=MUTED, anchor="ls")
        mots, l2, cur = a["astuce"].split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(10.5, False)) > 356 and cur:
                l2.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            l2.append(cur)
        ytxt = y + 8 + sch.height + 30
        for i, l in enumerate(l2[:4]):
            d.text((X_SCHEMA + 2, ytxt + i * 13.5), ("• " if i == 0 else "  ") + l, font=font(10.5, False), fill=DESC, anchor="ls")
        y += LIGNE

    # --- notes (repliées sur la largeur) ---
    puces = [
        "Grande salle fermée : bordure de murs du monde + piliers bloquants ; le reste est du sol praticable — mêmes collisions et mêmes tuiles que les stages.",
        "Caméra dézoomée à 0,75 dans l'arène (les 15 stages gardent le zoom 1) : 15×11 cases = 720×528 px → toute la salle visible en paysage comme en portrait.",
        "Portail bas centre : Bobo entre par là (le portail se referme), et il se rouvre quand le boss tombe à 0 PV → sortie → écran « MISSION ACCOMPLIE ».",
        "Cœurs de secours : apparaissent sur une case libre ALÉATOIRE toutes les 10 s (max 2 au sol, ils disparaissent après 12 s), seulement si Bobo a moins de 3 vies ; les prendre rend +1 vie (plafond 3), sans accélérer le boss ni invoquer d'ombre.",
        "En jeu : nuit + lanterne de Bobo (seule la zone autour de lui est éclairée) ; le boss a son propre halo coloré. Décor au sol = purement visuel.",
        "Boss : 1 case de contact (rayon 44 px), se déplace sur la grille en contournant les piliers. Aucun code de jeu modifié pour l'instant (maquette).",
    ]
    larg = W - 48 - 32
    lignes_f = []
    for p in puces:
        mots, l2, cur = p.split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(11, False)) > larg and cur:
                l2.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            l2.append(cur)
        lignes_f.append(l2)
    total = sum(len(l) for l in lignes_f) + len(lignes_f)  # + un petit espace entre puces
    box_h = 46 + total * 17 + 14
    d.rounded_rectangle([24, y, W - 24, y + box_h], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((44, y + 22), "Règles de la map (communes aux 3 arènes)", font=font(15), fill=TEXT, anchor="ls")
    yy = y + 46
    for l2 in lignes_f:
        for i, l in enumerate(l2):
            d.text((48, yy), ("•  " if i == 0 else "    ") + l, font=font(11, False), fill=DESC, anchor="ls")
            yy += 17
        yy += 2

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "18-map-boss.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
