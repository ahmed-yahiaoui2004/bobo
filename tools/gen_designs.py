# -*- coding: utf-8 -*-
"""
BOBO — Générateur des planches de design (à valider par l'utilisateur).
Sorties : docs/designs/01-bobo.png, etc.

Usage : python tools/gen_designs.py [bobo|tous]
"""
import math
import os
import random
import sys

from PIL import Image, ImageDraw, ImageFont

import art

BASE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(BASE, "..", "docs", "designs")
FONT_DIR = r"C:\Windows\Fonts"

BG = (7, 11, 28, 255)
GRID_BG = (12, 21, 46, 255)
PANEL = (12, 20, 48, 255)
PANEL_LINE = (27, 51, 96, 255)
PANEL_DARK = (8, 13, 29, 255)
TXT = (232, 244, 255, 255)
TXT_DIM = (159, 179, 217, 255)
CYAN = (0, 229, 255, 255)
CYAN_SOFT = (34, 211, 238, 255)
AMBER = (255, 200, 87, 255)
MAGENTA = (255, 60, 172, 255)


def font(name, size):
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), size)
    except Exception:
        return ImageFont.load_default()


def f_bold(s):
    return font("segoeuib.ttf", s)


def f_semi(s):
    return font("seguisb.ttf", s)


def f_ui(s):
    return font("segoeui.ttf", s)


def f_mono(s):
    return font("consola.ttf", s)


def f_monob(s):
    return font("consolab.ttf", s)


