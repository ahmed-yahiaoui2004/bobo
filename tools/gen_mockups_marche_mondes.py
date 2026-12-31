# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — ANIMATION DE MARCHE de Bobo déclinée PAR MONDE.
Même cycle de marche que la planche 13 (4 temps, rebond, inclinaison) ; seuls les
effets de pas changent selon le biome (Forêt / Désert / Volcan).
Exemples AVANT toute modification du code de jeu. Génère docs/designs/14-marche-par-monde.png
Usage : python tools/gen_mockups_marche_mondes.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import art
import gen_mockups_marche as gm

FONT_DIR = r"C:\Windows\Fonts"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")

TEXT = (232, 245, 255)
MUTED = (150, 168, 200)
DESC = (168, 184, 214)
AMB_FOND = (255, 206, 120)

CELL = 132
SPR = 108
CELL_DETAIL = 168
SPR_DETAIL = 138

font = gm.font


# ---------------------------------------------------------------------------
#  Déclinaisons par monde
# ---------------------------------------------------------------------------
MONDES = {
    "foret": dict(
        titre="MONDE 1 · AUBE — Forêt",
        accent_txt=(140, 236, 176),
        desc=("Feuilles vertes qui s'envolent derrière le pied + lucioles vertes qui s'allument au contact. "
              "Anneau vert mousse au sol. Poussière teintée vert clair, plus discrète."),
        ring=(120, 240, 170),
        puffs={0: [(3.0, 1.5, 5.0, 0.46), (9.0, 4.0, 4.2, 0.34), (15.0, 7.5, 3.2, 0.22)],
               1: [(8.0, 4.0, 4.2, 0.24), (15.0, 8.0, 3.2, 0.16)]},
        puff_col=(170, 236, 190),
        leaves={0: [(5.0, -5.0, 4.4, 20.0, (120, 240, 170), 0.95),
                    (12.0, -10.0, 3.8, -35.0, (96, 214, 130), 0.90),
                    (19.0, -3.5, 3.2, 55.0, (186, 255, 200), 0.85)],
                1: [(15.0, -13.0, 4.0, -15.0, (120, 240, 170), 0.70),
                    (23.0, -6.0, 3.4, 40.0, (96, 214, 130), 0.60),
                    (28.0, -12.0, 2.8, 80.0, (186, 255, 200), 0.50)]},
        lucioles={0: [(20.0, -14.0, 2.0, 0.90)],
                  1: [(9.0, -16.0, 1.8, 0.75), (25.0, -18.0, 2.2, 0.90), (17.0, -8.0, 1.6, 0.50)]},
        braises=None,
        fissure=False,
    ),
    "desert": dict(
        titre="MONDE 2 · CRÉPUSCULE — Désert",
        accent_txt=(255, 156, 206),
        desc=("Sable rose et or qui s'envole en nuage derrière le pied + grains dorés qui scintillent. "
              "Anneau rose/prune au sol. Poussière rose clair."),
        ring=(255, 140, 196),
        puffs={0: [(3.0, 1.5, 5.8, 0.55), (10.0, 4.5, 4.8, 0.40), (17.0, 8.5, 3.8, 0.26)],
               1: [(8.0, 4.0, 4.6, 0.30), (16.0, 8.0, 3.6, 0.20)]},
        puff_col=(255, 196, 224),
        leaves=None,
        lucioles=None,
        scintille={0: [(8.0, -7.0, 3.4, (255, 206, 110), 0.95),
                       (17.0, -4.0, 2.6, (255, 236, 180), 0.85),
                       (24.0, -11.0, 2.2, (255, 206, 110), 0.75)],
                   1: [(14.0, -12.0, 2.6, (255, 206, 110), 0.75),
                       (22.0, -7.0, 2.0, (255, 236, 180), 0.65),
                       (29.0, -14.0, 1.8, (255, 206, 110), 0.55)]},
        braises=None,
        fissure=False,
    ),
    "volcan": dict(
        titre="MONDE 3 · ÉCLIPSE — Volcan",
        accent_txt=(255, 166, 96),
        desc=("Braises orange qui giclent et montent + cendres sombres derrière le pied ; "
              "petite fissure rougeoyante qui s'allume sous le pas puis s'éteint. Anneau orange feu."),
        ring=(255, 150, 60),
        puffs={0: [(3.0, 1.5, 5.2, 0.50), (10.0, 4.5, 4.4, 0.36), (16.0, 8.0, 3.4, 0.24)],
               1: [(8.0, 4.0, 4.2, 0.26), (15.0, 8.0, 3.2, 0.16)]},
        puff_col=(126, 104, 98),
        leaves=None,
        lucioles=None,
        scintille=None,
        braises={0: [(6.0, -7.0, 2.4, 0.95), (13.0, -12.0, 2.0, 0.85), (21.0, -6.0, 1.7, 0.75)],
                 1: [(12.0, -15.0, 2.0, 0.70), (19.0, -19.0, 1.6, 0.60), (26.0, -9.0, 1.4, 0.50)]},
        fissure=True,
    ),
}


