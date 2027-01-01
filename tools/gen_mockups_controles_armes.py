# -*- coding: utf-8 -*-
"""Maquettes (proposition) — COMMANDES D'ARMES : PC 1 appui Espace = Flash, 2 appuis rapides = arme ;
Mobile double-tap = Flash, triple-tap = arme ; HUD portrait à deux jauges (Flash + arme).
Exemples AVANT intégration. Génère docs/designs/24-controles-armes.png
Usage : python tools/gen_mockups_controles_armes.py
"""
import os

from PIL import Image, ImageDraw

import gen_mockups_armes_boss as garm
import gen_mockups_marche as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")
UI = os.path.join(ROOT, "assets", "ui", "icones")

TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)
AMB = (255, 199, 87)
COLS = {"pistolet": (255, 214, 110), "givre": (140, 220, 255), "marteau": (255, 150, 70)}
NOMS = {"pistolet": "PISTOLET", "givre": "GIVRE", "marteau": "MARTEAU"}
font = gm.font


def icone_png(nom, size):
    ic = Image.open(os.path.join(UI, nom + ".png")).convert("RGBA")
    s = int(round(size))
    return ic.resize((s, s), Image.LANCZOS)


def keycap(d, x, y, w, h, label, col=(36, 52, 92), txt_col=(236, 244, 255), size=14, appui=False):
    dy = 3 if appui else 0
    d.rounded_rectangle([x, y + 4, x + w, y + h + 4], radius=9, fill=(6, 10, 22))
    d.rounded_rectangle([x, y + dy, x + w, y + h + dy], radius=9, fill=(24, 36, 66) if appui else col, outline=(90, 120, 170), width=2)
    if not appui:
        d.line([(x + 8, y + h - 7), (x + w - 8, y + h - 7)], fill=(16, 24, 48), width=2)
    d.text((x + w / 2, y + h / 2 + dy + 1), label, font=font(size), fill=txt_col, anchor="mm")


def fleche(d, x, y, w=46, col=(120, 160, 220)):
    d.line([(x, y), (x + w - 10, y)], fill=col, width=3)
    d.polygon([(x + w, y), (x + w - 12, y - 7), (x + w - 12, y + 7)], fill=col)


def tap_zone(d, x, y, n, col):
    """Petit écran tactile avec n pastilles d'appui numérotées (1, 2, 3)."""
    d.rounded_rectangle([x, y, x + 80, y + 76], radius=12, fill=(10, 17, 36), outline=(40, 56, 96), width=2)
    for k in range(n):
        cx, cy = x + 40, y + 38
        r = 14 - k * 2.4
        c = col if k == n - 1 else (150, 170, 200)
        d.ellipse([cx - r, cy - r, cx + r, cy + r], outline=c + (255,), width=2)
    d.text((x + 40, y + 38), str(n), font=font(12), fill=col, anchor="mm")


