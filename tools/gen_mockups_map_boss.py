# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — MAPS / ARÈNES DE BOSS (Forêt / Désert / Volcan).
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

COLS, ROWS, T = 11, 9, 64

ARENES = {
    "foret": dict(
        nom="Clairière des Racines",
        piliers=[(2, 2), (8, 2), (2, 6), (8, 6)],
        pil_txt="4 souches-arbres bloquantes : (2,2) (8,2) (2,6) (8,6)",
        deco="mousse, racines et touffes au sol (non bloquant)",
        astuce="Arène ouverte, coins occupés : idéale pour découvrir le boss ; le Gardien Sylvestre est lent et laisse le temps de viser un Flash.",
    ),
    "desert": dict(
        nom="Arène des Dunes",
        piliers=[(2, 4), (8, 4)],
        pil_txt="2 obélisques bloquants : (2,4) et (8,4)",
        deco="sable rose, ondulations et croissants au sol (non bloquant)",
        astuce="Deux obélisques sur les côtés : la piste centrale (7×7) reste large ; les Chasseurs invoqués peuvent contourner par les bords.",
    ),
    "volcan": dict(
        nom="Cœur du Volcan",
        piliers=[(2, 3), (8, 3), (2, 5), (8, 5)],
        pil_txt="4 pics de basalte bloquants : (2,3) (8,3) (2,5) (8,5)",
        deco="basalte et fissures de lave au sol (non bloquant)",
        astuce="Quatre pics forment trois couloirs ; le centre reste dégagé pour le Flash (rayon 3,5 cases) face au Colosse de Lave.",
    ),
}

BOSS_START = (5, 2)
BOBO_START = (5, 7)
PORTAIL = (5, 8)


def rendre_arene(theme, piliers, out_w=352):
    """Rendu « en jeu » de l'arène 11×9 (tuiles du monde, murs, piliers, portail, boss, Bobo, lumière)."""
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
    glow = art.radial_glow(w, w / 64.0, [(32.0, 43.0, 27.0, (255, 214, 150), 125),
                                          (32.0, 21.5, 21.0, couleur_boss, 46)]).crop((0, 0, w, h))
    lumiere = Image.alpha_composite(Image.new("RGBA", (w, h), (0, 0, 0, 255)), glow).convert("RGB")
    rgb = ImageChops.screen(rgb, lumiere)
    img = rgb.convert("RGBA")
    # liseré du monde autour des piliers (pour bien les repérer sur le rendu)
    acc = {"foret": (120, 236, 170), "desert": (255, 120, 180), "volcan": (255, 150, 70)}[theme]
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    do = ImageDraw.Draw(ov)
    for (px_, py_) in piliers:
        do.rounded_rectangle([px_ * T + 3, py_ * T + 3, (px_ + 1) * T - 4, (py_ + 1) * T - 4], radius=7,
                             outline=acc + (210,), width=3)
    img.alpha_composite(ov)
    # portail (entrée puis sortie) au centre bas : cellule (5,8)
    port = Image.open(os.path.join(ROOT, "assets", "sprites", "objets", "portail_ouvert_a.png")).convert("RGBA")
    port = port.resize((T, T), Image.LANCZOS)
    img.alpha_composite(port, (PORTAIL[0] * T, PORTAIL[1] * T))
    # boss au centre haut : cellule (5,2)
    bh = 104
    boss = gb.render_boss(theme, 0, size=bh)
    bx = int((BOSS_START[0] + 0.5) * T - bh / 2)
    by = int((BOSS_START[1] + 0.5) * T - bh / 2) - 4
    img.alpha_composite(boss, (bx, by))
    # Bobo en bas au centre : cellule (5,7)
    bob = art.render_bobo("up", "idle", 56)
    img.alpha_composite(bob, (int((BOBO_START[0] + 0.5) * T - 28), int((BOBO_START[1] + 0.5) * T - 28)))
    return img.resize((out_w, int(round(out_w * h / w))), Image.LANCZOS).convert("RGB")