def fond(w, h, graine=7):
    img = Image.new("RGBA", (w, h), BG)
    d = ImageDraw.Draw(img)
    for x in range(0, w + 1, 30):
        d.line([x, 0, x, h], fill=(10, 18, 40, 255), width=1)
    for y in range(0, h + 1, 30):
        d.line([0, y, w, y], fill=(10, 18, 40, 255), width=1)
    rnd = random.Random(graine)
    for _ in range(w * h // 9000):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        c = rnd.choice([(143, 163, 200), (255, 209, 102), (34, 211, 238)])
        d.ellipse([x, y, x + rnd.choice([1, 1.5, 2]), y + rnd.choice([1, 1.5, 2])],
                  fill=(c[0], c[1], c[2], 70))
    return img


def texte(d, xy, txt, fnt, fill, anchor="la"):
    d.text(xy, txt, font=fnt, fill=fill, anchor=anchor)


def espacer(txt):
    return " ".join(txt)


# ---------------------------------------------------------------------------
#  Planche 01 — BOBO
# ---------------------------------------------------------------------------
def sheet_bobo():
    W, H = 900, 1190
    img = fond(W, H, graine=11)
    d = ImageDraw.Draw(img)

    # --- en-tête -----------------------------------------------------------
    texte(d, (30, 24), espacer("DESIGN 01 / 06"), f_monob(12), CYAN)
    texte(d, (W - 30, 24), "Étape 1  ·  en attente de validation", f_semi(12), AMBER, anchor="ra")

    d.text((30, 44), "BOBO", font=f_bold(42), fill=TXT)
    w_bobo = d.textlength("BOBO", font=f_bold(42))
    d.text((30 + w_bobo + 16, 58), "le robot-lanterne", font=f_semi(24), fill=AMBER)
    d.text((30, 98), "4 directions  ×  6 poses   ·   sprite final 64 × 64 px (aperçu ×2)   ·   lumière & ombres",
           font=f_ui(13), fill=TXT_DIM)
    d.line([30, 122, W - 30, 122], fill=PANEL_LINE, width=1)
    d.line([30, 122, 150, 122], fill=CYAN, width=3)

    # --- grille ------------------------------------------------------------
    label_w, col_w, row_h = 130, 176, 148
    gx, gy = 30 + label_w, 150
    cols = ["FACE · BAS", "DOS · HAUT", "PROFIL GAUCHE", "PROFIL DROIT"]
    rows = [
        ("Repos", "idle", art.CYAN),
        ("Marche A", "walk1", art.CYAN_DARK),
        ("Marche B", "walk2", art.CYAN_DARK),
        ("Flash", "flash", art.AMBER),
        ("Furtif", "stealth", (91, 122, 160)),
        ("Dégât", "hurt", art.HURT_LINE),
    ]

    for j, nom in enumerate(cols):
        cx = gx + j * col_w + (col_w - 16) / 2 + 8
        texte(d, (cx, gy - 14), nom, f_semi(13), TXT_DIM, anchor="mm")

    for i, (label, pose, accent) in enumerate(rows):
        y0 = gy + i * row_h

        # étiquette de ligne
        texte(d, (gx - 18, y0 + 62), label, f_semi(17), TXT, anchor="rm")
        texte(d, (gx - 18, y0 + 84), pose, f_mono(11), TXT_DIM, anchor="rm")
        d.rounded_rectangle([gx - 12 - 4, y0 + 44, gx - 12, y0 + 100], radius=2,
                            fill=(accent[0], accent[1], accent[2], 255))

        for j, direction in enumerate(("down", "up", "left", "right")):
            x0 = gx + j * col_w + 8
            fond_case = PANEL_DARK if pose == "stealth" else PANEL
            d.rounded_rectangle([x0, y0 + 2, x0 + col_w - 16, y0 + row_h - 10], radius=14,
                                fill=fond_case, outline=PANEL_LINE, width=1)
            sprite = art.render_bobo(direction, pose, 128)
            img.alpha_composite(sprite, (x0 + (col_w - 16 - 128) // 2, y0 + 6))

    # --- palette -----------------------------------------------------------
    y_pal = gy + 6 * row_h + 12
    d.line([30, y_pal, W - 30, y_pal], fill=PANEL_LINE, width=1)
    texte(d, (30, y_pal + 14), espacer("PALETTE"), f_monob(11), CYAN)

    swatches = [
        ("Ivoire", art.IVORY, "#E8F4FF"),
        ("Cyan", art.CYAN, "#00E5FF"),
        ("Ambre", art.AMBER, "#FFC857"),
        ("Nuit", art.NAVY, "#061226"),
        ("Furtif", art.STEALTH_BODY, "#7A90B6"),
        ("Dégât", art.HURT_LINE, "#FF5C7A"),
    ]
    x = 30
    y_sw = y_pal + 48
    for nom, col, code in swatches:
        d.rounded_rectangle([x, y_sw, x + 24, y_sw + 22], radius=6, fill=(col[0], col[1], col[2], 255),
                            outline=(60, 84, 130, 255), width=1)
        d.text((x + 32, y_sw + 2), nom, font=f_semi(12), fill=TXT)
        d.text((x + 32, y_sw + 18), code, font=f_mono(10), fill=TXT_DIM)
        x += 32 + max(d.textlength(nom, font=f_semi(12)), d.textlength(code, font=f_mono(10))) + 26

    texte(d, (30, H - 26), "Généré par tools/gen_designs.py  —  design à valider par l’utilisateur avant toute intégration (règle T1).",
          f_ui(11), (127, 149, 189, 255), anchor="lm")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.abspath(os.path.join(OUT, "01-bobo.png"))
    img.convert("RGB").save(chemin)
    print("Planche generee :", chemin, img.size)


# ---------------------------------------------------------------------------
#  Planche 02 — DÉCOR & PALETTE
# ---------------------------------------------------------------------------
def panneau_tuile(d, img, x, y, taille_panneau, tuile, nom, desc):
    d.rounded_rectangle([x, y, x + taille_panneau, y + taille_panneau], radius=14,
                        fill=PANEL, outline=PANEL_LINE, width=1)
    dec = (taille_panneau - tuile.width) // 2
    img.alpha_composite(tuile, (x + dec, y + dec))
    texte(d, (x + taille_panneau / 2, y + taille_panneau + 10), nom, f_semi(11), TXT, anchor="mm")
    texte(d, (x + taille_panneau / 2, y + taille_panneau + 25), desc, f_ui(9), TXT_DIM, anchor="mm")


def sheet_decor():
    W, H = 960, 1150
    img = fond(W, H, graine=23)
    d = ImageDraw.Draw(img)

    # --- en-tête -----------------------------------------------------------
    texte(d, (30, 24), espacer("DESIGN 02 / 06"), f_monob(12), CYAN)
    texte(d, (W - 30, 24), "Étape 2  ·  en attente de validation", f_semi(12), AMBER, anchor="ra")
    d.text((30, 44), "DÉCOR & PALETTE", font=f_bold(38), fill=TXT)
    w_t = d.textlength("DÉCOR & PALETTE", font=f_bold(38))
    d.text((30 + w_t + 16, 58), "tuiles, murs et ambiance lumineuse", font=f_semi(20), fill=AMBER)
    d.text((30, 96), "Tuiles 64 × 64 px (aperçu ×1,5)   ·   labyrinthe d’aperçu 13 × 7 cases   ·   simulation de la lanterne Godot 2D",
           font=f_ui(13), fill=TXT_DIM)
    d.line([30, 122, W - 30, 122], fill=PANEL_LINE, width=1)
    d.line([30, 122, 150, 122], fill=CYAN, width=3)

    # --- palette -----------------------------------------------------------
    y = 138
    texte(d, (30, y), espacer("PALETTE DÉFINITIVE"), f_monob(11), CYAN)
    palette = [
        ("Nuit", (5, 8, 22), "#050816", "fond / noir total"),
        ("Sol", art.FLOOR_BASE, "#0C1530", "dalles"),
        ("Mur", art.WALL_BASE, "#16203F", "blocs"),
        ("Arête", (76, 102, 160), "#4C66A0", "biseau clair"),
        ("Ivoire", art.IVORY, "#E8F4FF", "corps de Bobo"),
        ("Cyan", art.CYAN, "#00E5FF", "contour, yeux, halo"),
        ("Ambre", art.AMBER, "#FFC857", "lanterne, lueurs"),
        ("Or", (255, 209, 102), "#FFD166", "cœurs de lumière"),
        ("Portail", (56, 245, 165), "#38F5A5", "sortie"),
        ("Ombre", (26, 15, 46), "#1A0F2E", "ennemis"),
        ("Magenta", (255, 60, 172), "#FF3CAC", "contour des ombres"),
        ("Danger", (255, 92, 122), "#FF5C7A", "pointes, lasers"),
        ("Furtif", art.STEALTH_BODY, "#7A90B6", "Bobo sans lumière"),
        ("Texte", (232, 244, 255), "#E8F4FF", "interface"),
    ]
    cols = 7
    col_w = (W - 60) / cols
    for i, (nom, rgb, code, usage) in enumerate(palette):
        cx = 30 + (i % cols) * col_w
        cy = y + 24 + (i // cols) * 44
        d.rounded_rectangle([cx, cy, cx + 30, cy + 24], radius=6,
                            fill=(rgb[0], rgb[1], rgb[2], 255), outline=(60, 84, 130, 255), width=1)
        d.text((cx + 38, cy - 2), nom, font=f_semi(12), fill=TXT)
        d.text((cx + 38, cy + 13), code, font=f_mono(10), fill=TXT_DIM)
        d.text((cx + 38, cy + 26), usage, font=f_ui(8), fill=(127, 149, 189, 255))

    # --- tuiles de sol -----------------------------------------------------
    y = 262
    texte(d, (30, y), espacer("TUILES DE SOL"), f_monob(11), CYAN)
    texte(d, (W - 30, y), "64 × 64 px  ·  aperçu ×1,5", f_ui(11), TXT_DIM, anchor="ra")
    sols = [
        ("Sol A", "dalle simple", 0),
        ("Sol B", "grille d’aération", 1),
        ("Sol C", "trappe", 2),
        ("Sol D", "dalle fissurée", 3),
        ("Sol E", "poussière", 4),
    ]
    for i, (nom, desc, var) in enumerate(sols):
        x = 30 + i * 138
        tuile = art.render_floor(var, 96)
        panneau_tuile(d, img, x, y + 20, 116, tuile, nom, desc)

    # --- blocs de mur ------------------------------------------------------
    y = 448
    texte(d, (30, y), espacer("BLOCS DE MUR"), f_monob(11), CYAN)
    texte(d, (W - 30, y), "64 × 64 px  ·  aperçu ×1,5", f_ui(11), TXT_DIM, anchor="ra")
    murs = [
        ("Mur A", "bloc simple", 0),
        ("Mur B", "aération", 1),
        ("Mur C", "bande néon", 2),
        ("Mur D", "fissuré", 3),
    ]
    for i, (nom, desc, var) in enumerate(murs):
        x = 30 + i * 138
        tuile = art.render_wall(var, 96)
        panneau_tuile(d, img, x, y + 20, 116, tuile, nom, desc)

    # assemblage 2 × 2
    x = 30 + 4 * 138
    yp = y + 20
    d.rounded_rectangle([x, yp, x + 116, yp + 116], radius=14, fill=PANEL_DARK, outline=PANEL_LINE, width=1)
    assemblage = [(0, 0, 0), (48, 0, 0), (0, 48, 0), (48, 48, 2)]
    for dx, dy, var in assemblage:
        img.alpha_composite(art.render_wall(var, 48), (x + 10 + dx, yp + 10 + dy))
    texte(d, (x + 58, yp + 126), "Assemblage", f_semi(11), TXT, anchor="mm")
    texte(d, (x + 58, yp + 141), "2 × 2 blocs", f_ui(9), TXT_DIM, anchor="mm")

    # --- aperçu en jeu -----------------------------------------------------
    y = 626
    texte(d, (30, y), espacer("APERÇU EN JEU — COULOIR ÉCLAIRÉ PAR LA LANTERNE"), f_monob(11), CYAN)
    scene = art.render_corridor_preview(780, 420, cell=60, seed=5, rays=215)
    sx, sy = (W - 780) // 2, y + 22
    d.rounded_rectangle([sx - 3, sy - 3, sx + 783, sy + 423], radius=6, fill=None, outline=PANEL_LINE, width=2)
    img.paste(scene, (sx, sy))
    texte(d, (W / 2, sy + 438), "Simulation de l’éclairage : hors de la lanterne, noir total  ·  halo ambre autour de Bobo  ·  murs à biseaux",
          f_ui(11), TXT_DIM, anchor="mm")

    texte(d, (30, H - 24), "Généré par tools/gen_designs.py  —  design à valider par l’utilisateur avant toute intégration (règle T1).",
          f_ui(11), (127, 149, 189, 255), anchor="lm")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.abspath(os.path.join(OUT, "02-decor.png"))
    img.convert("RGB").save(chemin)
    print("Planche generee :", chemin, img.size)


# ---------------------------------------------------------------------------
#  Planche 03 — ENNEMIS D'OMBRE
# ---------------------------------------------------------------------------
def envelopper(d, txt, fnt, maxw):
    lignes, cur = [], ""
    for mot in txt.split():
        essai = (cur + " " + mot).strip()
        if d.textlength(essai, font=fnt) <= maxw:
            cur = essai
        else:
            if cur:
                lignes.append(cur)
            cur = mot
    if cur:
        lignes.append(cur)
    return lignes


def carte_ennemi(d, img, x, y, w, kind, nom, badge, badge_col, tagline, stats):
    h = 384
    d.rounded_rectangle([x, y, x + w, y + h], radius=16, fill=PANEL, outline=PANEL_LINE, width=1)
    d.rounded_rectangle([x + 16, y + 1, x + w - 16, y + 5], radius=2, fill=badge_col)

    d.text((x + 16, y + 14), nom, font=f_bold(21), fill=TXT)
    bw = d.textlength(badge, font=f_monob(9)) + 16
    fond_badge = tuple(int(PANEL[i] * 0.80 + badge_col[i] * 0.20) for i in range(3))
    d.rounded_rectangle([x + w - 14 - bw, y + 18, x + w - 14, y + 34], radius=8,
                        fill=fond_badge, outline=badge_col, width=1)
    d.text((x + w - 14 - bw / 2, y + 26), badge, font=f_monob(9), fill=badge_col, anchor="mm")
    d.text((x + 16, y + 46), tagline, font=f_ui(11), fill=TXT_DIM)

    for i, fr in enumerate((0, 1)):
        px = x + 10 + i * 134
        py = y + 68
        d.rounded_rectangle([px, py, px + 128, py + 128], radius=12, fill=PANEL_DARK, outline=PANEL_LINE, width=1)
        img.alpha_composite(art.render_enemy(kind, fr, 128), (px, py))

    d.text((x + 74, y + 207), "image A", font=f_mono(9), fill=TXT_DIM, anchor="mm")
    d.text((x + 208, y + 207), "image B", font=f_mono(9), fill=TXT_DIM, anchor="mm")
    d.line([x + 16, y + 219, x + w - 16, y + 219], fill=PANEL_LINE, width=1)

    d.rounded_rectangle([x + 12, y + 230, x + 88, y + 306], radius=12, fill=PANEL_DARK, outline=PANEL_LINE, width=1)
    img.alpha_composite(art.render_enemy(kind, 0, 64), (x + 18, y + 236))
    d.text((x + 50, y + 319), "taille réelle · 64 px", font=f_ui(9), fill=TXT_DIM, anchor="mm")

    cy = y + 232
    for titre, txt, col in stats:
        d.text((x + 98, cy), titre.upper(), font=f_monob(8), fill=col)
        cy += 13
        for ln in envelopper(d, txt, f_ui(10), w - 98 - 14):
            d.text((x + 98, cy), ln, font=f_ui(10), fill=TXT)
            cy += 13
        cy += 7


def sheet_ennemis():
    W, H = 960, 732
    img = fond(W, H, graine=31)
    d = ImageDraw.Draw(img)

    texte(d, (30, 24), espacer("DESIGN 03 / 06"), f_monob(12), CYAN)
    texte(d, (W - 30, 24), "Étape 3  ·  en attente de validation", f_semi(12), AMBER, anchor="ra")
    d.text((30, 44), "ENNEMIS D’OMBRE", font=f_bold(38), fill=TXT)
    w_t = d.textlength("ENNEMIS D’OMBRE", font=f_bold(38))
    d.text((30 + w_t + 16, 58), "Patrouilleur  ·  Chasseur  ·  Gardien", font=f_semi(20), fill=AMBER)
    d.text((30, 96), "Même style que Bobo (corps arrondi, visière, oreillettes, antenne) en version ombre corrompue   ·   sprites finaux 64 × 64 px (aperçu ×2)",
           font=f_ui(13), fill=TXT_DIM)
    d.line([30, 122, W - 30, 122], fill=PANEL_LINE, width=1)
    d.line([30, 122, 150, 122], fill=CYAN, width=3)

    cartes = [
        dict(kind="patrouilleur", nom="Patrouilleur", badge="PATROUILLE", badge_col=(255, 60, 172),
             tagline="L’ombre errante des couloirs",
             stats=[("Comportement", "Suit les couloirs, tourne aux intersections.", art.MAGENTA),
                    ("Détection", "Contact uniquement.", art.MAGENTA),
                    ("Réponse de Bobo", "Esquiver ou Flash.", art.MAGENTA)]),
        dict(kind="chasseur", nom="Chasseur", badge="POURSUITE A*", badge_col=(255, 92, 122),
             tagline="Le traqueur qui ne lâche rien",
             stats=[("Comportement", "Poursuit Bobo avec A* ; abandonne après ~3 s sans le voir.", (255, 92, 122)),
                    ("Détection", "Rayon d’environ 6 cases.", (255, 92, 122)),
                    ("Réponse de Bobo", "Flash, mode furtif, esquive.", (255, 92, 122))]),
        dict(kind="gardien", nom="Gardien", badge="GARDE", badge_col=(255, 200, 87),
             tagline="Le gardien du cœur de lumière",
             stats=[("Comportement", "Ronde autour d’un cœur ; s’active quand Bobo approche.", (255, 200, 87)),
                    ("Détection", "Courte portée autour du cœur.", (255, 200, 87)),
                    ("Réponse de Bobo", "Flash, furtif, timing.", (255, 200, 87))]),
    ]
    cw, gap, y0 = 290, 15, 142
    for i, c in enumerate(cartes):
        x = 30 + i * (cw + gap)
        carte_ennemi(d, img, x, y0, cw, c["kind"], c["nom"], c["badge"], c["badge_col"], c["tagline"], c["stats"])

    # --- palette des ombres ------------------------------------------------
    y = y0 + 384 + 22
    texte(d, (30, y), espacer("PALETTE DES OMBRES"), f_monob(11), CYAN)
    sw = [("Ombre", art.SHADOW_BODY, "#221540"), ("Ombre claire", art.SHADOW_INNER, "#301C56"),
          ("Magenta", art.MAGENTA, "#FF3CAC"), ("Yeux", art.PINK_LIGHT, "#FFD1EC"),
          ("Braise", art.BRAISE, "#FF5C7A"), ("Cœur doré", art.CORE_GOLD, "#FFD166"),
          ("Cœur pâle", art.CORE_PALE, "#FFF3CF")]
    x = 30
    y_sw = y + 24
    for nom, col, code in sw:
        d.rounded_rectangle([x, y_sw, x + 24, y_sw + 22], radius=6,
                            fill=(col[0], col[1], col[2], 255), outline=(60, 84, 130, 255), width=1)
        d.text((x + 32, y_sw - 2), nom, font=f_semi(11), fill=TXT)
        d.text((x + 32, y_sw + 13), code, font=f_mono(10), fill=TXT_DIM)
        x += 32 + max(d.textlength(nom, font=f_semi(11)), d.textlength(code, font=f_mono(10))) + 22

    # --- notes -------------------------------------------------------------
    y_note = 614
    texte(d, (30, y_note), espacer("NOTES DE DESIGN"), f_monob(11), CYAN)
    notes = [
        "• Les ennemis reprennent le style de Bobo : même corps arrondi, même visière, mêmes oreillettes et antenne, en version ombre corrompue.",
        "• Différences : contour magenta, yeux roses · lanterne magenta (Patrouilleur) · ailettes + crocs + braise (Chasseur) · masse + cornes + épaulettes + cœur doré (Gardien).",
        "• Deux images par ennemi (A/B : cycle de marche / pulsation) ; en jeu, Godot ajoute halos, ombres portées et particules.",
    ]
    for i, n in enumerate(notes):
        texte(d, (30, y_note + 20 + i * 17), n, f_ui(11), TXT_DIM)

    texte(d, (30, H - 22), "Généré par tools/gen_designs.py  —  design à valider par l’utilisateur avant toute intégration (règle T1).",
          f_ui(11), (127, 149, 189, 255), anchor="lm")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.abspath(os.path.join(OUT, "03-ennemis.png"))
    img.convert("RGB").save(chemin)
    print("Planche generee :", chemin, img.size)


# ---------------------------------------------------------------------------
#  Planche 04 — OBJETS
# ---------------------------------------------------------------------------
BLEU_BORD = (77, 124, 255)


def carte_objet(d, img, x, y, w, nom, badge, badge_col, tagline, img_a, lab_a, img_b, lab_b, regles, h=320):
    d.rounded_rectangle([x, y, x + w, y + h], radius=16, fill=PANEL, outline=PANEL_LINE, width=1)
    d.rounded_rectangle([x + 16, y + 1, x + w - 16, y + 5], radius=2, fill=badge_col)

    d.text((x + 16, y + 12), nom, font=f_bold(20), fill=TXT)
    bw = d.textlength(badge, font=f_monob(9)) + 16
    fond_badge = tuple(int(PANEL[i] * 0.80 + badge_col[i] * 0.20) for i in range(3))
    d.rounded_rectangle([x + w - 14 - bw, y + 16, x + w - 14, y + 32], radius=8,
                        fill=fond_badge, outline=badge_col, width=1)
    d.text((x + w - 14 - bw / 2, y + 24), badge, font=f_monob(9), fill=badge_col, anchor="mm")
    d.text((x + 16, y + 44), tagline, font=f_ui(11), fill=TXT_DIM)

    px0 = x + (w - 264) // 2
    for i, (sp, lab) in enumerate(((img_a, lab_a), (img_b, lab_b))):
        px = px0 + i * 136
        py = y + 64
        d.rounded_rectangle([px, py, px + 128, py + 128], radius=12, fill=PANEL_DARK, outline=PANEL_LINE, width=1)
        img.alpha_composite(sp, (px, py))
        d.text((px + 64, py + 138), lab, font=f_mono(9), fill=TXT_DIM, anchor="mm")

    d.line([x + 16, y + 214, x + w - 16, y + 214], fill=PANEL_LINE, width=1)

    # aperçu taille réelle (64 px)
    d.rounded_rectangle([x + 12, y + 224, x + 80, y + 292], radius=10, fill=PANEL_DARK, outline=PANEL_LINE, width=1)
    img.alpha_composite(img_a.resize((64, 64), Image.LANCZOS), (x + 14, y + 226))
    d.text((x + 46, y + 302), "taille réelle 64 px", font=f_ui(8), fill=TXT_DIM, anchor="mm")

    cy = y + 224
    for titre, txt, col in regles:
        d.text((x + 90, cy), titre.upper(), font=f_monob(8), fill=col)
        cy += 13
        for ln in envelopper(d, txt, f_ui(10), w - 90 - 12):
            d.text((x + 90, cy), ln, font=f_ui(10), fill=TXT)
            cy += 12.5
        cy += 6


def sheet_objets():
    W, H = 960, 1176
    img = fond(W, H, graine=41)
    d = ImageDraw.Draw(img)

    texte(d, (30, 24), espacer("DESIGN 04 / 06"), f_monob(12), CYAN)
    texte(d, (W - 30, 24), "Étape 4  ·  en attente de validation", f_semi(12), AMBER, anchor="ra")
    d.text((30, 44), "OBJETS & INTERACTIONS", font=f_bold(38), fill=TXT)
    w_t = d.textlength("OBJETS & INTERACTIONS", font=f_bold(38))
    d.text((30 + w_t + 16, 58), "cœur, portail, pièges, laser, bloc, porte, levier", font=f_semi(20), fill=AMBER)
    d.text((30, 96), "Sprites 64 × 64 px (aperçu ×2)   ·   chaque objet a 2 états ou 2 images d’animation   ·   même famille visuelle que Bobo",
           font=f_ui(13), fill=TXT_DIM)
    d.line([30, 122, W - 30, 122], fill=PANEL_LINE, width=1)
    d.line([30, 122, 150, 122], fill=CYAN, width=3)

    cw, gap = 290, 15
    xs = [30 + i * (cw + gap) for i in range(3)]
    GOLD, GOLD_PALE = art.GOLD, art.GOLD_PALE
    PORTAL, DANGER, RAIL, MAGENTA = art.PORTAL, art.DANGER, art.RAIL, art.MAGENTA

    # --- rangée 1 ----------------------------------------------------------
    y1 = 140
    carte_objet(d, img, xs[0], y1, cw, "Cœur de lumière", "COLLECTIBLE", GOLD, "La lumière à rassembler",
                art.render_core(0, 128), "A · pulsation", art.render_core(1, 128), "B · pulsation",
                [("États", "Pulse en continu (2 images A / B).", GOLD),
                 ("Règle", "À ramasser ; tous les cœurs ouvrent la sortie.", GOLD)])
    carte_objet(d, img, xs[1], y1, cw, "Portail de sortie", "SORTIE", PORTAL, "La porte vers le stage suivant",
                art.render_exit("locked", 0, 128), "A · verrouillé", art.render_exit("open", 0, 128), "B · ouvert",
                [("États", "Verrouillé s’il manque un cœur ; s’ouvre quand tous sont ramassés.", PORTAL),
                 ("Règle", "L’atteindre termine le stage et débloque le suivant.", PORTAL)])
    carte_objet(d, img, xs[2], y1, cw, "Pièges à pointes", "PIÈGE", DANGER, "Dalles traîtresses du labyrinthe",
                art.render_spikes("repos", 0, 128), "A · repos", art.render_spikes("sorti", 0, 128), "B · sorti",
                [("États", "Repos → pré-alerte (LED rouge) → pointes sorties → repos.", DANGER),
                 ("Règle", "Toucher une pointe sortie = −1 vie.", DANGER)])

    # --- rangée 2 ----------------------------------------------------------
    y2 = y1 + 332
    carte_objet(d, img, xs[0], y2, cw, "Laser", "DANGER", DANGER, "Émetteur mural et faisceau rythmé",
                art.render_laser(True, 0, 128), "A · allumé", art.render_laser(False, 0, 128), "B · éteint",
                [("États", "Émetteur mural + faisceau : alterne allumé / éteint en rythme.", DANGER),
                 ("Règle", "Traverser un faisceau allumé = −1 vie.", DANGER)])
    carte_objet(d, img, xs[1], y2, cw, "Bloc mobile", "OBSTACLE", RAIL, "Engrenage qui glisse sur son rail",
                art.render_block("h", 128), "A · rail horizontal", art.render_block("v", 128), "B · rail vertical",
                [("États", "Glisse sur un rail, fait des allers-retours (horizontal ou vertical).", RAIL),
                 ("Règle", "Bloque le passage (pas de dégât) ; A* en tient compte.", RAIL)])
    carte_objet(d, img, xs[2], y2, cw, "Porte", "ACCÈS", BLEU_BORD, "Barrière d’énergie verrouillée",
                art.render_door(False, 128), "A · fermée", art.render_door(True, 128), "B · ouverte",
                [("États", "Fermée = barrière d’énergie magenta ; s’ouvre avec son levier.", BLEU_BORD),
                 ("Règle", "Infranchissable fermée ; le levier associé la libère.", BLEU_BORD)])

    # --- rangée 3 : levier + notes ------------------------------------------
    y3 = y2 + 332
    carte_objet(d, img, xs[0], y3, cw, "Levier", "INTERACTIF", PORTAL, "Le déclencheur des portes",
                art.render_lever(False, 128), "A · repos", art.render_lever(True, 128), "B · activé",
                [("États", "S’active au contact (Bobo passe dessus).", PORTAL),
                 ("Règle", "Ouvre la ou les portes associées.", PORTAL)])

    nx, ny, nw, nh = xs[1], y3, W - xs[1] - 30, 320
    d.rounded_rectangle([nx, ny, nx + nw, ny + nh], radius=16, fill=PANEL, outline=PANEL_LINE, width=1)
    d.rounded_rectangle([nx + 16, ny + 1, nx + nw - 16, ny + 5], radius=2, fill=CYAN)
    texte(d, (nx + 20, ny + 18), espacer("NOTES DE DESIGN"), f_monob(11), CYAN)

    notes = [
        "• Même famille visuelle que Bobo et le décor : formes arrondies, contours nets, halos lumineux.",
        "• Codes couleur : or = à collecter · vert = sortie / ouverture · ambre = obstacle mobile · rouge = danger · magenta = énergie corrompue.",
        "• Chaque objet a 2 états (ou 2 images) pour les animations ; en jeu, Godot ajoute halos, particules et ombres portées.",
        "• Taille réelle 64 × 64 px ; les aperçus des fiches sont agrandis ×2.",
    ]
    yy = ny + 46
    for n in notes:
        for ln in envelopper(d, n, f_ui(11), nw - 40):
            d.text((nx + 20, yy), ln, font=f_ui(11), fill=TXT_DIM)
            yy += 16
        yy += 2

    yy += 10
    texte(d, (nx + 20, yy), espacer("PALETTE DES OBJETS"), f_monob(10), CYAN)
    sw = [("Or", GOLD, "#FFD166"), ("Or pâle", GOLD_PALE, "#FFF3CF"), ("Portail", PORTAL, "#38F5A5"),
          ("Danger", DANGER, "#FF5C7A"), ("Ambre", RAIL, "#FFC857"), ("Bleu bord", BLEU_BORD, "#4D7CFF"),
          ("Acier", art.ACIER, "#16203F"), ("Magenta", MAGENTA, "#FF3CAC")]
    cols = 4
    colw = (nw - 40) / cols
    for i, (nom, col, code) in enumerate(sw):
        sx = nx + 20 + (i % cols) * colw
        sy = yy + 26 + (i // cols) * 36
        d.rounded_rectangle([sx, sy, sx + 22, sy + 18], radius=5,
                            fill=(col[0], col[1], col[2], 255), outline=(60, 84, 130, 255), width=1)
        d.text((sx + 28, sy - 4), nom, font=f_semi(10), fill=TXT)
        d.text((sx + 28, sy + 9), code, font=f_mono(9), fill=TXT_DIM)

    texte(d, (30, H - 20), "Généré par tools/gen_designs.py  —  design à valider par l’utilisateur avant toute intégration (règle T1).",
          f_ui(11), (127, 149, 189, 255), anchor="lm")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.abspath(os.path.join(OUT, "04-objets.png"))
    img.convert("RGB").save(chemin)
    print("Planche generee :", chemin, img.size)


# ---------------------------------------------------------------------------
#  Planche 05 — INTERFACE (logo, icônes, boutons, écrans, HUD)
# ---------------------------------------------------------------------------
def _fond_ecran(w, h, graine=5):
    img = Image.new("RGBA", (w, h), (7, 11, 28, 255))
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d0 = ImageDraw.Draw(ov)
    for x in range(0, w + 1, 40):
        d0.line([x, 0, x, h], fill=(11, 20, 44, 255), width=1)
    for y in range(0, h + 1, 40):
        d0.line([0, y, w, y], fill=(11, 20, 44, 255), width=1)
    rnd = random.Random(graine)
    for _ in range(w * h // 9000):
        x, y = rnd.uniform(0, w), rnd.uniform(0, h)
        r = rnd.choice([1.0, 1.4, 1.8])
        c = rnd.choice([(143, 163, 200), (255, 209, 102), (34, 211, 238)])
        d0.ellipse([x, y, x + r, y + r], fill=(c[0], c[1], c[2], 110))
    return Image.alpha_composite(img, ov)


def _bouton(d, x, y, w, h, texte, style="primary", play=False, taille=None):
    if style == "primary":
        d.rounded_rectangle([x - 4, y - 4, x + w + 4, y + h + 4], radius=20, outline=(122, 92, 38, 255), width=3)
        d.rounded_rectangle([x, y, x + w, y + h], radius=16, fill=(255, 200, 87, 255),
                            outline=(255, 240, 200, 255), width=2)
        col = (30, 20, 6, 255)
        d.line([x + 24, y + 8, x + w - 24, y + 8], fill=(255, 246, 214, 255), width=2)
    elif style == "secondary":
        d.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=(14, 24, 52, 255),
                            outline=(0, 183, 214, 255), width=2)
        col = (200, 240, 255, 255)
    else:
        d.rounded_rectangle([x, y, x + w, y + h], radius=14, fill=(16, 24, 46, 255),
                            outline=(42, 58, 94, 255), width=2)
        col = (100, 116, 148, 255)
    fnt = f_bold(taille or max(10, int(h * 0.42)))
    tw = d.textlength(texte, font=fnt)
    if play:
        cx = x + (w - tw) / 2 - 14
        d.polygon([(cx - 4, y + h / 2 - 9), (cx + 10, y + h / 2), (cx - 4, y + h / 2 + 9)], fill=col)
        d.text((x + (w + tw) / 2 + 10, y + h / 2), texte, font=fnt, fill=col, anchor="mm")
    else:
        d.text((x + w / 2, y + h / 2), texte, font=fnt, fill=col, anchor="mm")


def _pastille(img, cx, cy, r, icone, taille_ic, fond=(10, 18, 40, 235), bord=(0, 183, 214, 255)):
    ov = Image.new("RGBA", img.size, (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.ellipse([cx - r, cy - r, cx + r, cy + r], fill=fond, outline=bord, width=max(2, int(r * 0.09)))
    img.alpha_composite(ov)
    img.alpha_composite(art.render_icon(icone, taille_ic), (int(cx - taille_ic / 2), int(cy - taille_ic / 2)))


def mockup_titre(w=1280, h=720):
    img = _fond_ecran(w, h, 5)
    halo = art.radial_glow(720, 1.0, [(32, 47, 40, (255, 180, 80), 66)])
    img.alpha_composite(halo, (w // 2 - 360, 40))
    img.alpha_composite(art.render_logo_lockup(700, 210, "dark", True), (w // 2 - 350, 80))
    d = ImageDraw.Draw(img)
    d.text((w // 2, 360), "Un petit robot-lanterne perdu dans des labyrinthes plongés dans le noir.",
           font=f_ui(19), fill=(199, 214, 240, 255), anchor="mm")
    _bouton(d, w // 2 - 190, 408, 380, 70, "JOUER", "primary", play=True)
    labels = ["RÉGLAGES", "CRÉDITS", "QUITTER"]
    bw, gap = 190, 22
    x0 = w // 2 - (3 * bw + 2 * gap) // 2
    for i, lab in enumerate(labels):
        _bouton(d, x0 + i * (bw + gap), 516, bw, 48, lab, "secondary")
    d.text((w // 2, 664), "v1.1  ·  Godot 4.7  ·  PC + Android  ·  15 stages", font=f_ui(14),
           fill=(127, 149, 189, 255), anchor="mm")
    d.text((44, 38), "FR / EN", font=f_monob(14), fill=(34, 211, 238, 255), anchor="lm")
    d.text((w - 44, 38), "LIGHT & SHADOW", font=f_monob(14), fill=(255, 200, 87, 255), anchor="rm")
    return img.convert("RGB")


def mockup_selection(w=1280, h=720):
    img = _fond_ecran(w, h, 9)
    d = ImageDraw.Draw(img)
    d.ellipse([36, 30, 86, 80], fill=(14, 24, 52, 255), outline=(0, 183, 214, 255), width=2)
    img.alpha_composite(art.render_icon("retour", 32), (45, 39))
    d = ImageDraw.Draw(img)
    d.text((104, 34), "SÉLECTION DES STAGES", font=f_bold(32), fill=(232, 244, 255, 255))
    d.text((106, 76), "3 stages terminés sur 15  ·  records enregistrés localement", font=f_ui(15), fill=(159, 179, 217, 255))
    d.line([40, 112, w - 40, 112], fill=(27, 51, 96, 255), width=1)
    d.line([40, 112, 150, 112], fill=(34, 211, 238, 255), width=3)

    mondes = [
        ("AUBE", "Monde 1", (255, 200, 87, 255), "1", ["done", "done", "done", "open", "open"],
         ["00:18", "00:24", "00:31", "", ""]),
        ("CRÉPUSCULE", "Monde 2", (255, 60, 172, 255), "2", ["open", "open", "open", "open", "open"],
         ["", "", "", "", ""]),
        ("ÉCLIPSE", "Monde 3", (160, 130, 255, 255), "3", ["locked"] * 5, ["", "", "", "", ""]),
    ]
    y = 134
    for nom, sous, col, prefix, etats, temps in mondes:
        d.text((52, y + 10), nom, font=f_bold(26), fill=col)
        d.text((52, y + 46), sous, font=f_ui(14), fill=(159, 179, 217, 255))
        d.text((52, y + 68), f"{etats.count('done')} / 5 terminés", font=f_ui(12), fill=(127, 149, 189, 255))
        for i, etat in enumerate(etats):
            cx = 250 + i * 186
            cy = y
            cw_, ch_ = 170, 118
            if etat == "done":
                d.rounded_rectangle([cx, cy, cx + cw_, cy + ch_], radius=14, fill=(10, 34, 34, 255),
                                    outline=(56, 245, 165, 255), width=2)
                d.text((cx + 14, cy + 8), prefix + "-" + str(i + 1), font=f_bold(24), fill=(232, 244, 255, 255))
                d.text((cx + 14, cy + 72), temps[i], font=f_monob(18), fill=(56, 245, 165, 255))
                d.text((cx + cw_ - 12, cy + 94), "TERMINÉ", font=f_monob(9), fill=(56, 245, 165, 255), anchor="rm")
            elif etat == "open":
                d.rounded_rectangle([cx, cy, cx + cw_, cy + ch_], radius=14, fill=(12, 20, 48, 255),
                                    outline=(34, 211, 238, 255), width=2)
                d.text((cx + 14, cy + 8), prefix + "-" + str(i + 1), font=f_bold(24), fill=(232, 244, 255, 255))
                d.rounded_rectangle([cx + 14, cy + 76, cx + 98, cy + 102], radius=13, fill=(255, 200, 87, 255))
                d.text((cx + 56, cy + 89), "JOUER", font=f_bold(12), fill=(30, 20, 6, 255), anchor="mm")
            else:
                d.rounded_rectangle([cx, cy, cx + cw_, cy + ch_], radius=14, fill=(11, 17, 36, 255),
                                    outline=(38, 54, 92, 255), width=2)
                d.text((cx + 14, cy + 8), prefix + "-" + str(i + 1), font=f_bold(24), fill=(84, 100, 132, 255))
                img.alpha_composite(art.render_icon("cadenas", 42), (cx + cw_ // 2 - 21, cy + 58))
                d = ImageDraw.Draw(img)
        y += 176
    d.text((w // 2, 674), "Un stage terminé débloque le suivant  ·  3 stages terminés sur 5 ouvrent le monde suivant",
           font=f_ui(14), fill=(127, 149, 189, 255), anchor="mm")
    return img.convert("RGB")


def mockup_hud(w=1280, h=720, seed=8):
    cell = 64
    hs = 704
    scene = art.render_corridor_preview(w, hs, cell=cell, seed=seed, rays=310).convert("RGBA")
    img = Image.new("RGBA", (w, h), (5, 8, 20, 255))
    img.paste(scene, (0, 0))

    # cœur de lumière dans un couloir voisin de Bobo
    cols, rows = w // cell, hs // cell
    ouvert = art.mini_maze(cols, rows, seed)
    cible = (rows // 2, cols // 2)
    tri = sorted(ouvert, key=lambda rc: (rc[0] - cible[0]) ** 2 + (rc[1] - cible[1]) ** 2)
    br, bc = tri[0]
    for dr, dc in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        if (br + dr, bc + dc) in ouvert:
            cx_c = (bc + dc) * cell + cell // 2
            cy_c = (br + dr) * cell + cell // 2
            img.alpha_composite(art.render_core(0, 52), (cx_c - 26, cy_c - 26))
            break

    # barre du haut + contrôles tactiles (translucides)
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle([20, 14, w - 20, 86], radius=20, fill=(7, 11, 28, 205), outline=(27, 51, 96, 255), width=2)
    od.rounded_rectangle([20, 94, 172, 122], radius=10, fill=(7, 11, 28, 170), outline=(255, 200, 87, 200), width=1)
    od.ellipse([140 - 66, 600 - 66, 140 + 66, 600 + 66], fill=(10, 18, 40, 110),
               outline=(34, 211, 238, 170), width=4)
    od.ellipse([140 - 28, 600 - 28, 140 + 28, 600 + 28], fill=(34, 211, 238, 190),
               outline=(200, 250, 255, 230), width=3)
    od.ellipse([1132 - 50, 598 - 50, 1132 + 50, 598 + 50], fill=(20, 22, 34, 235),
               outline=(255, 200, 87, 255), width=4)
    od.ellipse([1020 - 38, 648 - 38, 1020 + 38, 648 + 38], fill=(10, 18, 40, 190),
               outline=(110, 134, 180, 255), width=3)
    img = Image.alpha_composite(img, ov)

    for i in range(3):
        img.alpha_composite(art.render_icon("vie_pleine", 42), (40 + i * 46, 29))
    img.alpha_composite(art.render_icon("flash", 42), (236, 29))
    img.alpha_composite(art.render_icon("furtif", 42), (486, 29))
    img.alpha_composite(art.render_icon("coeur", 44), (628, 28))
    img.alpha_composite(art.render_icon("chrono", 42), (944, 29))
    img.alpha_composite(art.render_icon("flash", 46), (1132 - 23, 598 - 23))
    img.alpha_composite(art.render_icon("furtif", 38), (1020 - 19, 648 - 19))
    _pastille(img, 1208, 50, 25, "pause", 30)

    d = ImageDraw.Draw(img)
    d.text((188, 50), "VIES", font=f_monob(9), fill=(127, 149, 189, 255), anchor="lm")
    d.text((286, 30), "FLASH", font=f_monob(9), fill=(255, 200, 87, 255), anchor="lm")
    d.rounded_rectangle([286, 40, 446, 60], radius=10, fill=(16, 26, 52, 255), outline=(52, 74, 122, 255), width=2)
    d.rounded_rectangle([289, 43, 289 + 98, 57], radius=7, fill=(255, 200, 87, 255))
    d.text((532, 40), "FURTIF", font=f_monob(9), fill=(127, 149, 189, 255))
    d.text((532, 54), "prêt", font=f_semi(12), fill=(200, 220, 250, 255))
    d.text((680, 51), "2 / 4", font=f_bold(28), fill=(232, 244, 255, 255), anchor="lm")
    d.text((994, 51), "00:42", font=f_bold(28), fill=(232, 244, 255, 255), anchor="lm")
    d.text((34, 108), "1-2  ·  AUBE", font=f_monob(11), fill=(255, 200, 87, 255), anchor="lm")
    d.text((1132, 664), "FLASH", font=f_monob(10), fill=(255, 240, 200, 235), anchor="mm")
    d.text((1020, 698), "FURTIF", font=f_monob(9), fill=(170, 190, 225, 235), anchor="mm")
    return img.convert("RGB")


def mockup_hud_portrait(w=360, h=640, seed=8):
    img = Image.new("RGBA", (w, h), (5, 8, 20, 255))
    scene = art.render_corridor_preview(w, 360, cell=60, seed=seed, rays=215).convert("RGBA")
    img.paste(scene, (0, 96))
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle([10, 10, w - 10, 84], radius=18, fill=(7, 11, 28, 215), outline=(27, 51, 96, 255), width=2)
    od.ellipse([80 - 50, 560 - 50, 80 + 50, 560 + 50], fill=(10, 18, 40, 110),
               outline=(34, 211, 238, 170), width=4)
    od.ellipse([80 - 22, 560 - 22, 80 + 22, 560 + 22], fill=(34, 211, 238, 190),
               outline=(200, 250, 255, 230), width=3)
    od.ellipse([272 - 42, 548 - 42, 272 + 42, 548 + 42], fill=(20, 22, 34, 235),
               outline=(255, 200, 87, 255), width=4)
    od.ellipse([316 - 30, 606 - 30, 316 + 30, 606 + 30], fill=(10, 18, 40, 200),
               outline=(110, 134, 180, 255), width=3)
    img = Image.alpha_composite(img, ov)

    img.alpha_composite(art.render_icon("vie_pleine", 30), (18, 18))
    img.alpha_composite(art.render_icon("vie_pleine", 30), (48, 18))
    img.alpha_composite(art.render_icon("vie_vide", 30), (78, 18))
    img.alpha_composite(art.render_icon("coeur", 32), (124, 17))
    img.alpha_composite(art.render_icon("chrono", 30), (228, 18))
    img.alpha_composite(art.render_icon("flash", 42), (272 - 21, 548 - 21))
    img.alpha_composite(art.render_icon("furtif", 30), (316 - 15, 606 - 15))
    _pastille(img, 322, 34, 19, "pause", 22)

    d = ImageDraw.Draw(img)
    d.text((160, 34), "1 / 4", font=f_bold(20), fill=(232, 244, 255, 255), anchor="lm")
    d.text((262, 34), "00:42", font=f_bold(19), fill=(232, 244, 255, 255), anchor="lm")
    return img.convert("RGB")


def sheet_interface():
    W, H = 990, 1312
    img = fond(W, H, graine=53)
    d = ImageDraw.Draw(img)

    texte(d, (30, 24), espacer("DESIGN 05 / 06"), f_monob(12), CYAN)
    texte(d, (W - 30, 24), "Étape 5  ·  en attente de validation", f_semi(12), AMBER, anchor="ra")
    d.text((30, 44), "INTERFACE", font=f_bold(38), fill=TXT)
    w_t = d.textlength("INTERFACE", font=f_bold(38))
    d.text((30 + w_t + 16, 58), "logo, icônes, boutons, écrans et HUD", font=f_semi(20), fill=AMBER)
    d.text((30, 96), "Même famille visuelle que le jeu : bleu nuit, cyan, ambre, formes arrondies et halos   ·   écrans 1280 × 720 responsives",
           font=f_ui(13), fill=TXT_DIM)
    d.line([30, 122, W - 30, 122], fill=PANEL_LINE, width=1)
    d.line([30, 122, 150, 122], fill=CYAN, width=3)

    # --- A · logo (choisi : concept A — Mascotte Bobo) ---------------------
    y = 136
    texte(d, (30, y), espacer("LOGO"), f_monob(11), CYAN)
    texte(d, (W - 30, y), "concept A · Mascotte Bobo  ·  grand format, version claire, icône", f_ui(11), TXT_DIM, anchor="ra")
    d.rounded_rectangle([30, y + 20, 590, y + 214], radius=16, fill=art.LOGO_DARK_BG, outline=PANEL_LINE, width=1)
    img.alpha_composite(art.render_logo_lockup(520, 162, "dark", True), (50, y + 36))
    d.rounded_rectangle([606, y + 20, 960, y + 124], radius=16, fill=art.LOGO_LIGHT, outline=PANEL_LINE, width=1)
    img.alpha_composite(art.render_logo_lockup(320, 86, "light", False), (623, y + 29))
    d = ImageDraw.Draw(img)
    img.alpha_composite(art.render_app_icon(72), (606, y + 140))
    d = ImageDraw.Draw(img)
    d.text((690, y + 146), "Icône d’application", font=f_semi(11), fill=TXT)
    for i, ln in enumerate(envelopper(d, "Symbole Mascotte + wordmark plat + pastille lanterne ambre ; version 1 couleur pour les fonds clairs.",
                                      f_ui(10), 262)):
        d.text((690, y + 164 + i * 13), ln, font=f_ui(10), fill=TXT_DIM)

    # --- B · icônes --------------------------------------------------------
    y = 372
    texte(d, (30, y), espacer("ICÔNES DU HUD"), f_monob(11), CYAN)
    texte(d, (W - 30, y), "sprites 64 × 64 px  ·  aperçu ×0,8", f_ui(11), TXT_DIM, anchor="ra")
    icones = [("vie_pleine", "Vie pleine"), ("vie_vide", "Vie vide"), ("flash", "Flash"), ("furtif", "Furtif"),
              ("coeur", "Cœur de lumière"), ("chrono", "Chrono"), ("pause", "Pause"), ("cadenas", "Verrou"),
              ("son", "Son"), ("reglages", "Réglages"), ("langue", "Langue"), ("plein_ecran", "Plein écran")]
    for i, (nom_ic, lab) in enumerate(icones):
        px = 30 + i * 77
        py = y + 20
        d.rounded_rectangle([px, py, px + 70, py + 70], radius=14, fill=PANEL, outline=PANEL_LINE, width=1)
        img.alpha_composite(art.render_icon(nom_ic, 50), (px + 10, py + 10))
        d = ImageDraw.Draw(img)
        d.text((px + 35, py + 82), lab, font=f_ui(9), fill=TXT_DIM, anchor="mm")

    # --- C · boutons -------------------------------------------------------
    y = 490
    texte(d, (30, y), espacer("BOUTONS"), f_monob(11), CYAN)
    _bouton(d, 30, y + 22, 240, 56, "JOUER", "primary", play=True)
    _bouton(d, 300, y + 28, 170, 44, "RÉGLAGES", "secondary")
    _bouton(d, 492, y + 28, 170, 44, "QUITTER", "disabled")
    _pastille(img, 714, y + 50, 24, "pause", 30)
    d = ImageDraw.Draw(img)
    d.ellipse([756, y + 26, 804, y + 74], fill=(14, 24, 52, 255), outline=(0, 183, 214, 255), width=2)
    img.alpha_composite(art.render_icon("retour", 30), (765, y + 35))
    d = ImageDraw.Draw(img)
    for cx_, lab in ((150, "Principal"), (385, "Secondaire"), (577, "Désactivé"), (714, "Icône"), (780, "Retour")):
        d.text((cx_, y + 90), lab, font=f_ui(9), fill=TXT_DIM, anchor="mm")

    # --- D · écrans --------------------------------------------------------
    y = 612
    texte(d, (30, y), espacer("ÉCRANS — TITRE & SÉLECTION DES STAGES"), f_monob(11), CYAN)
    vue_titre = mockup_titre().resize((440, 248), Image.LANCZOS)
    vue_select = mockup_selection().resize((440, 248), Image.LANCZOS)
    img.paste(vue_titre, (30, y + 22))
    img.paste(vue_select, (500, y + 22))
    d = ImageDraw.Draw(img)
    d.rectangle([29, y + 21, 470, y + 270], outline=PANEL_LINE, width=1)
    d.rectangle([499, y + 21, 940, y + 270], outline=PANEL_LINE, width=1)
    d.text((30, y + 286), "Écran titre — logo, JOUER, Réglages / Crédits / Quitter", font=f_ui(10), fill=TXT_DIM)
    d.text((500, y + 286), "Sélection — 3 mondes × 5 cartes : terminé (record), jouable, verrouillé", font=f_ui(10), fill=TXT_DIM)

    # --- E · HUD -----------------------------------------------------------
    y = 926
    texte(d, (30, y), espacer("HUD EN JEU — PAYSAGE & PORTRAIT"), f_monob(11), CYAN)
    vue_hud = mockup_hud().resize((546, 307), Image.LANCZOS)
    vue_port = mockup_hud_portrait().resize((173, 307), Image.LANCZOS)
    img.paste(vue_hud, (30, y + 22))
    img.paste(vue_port, (596, y + 22))
    d = ImageDraw.Draw(img)
    d.rectangle([29, y + 21, 577, y + 330], outline=PANEL_LINE, width=1)
    d.rectangle([595, y + 21, 770, y + 330], outline=PANEL_LINE, width=1)
    d.text((30, y + 342), "Paysage 16:9 — HUD en haut, joystick à gauche, Flash / Furtif à droite", font=f_ui(10), fill=TXT_DIM)
    d.text((596, y + 342), "Portrait 9:16 — HUD compact", font=f_ui(10), fill=TXT_DIM)

    nx = 786
    texte(d, (nx, y + 24), espacer("REPÈRES"), f_monob(10), CYAN)
    notes = [
        "HUD : vies (3 cœurs), jauge Flash, Furtif, cœurs X/Y, chrono, pause.",
        "Détecteur de proximité : vignette ambre qui s’intensifie près d’un cœur, puis flèche discrète.",
        "Mobile : joystick virtuel + boutons Flash et Furtif (masqués sur PC).",
        "Réglages : langue FR/EN, volumes, plein écran, tactile, secousses.",
        "Autres écrans (même style) : Pause, Réglages, Intro de monde, Stage réussi, Stage échoué, Fin + crédits.",
    ]
    yy = y + 46
    for n in notes:
        for ln in envelopper(d, "• " + n, f_ui(10), 172):
            d.text((nx, yy), ln, font=f_ui(10), fill=TXT_DIM)
            yy += 13
        yy += 5

    texte(d, (30, H - 20), "Généré par tools/gen_designs.py  —  design à valider par l’utilisateur avant toute intégration (règle T1).",
          f_ui(11), (127, 149, 189, 255), anchor="lm")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.abspath(os.path.join(OUT, "05-interface.png"))
    img.convert("RGB").save(chemin)
    print("Planche generee :", chemin, img.size)


# ---------------------------------------------------------------------------
#  Planche 05b — NOUVEAU LOGO (5 concepts, règles logo-design-generator)
# ---------------------------------------------------------------------------
def _carte_concept_logo(d, img, x, y, w, h, c):
    col = c["badge_col"]
    d.rounded_rectangle([x, y, x + w, y + h], radius=16, fill=PANEL, outline=PANEL_LINE, width=1)
    d.rounded_rectangle([x + 16, y + 1, x + w - 16, y + 5], radius=2, fill=col)

    d.text((x + 16, y + 11), c["nom"], font=f_bold(19), fill=TXT)
    bw = d.textlength(c["badge"], font=f_monob(9)) + 16
    fond_badge = tuple(int(PANEL[i] * 0.80 + col[i] * 0.20) for i in range(3))
    d.rounded_rectangle([x + w - 14 - bw, y + 13, x + w - 14, y + 29], radius=8,
                        fill=fond_badge, outline=col, width=1)
    d.text((x + w - 14 - bw / 2, y + 21), c["badge"], font=f_monob(9), fill=col, anchor="mm")
    d.text((x + 16, y + 39), c["tagline"], font=f_ui(10.5), fill=TXT_DIM)

    py = y + 60
    px0 = x + 14
    # panneau 1 : couleur sur fond sombre
    d.rounded_rectangle([px0, py, px0 + 128, py + 128], radius=12, fill=art.LOGO_DARK_BG,
                        outline=PANEL_LINE, width=1)
    img.alpha_composite(art.render_logo_symbol(c["code"], 112, "color"), (px0 + 8, py + 8))
    # panneau 2 : 1 couleur sur fond clair
    px1 = px0 + 152
    d.rounded_rectangle([px1, py, px1 + 128, py + 128], radius=12, fill=art.LOGO_LIGHT,
                        outline=PANEL_LINE, width=1)
    img.alpha_composite(art.render_logo_symbol(c["code"], 112, "mono_light"), (px1 + 8, py + 8))
    # panneau 3 : tailles réelles 64 / 32 / 24 / 16
    px2 = px1 + 152
    d.rounded_rectangle([px2, py, px2 + 128, py + 128], radius=12, fill=art.LOGO_DARK_BG,
                        outline=PANEL_LINE, width=1)
    img.alpha_composite(art.render_logo_symbol(c["code"], 64, "color"), (px2 + 32, py + 8))
    img.alpha_composite(art.render_logo_symbol(c["code"], 32, "color"), (px2 + 22, py + 84))
    img.alpha_composite(art.render_logo_symbol(c["code"], 24, "color"), (px2 + 64, py + 88))
    img.alpha_composite(art.render_logo_symbol(c["code"], 16, "color"), (px2 + 98, py + 92))

    d = ImageDraw.Draw(img)
    for cx_, lab in ((px0 + 64, "Couleur · fond sombre"), (px1 + 64, "1 couleur · fond clair"),
                     (px2 + 64, "64 · 32 · 24 · 16 px")):
        d.text((cx_, y + 198), lab, font=f_ui(8.5), fill=TXT_DIM, anchor="mm")

    d.line([x + 16, y + 212, x + w - 16, y + 212], fill=PANEL_LINE, width=1)
    d.text((x + 16, y + 220), "IDÉE", font=f_monob(8), fill=col)
    yy = y + 232
    for ln in envelopper(d, c["idee"], f_ui(10), w - 32)[:2]:
        d.text((x + 16, yy), ln, font=f_ui(10), fill=TXT)
        yy += 11.5
    d.text((x + 16, y + 266), "PROMPT IA (belt / inference.sh, si activé plus tard)", font=f_monob(8), fill=TXT_DIM)
    yy = y + 279
    for ln in envelopper(d, c["prompt"], f_mono(8.5), w - 32)[:3]:
        d.text((x + 16, yy), ln, font=f_mono(8.5), fill=(160, 178, 212, 255))
        yy += 11


def _carte_reco_logo(d, img, x, y, w, h):
    d.rounded_rectangle([x, y, x + w, y + h], radius=16, fill=PANEL, outline=(255, 200, 87, 255), width=2)
    d.rounded_rectangle([x + 16, y + 1, x + w - 16, y + 5], radius=2, fill=(255, 200, 87, 255))
    # étoile dessinée (le glyphe ★ n'existe pas dans Segoe UI)
    import math as _math
    cx_s, cy_s = x + 26, y + 22
    pts = []
    for i in range(10):
        r = 8.5 if i % 2 == 0 else 3.8
        a = -_math.pi / 2 + i * _math.pi / 5
        pts.append((cx_s + _math.cos(a) * r, cy_s + _math.sin(a) * r))
    d.polygon(pts, fill=(255, 200, 87, 255))
    d.text((x + 40, y + 11), "RECOMMANDATION", font=f_bold(19), fill=TXT)
    bw = d.textlength("COMBINAISON", font=f_monob(9)) + 16
    d.rounded_rectangle([x + w - 14 - bw, y + 13, x + w - 14, y + 29], radius=8,
                        fill=(46, 42, 30, 255), outline=(255, 200, 87, 255), width=1)
    d.text((x + w - 14 - bw / 2, y + 21), "COMBINAISON", font=f_monob(9), fill=(255, 200, 87, 255), anchor="mm")
    d.text((x + 16, y + 39), "Symbole A (Mascotte Bobo) + wordmark BOBO plat", font=f_ui(10.5), fill=TXT_DIM)

    # aperçu sur fond sombre
    px, py = x + 14, y + 60
    d.rounded_rectangle([px, py, px + w - 28, py + 108], radius=14, fill=art.LOGO_DARK_BG,
                        outline=PANEL_LINE, width=1)
    img.alpha_composite(art.render_logo_symbol("A", 88, "color"), (px + 18, py + 10))
    f_word = f_bold(60)
    tw = d.textlength("BOBO", font=f_word)
    tx = px + 126
    d.text((tx, py + 52), "BOBO", font=f_word, fill=TXT, anchor="lm")
    d.ellipse([tx + tw + 10, py + 62, tx + tw + 24, py + 76], fill=(255, 200, 87, 255))
    # aperçu sur fond clair (mono)
    py2 = py + 116
    d.rounded_rectangle([px, py2, px + w - 28, py2 + 70], radius=14, fill=art.LOGO_LIGHT,
                        outline=PANEL_LINE, width=1)
    img.alpha_composite(art.render_logo_symbol("A", 56, "mono_light"), (px + 14, py2 + 7))
    f_word2 = f_bold(38)
    tw2 = d.textlength("BOBO", font=f_word2)
    d.text((px + 84, py2 + 33), "BOBO", font=f_word2, fill=art.LOGO_NAVY, anchor="lm")
    d.ellipse([px + 84 + tw2 + 7, py2 + 38, px + 84 + tw2 + 17, py2 + 48], fill=art.LOGO_NAVY)

    d = ImageDraw.Draw(img)
    puces = [
        "Symbole = mascotte du jeu : identifiable dès 16 px, testé en 1 couleur.",
        "3 couleurs max (nuit, ivoire, ambre) ; wordmark plat, sans halo.",
        "Icône d’application : symbole A sur fond nuit (ou B sur fond ambre).",
    ]
    yy = y + 266
    for p_ in puces:
        d.text((x + 16, yy), "•", font=f_ui(10), fill=(255, 200, 87, 255))
        d.text((x + 28, yy), p_, font=f_ui(9.5), fill=TXT)
        yy += 14


def sheet_logo_concepts():
    W, H = 990, 1210
    img = fond(W, H, graine=61)
    d = ImageDraw.Draw(img)

    texte(d, (30, 24), espacer("DESIGN 05B · REFONTE DU LOGO"), f_monob(12), CYAN)
    texte(d, (W - 30, 24), "Étape 5  ·  en attente de validation", f_semi(12), AMBER, anchor="ra")
    d.text((30, 44), "NOUVEAU LOGO — 5 CONCEPTS", font=f_bold(36), fill=TXT)
    w_t = d.textlength("NOUVEAU LOGO — 5 CONCEPTS", font=f_bold(36))
    d.text((30 + w_t + 14, 57), "flat  ·  3 couleurs max  ·  lisible à 16 px", font=f_semi(19), fill=AMBER)
    d.text((30, 96), "Règles du skill logo-design-generator : symbole seul (sans texte), test 1 couleur clair / sombre, tests de taille réelle 64 · 32 · 24 · 16 px",
           font=f_ui(12.5), fill=TXT_DIM)
    d.line([30, 122, W - 30, 122], fill=PANEL_LINE, width=1)
    d.line([30, 122, 150, 122], fill=CYAN, width=3)

    concepts = [
        dict(code="A", nom="A · Mascotte Bobo", badge="MASCOTTE", badge_col=(255, 200, 87),
             tagline="La tête de Bobo : visière, oreillettes, antenne-lanterne",
             idee="Le personnage du jeu comme symbole : immédiat pour les joueurs, parfait en icône d’application.",
             prompt="flat vector logo of a minimal cute robot head with a small lantern antenna, geometric, ivory and amber on deep navy, negative space visor with two round eyes, clean lines"),
        dict(code="B", nom="B · Lanterne B", badge="LETTRAGE", badge_col=(255, 60, 172),
             tagline="Un B construit comme une lanterne, flamme au cœur",
             idee="Lettermark : la lettre B en ambre, ses contre-formes évoquent une lanterne et sa flamme.",
             prompt="flat vector logo of a bold letter B shaped like a lantern with a small diamond flame inside, amber single color, deep navy background, minimal geometric"),
        dict(code="C", nom="C · Cœur-labyrinthe", badge="SYMBOLE", badge_col=(56, 245, 165),
             tagline="Une tuile de labyrinthe qui renferme un cœur de lumière",
             idee="Résume le jeu (labyrinthe + cœurs de lumière) en une seule forme géométrique simple.",
             prompt="flat vector logo of a rounded square maze tile with a heart shaped negative space in the center and a small dot inside, amber tile, navy cutouts, minimal geometric"),
        dict(code="D", nom="D · Yeux dans l’ombre", badge="ABSTRAIT", badge_col=(34, 211, 238),
             tagline="Deux yeux luisants dans la nuit : le côté light & shadow",
             idee="Silhouette sombre + deux points lumineux : très fort contraste, lisible même à 16 px.",
             prompt="flat vector logo of a rounded square shadow silhouette with two glowing amber eyes and a small lantern antenna, deep blue and amber, minimal flat icon, negative space"),
        dict(code="E", nom="E · Monogramme B + étincelle", badge="MONOGRAMME", badge_col=(160, 130, 255),
             tagline="Un B épais accompagné d’une étincelle de lumière",
             idee="Monogramme moderne : B en trait épais, étincelle ambre en accent.",
             prompt="flat vector logo of a bold geometric letter B monogram with a four point sparkle star at the top right, ivory and amber on deep navy, minimal flat design"),
    ]

    cw, ch, gx, gy = 460, 330, 20, 16
    for i, c in enumerate(concepts):
        cx = 30 + (i % 2) * (cw + gx)
        cy = 138 + (i // 2) * (ch + gy)
        _carte_concept_logo(d, img, cx, cy, cw, ch, c)
        d = ImageDraw.Draw(img)

    # 6e case : recommandation
    _carte_reco_logo(d, img, 30 + (cw + gx), 138 + 2 * (ch + gy), cw, ch)

    d = ImageDraw.Draw(img)
    texte(d, (30, H - 20), "Généré par tools/gen_designs.py  —  design à valider par l’utilisateur avant toute intégration (règle T1).",
          f_ui(11), (127, 149, 189, 255), anchor="lm")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.abspath(os.path.join(OUT, "05b-logo-concepts.png"))
    img.convert("RGB").save(chemin)
    print("Planche generee :", chemin, img.size)


# ---------------------------------------------------------------------------
#  Planche 06 — AMBIANCE EN JEU (capture complète simulée)
# ---------------------------------------------------------------------------
def _dessiner_hud(img, vies=3, coeurs_txt="2 / 4", chrono="00:42", flash_val=0.56,
                  furtif_actif=False, niveau_txt="1-2  ·  AUBE", afficher_tactile=True):
    """Dessine le HUD (barre du haut + contrôles tactiles) sur une image RGBA 1280 × 720."""
    w, h = img.size
    ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    od = ImageDraw.Draw(ov)
    od.rounded_rectangle([20, 14, w - 20, 86], radius=20, fill=(7, 11, 28, 205), outline=(27, 51, 96, 255), width=2)
    od.rounded_rectangle([20, 94, 172, 122], radius=10, fill=(7, 11, 28, 170), outline=(255, 200, 87, 200), width=1)
    if afficher_tactile:
        od.ellipse([140 - 66, 600 - 66, 140 + 66, 600 + 66], fill=(10, 18, 40, 110),
                   outline=(34, 211, 238, 170), width=4)
        od.ellipse([140 - 28, 600 - 28, 140 + 28, 600 + 28], fill=(34, 211, 238, 190),
                   outline=(200, 250, 255, 230), width=3)
        od.ellipse([1132 - 50, 598 - 50, 1132 + 50, 598 + 50], fill=(20, 22, 34, 235),
                   outline=(255, 200, 87, 255), width=4)
        od.ellipse([1020 - 38, 648 - 38, 1020 + 38, 648 + 38], fill=(10, 18, 40, 190),
                   outline=(110, 134, 180, 255), width=3)
    img.alpha_composite(ov)

    for i in range(3):
        img.alpha_composite(art.render_icon("vie_pleine" if i < vies else "vie_vide", 42), (40 + i * 46, 29))
    img.alpha_composite(art.render_icon("flash", 42), (236, 29))
    img.alpha_composite(art.render_icon("furtif", 42), (486, 29))
    img.alpha_composite(art.render_icon("coeur", 44), (628, 28))
    img.alpha_composite(art.render_icon("chrono", 42), (944, 29))
    if afficher_tactile:
        img.alpha_composite(art.render_icon("flash", 46), (1132 - 23, 598 - 23))
        img.alpha_composite(art.render_icon("furtif", 38), (1020 - 19, 648 - 19))
    _pastille(img, 1208, 50, 25, "pause", 30)

    d = ImageDraw.Draw(img)
    d.text((188, 50), "VIES", font=f_monob(9), fill=(127, 149, 189, 255), anchor="lm")
    d.text((286, 30), "FLASH", font=f_monob(9), fill=(255, 200, 87, 255), anchor="lm")
    d.rounded_rectangle([286, 40, 446, 60], radius=10, fill=(16, 26, 52, 255), outline=(52, 74, 122, 255), width=2)
    rempli = max(0, int(154 * max(0.0, min(1.0, flash_val))))
    if rempli > 6:
        d.rounded_rectangle([289, 43, 289 + rempli, 57], radius=7,
                            fill=((255, 200, 87, 255) if flash_val > 0.2 else (255, 92, 122, 255)))
    d.text((532, 40), "FURTIF", font=f_monob(9), fill=(127, 149, 189, 255))
    if furtif_actif:
        d.text((532, 54), "ACTIF", font=f_semi(12), fill=(120, 220, 255, 255))
    else:
        d.text((532, 54), "prêt", font=f_semi(12), fill=(200, 220, 250, 255))
    d.text((680, 51), coeurs_txt, font=f_bold(28), fill=(232, 244, 255, 255), anchor="lm")
    d.text((994, 51), chrono, font=f_bold(28), fill=(232, 244, 255, 255), anchor="lm")
    d.text((34, 108), niveau_txt, font=f_monob(11), fill=(255, 200, 87, 255), anchor="lm")
    if afficher_tactile:
        d.text((1132, 664), "FLASH", font=f_monob(10), fill=(255, 240, 200, 235), anchor="mm")
        d.text((1020, 698), "FURTIF", font=f_monob(9), fill=(170, 190, 225, 235), anchor="mm")


def _ambiance_scene(state="explore", seed=8):
    """Construit une capture 1280 × 720 simulant le rendu Godot pour un état de lumière."""
    from collections import deque
    from PIL import ImageChops, ImageEnhance, ImageOps

    w, h, cell = 1280, 704, 64
    cols, rows = w // cell, h // cell
    ouvert = art.mini_maze(cols, rows, seed)
    cible = (rows // 2, cols // 2)
    tri = sorted(ouvert, key=lambda rc: (rc[0] - cible[0]) ** 2 + (rc[1] - cible[1]) ** 2)
    bobo = tri[0]

    dist = {bobo: 0}
    file = deque([bobo])
    while file:
        r_, c_ = file.popleft()
        for dr, dc in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            n = (r_ + dr, c_ + dc)
            if n in ouvert and n not in dist:
                dist[n] = dist[(r_, c_)] + 1
                file.append(n)

    def visible_droit(t):
        if t[0] == bobo[0]:
            pas = 1 if t[1] > bobo[1] else -1
            return all((bobo[0], cc) in ouvert for cc in range(bobo[1] + pas, t[1] + pas, pas))
        if t[1] == bobo[1]:
            pas = 1 if t[0] > bobo[0] else -1
            return all((rr, bobo[1]) in ouvert for rr in range(bobo[0] + pas, t[0] + pas, pas))
        return False

    cands = [c for c, d in dist.items() if 2 <= d <= 3 and visible_droit(c)]
    if not cands:
        cands = [c for c, d in dist.items() if d == 1]
    cands.sort(key=lambda c: -dist[c])
    coeur = cands[0]

    cands_p = [c for c, d in dist.items() if 3 <= d <= 4 and visible_droit(c) and c != coeur]
    if not cands_p:
        cands_p = [c for c, d in dist.items() if d == 2 and c != coeur]
    cands_p.sort(key=lambda c: abs(dist[c] - 3))
    patrouilleur = cands_p[0] if cands_p else None

    cands_c = [c for c, d in dist.items() if 4 <= d <= 6 and c not in (coeur, patrouilleur) and visible_droit(c)]
    if not cands_c:
        cands_c = [c for c, d in dist.items() if d >= 4 and c not in (coeur, patrouilleur)]
    cands_c.sort(key=lambda c: dist[c])
    chasseur = cands_c[0] if cands_c else None

    scene = Image.new("RGBA", (w, h), (5, 8, 20, 255))
    for r in range(rows):
        for c in range(cols):
            if (r, c) in ouvert:
                v = (r * 7 + c * 3) % 5
                if v == 2 and (r + c) % 3:
                    v = 0
                tuile = art.render_floor(v, cell)
            else:
                v = (r * 5 + c * 2) % 7
                variant = 2 if v == 2 else (1 if v == 1 else (3 if v == 4 else 0))
                tuile = art.render_wall(variant, cell)
            scene.alpha_composite(tuile, (c * cell, r * cell))

    def centre(cel):
        return (cel[1] * cell + cell // 2, cel[0] * cell + cell // 2)

    cx, cy = centre(coeur)
    scene.alpha_composite(art.render_core(0, 54), (cx - 27, cy - 27))
    if patrouilleur is not None:
        ex, ey = centre(patrouilleur)
        scene.alpha_composite(art.render_enemy("patrouilleur", 1 if state == "flash" else 0, 60), (ex - 30, ey - 30))
    if chasseur is not None:
        ex2, ey2 = centre(chasseur)
        scene.alpha_composite(art.render_enemy("chasseur", 0, 62), (ex2 - 31, ey2 - 31))

    bx, by = centre(bobo)
    pose = "stealth" if state == "stealth" else ("flash" if state == "flash" else "walk1")
    direction = "down"
    if coeur[0] == bobo[0]:
        direction = "right" if coeur[1] > bobo[1] else "left"
    elif coeur[1] == bobo[1]:
        direction = "down" if coeur[0] > bobo[0] else "up"
    scene.alpha_composite(art.render_bobo(direction, pose, 60), (bx - 30, by - 30))

    # --- éclairage simulé (CanvasModulate + PointLight2D) --------------------
    scene_rgb = scene.convert("RGB")
    if state == "stealth":
        rays, pui, teinte, boost, amb = 118, 1.35, (170, 205, 255), 1.65, (8, 12, 26)
    elif state == "flash":
        rays, pui, teinte, boost, amb = 440, 1.12, (255, 242, 215), 3.15, (13, 17, 34)
    else:
        rays, pui, teinte, boost, amb = 252, 1.32, (255, 235, 205), 2.85, (8, 12, 27)

    def masque(rayon, puissance):
        grad = ImageOps.invert(Image.radial_gradient("L")).resize((rayon * 2, rayon * 2), Image.BILINEAR)
        grad = grad.point(lambda v: int(255 * ((v / 255.0) ** puissance)))
        m = Image.new("L", (w, h), 0)
        m.paste(grad, (bx - rayon, by - rayon))
        return m

    clair = masque(rays, pui)
    eclaire = ImageEnhance.Brightness(scene_rgb).enhance(boost)
    eclaire = ImageChops.multiply(eclaire, Image.new("RGB", (w, h), teinte))
    ambiance = ImageChops.multiply(scene_rgb, Image.new("RGB", (w, h), amb))
    final = Image.composite(eclaire, ambiance, clair)

    part_halo = 0.13 if state == "stealth" else (0.24 if state == "flash" else 0.15)
    halo_m = masque(max(30, int(rays * 0.8)), 2.2).point(lambda v: int(v * part_halo))
    hcol = (110, 150, 255) if state == "stealth" else (255, 184, 90)
    halo = ImageChops.multiply(Image.new("RGB", (w, h), hcol), Image.merge("RGB", (halo_m, halo_m, halo_m)))
    final = ImageChops.screen(final, halo)

    # poussières dans la lumière
    rnd = random.Random(77)
    pous = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dp = ImageDraw.Draw(pous)
    for _ in range(70):
        ang = rnd.uniform(0, 2 * math.pi)
        rr = rnd.uniform(0.1, 0.9) * rays * 0.75
        px_, py_ = bx + math.cos(ang) * rr, by + math.sin(ang) * rr
        rr2 = rnd.choice([0.8, 1.1, 1.5])
        dp.ellipse([px_ - rr2, py_ - rr2, px_ + rr2, py_ + rr2],
                   fill=(255, 228, 180, int(150 * (1 - rr / (rays * 0.75)))))
    final_rgba = Image.alpha_composite(final.convert("RGBA"), pous)
    final = final_rgba.convert("RGB")

    # onde du flash + étourdissement
    if state == "flash":
        ov = Image.new("RGBA", (w, h), (0, 0, 0, 0))
        do = ImageDraw.Draw(ov)
        for rad, wid, al in ((210, 7, 150), (300, 4, 95), (385, 2, 55)):
            do.ellipse([bx - rad, by - rad, bx + rad, by + rad], outline=(255, 220, 150, al), width=wid)
        do.ellipse([bx - 90, by - 90, bx + 90, by + 90], outline=(255, 255, 255, 150), width=3)
        final_rgba = Image.alpha_composite(final.convert("RGBA"), ov)
        dstar = ImageDraw.Draw(final_rgba)
        for cel_e in (patrouilleur, chasseur):
            if cel_e is None:
                continue
            ex, ey = centre(cel_e)
            for k in range(3):
                ang = -2.2 + k * 0.9
                sx_, sy_ = ex + math.cos(ang) * 20, ey - 34 + math.sin(ang) * 5
                dstar.ellipse([sx_ - 3, sy_ - 3, sx_ + 3, sy_ + 3], fill=(255, 232, 160, 240))
        final = final_rgba.convert("RGB")

    # détecteur de proximité (vignette ambre sur les bords) en exploration
    if state == "explore":
        edge = ImageOps.invert(Image.radial_gradient("L")).resize((w + 240, h + 240), Image.BILINEAR)
        edge = edge.crop((120, 120, 120 + w, 120 + h)).point(lambda v: int(v * 0.17))
        ov = Image.new("RGBA", (w, h), (255, 176, 70, 0))
        ov.putalpha(edge)
        final = Image.alpha_composite(final.convert("RGBA"), ov).convert("RGB")

    # vignette
    vig = ImageOps.invert(Image.radial_gradient("L")).resize((w, h), Image.BILINEAR)
    vig = vig.point(lambda v: 168 + int(v * 87 / 255.0))
    final = ImageChops.multiply(final, Image.merge("RGB", (vig, vig, vig)))

    # HUD par-dessus
    canvas = Image.new("RGBA", (w, 720), (5, 8, 20, 255))
    canvas.paste(final.convert("RGBA"), (0, 8))
    if state == "flash":
        _dessiner_hud(canvas, flash_val=0.08, furtif_actif=False)
    elif state == "stealth":
        _dessiner_hud(canvas, flash_val=0.56, furtif_actif=True)
    else:
        _dessiner_hud(canvas, flash_val=0.56, furtif_actif=False)
    return canvas, (bx, by + 8)


def sheet_ambiance():
    W, H = 990, 1072
    img = fond(W, H, graine=71)
    d = ImageDraw.Draw(img)

    texte(d, (30, 24), espacer("DESIGN 06 / 06"), f_monob(12), CYAN)
    texte(d, (W - 30, 24), "Étape 6  ·  en attente de validation", f_semi(12), AMBER, anchor="ra")
    d.text((30, 44), "AMBIANCE EN JEU", font=f_bold(38), fill=TXT)
    w_t = d.textlength("AMBIANCE EN JEU", font=f_bold(38))
    d.text((30 + w_t + 16, 58), "capture complète — lumière, ombre et HUD", font=f_semi(20), fill=AMBER)
    d.text((30, 96), "Simulation du rendu Godot : lanterne de Bobo, noir total hors lumière, ennemis d’ombre, cœur de lumière, HUD et détecteur de proximité",
           font=f_ui(12.5), fill=TXT_DIM)
    d.line([30, 122, W - 30, 122], fill=PANEL_LINE, width=1)
    d.line([30, 122, 150, 122], fill=CYAN, width=3)

    # --- vue principale ---------------------------------------------------
    y = 136
    texte(d, (30, y), espacer("EXPLORATION — LA LUMIÈRE DE LA LANTERNE"), f_monob(11), CYAN)
    texte(d, (W - 30, y), "écran 1280 × 720  ·  aperçu ×0,72", f_ui(11), TXT_DIM, anchor="ra")
    explore, (bx, by) = _ambiance_scene("explore")
    vue = explore.resize((920, 518), Image.LANCZOS)
    img.paste(vue, (35, y + 22))
    d = ImageDraw.Draw(img)
    d.rectangle([34, y + 21, 955, y + 540], outline=PANEL_LINE, width=1)
    d.text((35, y + 548), "Bobo explore un labyrinthe : la lanterne révèle le couloir, le cœur de lumière brille, un Patrouilleur rôde dans la pénombre, un Chasseur approche.",
           font=f_ui(10), fill=TXT_DIM)

    # --- crops des 3 états -------------------------------------------------
    y2 = 716
    texte(d, (30, y2), espacer("LES TROIS ÉTATS DE LUMIÈRE"), f_monob(11), CYAN)
    etats = [
        ("explore", "Exploration",
         "Lanterne ambre ; le détecteur de proximité teinte les bords en ambre quand un cœur est proche."),
        ("flash", "Flash",
         "Onde de lumière : étourdit et repousse les ennemis autour de Bobo (étoiles = étourdis)."),
        ("stealth", "Mode furtif",
         "Lumière froide minuscule : les Chasseurs et Gardiens ne détectent plus Bobo à distance."),
    ]
    for i, (state, nom, desc) in enumerate(etats):
        sc, (sx, sy) = _ambiance_scene(state)
        x0_ = max(0, min(1280 - 520, sx - 260))
        y0_ = max(0, min(720 - 300, sy - 150))
        crop = sc.crop((x0_, y0_, x0_ + 520, y0_ + 300)).resize((300, 173), Image.LANCZOS)
        px = 30 + i * 315
        img.paste(crop, (px, y2 + 20))
        d = ImageDraw.Draw(img)
        bord = PANEL_LINE if state == "explore" else ((255, 200, 87, 255) if state == "flash" else (110, 150, 220, 255))
        d.rectangle([px - 1, y2 + 19, px + 300, y2 + 194], outline=bord, width=1)
        d.text((px, y2 + 202), nom, font=f_semi(14), fill=TXT)
        yy = y2 + 222
        for ln in envelopper(d, desc, f_ui(10), 290):
            d.text((px, yy), ln, font=f_ui(10), fill=TXT_DIM)
            yy += 13

    # --- notes -------------------------------------------------------------
    y3 = 992
    texte(d, (30, y3), espacer("NOTES DE DESIGN"), f_monob(11), CYAN)
    notes = [
        "• Rendu réel prévu dans Godot : CanvasModulate (nuit) + PointLight2D (lanterne, flash) + LightOccluder2D sur les murs (ombres portées) + particules de poussière + vignette.",
        "• HUD identique à la planche 05 ; le détecteur de proximité est une vignette ambre sur les bords qui s’intensifie quand un cœur de lumière est proche.",
    ]
    yy = y3 + 18
    for n in notes:
        for ln in envelopper(d, n, f_ui(10), W - 60):
            d.text((30, yy), ln, font=f_ui(10), fill=TXT_DIM)
            yy += 13

    texte(d, (30, H - 20), "Généré par tools/gen_designs.py  —  design à valider par l’utilisateur avant toute intégration (règle T1).",
          f_ui(11), (127, 149, 189, 255), anchor="lm")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.abspath(os.path.join(OUT, "06-ambiance.png"))
    img.convert("RGB").save(chemin)
    print("Planche generee :", chemin, img.size)


def main():
    cible = sys.argv[1].lower() if len(sys.argv) > 1 else "tous"
    if cible in ("tous", "bobo"):
        sheet_bobo()
    if cible in ("tous", "decor"):
        sheet_decor()
    if cible in ("tous", "ennemis"):
        sheet_ennemis()
    if cible in ("tous", "objets"):
        sheet_objets()
    if cible in ("tous", "interface"):
        sheet_interface()
    if cible in ("tous", "logo"):
        sheet_logo_concepts()
    if cible in ("tous", "ambiance"):
        sheet_ambiance()


if __name__ == "__main__":
    main()