def composer():
    W = 1080
    M = 20
    H = 890
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((M, 42), "BOBO  ·  Activer le Flash et l'arme — nouvelles commandes (proposition avant intégration)",
           font=font(22), fill=TEXT, anchor="ls")
    d.text((M, 74), "Le Flash ET l'arme restent disponibles en même temps (l'arme ne remplace plus le Flash) · mêmes recharges, mêmes durées, mêmes effets qu'avant",
           font=font(12), fill=MUTED, anchor="ls")

    # ---------------- 1) PC ----------------
    y = 112
    d.text((M, y), "1 · PC (clavier / manette) — touche « Espace » (ou E / bouton A)", font=font(15), fill=TEXT, anchor="ls")
    # carte appui simple
    d.rounded_rectangle([M, y + 20, M + 508, y + 196], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    keycap(d, M + 20, y + 46, 150, 46, "ESPACE", appui=True)
    d.text((M + 95, y + 110), "1 appui", font=font(12), fill=DESC, anchor="mm")
    fleche(d, M + 190, y + 70)
    ic = icone_png("hud_flash", 54)
    sheet.paste(ic, (M + 258, y + 42), ic)
    d.text((M + 328, y + 56), "FLASH", font=font(18), fill=AMB, anchor="ls")
    d.text((M + 328, y + 78), "étourdit + repousse autour de Bobo", font=font(10.5, False), fill=DESC, anchor="ls")
    d.text((M + 328, y + 94), "(le boss perd 1 PV, invulnérable 2 s)", font=font(10.5, False), fill=MUTED, anchor="ls")
    d.text((M + 24, y + 140), "Un appui = Flash, comme le Flash de la v1.1. Aucun délai ajouté.", font=font(11, False), fill=MUTED, anchor="ls")
    d.text((M + 24, y + 158), "Recharge du Flash : 4 s (inchangée).", font=font(11, False), fill=MUTED, anchor="ls")

    # carte double appui
    x2 = M + 532
    d.rounded_rectangle([x2, y + 20, x2 + 508, y + 196], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    keycap(d, x2 + 20, y + 46, 132, 46, "ESPACE", appui=True)
    keycap(d, x2 + 160, y + 46, 132, 46, "ESPACE", appui=True)
    d.text((x2 + 156, y + 110), "2 appuis rapides (≤ 0,35 s)", font=font(12), fill=DESC, anchor="mm")
    fleche(d, x2 + 300, y + 70, 34)
    for k, (kind, col) in enumerate((("pistolet", COLS["pistolet"]), ("givre", COLS["givre"]), ("marteau", COLS["marteau"]))):
        ic = garm.icone(kind, 36, col)
        sheet.paste(ic, (x2 + 346 + k * 40, y + 52), ic)
    d.text((x2 + 344, y + 104), "ARME équipée", font=font(15), fill=TEXT, anchor="mm")
    d.text((x2 + 24, y + 140), "Le 1er appui déclenche le Flash (s'il est prêt) ; le 2e appui rapide déclenche l'arme sélectionnée.", font=font(10.5, False), fill=MUTED, anchor="ls")
    d.text((x2 + 24, y + 158), "Chaque arme garde sa recharge : Pistolet 2,5 s · Givre 5 s · Marteau 4,5 s.", font=font(10.5, False), fill=MUTED, anchor="ls")

    # ---------------- 2) Mobile ----------------
    y2 = y + 216
    d.text((M, y2), "2 · Mobile (tactile) — sur le joystick libre (n'importe où sous le HUD)", font=font(15), fill=TEXT, anchor="ls")
    xs = [M, M + 348, M + 696]
    cards = [
        ("1 appui", "Joystick", "déplacement (inchangé)", (150, 170, 200)),
        ("2 appuis rapides", "FLASH", "double-tap ≤ 0,40 s, ≤ 70 px", AMB),
        ("3 appuis rapides", "ARME équipée", "triple-tap au même endroit", (255, 214, 110)),
    ]
    for i, (titre, nom, sous, col) in enumerate(cards):
        x = xs[i]
        d.rounded_rectangle([x, y2 + 20, x + 328, y2 + 168], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
        tap_zone(d, x + 18, y2 + 44, i + 1, col)
        d.text((x + 114, y2 + 54), titre, font=font(13), fill=TEXT, anchor="ls")
        d.text((x + 114, y2 + 80), nom, font=font(17 if i else 14), fill=col, anchor="ls")
        d.text((x + 114, y2 + 104), sous, font=font(10, False), fill=MUTED, anchor="ls")
        if i == 1:
            d.text((x + 114, y2 + 124), "identique à la v1.1", font=font(10, False), fill=DESC, anchor="ls")
        if i == 2:
            d.text((x + 114, y2 + 124), "le 2e appui a déjà lancé le Flash", font=font(10, False), fill=DESC, anchor="ls")
            d.text((x + 114, y2 + 140), "s'il était prêt", font=font(10, False), fill=DESC, anchor="ls")
    d.text((M, y2 + 180), "Un 4e appui rapide relance le cycle : Flash (2e), puis arme (3e) → chaque « rafale » de 2 appuis = Flash, de 3 appuis = arme.",
           font=font(10.5, False), fill=MUTED, anchor="ls")

    # ---------------- 3) HUD portrait à deux jauges ----------------
    y3 = y2 + 206
    d.text((M, y3), "3 · HUD portrait : deux emplacements (FLASH + ARME) — le paysage ne change pas", font=font(15), fill=TEXT, anchor="ls")
    # miniature HUD portrait 720 -> 0.85
    hud = Image.new("RGBA", (720, 76), (0, 0, 0, 0))
    hd = ImageDraw.Draw(hud)
    # vies
    for i in range(3):
        ic = icone_png("hud_vie_pleine", 26 * 1.25)
        hud.alpha_composite(ic, (int(24 + i * 30 - 26 * 0.125), int(23 - 26 * 0.125)))
    # emplacement à deux jauges (x 120..256)
    hd.rounded_rectangle([120, 15, 258, 57], radius=10, fill=(10, 17, 36), outline=(40, 58, 96), width=1)
    ic = icone_png("hud_flash", 20 * 1.25)
    hud.alpha_composite(ic, (int(124 - 20 * 0.125), int(19 - 20 * 0.125)))
    hd = ImageDraw.Draw(hud)
    hd.text((154, 24), "FLASH", font=font(8), fill=(255, 204, 107), anchor="lm")
    hd.rounded_rectangle([154, 27, 250, 35], radius=4, fill=(16, 26, 52), outline=(4, 7, 16), width=1)
    hd.rounded_rectangle([155, 28, 226, 34], radius=3, fill=AMB)
    ic = icone_png("hud_arme_pistolet", 20 * 1.25)
    hud.alpha_composite(ic, (int(124 - 20 * 0.125), int(37 - 20 * 0.125)))
    hd = ImageDraw.Draw(hud)
    hd.text((154, 43), "PISTOLET 0:47", font=font(8), fill=(255, 214, 110), anchor="lm")
    hd.rounded_rectangle([154, 47, 250, 55], radius=4, fill=(16, 26, 52), outline=(4, 7, 16), width=1)
    hd.rounded_rectangle([155, 48, 230, 54], radius=3, fill=(255, 214, 110))
    # coeur, chrono, pause
    ic = icone_png("hud_coeur", 28 * 1.25)
    hud.alpha_composite(ic, (int(272 - 28 * 0.125), int(22 - 28 * 0.125)))
    hd = ImageDraw.Draw(hud)
    hd.text((306, 45), "2 / 4", font=font(21), fill=(232, 245, 255), anchor="ls")
    ic = icone_png("hud_chrono", 26 * 1.25)
    hud.alpha_composite(ic, (int(424 - 26 * 0.125), int(23 - 26 * 0.125)))
    hd = ImageDraw.Draw(hud)
    hd.text((456, 45), "00:52", font=font(21), fill=(232, 245, 255), anchor="ls")
    hd.ellipse([664 - 19, 36 - 19, 664 + 19, 36 + 19], fill=(10, 18, 41), outline=(0, 184, 214), width=2)
    ic = icone_png("hud_pause", 24 * 1.25)
    hud.alpha_composite(ic, (int(664 - 12 - 24 * 0.125), int(24 - 24 * 0.125)))
    hud_s = hud.resize((612, 65), Image.LANCZOS)
    bg = Image.new("RGBA", (612, 150), (14, 22, 40, 255))
    bg.alpha_composite(hud_s, (0, 0))
    bd = ImageDraw.Draw(bg)
    bd.rounded_rectangle([0, 0, 611, 149], radius=12, outline=(40, 54, 92), width=2)
    bd.text((16, 96), "FLASH = 2 appuis / double-tap   ·   ARME = 2 appuis rapides / triple-tap", font=font(10.5, False), fill=MUTED, anchor="ls")
    bd.text((16, 114), "Deux jauges empilées dans l'emplacement (mêmes touches / gestes).", font=font(10.5, False), fill=MUTED, anchor="ls")
    bd.text((16, 132), "Sans arme : la jauge FLASH occupe tout l'emplacement (comme la v1.1).", font=font(10.5, False), fill=MUTED, anchor="ls")
    sheet.paste(bg.convert("RGB"), (M, y3 + 20))

    # paysage mini (inchangé)
    lx = M + 640
    d.rounded_rectangle([lx, y3 + 20, lx + 380, y3 + 170], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((lx + 14, y3 + 40), "Paysage (inchangé)", font=font(13), fill=TEXT, anchor="ls")
    d.text((lx + 14, y3 + 62), "FLASH (jauge à gauche) + chip d'arme", font=font(10.5, False), fill=DESC, anchor="ls")
    d.text((lx + 14, y3 + 78), "entre les cœurs et le chrono.", font=font(10.5, False), fill=DESC, anchor="ls")
    d.text((lx + 14, y3 + 104), "Changer d'arme (si plusieurs possédées) :", font=font(10.5, False), fill=DESC, anchor="ls")
    d.text((lx + 14, y3 + 120), "X / Tab · LB/RB · clic / tap sur le chip", font=font(10.5), fill=(255, 214, 110), anchor="ls")
    d.text((lx + 14, y3 + 140), "→ fait défiler uniquement les armes possédées", font=font(10, False), fill=MUTED, anchor="ls")

    # ---------------- Footer ----------------
    y_f = y3 + 186
    d.rounded_rectangle([M, y_f, W - M, y_f + 142], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((M + 20, y_f + 20), "Règles proposées", font=font(14.5), fill=TEXT, anchor="ls")
    puces = [
        "Le Flash et l'arme sont tous les deux disponibles en permanence : plus besoin de « passer » sur le Flash. Flash : recharge 4 s ; armes : 2,5 / 5 / 4,5 s ; mêmes effets, mêmes durées.",
        "PC / manette : 1 appui « Espace » (E / bouton A) = Flash ; 2 appuis rapides (≤ 0,35 s) = arme sélectionnée. Le 1er appui déclenche le Flash s'il est prêt ; le 2e déclenche l'arme.",
        "Mobile : 1 appui = joystick ; double-tap (≤ 0,40 s, ≤ 70 px) = Flash (comme la v1.1) ; triple-tap au même endroit = arme sélectionnée.",
        "Sélection de l'arme : X / Tab (LB/RB) ou clic / tap sur le chip du HUD fait défiler les armes possédées (1 seule en stage ; 1 à 3 dans l'arène de boss). En stage l'arme garde ses 1–2 utilisations, dans l'arène son chrono de 1 min.",
        "Maquette seule : aucun code de jeu modifié pour l'instant (à valider avant intégration).",
    ]
    for i, p in enumerate(puces):
        d.text((M + 24, y_f + 42 + i * 17), "•  " + p, font=font(10, False), fill=DESC, anchor="ls")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "24-controles-armes.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
