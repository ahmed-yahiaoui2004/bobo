# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — ARMES DE BOSS : Flash + 1 / 2 / 3 armes selon le monde.
Exemples AVANT toute intégration dans le jeu. Génère docs/designs/19-armes-boss.png
Usage : python tools/gen_mockups_armes_boss.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageFilter

import art
import art_themes as at
import gen_mockups_boss as gb
import gen_mockups_marche as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")

TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)

FLASH_COL = (255, 196, 96)
PIST_COL = (255, 214, 110)
GIVRE_COL = (140, 220, 255)
MART_COL = (255, 150, 70)

font = gm.font


# ---------------------------------------------------------------------------
#  Icônes (28 px) pour le HUD des pouvoirs
# ---------------------------------------------------------------------------
def icone(kind, size=30, col=None):
    s = size * 3
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2.0
    if kind == "flash":
        col = col or FLASH_COL
        r = s * 0.17
        for k in range(8):
            a = k * math.tau / 8
            d.line([(c + math.cos(a) * r * 1.5, c + math.sin(a) * r * 1.5),
                    (c + math.cos(a) * s * 0.42, c + math.sin(a) * s * 0.42)], fill=col, width=max(2, int(s * 0.07)))
        d.ellipse([c - r, c - r, c + r, c + r], fill=(255, 240, 200))
    elif kind == "pistolet":
        col = col or PIST_COL
        # éclair / trait lumineux
        d.line([(s * 0.16, c), (s * 0.84, c)], fill=col, width=max(2, int(s * 0.09)))
        d.polygon([(s * 0.84, c), (s * 0.62, c - s * 0.17), (s * 0.66, c), (s * 0.62, c + s * 0.17)], fill=col)
        d.ellipse([s * 0.10, c - s * 0.08, s * 0.26, c + s * 0.08], fill=(255, 248, 220))
    elif kind == "givre":
        col = col or GIVRE_COL
        for k in range(6):
            a = k * math.pi / 3
            x1, y1 = c + math.cos(a) * s * 0.40, c + math.sin(a) * s * 0.40
            d.line([(c, c), (x1, y1)], fill=col, width=max(2, int(s * 0.055)))
            bx, by = c + math.cos(a) * s * 0.26, c + math.sin(a) * s * 0.26
            for da in (0.6, -0.6):
                d.line([(bx, by), (bx + math.cos(a + da) * s * 0.13, by + math.sin(a + da) * s * 0.13)],
                       fill=col, width=max(2, int(s * 0.045)))
        d.ellipse([c - s * 0.08, c - s * 0.08, c + s * 0.08, c + s * 0.08], fill=(240, 252, 255))
    else:  # marteau / onde de choc
        col = col or MART_COL
        for r, w in ((s * 0.42, 0.07), (s * 0.30, 0.08), (s * 0.18, 0.09)):
            d.arc([c - r, c - r, c + r, c + r], -60, 60, fill=col, width=max(2, int(s * w)))
        d.ellipse([c - s * 0.09, c - s * 0.09, c + s * 0.09, c + s * 0.09], fill=(255, 236, 200))
    return im.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------------------
#  Illustrations d'effet (240 × 118)
# ---------------------------------------------------------------------------
def _fond_effet(w, h, theme=None):
    im = Image.new("RGBA", (w, h), (12, 18, 36, 255))
    d = ImageDraw.Draw(im)
    if theme is not None:
        for y in range(0, h, 26):
            for x in range(0, w, 32):
                d.rectangle([x + 1, y + 1, x + 31, y + 25], outline=(24, 36, 62, 255))
    d.rounded_rectangle([0, 0, w - 1, h - 1], radius=12, outline=(40, 56, 96), width=2)
    return im


def _calque(w, h, dessin_fn, blur=3.0):
    lay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    dd = ImageDraw.Draw(lay)
    dessin_fn(dd)
    if blur > 0:
        lay = lay.filter(ImageFilter.GaussianBlur(blur))
    return lay


