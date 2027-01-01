# -*- coding: utf-8 -*-
"""Maquettes — HUD DES ARMES : barres + chrono / utilisations (stages et arènes de boss, paysage et portrait).
Exemples AVANT toute intégration dans le jeu. Génère docs/designs/20-hud-armes.png
Usage : python tools/gen_mockups_hud_armes.py
"""
import os

from PIL import Image, ImageDraw

import gen_mockups_armes_boss as garm
import gen_mockups_marche as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")
CAP = os.path.join(ROOT, "docs", "captures")

TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)
AMB = (255, 204, 107)
ROUGE = (255, 90, 110)
COLS = {"pistolet": (255, 214, 110), "givre": (140, 220, 255), "marteau": (255, 150, 70)}
NOMS = {"pistolet": "PISTOLET", "givre": "GIVRE", "marteau": "MARTEAU"}
MAX_STAGE = {"pistolet": 2, "givre": 1, "marteau": 1}
NOMS_LONGS = {"pistolet": "Pistolet de lumière", "givre": "Souffle de givre", "marteau": "Marteau"}

font = gm.font
_icones = {}


def icone_png(nom):
    if nom not in _icones:
        _icones[nom] = Image.open(os.path.join(ROOT, "assets", "ui", "icones", nom + ".png")).convert("RGBA")
    return _icones[nom]


def _pose_png(im, nom, x, y, size):
    ic = icone_png(nom).resize((int(round(size)), int(round(size))), Image.LANCZOS)
    im.alpha_composite(ic, (int(round(x)), int(round(y))))


def _diamant(d, cx, cy, r, col, plein=True):
    pts = [(cx, cy - r), (cx + r, cy), (cx, cy + r), (cx - r, cy)]
    if plein:
        d.polygon(pts, fill=col)
        d.polygon([(cx - r * 0.35, cy - r * 0.35), (cx + r * 0.35, cy - r * 0.35), (cx, cy + r * 0.25)],
                  fill=(255, 255, 255))
    else:
        d.polygon(pts, fill=(26, 34, 54), outline=(60, 74, 104))