# ---------------------------------------------------------------------------
#  Dessin des effets
# ---------------------------------------------------------------------------
def _fond_monde(c, theme):
    cell = Image.new("RGBA", (c, c), (10, 14, 24, 255))
    ts = c // 3
    for j in range(3):
        for i in range(3):
            v = (i * 3 + j * 2) % 5
            t = art.render_floor_theme(theme, v, ts).convert("RGB")
            t = ImageEnhance.Brightness(t).enhance(0.80)
            cell.paste(t, (i * ts, j * ts))
    # halo chaud de la lanterne de Bobo, comme en jeu
    glow = art.radial_glow(c, c / 64.0, [(32.0, 36.0, 34.0, (255, 226, 172), 78)])
    cell.alpha_composite(glow)
    return cell


def _masque_arrondi(cell, radius=14):
    c = cell.width
    mask = Image.new("L", (c, c), 0)
    ImageDraw.Draw(mask).rounded_rectangle([0, 0, c - 1, c - 1], radius=radius, fill=255)
    cell.putalpha(mask)
    d = ImageDraw.Draw(cell)
    d.rounded_rectangle([1, 1, c - 2, c - 2], radius=radius, outline=(46, 60, 98, 255), width=2)


def _feuille(cell, x, y, r, angle, color, alpha=1.0):
    layer = Image.new("RGBA", cell.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = math.radians(angle)
    pts = []
    n = 12
    for i in range(n):
        t = 2.0 * math.pi * i / n
        ex = math.cos(t) * r * 1.7
        ey = math.sin(t) * r * 0.72
        pts.append((x + ex * math.cos(a) - ey * math.sin(a), y + ex * math.sin(a) + ey * math.cos(a)))
    d.polygon(pts, fill=color + (int(255 * alpha),))
    d.line([(x - r * 1.25 * math.cos(a), y - r * 1.25 * math.sin(a)),
            (x + r * 1.25 * math.cos(a), y + r * 1.25 * math.sin(a))],
           fill=(238, 255, 232, int(190 * alpha)), width=1)
    layer = layer.filter(ImageFilter.GaussianBlur(0.35))
    cell.alpha_composite(layer)


def _luciole(cell, x, y, r, alpha=1.0):
    gm._halo(cell, x, y, r * 3.4, (120, 255, 180), 0.42 * alpha, blur=max(1.2, r * 1.6))
    layer = Image.new("RGBA", cell.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([x - r, y - r, x + r, y + r], fill=(214, 255, 226, int(255 * min(1.0, alpha * 1.1))))
    cell.alpha_composite(layer)


def _etincelle(cell, x, y, r, color, alpha=1.0):
    gm._halo(cell, x, y, r * 2.6, color, 0.40 * alpha, blur=max(1.0, r * 1.2))
    layer = Image.new("RGBA", cell.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * min(1.0, alpha))
    d.line([(x - r, y), (x + r, y)], fill=color + (a,), width=1)
    d.line([(x, y - r), (x, y + r)], fill=color + (a,), width=1)
    d.ellipse([x - r * 0.42, y - r * 0.42, x + r * 0.42, y + r * 0.42], fill=(255, 250, 235, a))
    layer = layer.filter(ImageFilter.GaussianBlur(0.35))
    cell.alpha_composite(layer)


def _braise(cell, x, y, r, alpha=1.0):
    gm._halo(cell, x, y, r * 2.8, (255, 140, 56), 0.50 * alpha, blur=max(1.0, r * 1.3))
    layer = Image.new("RGBA", cell.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    a = int(255 * min(1.0, alpha))
    d.ellipse([x - r, y - r, x + r, y + r], fill=(255, 146, 62, a))
    d.ellipse([x - r * 0.5, y - r * 0.5, x + r * 0.5, y + r * 0.5], fill=(255, 228, 164, a))
    cell.alpha_composite(layer)


def _fissure(cell, cx, fy, u, alpha):
    """Fissure de lave sous le pas (volcan) : éclat rougeoyant au contact, presque éteint au passage."""
    if alpha <= 0.0:
        return
    layer = Image.new("RGBA", cell.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    pts = [(cx - 17 * u, fy + 4.5 * u), (cx - 9 * u, fy + 2.0 * u), (cx - 2 * u, fy + 5.0 * u),
           (cx + 6 * u, fy + 1.5 * u), (cx + 16 * u, fy + 4.0 * u)]
    d.line(pts, fill=(255, 118, 44, int(255 * alpha)), width=max(2, int(round(2.4 * u))), joint="curve")
    d.line(pts, fill=(255, 214, 140, int(255 * min(1.0, alpha * 1.1))), width=max(1, int(round(0.9 * u))), joint="curve")
    halo = layer.filter(ImageFilter.GaussianBlur(3.2 * u))
    cell.alpha_composite(halo)
    cell.alpha_composite(layer.filter(ImageFilter.GaussianBlur(0.4)))


def vignette_monde(theme, phase, c=CELL, s=SPR):
    """Image du cycle de marche dans un monde : décor du biome + marche + effets propres au monde."""
    m = MONDES[theme]
    u = s / 108.0
    cell = _fond_monde(c, theme)
    pose, shift, rot, sx, sy, dust_i, ralpha = gm.PHASES[phase % 4]
    side = 1  # profil gauche : Bobo marche vers la gauche, les effets traînent à droite
    base = art.render_bobo("left", pose, s)
    w, h = base.size
    nw, nh = max(4, int(round(w * sx))), max(4, int(round(h * sy)))
    im = base.resize((nw, nh), Image.LANCZOS)
    im = im.rotate(rot, resample=Image.BICUBIC, center=(nw / 2.0, nh / 2.0))
    px = (c - nw) / 2.0
    fy = gm._pied_y(c, s)
    py = fy - (53.0 / 64.0) * nh + shift
    cx = c / 2.0
    fx = cx + s * 0.13

    # --- 1) marques au sol (anneau + fissure volcan) ---
    rx = (16.0 + (10.0 if dust_i == 0 else 18.0) * 0.6) * u
    gm._anneau(cell, cx, fy + 1.0, rx, rx * 0.34, ralpha, color=m["ring"], width=max(2, int(round(2 * u))))
    if dust_i == 0:
        gm._anneau(cell, cx, fy + 1.0, rx * 1.5, rx * 0.34 * 1.5, ralpha * 0.35, color=m["ring"], width=1)
    if m["fissure"]:
        _fissure(cell, cx, fy, u, 0.92 if dust_i == 0 else 0.30)

    # --- 2) poussière du biome derrière le pied arrière ---
    for dx, dy, r, a in m["puffs"][dust_i]:
        gm._halo(cell, fx + side * dx * u, fy + 1.0 - dy * u, r * u, m["puff_col"], a, blur=max(1.0, r * 0.55 * u))

    # --- 3) effets propres au monde ---
    if m["leaves"] is not None:
        for dx, dy, r, ang, col, a in m["leaves"][dust_i]:
            _feuille(cell, fx + side * dx * u, fy - dy * u, r * u, ang, col, a)
    if m["lucioles"] is not None:
        for dx, dy, r, a in m["lucioles"][dust_i]:
            _luciole(cell, fx + side * dx * u, fy - dy * u, r * u, a)
    if m.get("scintille") is not None:
        for dx, dy, r, col, a in m["scintille"][dust_i]:
            _etincelle(cell, fx + side * dx * u, fy - dy * u, r * u, col, a)
    if m["braises"] is not None:
        for dx, dy, r, a in m["braises"][dust_i]:
            _braise(cell, fx + side * dx * u, fy - dy * u, r * u, a)

    # --- 4) lanterne de Bobo : pulsation ambre au contact ---
    pulse = 1.0 if dust_i == 0 else 0.38
    lx = cx - s * 0.135
    ly = fy - s * 0.175 + shift * 0.6
    gm._halo(cell, lx, ly, 15.0 * u, AMB_FOND, 0.28 * pulse, blur=5.0 * u)

    # --- 5) Bobo (même rebond / inclinaison / écrasement que la planche 13) ---
    gm._coller(cell, im, px, py)

    # voile ambre léger devant (lanterne qui s'allume)
    gm._halo(cell, lx, ly, 5.0 * u, AMB_FOND, 0.52 * pulse, blur=2.2 * u)

    _masque_arrondi(cell)
    return cell.convert("RGB")


def composer():
    W = 1080
    GAUCHE = 300
    HAUT = 122
    LIGNE_H = CELL + 34 + 14

    sheet_rows = []
    ordre = ["foret", "desert", "volcan"]
    for th in ordre:
        frames = [(vignette_monde(th, ph), cap) for ph, cap in
                  enumerate(("contact A · 0,00 s", "passage · 0,07 s", "contact B · 0,14 s", "passage · 0,21 s"))]
        sheet_rows.append((th, frames))

    # rangée de détail (3 gros plans au contact)
    details = [(vignette_monde(th, 0, c=CELL_DETAIL, s=SPR_DETAIL), cap) for th, cap in
               (("foret", "Forêt — feuilles + lucioles"), ("desert", "Désert — sable rose + grains dorés"),
                ("volcan", "Volcan — braises + fissure"))]

    H = HAUT + len(ordre) * LIGNE_H + CELL_DETAIL + 34 + 14 + 8
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((24, 44), "BOBO  ·  Animation de marche déclinée par monde — Forêt / Désert / Volcan (exemples avant intégration)",
           font=font(20), fill=TEXT, anchor="ls")
    d.text((24, 78), "Même marche pour les 3 mondes (4 temps, rebond, inclinaison, lanterne qui pulse) ; seuls les effets de pas changent selon le biome · aucun changement de gameplay",
           font=font(12.5, False), fill=MUTED, anchor="ls")

    y = HAUT
    for th, frames in sheet_rows:
        m = MONDES[th]
        tn = 15
        while tn > 11 and d.textlength(m["titre"], font=font(tn)) > 252:
            tn -= 1
        d.text((24, y + 18), m["titre"], font=font(tn), fill=m["accent_txt"], anchor="ls")
        # description sur plusieurs lignes
        mots, lignes, cur = m["desc"].split(), [], ""
        for mo in mots:
            test = (cur + " " + mo).strip()
            if d.textlength(test, font=font(11.5, False)) > 250 and cur:
                lignes.append(cur)
                cur = mo
            else:
                cur = test
        if cur:
            lignes.append(cur)
        for li, l in enumerate(lignes[:6]):
            d.text((24, y + 42 + li * 14.5), l, font=font(11.5, False), fill=DESC, anchor="ls")
        # puces des effets
        puces = {
            "foret": ["anneau vert mousse", "feuilles + lucioles", "poussière vert clair"],
            "desert": ["anneau rose/prune", "sable rose + grains dorés", "poussière rose"],
            "volcan": ["anneau orange feu", "braises + cendres", "fissure rougeoyante"],
        }[th]
        for k, b in enumerate(puces):
            d.ellipse([24, y + 128 + k * 15, 30, y + 134 + k * 15], fill=m["ring"])
            d.text((38, y + 137 + k * 15), b, font=font(11, False), fill=MUTED, anchor="ls")
        x = GAUCHE
        for img, cap in frames:
            sheet.paste(img, (x, y))
            d.text((x + img.width / 2, y + img.height + 13), cap, font=font(11.5, False), fill=MUTED, anchor="mm")
            x += img.width + 10
        y += LIGNE_H

    # détail
    tdet = "Gros plan — au contact"
    td = 15
    while td > 11 and d.textlength(tdet, font=font(td)) > 252:
        td -= 1
    d.text((24, y + 18), tdet, font=font(td), fill=TEXT, anchor="ls")
    mots, lignes, cur = ("Zoom ×1,27 sur le premier temps du cycle, pour juger les effets de chaque biome."
                         ).split(), [], ""
    for mo in mots:
        test = (cur + " " + mo).strip()
        if d.textlength(test, font=font(11.5, False)) > 250 and cur:
            lignes.append(cur)
            cur = mo
        else:
            cur = test
    if cur:
        lignes.append(cur)
    for k, l in enumerate(lignes[:4]):
        d.text((24, y + 42 + k * 14.5), l, font=font(11.5, False), fill=DESC, anchor="ls")
    x = GAUCHE
    for img, cap in details:
        sheet.paste(img, (x, y))
        d.text((x + img.width / 2, y + img.height + 13), cap, font=font(11.5, False), fill=MUTED, anchor="mm")
        x += img.width + 16

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "14-marche-par-monde.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