def schema(theme, piliers, cell=20, pad=10):
    """Grille schématique 11×9 : murs, sol, piliers, départs Bobo / boss, portail."""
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
        d.text((px + cell // 2, py + cell // 2 + 1), txt, font=font(11), fill=col, anchor="mm")

    marqueur(BOSS_START, "B", (255, 226, 120), fond=(60, 44, 20))
    marqueur(BOBO_START, "b", (120, 236, 255), fond=(16, 40, 58))
    marqueur(PORTAIL, "P", (200, 255, 220), fond=(20, 60, 50))
    return img


def composer():
    W = 1080
    GAUCHE = 24
    X_ARENE = 284
    X_SCHEMA = 660
    LIGNE = 314
    HAUT = 118
    H = HAUT + 3 * LIGNE + 172

    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((24, 44), "BOBO  ·  Arènes de boss — exemples de maps (Forêt / Désert / Volcan)", font=font(21), fill=TEXT, anchor="ls")
    d.text((24, 78), "Même salle 11×9 cases (9×7 intérieur + murs) dans les 3 mondes · 704×576 px : entière visible en paysage (20×11,25 cases) et en portrait (11,25 cases de large)",
           font=font(12), fill=MUTED, anchor="ls")

    y = HAUT
    for th in ("foret", "desert", "volcan"):
        a = ARENES[th]
        acc = ACC[th]
        titre = {"foret": "MONDE 1 · AUBE — Forêt", "desert": "MONDE 2 · CRÉPUSCULE — Désert",
                 "volcan": "MONDE 3 · ÉCLIPSE — Volcan"}[th]
        d.text((GAUCHE, y + 14), titre, font=font(13), fill=acc, anchor="ls")
        d.text((GAUCHE, y + 36), a["nom"], font=font(16), fill=TEXT, anchor="ls")
        lignes = [("Grille 11×9 cases (9×7 intérieur + murs).", DESC),
                  (a["pil_txt"], DESC),
                  ("Boss au départ : (5,2) centre-haut.", DESC),
                  ("Bobo entre en (5,7), bas centre.", DESC),
                  ("Portail en (5,8) bas centre : entrée puis sortie.", DESC),
                  ("Décor : " + a["deco"] + ".", MUTED)]
        yy = y + 60
        for txt, col in lignes:
            mots, l2, cur = txt.split(), [], ""
            for m in mots:
                test = (cur + " " + m).strip()
                if d.textlength(test, font=font(11, False)) > 244 and cur:
                    l2.append(cur)
                    cur = m
                else:
                    cur = test
            if cur:
                l2.append(cur)
            for l in l2[:2]:
                d.text((GAUCHE, yy), l, font=font(11, False), fill=col, anchor="ls")
                yy += 14.5
            yy += 2
        sheet.paste(rendre_arene(th, a["piliers"]), (X_ARENE, y + 8))
        d.text((X_ARENE + 4, y + 8 + 292), "Rendu en jeu (éclairci pour lire la map ; en vrai : nuit + lanterne)", font=font(10, False), fill=MUTED, anchor="ls")
        sch = schema(th, a["piliers"])
        sheet.paste(sch, (X_SCHEMA, y + 8))
        d.text((X_SCHEMA + 4, y + 8 + sch.height + 12), "Schéma 11×9 : b = Bobo · B = boss · P = portail · cases vives = piliers", font=font(9.5, False), fill=MUTED, anchor="ls")
        # puce d'astuce
        mots, l2, cur = a["astuce"].split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(10.5, False)) > 390 and cur:
                l2.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            l2.append(cur)
        ytxt = y + 8 + sch.height + 32
        for i, l in enumerate(l2[:4]):
            d.text((X_SCHEMA + 4, ytxt + i * 13.5), ("• " if i == 0 else "  ") + l, font=font(10.5, False), fill=DESC, anchor="ls")
        y += LIGNE

    # --- notes ---
    d.rounded_rectangle([24, y, W - 24, y + 148], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((44, y + 22), "Règles de la map (communes aux 3 arènes)", font=font(15), fill=TEXT, anchor="ls")
    puces = [
        "Salle fermée : bordure de murs du monde + piliers bloquants (murs) ; le reste est du sol praticable — mêmes collisions et mêmes tuiles que les stages.",
        "Portail bas centre : Bobo entre par là (le portail se referme), et il se rouvre quand le boss tombe à 0 PV → sortie → écran « MISSION ACCOMPLIE ».",
        "En jeu : nuit + lanterne de Bobo (seule la zone autour de lui est éclairée, comme dans les stages) ; le boss a son propre halo coloré.",
        "Boss : 1 case de contact (rayon 44 px comme les autres ombres) ; il se déplace sur la grille et contourne les piliers. Décor au sol = purement visuel.",
        "Les 15 stages restent inchangés ; l'arène n'existe qu'en phase 2 de x-5 (après le portail). Aucun code de jeu modifié pour l'instant.",
    ]
    for i, p in enumerate(puces):
        d.text((48, y + 46 + i * 18.5), "•  " + p, font=font(11, False), fill=DESC, anchor="ls")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "18-map-boss.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