def illust_flash(w=240, h=118):
    im = _fond_effet(w, h)
    cx, cy = 72, h // 2

    def halo(dd):
        for r, a in ((54, 60), (42, 90), (30, 130)):
            dd.ellipse([cx - r, cy - r, cx + r, cy + r], outline=(255, 196, 96, a), width=5)
            dd.ellipse([cx - r * 0.8, cy - r * 0.8, cx + r * 0.8, cy + r * 0.8], outline=(120, 232, 255, a - 30), width=2)
    im.alpha_composite(_calque(w, h, halo, 2.2))
    d = ImageDraw.Draw(im)
    d.ellipse([cx - 46, cy - 46, cx + 46, cy + 46], outline=(255, 230, 160, 200), width=2)
    d.ellipse([cx - 32, cy - 32, cx + 32, cy + 32], outline=(140, 236, 255, 160), width=2)
    b = art.render_bobo("right", "flash", 56)
    im.alpha_composite(b, (cx - 28, cy - 28))
    e = at.render_ennemi_theme("foret", "patrouilleur", 0, 46)
    im.alpha_composite(e, (w - 66, cy - 24))
    d.text((w - 12, h - 12), "étourdit + recul", font=font(9.5, False), fill=MUTED, anchor="rs")
    return im.convert("RGB")


def illust_pistolet(w=240, h=118):
    im = _fond_effet(w, h)
    cy = h // 2 - 4
    bx = 34
    b = art.render_bobo("right", "idle", 54)
    im.alpha_composite(b, (bx - 12, cy - 30))

    def trait(dd):
        dd.line([(bx + 46, cy), (w - 40, cy)], fill=(255, 214, 110, 230), width=7)
        dd.line([(w - 40, cy), (w - 18, cy)], fill=(255, 248, 220, 255), width=9)
    im.alpha_composite(_calque(w, h, trait, 3.0))
    d = ImageDraw.Draw(im)
    d.line([(bx + 46, cy), (w - 44, cy)], fill=(255, 236, 170), width=3)
    d.ellipse([w - 30, cy - 5, w - 14, cy + 5], fill=(255, 252, 235))
    e = at.render_ennemi_theme("foret", "patrouilleur", 0, 46)
    e2 = _eclaircir(e, 0.45)
    im.alpha_composite(e2, (w - 72, cy - 22))
    for k in range(5):
        a = -0.9 + k * 0.45
        d.line([(w - 46, cy), (w - 46 + math.cos(a) * 16, cy + math.sin(a) * 16)], fill=(255, 230, 150), width=2)
    d.text((w - 12, h - 12), "tir droit · 7 cases", font=font(9.5, False), fill=MUTED, anchor="rs")
    return im.convert("RGB")


def _eclaircir(img, k):
    r, g, b, a = img.split()
    r = r.point(lambda v: min(255, int(v + (255 - v) * k)))
    g = g.point(lambda v: min(255, int(v + (255 - v) * k)))
    b = b.point(lambda v: min(255, int(v + (255 - v) * k * 0.8)))
    return Image.merge("RGBA", (r, g, b, a))


def _teinter(img, col, k):
    r, g, b, a = img.split()
    r = r.point(lambda v: int(v + (col[0] - v) * k))
    g = g.point(lambda v: int(v + (col[1] - v) * k))
    b = b.point(lambda v: int(v + (col[2] - v) * k))
    return Image.merge("RGBA", (r, g, b, a))