def _chip(im, d, x, y, kind, mode, valeur, w=364, h=44, sc=1.0):
    """Chip d'arme : mode 'stage' (valeur = utilisations restantes) ou 'boss' (valeur = secondes restantes / 60)."""
    col = COLS[kind]
    if mode == "boss" and valeur <= 10:
        col = ROUGE
    d.rounded_rectangle([x, y, x + w, y + h], radius=12 * sc, fill=(22, 32, 58), outline=COLS[kind], width=max(1, int(round(2 * sc))))
    ic = garm.icone(kind, int(round(26 * sc)), COLS[kind])
    im.alpha_composite(ic, (int(round(x + 12 * sc)), int(round(y + (h - 26 * sc) / 2))))
    tx = x + 48 * sc
    d.text((tx, y + 14 * sc), NOMS[kind], font=font(12.5 * sc), fill=TEXT, anchor="lm")
    if mode == "stage":
        total = MAX_STAGE[kind]
        reste = int(valeur)
        lib = "%d utilisation%s restante%s" % (reste, "" if reste <= 1 else "s", "" if reste <= 1 else "s")
        d.text((tx, y + 31 * sc), lib, font=font(9 * sc, False), fill=MUTED, anchor="lm")
        for k in range(total):
            cx = x + w - 22 * sc - k * 20 * sc
            _diamant(d, cx, y + h / 2.0, 7 * sc, COLS[kind], plein=k < reste)
    else:
        sec = int(round(valeur))
        txt = "%d:%02d" % (sec // 60, sec % 60)
        d.text((x + w - 16 * sc, y + 19 * sc), txt, font=font(18 * sc), fill=col, anchor="rm")
        bx0, bx1 = tx, x + w - 16 * sc
        by = y + 31 * sc
        d.rounded_rectangle([bx0, by, bx1, by + 6 * sc], radius=3, fill=(16, 26, 46), outline=(50, 70, 110), width=1)
        remp = (bx1 - bx0) * max(0.0, min(1.0, float(valeur) / 60.0))
        if remp > 2:
            d.rounded_rectangle([bx0 + 1, by + 1, bx0 + remp, by + 5 * sc], radius=2, fill=col)


def _barre_base(im, d, x0, y0, x1, y1):
    d.rounded_rectangle([x0, y0, x1, y1], radius=16, fill=(7, 11, 28), outline=(28, 51, 97), width=2)


def hud_paysage(arme=None, boss=None, vies=3, vies_max=3, coeurs=2, coeurs_max=4, flash=0.72, temps=52.0):
    """HUD paysage 1280×76 (+ barre de boss sous la barre s'il y a lieu). arme = (kind, mode, valeur)."""
    W = 1280
    H = 104 if boss else 76
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _barre_base(im, d, 20, 10, W - 20, 62)
    for i in range(vies_max):
        _pose_png(im, "vie_pleine" if i < vies else "vie_vide", 36 + i * 34, 21, 30)
    _pose_png(im, "flash", 214, 21, 30)
    d.text((250, 21), "FLASH", font=font(9), fill=AMB, anchor="lm")
    d.rounded_rectangle([250, 30, 374, 46], radius=8, fill=(16, 26, 52), outline=(52, 74, 122), width=2)
    rempli = int(118 * max(0.0, min(1.0, flash)))
    if rempli > 5:
        d.rounded_rectangle([253, 33, 253 + rempli, 43], radius=5, fill=(255, 199, 87) if flash > 0.2 else ROUGE)
    _pose_png(im, "coeur", 404, 19, 34)
    d.text((442, 36), "%d / %d" % (coeurs, coeurs_max), font=font(22), fill=(232, 245, 255), anchor="lm")
    if arme is not None:
        _chip(im, d, 560, 14, arme[0], arme[1], arme[2], w=346, h=44)
    _pose_png(im, "chrono", 920, 21, 30)
    d.text((956, 36), "%02d:%02d" % (int(temps) // 60, int(temps) % 60), font=font(22), fill=(232, 245, 255), anchor="lm")
    px = W - 56
    d.ellipse([px - 19, 36 - 19, px + 19, 36 + 19], fill=(10, 18, 41), outline=(0, 184, 214), width=2)
    _pose_png(im, "pause", px - 12, 24, 24)
    if boss is not None:
        _barre_boss(im, d, 640, 66, 430, 30, boss)
    return im


def _barre_boss(im, d, cx, y, w, h, boss, sc=1.0):
    nom, acc, pv, pv_max = boss
    x0 = cx - w / 2.0
    d.rounded_rectangle([x0, y, x0 + w, y + h], radius=int(h / 2), fill=(10, 17, 36), outline=acc, width=max(1, int(round(2 * sc))))
    d.text((x0 + 18 * sc, y + h / 2.0 + 1), nom, font=font(12.5 * sc), fill=acc, anchor="lm")
    for k in range(pv_max):
        px = x0 + w - 24 * sc - k * 22 * sc
        _diamant(d, px, y + h / 2.0, 7.5 * sc, acc, plein=(pv_max - k) <= pv)


def hud_portrait(arme=None, boss=None, vies=3, vies_max=3, coeurs=2, coeurs_max=4, flash=0.72, temps=52.0):
    """HUD portrait 720×76 (+ barre de boss sous la barre). L'emplacement FLASH devient l'emplacement du pouvoir actif."""
    W = 720
    H = 104 if boss else 76
    im = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    _barre_base(im, d, 12, 10, W - 12, 62)
    for i in range(vies_max):
        _pose_png(im, "vie_pleine" if i < vies else "vie_vide", 24 + i * 30, 23, 26)
    # emplacement du pouvoir actif (icône + libellé + jauge)
    if arme is None:
        _pose_png(im, "flash", 124, 20, 26)
        d.text((154, 24), "FLASH", font=font(9), fill=AMB, anchor="lm")
        fond_col, bord_col, rempli_f, lib = (255, 199, 87), None, flash, None
    else:
        kind, mode, valeur = arme
        col = COLS[kind]
        if mode == "boss" and valeur <= 10:
            col = ROUGE
        im.alpha_composite(garm.icone(kind, 26, COLS[kind]), (124, 20))
        if mode == "stage":
            lib = "%s ×%d" % (NOMS[kind], int(valeur))
            rempli_f = float(valeur) / float(MAX_STAGE[kind])
        else:
            lib = "%s %d:%02d" % (NOMS[kind], int(valeur) // 60, int(valeur) % 60)
            rempli_f = float(valeur) / 60.0
        d.text((154, 24), lib, font=font(8.5), fill=col, anchor="lm")
        fond_col = col
    d.rounded_rectangle([154, 32, 246, 46], radius=7, fill=(16, 26, 52), outline=(52, 74, 122), width=2)
    remp = int(86 * max(0.0, min(1.0, rempli_f)))
    if remp > 4:
        d.rounded_rectangle([157, 35, 157 + remp, 43], radius=4, fill=fond_col)
    _pose_png(im, "coeur", 272, 22, 28)
    d.text((306, 36), "%d / %d" % (coeurs, coeurs_max), font=font(21), fill=(232, 245, 255), anchor="lm")
    _pose_png(im, "chrono", 424, 23, 26)
    d.text((456, 36), "%02d:%02d" % (int(temps) // 60, int(temps) % 60), font=font(21), fill=(232, 245, 255), anchor="lm")
    px = W - 56
    d.ellipse([px - 19, 36 - 19, px + 19, 36 + 19], fill=(10, 18, 41), outline=(0, 184, 214), width=2)
    _pose_png(im, "pause", px - 12, 24, 24)
    if boss is not None:
        _barre_boss(im, d, 360, 66, 430, 28, boss, sc=0.92)
    return im


def _scene_landscape(src, h_src=236, arme=None, boss=None, w_out=1240, **kw):
    """Assemble une scène paysage : fond (capture recadrée sous l'ancien HUD) + nouveau HUD par-dessus."""
    bg = Image.open(os.path.join(CAP, src)).convert("RGB").crop((0, 76, 1280, 76 + h_src))
    hud = hud_paysage(arme=arme, boss=boss, **kw)
    full = Image.new("RGBA", (1280, h_src), (0, 0, 0, 255))
    full.paste(bg, (0, 0))
    full.alpha_composite(hud, (0, 0))
    return full.resize((w_out, int(round(h_src * w_out / 1280.0))), Image.LANCZOS).convert("RGB")


def _scene_portrait(src, box, arme=None, boss=None, w_out=612, **kw):
    bg = Image.open(os.path.join(CAP, src)).convert("RGB")
    x0, y0, x1, y1 = box
    crop = bg.crop((x0, y0, x1, y1))
    hud = hud_portrait(arme=arme, boss=boss, **kw)
    full = Image.new("RGBA", crop.size, (0, 0, 0, 255))
    full.paste(crop, (0, 0))
    full.alpha_composite(hud, (0, 0))
    return full.resize((w_out, int(round(crop.height * w_out / 720.0))), Image.LANCZOS).convert("RGB")


def composer():
    W = 1280
    M = 20
    LIEN = W - 2 * M  # 1240

    y = 104
    # 1) stage normal paysage
    d_title = 15
    sections = []
    img1 = _scene_landscape("env_foret.png", 224, arme=("pistolet", "stage", 2), vies=3, coeurs=2, coeurs_max=4, flash=0.72, temps=52.0)
    sections.append(("1 · Stage normal — paysage (1280×720)", (255, 214, 110),
                     "Arme obtenue : chip « PISTOLET — 2 utilisations restantes » entre les cœurs et le chrono · le FLASH reste à gauche",
                     img1, y))
    y += 26 + img1.height + 26
    img2 = _scene_landscape("env_desert.png", 250, arme=("pistolet", "boss", 47), boss=("GARDIEN DU CRÉPUSCULE", (255, 156, 206), 2, 4),
                            vies=2, coeurs=0, coeurs_max=0, flash=0.55, temps=31.0)
    sections.append(("2 · Arène de boss — paysage (1280×720)", (255, 166, 96),
                     "Arme obtenue : chip « PISTOLET 0:47 » + barre de temps (1 min) · sous la barre : nom du boss + pips de PV",
                     img2, y))
    y += 26 + img2.height + 26

    # 3) portrait : deux colonnes
    y_port = y
    img3 = _scene_portrait("j8_jeu_portrait.png", (0, 76, 720, 76 + 222), arme=("pistolet", "stage", 1),
                           vies=3, coeurs=1, coeurs_max=4, flash=0.8, temps=74.0, w_out=612)
    img4 = _scene_portrait("env_volcan.png", (280, 76, 1000, 76 + 222), arme=("marteau", "boss", 30),
                           boss=("COLOSSE DE LAVE", (255, 166, 96), 3, 5), vies=2, coeurs=0, coeurs_max=0, flash=0.6, temps=18.0, w_out=612)
    y = y_port + 26 + max(img3.height, img4.height) + 26

    # 5) gros plan sur les chips (zoom ×1,35)
    zoom_h = 62
    zoom_w = 486
    chips = [
        ("Pistolet — stage : 2 utilisations (2 pépites pleines)", ("pistolet", "stage", 2)),
        ("Pistolet — stage : 1 utilisation restante (1 pépite)", ("pistolet", "stage", 1)),
        ("Givre — stage : 1 utilisation", ("givre", "stage", 1)),
        ("Marteau — stage : 1 utilisation", ("marteau", "stage", 1)),
        ("Pistolet — boss : 0:59 (barre presque pleine)", ("pistolet", "boss", 59)),
        ("Pistolet — boss : 0:47", ("pistolet", "boss", 47)),
        ("Pistolet — boss : 0:08 (rouge, clignote)", ("pistolet", "boss", 8)),
        ("Givre — boss : 0:58 (couleur givre)", ("givre", "boss", 58)),
    ]
    rows_chips = (len(chips) + 1) // 2
    y_chips = y + 26
    y_foot = y_chips + rows_chips * (zoom_h + 30) + 4
    FOOT_H = 128
    H = y_foot + FOOT_H + 16

    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((M, 42), "BOBO  ·  HUD des armes — barres, chrono et utilisations (exemples avant intégration)",
           font=font(23), fill=TEXT, anchor="ls")
    d.text((M, 72), "Barres du vrai HUD reproduites fidèlement (vies · FLASH · arme · cœurs · chrono · pause) + ajout du chip d'arme et de la barre de boss",
           font=font(12), fill=MUTED, anchor="ls")

    for titre, col, cap, img, yy in sections:
        d.text((M, yy + 14), titre, font=font(15), fill=col, anchor="ls")
        d.text((M + 340, yy + 14), cap, font=font(11, False), fill=MUTED, anchor="ls")
        sheet.paste(img, (M, yy + 26))

    # portrait : titres au-dessus de y_port
    d.text((M, y_port + 14), "3 · Stage normal — portrait (720×1280)", font=font(15), fill=(255, 214, 110), anchor="ls")
    d.text((648, y_port + 14), "4 · Arène de boss — portrait (720×1280)", font=font(15), fill=(255, 166, 96), anchor="ls")
    sheet.paste(img3, (M, y_port + 26))
    sheet.paste(img4, (648, y_port + 26))
    d.text((648, y_port + 26 + img4.height + 5), "« MARTEAU 0:30 » + jauge de temps (1 min) · barre du boss dessous", font=font(10.5, False), fill=MUTED, anchor="ls")
    d.text((M, y_port + 26 + img3.height + 5), "« PISTOLET ×1 » + jauge = utilisations restantes ; à 0 → retour FLASH", font=font(10.5, False), fill=MUTED, anchor="ls")

    # chips zoom
    d.text((M, y_chips - 4), "5 · Gros plan sur les chips d'arme (états) — paysage ; en portrait le même contenu remplace l'emplacement FLASH", font=font(15), fill=TEXT, anchor="ls")
    for i, (lab, (kind, mode, val)) in enumerate(chips):
        col_i = i % 2
        row = i // 2
        x = M + col_i * (zoom_w + 28)
        yy = y_chips + 14 + row * (zoom_h + 30)
        box = Image.new("RGBA", (zoom_w, zoom_h), (10, 17, 36, 255))
        bd = ImageDraw.Draw(box)
        bd.rounded_rectangle([0, 0, zoom_w - 1, zoom_h - 1], radius=14, outline=(32, 52, 92), width=2)
        _chip(box, bd, 10, 7, kind, mode, val, w=zoom_w - 20, h=48, sc=1.12)
        sheet.paste(box.convert("RGB"), (x, yy))
        d.text((x + 2, yy + zoom_h + 13), lab, font=font(10.5, False), fill=DESC, anchor="ls")

    # footer
    d.rounded_rectangle([M, y_foot, W - M, y_foot + FOOT_H], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((M + 20, y_foot + 22), "Règles d'affichage", font=font(15), fill=TEXT, anchor="ls")
    puces = [
        "Paysage : la jauge FLASH reste toujours à gauche ; le chip d'arme s'affiche entre les cœurs et le chrono (rien quand aucune arme n'est équipée).",
        "Portrait : l'emplacement FLASH (icône + libellé + jauge) devient l'emplacement du pouvoir ACTIF — FLASH, ou l'arme avec son chrono (boss) / ses utilisations (stage) ; à la fin, il redevient FLASH.",
        "Arène de boss : le nom du boss + ses pips de PV s'affichent sous la barre, centrés (paysage et portrait). Les cœurs de lumière 0 / 0 sont masqués en arène.",
        "Couleurs : Pistolet = or · Givre = bleu glacé · Marteau = orange · chrono ≤ 10 s = rouge clignotant. Changer d'arme : X / Tab ou clic / tap sur l'icône.",
        "Exemples avant intégration : aucun code de jeu modifié (maquettes boss 17, maps 18, armes 19, HUD 20 à valider).",
    ]
    for i, p in enumerate(puces):
        d.text((M + 24, y_foot + 44 + i * 17), "•  " + p, font=font(10, False), fill=DESC, anchor="ls")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "20-hud-armes.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