def illust_givre(w=240, h=118):
    im = _fond_effet(w, h)
    cy = h // 2 - 4
    bx = 30
    b = art.render_bobo("right", "idle", 54)
    im.alpha_composite(b, (bx - 8, cy - 30))

    def cone(dd):
        dd.polygon([(bx + 34, cy - 8), (w - 22, cy - 44), (w - 22, cy + 44), (bx + 34, cy + 8)], fill=(140, 220, 255, 110))
    im.alpha_composite(_calque(w, h, cone, 3.5))
    d = ImageDraw.Draw(im)
    d.polygon([(bx + 34, cy - 6), (w - 24, cy - 40), (w - 24, cy + 40), (bx + 34, cy + 6)], outline=(190, 240, 255, 220), width=2)
    # cristaux de givre
    for (x, y, r) in ((110, cy - 18, 7), (140, cy + 14, 8), (174, cy - 8, 6), (198, cy + 18, 7), (96, cy + 10, 5)):
        for k in range(3):
            a = k * math.pi / 3 + 0.3
            d.line([(x - math.cos(a) * r, y - math.sin(a) * r), (x + math.cos(a) * r, y + math.sin(a) * r)],
                   fill=(225, 248, 255), width=2)
    boss = gb.render_boss("desert", 0, size=58)
    boss = _teinter(boss, (150, 225, 255), 0.5)
    im.alpha_composite(boss, (w - 88, cy - 34))
    d.text((w - 12, h - 12), "cône 3 cases · gèle 2,5 s", font=font(9.5, False), fill=MUTED, anchor="rs")
    return im.convert("RGB")


def illust_marteau(w=240, h=118):
    im = _fond_effet(w, h)
    cy = h // 2 - 4
    bx = 30
    b = art.render_bobo("right", "idle", 54)
    im.alpha_composite(b, (bx - 8, cy - 30))
    cx = 128

    def onde(dd):
        for r, a in ((34, 200), (52, 120), (68, 70)):
            dd.arc([cx - r, cy - r, cx + r, cy + r], -62, 62, fill=(255, 150, 70, a), width=6)
    im.alpha_composite(_calque(w, h, onde, 2.6))
    d = ImageDraw.Draw(im)
    # boss repoussé vers un pilier à droite
    boss = gb.render_boss("volcan", 0, size=58)
    im.alpha_composite(boss, (w - 84, cy - 36))
    # impact mur/pilier
    for k in range(8):
        a = k * math.tau / 8
        d.line([(w - 26, cy - 4), (w - 26 + math.cos(a) * 12, cy - 4 + math.sin(a) * 12)], fill=(255, 220, 140), width=2)
    d.text((w - 12, h - 12), "recul 2 cases · mur = −1 PV", font=font(9.5, False), fill=MUTED, anchor="rs")
    return im.convert("RGB")


ARMES = [
    dict(cle="flash", nom="Flash", col=FLASH_COL, ill=illust_flash, dispo=0,
         role="Base · défensif — toujours disponible",
         l1="Boss : étourdi 1,5 s + recul 1 case + −1 PV",
         l2="Ombres : étourdies 3 s + recul 1 case",
         l3="Recharge 4 s · rayon 3,5 cases"),
    dict(cle="pistolet", nom="Pistolet de lumière", col=PIST_COL, ill=illust_pistolet, dispo=1,
         role="Offensif à distance — débloqué au Monde 1",
         l1="Boss : −1 PV (tir droit, portée 7 cases)",
         l2="Ombres : éliminée au passage (1 PV)",
         l3="Recharge 2,5 s · direction du regard"),
    dict(cle="givre", nom="Souffle de givre", col=GIVRE_COL, ill=illust_givre, dispo=2,
         role="Contrôle — débloqué au Monde 2",
         l1="Boss : gelé 2,5 s + fragile (coup suivant ×2)",
         l2="Ombres : gelées 4 s dans le cône",
         l3="Recharge 5 s · cône 3 cases"),
    dict(cle="marteau", nom="Marteau", col=MART_COL, ill=illust_marteau, dispo=3,
         role="Onde de choc · tactique — débloqué au Monde 3",
         l1="Boss : repoussé 2 cases ; mur/pilier = −1 PV + étourdi 2 s",
         l2="Ombres : repoussées 2 cases ; mur = éliminée",
         l3="Recharge 4,5 s · rayon 2 cases"),
]

MONDES = [
    dict(theme="foret", nom="MONDE 1 · AUBE — Forêt", boss="Gardien Sylvestre",
         titre="Flash + Pistolet de lumière", n=2,
         note="1 seule arme en plus du Flash : le pistolet pour toucher le boss à distance."),
    dict(theme="desert", nom="MONDE 2 · CRÉPUSCULE — Désert", boss="Gardien du Crépuscule",
         titre="Flash + Pistolet + Souffle de givre", n=3,
         note="2 armes : le givre gèle le boss 2,5 s et rend le coup suivant ×2 (pistolet ou Flash)."),
    dict(theme="volcan", nom="MONDE 3 · ÉCLIPSE — Volcan", boss="Colosse de Lave",
         titre="Flash + Pistolet + Givre + Marteau", n=4,
         note="3 armes : le marteau repousse le Colosse dans les piliers de l'arène (dégâts + étourdi)."),
]
ACC = {"foret": (140, 236, 176), "desert": (255, 156, 206), "volcan": (255, 166, 96)}


def hud_pouvoirs(dispo_n, largeur=640, hauteur=52):
    """Barre HUD factice : 4 emplacements (Flash, Pistolet, Givre, Marteau) ; les n premiers sont débloqués."""
    im = Image.new("RGBA", (largeur, hauteur), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([0, 0, largeur - 1, hauteur - 1], radius=14, fill=(10, 17, 36, 245), outline=(32, 52, 92), width=2)
    d.text((16, hauteur // 2 + 1), "POUVOIRS", font=font(11), fill=MUTED, anchor="lm")
    x0 = 98
    cw = (largeur - x0 - 10) // 4
    for i, a in enumerate(ARMES):
        x = x0 + i * cw
        ouvert = i < dispo_n
        sel = i == (dispo_n - 1)  # exemple : la dernière arme débloquée est sélectionnée
        if ouvert:
            fond = (22, 32, 58, 255)
            bord = a["col"] if sel else (54, 74, 116)
            txt = TEXT if sel else DESC
        else:
            fond = (14, 20, 36, 255)
            bord = (34, 44, 66)
            txt = (96, 108, 134)
        d.rounded_rectangle([x + 3, 7, x + cw - 4, hauteur - 8], radius=9, fill=fond, outline=bord, width=2 if sel else 1)
        ic = icone(a["cle"], 26, a["col"] if ouvert else (80, 92, 118))
        if not ouvert:
            ic = ic.convert("RGBA")
            ic.putalpha(ic.getchannel("A").point(lambda v: int(v * 0.35)))
        im.alpha_composite(ic, (x + 10, (hauteur - 26) // 2))
        nom_court = {"flash": "FLASH", "pistolet": "PISTOLET", "givre": "GIVRE", "marteau": "MARTEAU"}[a["cle"]]
        d.text((x + 42, hauteur // 2 + 1), nom_court if ouvert else "VERROUILLÉ", font=font(10.5), fill=txt, anchor="lm")
    return im.convert("RGBA")


def composer():
    W = 1080
    HAUT = 118
    CARD_W = 248
    CARD_H = 268
    GAP = 12
    y_cards = HAUT
    y_mondes = y_cards + CARD_H + 34
    MONDE_H = 96
    y_foot = y_mondes + 3 * MONDE_H + 10
    FOOT_H = 132
    H = y_foot + FOOT_H + 16

    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((24, 42), "BOBO  ·  Armes de boss — Flash + 1 / 2 / 3 armes selon le monde (exemples avant intégration)",
           font=font(20), fill=TEXT, anchor="ls")
    d.text((24, 76), "15 stages inchangés (Flash seul) · armes uniquement dans les arènes de boss · utiliser = même bouton que le Flash · changer d'arme : X / Tab ou clic sur l'icône du HUD",
           font=font(11.5), fill=MUTED, anchor="ls")

    # --- cartes des 4 pouvoirs ---
    for i, a in enumerate(ARMES):
        x = 24 + i * (CARD_W + GAP)
        d.rounded_rectangle([x, y_cards, x + CARD_W, y_cards + CARD_H], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
        ill = a["ill"](240, 118)
        sheet.paste(ill, (x + 4, y_cards + 4))
        d.rounded_rectangle([x, y_cards, x + CARD_W, y_cards + CARD_H], radius=14, outline=(40, 54, 92), width=2)
        # titre + pastille de déblocage
        d.text((x + 12, y_cards + 140), a["nom"], font=font(14.5), fill=a["col"], anchor="ls")
        badge = "BASE" if a["dispo"] == 0 else "MONDE %d" % a["dispo"]
        bw = d.textlength(badge, font=font(9.5)) + 14
        d.rounded_rectangle([x + CARD_W - 12 - bw, y_cards + 126, x + CARD_W - 12, y_cards + 142], radius=7,
                            fill=(20, 30, 54), outline=a["col"], width=1)
        d.text((x + CARD_W - 12 - bw / 2, y_cards + 135), badge, font=font(9.5), fill=a["col"], anchor="mm")
        d.text((x + 12, y_cards + 160), a["role"], font=font(10.5, False), fill=MUTED, anchor="ls")
        yy = y_cards + 182
        for txt, col in ((a["l1"], DESC), (a["l2"], DESC), (a["l3"], MUTED)):
            mots, l2, cur = txt.split(), [], ""
            for m in mots:
                test = (cur + " " + m).strip()
                if d.textlength(test, font=font(10.5, False)) > CARD_W - 24 and cur:
                    l2.append(cur)
                    cur = m
                else:
                    cur = test
            if cur:
                l2.append(cur)
            for l in l2[:3]:
                d.text((x + 12, yy), l, font=font(10.5, False), fill=col, anchor="ls")
                yy += 14
            yy += 3

    # --- déblocage par monde ---
    d.text((24, y_mondes - 12), "Déblocage par monde (arsenal disponible dans l'arène du boss)", font=font(15), fill=TEXT, anchor="ls")
    y = y_mondes
    for m in MONDES:
        acc = ACC[m["theme"]]
        d.text((24, y + 16), m["nom"], font=font(13), fill=acc, anchor="ls")
        d.text((24, y + 38), "Boss : " + m["boss"], font=font(11, False), fill=DESC, anchor="ls")
        d.text((24, y + 55), m["titre"], font=font(11.5), fill=TEXT, anchor="ls")
        hud = hud_pouvoirs(m["n"])
        sheet.paste(hud.convert("RGB"), (330, y + 6), hud)
        # petit triangle « sélectionné » à droite de l'emplacement actif (dernière arme débloquée)
        cw = (640 - 98 - 10) // 4
        sx = 330 + 98 + (m["n"] - 1) * cw
        col_sel = ARMES[m["n"] - 1]["col"]
        d.polygon([(sx + cw - 44, y + 21), (sx + cw - 44, y + 41), (sx + cw - 32, y + 31)], fill=col_sel)
        d.text((330, y + 66), m["note"], font=font(10.5, False), fill=MUTED, anchor="ls")
        y += MONDE_H

    # --- notes ---
    d.rounded_rectangle([24, y_foot, W - 24, y_foot + FOOT_H], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((44, y_foot + 22), "Règles proposées (communes)", font=font(15), fill=TEXT, anchor="ls")
    puces = [
        "Arsenal : Monde 1 = Flash + Pistolet · Monde 2 = Flash + Pistolet + Givre · Monde 3 = Flash + Pistolet + Givre + Marteau (chaque arme s'ajoute, on ne perd rien).",
        "Utiliser = même commande que le Flash aujourd'hui (Espace / E au clavier, bouton manette, double-tap sur mobile). Changer d'arme : X / Tab, manette LB/RB, ou clic / tap sur l'icône du HUD.",
        "Chaque pouvoir a sa propre recharge (Flash 4 s · Pistolet 2,5 s · Givre 5 s · Marteau 4,5 s) ; l'icône du HUD se vide pendant la recharge.",
        "Les 15 stages gardent le Flash seul : rien ne change pour eux. Ces armes ne servent que dans les arènes de boss (piste : le boss lâche un cœur d'arme à chaque PV perdu).",
    ]
    for i, p in enumerate(puces):
        d.text((48, y_foot + 46 + i * 19), "•  " + p, font=font(10.5, False), fill=DESC, anchor="ls")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "19-armes-boss.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
