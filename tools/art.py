# -*- coding: utf-8 -*-
"""
BOBO — Boîte à outils graphique (100 % procédurale, Pillow).
Dessine les personnages et objets en espace 64 × 64 unités, avec
suréchantillonnage puis réduction LANCZOS pour des contours nets.

Règle du projet : tout design est d'abord présenté à l'utilisateur
(docs/designs/) avant d'être intégré dans le jeu (assets/).
"""
import math
import os
import random

from PIL import Image, ImageDraw, ImageFilter

SS = 4  # facteur de suréchantillonnage

# ---------------------------------------------------------------------------
#  Palette « Light and Shadow »
# ---------------------------------------------------------------------------
IVORY = (232, 244, 255)
IVORY_SHADE = (185, 214, 234)
CYAN = (0, 229, 255)
CYAN_DARK = (0, 183, 214)
CYAN_EYE = (185, 251, 255)
AMBER = (255, 200, 87)
ORANGE = (255, 176, 32)
PALE = (255, 243, 207)
NAVY = (6, 18, 38)
DARK_TEAL = (14, 43, 69)
STEALTH_BODY = (122, 144, 182)
STEALTH_LINE = (36, 96, 128)
STEALTH_EYE = (58, 120, 142)
HURT_BODY = (255, 214, 220)
HURT_LINE = (255, 92, 122)
FLASH_BODY = (248, 253, 255)
SHADOW = (3, 6, 15, 120)


def _rgba(c, a=255):
    return (c[0], c[1], c[2], a)


class Pen:
    """Dessine en unités 64 × 64 sur une image suréchantillonnée."""

    def __init__(self, draw, k):
        self.d = draw
        self.k = k

    def rect(self, x1, y1, x2, y2, fill=None, outline=None, width=1.0):
        k = self.k
        self.d.rectangle([x1 * k, y1 * k, x2 * k, y2 * k], fill=fill, outline=outline,
                         width=max(1, int(round(width * k))))

    def rrect(self, x1, y1, x2, y2, r, fill=None, outline=None, width=1.0):
        k = self.k
        self.d.rounded_rectangle(
            [x1 * k, y1 * k, x2 * k, y2 * k], radius=r * k,
            fill=fill, outline=outline, width=max(1, int(round(width * k))))

    def ellipse(self, cx, cy, rx, ry=None, fill=None, outline=None, width=1.0):
        k = self.k
        if ry is None:
            ry = rx
        self.d.ellipse([(cx - rx) * k, (cy - ry) * k, (cx + rx) * k, (cy + ry) * k],
                       fill=fill, outline=outline, width=max(1, int(round(width * k))))

    def circle(self, cx, cy, r, fill=None, outline=None, width=1.0):
        self.ellipse(cx, cy, r, r, fill=fill, outline=outline, width=width)

    def arc(self, cx, cy, r, start, end, fill, width=1.0):
        k = self.k
        self.d.arc([(cx - r) * k, (cy - r) * k, (cx + r) * k, (cy + r) * k],
                   start, end, fill=fill, width=max(1, int(round(width * k))))

    def line(self, x1, y1, x2, y2, fill, width=1.0):
        k = self.k
        self.d.line([x1 * k, y1 * k, x2 * k, y2 * k], fill=fill,
                    width=max(1, int(round(width * k))))

    def poly(self, points, fill=None, outline=None, width=1.0):
        k = self.k
        pts = [(x * k, y * k) for x, y in points]
        if fill is not None:
            self.d.polygon(pts, fill=fill)
        if outline is not None:
            self.d.line(pts + [pts[0]], fill=outline, width=max(1, int(round(width * k))), joint="curve")

    def polyline(self, points, fill, width=1.0):
        k = self.k
        self.d.line([(x * k, y * k) for x, y in points], fill=fill,
                    width=max(1, int(round(width * k))), joint="curve")


def radial_glow(size_px, k, spots, blur=True):
    """Couche de halos doux. spots = [(cx, cy, rayon, couleur, alpha_max)] en unités 64."""
    layer = Image.new("RGBA", (size_px, size_px), (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    steps = 26
    for cx, cy, r, color, alpha_max in spots:
        for i in range(steps, 0, -1):
            rr = r * i / steps
            t = 1.0 - i / steps
            a = int(alpha_max * (t ** 1.8))
            if a <= 1:
                continue
            d.ellipse([(cx - rr) * k, (cy - rr) * k, (cx + rr) * k, (cy + rr) * k],
                      fill=(color[0], color[1], color[2], a))
    if blur:
        layer = layer.filter(ImageFilter.GaussianBlur(max(0.8, k * 1.1)))
    return layer


# ---------------------------------------------------------------------------
#  BOBO — le robot-lanterne (4 directions, 6 poses)
# ---------------------------------------------------------------------------
DIRECTIONS = ("down", "up", "left", "right")
POSES = ("idle", "walk1", "walk2", "flash", "hurt")


def render_bobo(direction="down", pose="idle", size=128):
    """Retourne une image RGBA (size × size) de Bobo.

    direction : down (face), up (dos), left, right
    pose      : idle, walk1, walk2, flash, stealth, hurt
    """
    if direction == "right":
        return render_bobo("left", pose, size).transpose(Image.Transpose.FLIP_LEFT_RIGHT)

    W = int(round(size * SS))
    k = W / 64.0

    # --- réglages selon la pose -------------------------------------------
    bob = 0.0
    if pose == "walk1":
        bob = -1.4
    elif pose == "walk2":
        bob = 0.4

    if pose == "stealth":
        body_fill = _rgba(STEALTH_BODY)
        body_line = _rgba(STEALTH_LINE)
        ear_fill = _rgba((27, 94, 120))
        eye_fill = _rgba(STEALTH_EYE)
        lantern_fill = _rgba((46, 66, 96))
        bulb_fill = _rgba((66, 86, 118))
    elif pose == "hurt":
        body_fill = _rgba(HURT_BODY)
        body_line = _rgba(HURT_LINE)
        ear_fill = _rgba(HURT_LINE)
        eye_fill = _rgba(HURT_LINE)
        lantern_fill = _rgba(HURT_LINE)
        bulb_fill = _rgba(HURT_LINE)
    elif pose == "flash":
        body_fill = _rgba(FLASH_BODY)
        body_line = _rgba(CYAN)
        ear_fill = _rgba(CYAN_DARK)
        eye_fill = _rgba(CYAN_EYE)
        lantern_fill = _rgba(AMBER)
        bulb_fill = _rgba(PALE)
    else:
        body_fill = _rgba(IVORY)
        body_line = _rgba(CYAN_DARK)
        ear_fill = _rgba(CYAN_DARK)
        eye_fill = _rgba(CYAN_EYE)
        lantern_fill = _rgba(ORANGE)
        bulb_fill = _rgba(AMBER)

    # --- halos (derrière) ---------------------------------------------------
    glow = None
    if pose not in ("stealth",):
        spots = []
        if pose == "flash":
            spots.append((32, 32, 31, AMBER, 120))
            spots.append((32, 32, 24, CYAN, 90))
            spots.append((32, 42 + bob, 13, PALE, 200))
            spots.append((32, 6 + bob, 8, AMBER, 150))
        elif pose == "hurt":
            spots.append((32, 32, 24, HURT_LINE, 105))
            spots.append((32, 6 + bob, 6, HURT_LINE, 120))
        else:
            spots.append((32, 33, 23, CYAN, 46))
            spots.append((32, 42 + bob, 9.5, AMBER, 130))
            spots.append((32, 6 + bob, 5.5, AMBER, 100))
            if direction == "left":
                spots.append((23.5, 42 + bob, 8.5, AMBER, 110))
        glow = radial_glow(W, k, spots)

    # --- calque principal ---------------------------------------------------
    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(base), k)

    # ombre au sol
    p.ellipse(32, 54.5, 16.5, 3.6, fill=SHADOW)

    # pieds : à la marche, un pied se lève et, de profil, avance / recule (vrai balancement)
    dy_l = dy_r = dx_l = dx_r = 0.0
    sway = 0.0
    if pose == "walk1":
        dy_l, dy_r = -2.0, 0.8
        sway = 1.0
        if direction == "left":
            dx_l, dx_r = -1.8, 1.4
    elif pose == "walk2":
        dy_l, dy_r = 0.8, -2.0
        sway = -1.0
        if direction == "left":
            dx_l, dx_r = 1.4, -1.8
    foot_fill = _rgba(IVORY_SHADE) if pose not in ("stealth", "hurt") else _rgba(body_line)
    p.rrect(19 + dx_l, 45.5 + dy_l, 30.5 + dx_l, 52.5 + dy_l, 2.6, fill=foot_fill)
    p.rrect(33.5 + dx_r, 45.5 + dy_r, 45 + dx_r, 52.5 + dy_r, 2.6, fill=foot_fill)

    # oreillettes
    if direction == "left":
        p.rrect(50, 23 + bob, 56, 37 + bob, 2.6, fill=ear_fill)
    else:
        p.rrect(8, 23 + bob, 14.5, 37 + bob, 2.6, fill=ear_fill)
        p.rrect(49.5, 23 + bob, 56, 37 + bob, 2.6, fill=ear_fill)

    # antenne (léger balancement à la marche)
    if direction == "left":
        ax_t, ay_t = 29 + 0.2 * sway, 13.5 + bob
        ax_b, ay_b = 27 + 0.9 * sway, 7.6 + bob
    else:
        ax_t, ay_t = 32 + 0.2 * sway, 13.5 + bob
        ax_b, ay_b = 32 + 0.6 * sway, 7.6 + bob
    p.line(ax_t, ay_t, ax_b, ay_b, fill=body_line, width=1.7)
    bulb_r = 3.1 if pose == "flash" else 2.6
    p.circle(ax_b, ay_b - 0.4, bulb_r, fill=bulb_fill)

    # corps
    if direction == "left":
        bx1, bx2 = 15.0, 51.0
    else:
        bx1, bx2 = 14.0, 50.0
    p.rrect(bx1, 13 + bob, bx2, 47 + bob, 9.5, fill=body_fill, outline=body_line, width=1.7)

    # reflet supérieur
    if pose not in ("stealth", "hurt"):
        p.rrect(bx1 + 7, 16.5 + bob, bx1 + 20, 19.3 + bob, 1.4, fill=(255, 255, 255, 150))

    if direction == "down":
        # visière + yeux
        p.rrect(20, 21 + bob, 44, 37 + bob, 6.2, fill=_rgba(NAVY), outline=body_line, width=1.1)
        if pose == "hurt":
            for ex in (27.5, 36.5):
                p.line(ex - 2.6, 29 + bob - 2.6, ex + 2.6, 29 + bob + 2.6, fill=_rgba(HURT_LINE), width=1.7)
                p.line(ex - 2.6, 29 + bob + 2.6, ex + 2.6, 29 + bob - 2.6, fill=_rgba(HURT_LINE), width=1.7)
        elif pose == "stealth":
            p.circle(27.5, 29 + bob, 1.7, fill=eye_fill)
            p.circle(36.5, 29 + bob, 1.7, fill=eye_fill)
        else:
            er = 4.0 if pose == "flash" else 3.3
            for ex in (27.5, 36.5):
                p.circle(ex, 29 + bob, er, fill=_rgba(eye_fill))
                p.circle(ex + 1.1, 28 + bob - 1.1, 1.0, fill=(255, 255, 255, 235))
        # lanterne de poitrine
        lr = 6.0 if pose == "flash" else 4.4
        p.circle(32, 42 + bob, lr, fill=_rgba(lantern_fill))
        if pose != "stealth":
            p.circle(32, 42 + bob, lr * 0.48, fill=_rgba(PALE))

    elif direction == "up":
        # panneau dorsal
        p.rrect(22, 21 + bob, 42, 39 + bob, 5.2, fill=_rgba(DARK_TEAL), outline=body_line, width=1.1)
        for vy in (26.5, 30.5, 34.5):
            p.line(25.5, vy + bob, 38.5, vy + bob, fill=_rgba((30, 91, 122)), width=1.2)
        strip = _rgba(CYAN if pose not in ("stealth", "hurt") else body_line)
        p.rrect(29, 36.6 + bob, 35, 39.2 + bob, 1.1, fill=strip)

    else:  # left
        # visière tournée vers la gauche
        p.rrect(15, 21 + bob, 32.5, 37 + bob, 5.6, fill=_rgba(NAVY), outline=body_line, width=1.1)
        if pose == "hurt":
            for ex in (20.5, 27.0):
                p.line(ex - 2.3, 29 + bob - 2.3, ex + 2.3, 29 + bob + 2.3, fill=_rgba(HURT_LINE), width=1.6)
                p.line(ex - 2.3, 29 + bob + 2.3, ex + 2.3, 29 + bob - 2.3, fill=_rgba(HURT_LINE), width=1.6)
        elif pose == "stealth":
            p.circle(20.5, 29 + bob, 1.6, fill=eye_fill)
            p.circle(27.0, 29 + bob, 1.6, fill=eye_fill)
        else:
            er = 3.6 if pose == "flash" else 3.0
            for ex in (20.5, 27.0):
                p.circle(ex, 29 + bob, er, fill=_rgba(eye_fill))
                p.circle(ex + 0.9, 28 + bob - 0.9, 0.9, fill=(255, 255, 255, 235))
        # lanterne (côté avant)
        lr = 5.6 if pose == "flash" else 4.1
        p.circle(23.5, 42 + bob, lr, fill=_rgba(lantern_fill))
        if pose != "stealth":
            p.circle(23.5, 42 + bob, lr * 0.48, fill=_rgba(PALE))

    # --- effets au-dessus du corps ------------------------------------------
    fx = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    fp = Pen(ImageDraw.Draw(fx), k)

    if pose == "flash":
        # ondes lumineuses autour de Bobo
        fp.circle(32, 32, 21.5, outline=_rgba(AMBER, 150), width=1.4)
        fp.circle(32, 32, 27.0, outline=_rgba(AMBER, 95), width=1.1)
        fp.circle(32, 32, 31.5, outline=_rgba(CYAN, 70), width=1.0)
    elif pose == "hurt":
        # petits éclats
        for a, b in (((11, 20), (8, 16)), ((53, 20), (56, 16)), ((52, 40), (56, 42))):
            fp.line(a[0], a[1], b[0], b[1], fill=_rgba(HURT_LINE, 220), width=1.5)
    elif pose == "stealth":
        # petit indicateur « lumière éteinte »
        fp.circle(50, 9, 5.0, outline=_rgba(STEALTH_EYE, 150), width=1.0)
        fp.line(46.5, 12.5, 53.5, 5.5, fill=_rgba(STEALTH_EYE, 190), width=1.2)

    img = base
    if glow is not None:
        img = Image.alpha_composite(glow, img)
    img = Image.alpha_composite(img, fx)

    return img.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------------------
#  DÉCOR — tuiles de sol et blocs de mur (64 × 64 unités)
# ---------------------------------------------------------------------------
FLOOR_BASE = (12, 21, 48)
WALL_BASE = (22, 32, 63)

FLOOR_VARIANTS = (
    ("floor_0", "Dalle simple"),
    ("floor_1", "Dalle grille"),
    ("floor_2", "Dalle trappe"),
    ("floor_3", "Dalle fissurée"),
    ("floor_4", "Dalle poussière"),
)
WALL_VARIANTS = (
    ("wall_0", "Mur simple"),
    ("wall_1", "Mur aéré"),
    ("wall_2", "Mur + bande néon"),
    ("wall_3", "Mur fissuré"),
)


def render_floor(variant=0, size=64):
    """Tuile de sol 64 × 64 (5 variantes)."""
    W = int(round(size * SS))
    k = W / 64.0
    img = Image.new("RGBA", (W, W), _rgba(FLOOR_BASE))
    d = ImageDraw.Draw(img)
    p = Pen(d, k)

    teinte = {0: 0, 1: 1, 2: -1, 3: 1, 4: 2}.get(variant, 0)
    d.rectangle([0, 0, W, W], fill=_rgba((12 + teinte, 21 + teinte, 48 + 2 * teinte)))
    d.rectangle([0, 0, W - 1, W - 1], outline=_rgba((7, 12, 28)))

    # panneau intérieur
    p.rrect(2.2, 2.2, 61.8, 61.8, 5.5, fill=_rgba((14, 24, 54)),
            outline=_rgba((20, 34, 72)), width=1.0)
    # rivets aux coins
    for cx, cy in ((7, 7), (57, 7), (7, 57), (57, 57)):
        p.circle(cx, cy, 1.0, fill=_rgba((30, 52, 98)))
    # reflet supérieur
    p.line(7, 4.4, 38, 4.4, fill=_rgba((24, 40, 84)), width=1.0)

    if variant == 1:      # grille d'aération
        for i in range(4):
            p.line(37, 21 + i * 4.2, 54, 21 + i * 4.2, fill=_rgba((22, 40, 82)), width=1.4)
    elif variant == 2:    # trappe circulaire
        p.circle(46, 45, 7.2, outline=_rgba((28, 50, 98)), width=1.4)
        p.circle(46, 45, 2.2, fill=_rgba((30, 58, 112)))
    elif variant == 3:    # fissure
        p.line(10, 51, 18, 42, fill=_rgba((8, 14, 32)), width=1.3)
        p.line(18, 42, 24, 45, fill=_rgba((8, 14, 32)), width=1.3)
        p.line(24, 45, 31, 37, fill=_rgba((8, 14, 32)), width=1.1)
    elif variant == 4:    # poussières lumineuses
        rnd = random.Random(404)
        for _ in range(5):
            x, y = rnd.uniform(12, 52), rnd.uniform(12, 52)
            p.circle(x, y, 0.75, fill=_rgba((48, 86, 142)))

    return img.resize((size, size), Image.LANCZOS)


def render_wall(variant=0, size=64):
    """Bloc de mur 64 × 64 (4 variantes)."""
    W = int(round(size * SS))
    k = W / 64.0
    img = Image.new("RGBA", (W, W), _rgba((9, 15, 34)))
    d = ImageDraw.Draw(img)
    p = Pen(d, k)

    d.rectangle([0, 0, W, W], fill=_rgba((8, 13, 30)))

    # bloc principal
    p.rrect(2.5, 2.5, 61.5, 61.5, 7.5, fill=_rgba(WALL_BASE), outline=_rgba((5, 9, 22)), width=1.6)
    # biseau clair (haut + gauche)
    p.line(8, 6.2, 46, 6.2, fill=_rgba((46, 66, 112)), width=1.7)
    p.line(6.2, 8, 6.2, 40, fill=_rgba((40, 57, 100)), width=1.4)
    # ombre (bas + droite)
    p.line(18, 57.8, 56, 57.8, fill=_rgba((10, 17, 38)), width=1.7)
    p.line(57.8, 20, 57.8, 56, fill=_rgba((10, 17, 38)), width=1.4)
    # panneau central
    p.rrect(13, 13, 51, 51, 5, fill=_rgba((26, 38, 74)), outline=_rgba((37, 58, 106)), width=1.0)
    # rivets
    for cx, cy in ((9.5, 9.5), (54.5, 9.5), (9.5, 54.5), (54.5, 54.5)):
        p.circle(cx, cy, 1.3, fill=_rgba((52, 75, 126)))

    if variant == 1:      # aération
        for i in range(3):
            p.line(21, 24 + i * 8, 43, 24 + i * 8, fill=_rgba((15, 25, 52)), width=2.0)
    elif variant == 2:    # bande néon cyan discrète
        p.line(20, 32, 44, 32, fill=_rgba((0, 183, 214)), width=2.6)
        p.line(20, 32, 44, 32, fill=_rgba((130, 242, 255)), width=0.9)
    elif variant == 3:    # fissure
        p.line(21, 17, 30, 28, fill=_rgba((10, 17, 38)), width=1.4)
        p.line(30, 28, 27, 37, fill=_rgba((10, 17, 38)), width=1.2)
        p.line(30, 28, 41, 31, fill=_rgba((10, 17, 38)), width=1.1)

    return img.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------------------
#  TUILES PAR ENVIRONNEMENT (habillage des labyrinthes : Forêt / Désert / Volcan)
#  Mêmes formes de tuiles que le décor de base (dalles + blocs à panneau et rivets),
#  seuls les motifs, les couleurs et quelques détails changent selon le monde.
# ---------------------------------------------------------------------------
THEMES_TUILES = {
    "foret": dict(
        sol=dict(bord=(6, 14, 18),
                 teintes=[(14, 36, 36), (15, 38, 37), (13, 34, 34), (15, 38, 37), (16, 40, 38)],
                 panneau=(16, 40, 38), panneau_bord=(26, 62, 56), reflet=(28, 70, 60),
                 rivet=(42, 96, 82), motif=(70, 150, 110), motif2=(140, 214, 160), sombre=(8, 18, 18)),
        mur=dict(bord=(5, 12, 16), bloc=(20, 36, 46), biseau=(48, 84, 86), ombre=(10, 20, 26),
                 panneau=(26, 46, 54), panneau_bord=(42, 74, 74), rivet=(64, 110, 98),
                 motif=(44, 110, 84), bande=(80, 200, 150), bande_clair=(190, 255, 220), sombre=(10, 20, 22)),
    ),
    "desert": dict(
        sol=dict(bord=(14, 8, 16),
                 teintes=[(40, 20, 38), (42, 21, 39), (38, 19, 37), (42, 21, 39), (44, 22, 40)],
                 panneau=(44, 23, 40), panneau_bord=(78, 38, 62), reflet=(66, 32, 54),
                 rivet=(110, 56, 84), motif=(150, 80, 104), motif2=(230, 150, 170), sombre=(24, 10, 22)),
        mur=dict(bord=(14, 7, 12), bloc=(56, 26, 40), biseau=(120, 60, 80), ombre=(28, 12, 20),
                 panneau=(66, 30, 44), panneau_bord=(110, 52, 70), rivet=(150, 80, 96),
                 motif=(106, 48, 64), bande=(255, 110, 170), bande_clair=(255, 210, 230), sombre=(26, 10, 16)),
    ),
    "volcan": dict(
        sol=dict(bord=(10, 5, 7),
                 teintes=[(30, 14, 18), (32, 15, 19), (28, 13, 17), (32, 15, 19), (34, 16, 20)],
                 panneau=(34, 16, 20), panneau_bord=(66, 30, 28), reflet=(52, 24, 24),
                 rivet=(110, 52, 36), motif=(255, 130, 50), motif2=(255, 208, 132), sombre=(14, 6, 8)),
        mur=dict(bord=(10, 5, 7), bloc=(38, 18, 22), biseau=(96, 46, 40), ombre=(18, 8, 10),
                 panneau=(46, 22, 26), panneau_bord=(86, 40, 36), rivet=(130, 62, 42),
                 motif=(150, 60, 36), bande=(255, 140, 60), bande_clair=(255, 220, 150), sombre=(14, 6, 8)),
    ),
}


def _poly_tuile(d, k, pts, col, largeur):
    d.line([(x * k, y * k) for x, y in pts], fill=_rgba(col), width=max(1, int(round(largeur * k))), joint="curve")


def render_floor_theme(theme="foret", variant=0, size=64):
    """Dalle de sol par environnement (5 variantes) : mêmes dalles que render_floor, motifs et couleurs du thème."""
    t = THEMES_TUILES[theme]["sol"]
    W = int(round(size * SS))
    k = W / 64.0
    img = Image.new("RGBA", (W, W), _rgba(t["teintes"][variant % 5]))
    d = ImageDraw.Draw(img)
    p = Pen(d, k)
    d.rectangle([0, 0, W, W], fill=_rgba(t["teintes"][variant % 5]))
    d.rectangle([0, 0, W - 1, W - 1], outline=_rgba(t["bord"]))
    p.rrect(2.2, 2.2, 61.8, 61.8, 5.5, fill=_rgba(t["panneau"]), outline=_rgba(t["panneau_bord"]), width=1.0)
    for cx, cy in ((7, 7), (57, 7), (7, 57), (57, 57)):
        p.circle(cx, cy, 1.0, fill=_rgba(t["rivet"]))
    p.line(7, 4.4, 38, 4.4, fill=_rgba(t["reflet"]), width=1.0)

    if theme == "foret":
        if variant == 1:      # touffes de fougère
            for (x0, y0, x1, y1) in ((31, 34, 26, 22), (32, 34, 32, 19), (33, 34, 39, 22), (30, 34, 22, 30), (34, 34, 42, 30)):
                p.line(x0, y0, x1, y1, fill=_rgba(t["motif"]), width=1.5)
        elif variant == 2:    # nœud / anneau de bois
            p.circle(46, 45, 7.4, outline=_rgba(t["motif"]), width=1.5)
            p.circle(46, 45, 4.0, outline=_rgba(t["motif2"]), width=1.0)
            p.circle(46, 45, 1.3, fill=_rgba(t["motif2"]))
        elif variant == 3:    # racines / fissure moussue
            _poly_tuile(d, k, [(10, 51), (18, 42), (24, 45), (31, 37)], t["sombre"], 1.4)
            p.circle(25, 43, 1.1, fill=_rgba(t["motif"]))
            p.circle(16, 46, 0.9, fill=_rgba(t["motif"]))
        elif variant == 4:    # mousse lumineuse
            rnd = random.Random(404)
            for i in range(6):
                x, y = rnd.uniform(13, 51), rnd.uniform(13, 51)
                p.circle(x, y, 0.9 + 0.25 * (i % 2), fill=_rgba(t["motif"] if i % 2 else t["motif2"]))
    elif theme == "desert":
        if variant == 1:      # ondulations de sable
            for i in range(3):
                y0 = 21 + i * 7
                pts = [(14 + j * 4, y0 + math.sin(j * 1.1 + i * 0.8) * 2.2) for j in range(10)]
                _poly_tuile(d, k, pts, t["motif"] if i != 1 else t["motif2"], 1.3)
        elif variant == 2:    # cuvette / soleil séché
            p.circle(46, 45, 7.4, outline=_rgba(t["motif"]), width=1.5)
            p.circle(46, 45, 3.6, outline=_rgba(t["motif2"]), width=1.0)
            p.circle(46, 45, 1.1, fill=_rgba(t["motif2"]))
        elif variant == 3:    # crête de dune (ligne courbe + ombre)
            _poly_tuile(d, k, [(10, 52), (20, 44), (28, 46), (36, 38), (42, 40)], t["motif"], 1.6)
            _poly_tuile(d, k, [(12, 55), (22, 48), (30, 50), (38, 43)], t["sombre"], 1.2)
        elif variant == 4:    # grains de sable / éclats clairs
            rnd = random.Random(505)
            for i in range(7):
                x, y = rnd.uniform(12, 52), rnd.uniform(12, 52)
                p.circle(x, y, 0.7 + 0.3 * (i % 2), fill=_rgba(t["motif2"] if i % 2 else t["motif"]))
    elif theme == "volcan":
        if variant == 1:      # fissure de lave
            _poly_tuile(d, k, [(28, 18), (37, 29), (32, 37), (44, 48)], t["motif"], 2.4)
            _poly_tuile(d, k, [(28, 18), (37, 29), (32, 37), (44, 48)], t["motif2"], 0.9)
        elif variant == 2:    # cheminée de lave
            p.circle(46, 45, 7.4, outline=_rgba(t["motif"]), width=1.8)
            p.circle(46, 45, 3.2, fill=_rgba(t["motif"]))
            p.circle(46, 45, 1.2, fill=_rgba(t["motif2"]))
        elif variant == 3:    # fissure sombre + braise
            _poly_tuile(d, k, [(10, 51), (18, 42), (24, 45), (31, 37)], t["sombre"], 1.4)
            p.circle(24, 45, 1.0, fill=_rgba(t["motif"]))
        elif variant == 4:    # braises
            rnd = random.Random(606)
            for i in range(6):
                x, y = rnd.uniform(13, 51), rnd.uniform(13, 51)
                p.circle(x, y, 0.9 + 0.25 * (i % 2), fill=_rgba(t["motif2"] if i % 2 else t["motif"]))

    return img.resize((size, size), Image.LANCZOS)


def render_wall_theme(theme="foret", variant=0, size=64):
    """Bloc de mur par environnement (4 variantes) : même bloc que render_wall, motifs et couleurs du thème."""
    t = THEMES_TUILES[theme]["mur"]
    W = int(round(size * SS))
    k = W / 64.0
    img = Image.new("RGBA", (W, W), _rgba(t["ombre"]))
    d = ImageDraw.Draw(img)
    p = Pen(d, k)
    d.rectangle([0, 0, W, W], fill=_rgba(t["ombre"]))
    p.rrect(2.5, 2.5, 61.5, 61.5, 7.5, fill=_rgba(t["bloc"]), outline=_rgba(t["bord"]), width=1.6)
    # biseau clair (haut + gauche), ombre (bas + droite)
    p.line(8, 6.2, 46, 6.2, fill=_rgba(t["biseau"]), width=1.7)
    p.line(6.2, 8, 6.2, 40, fill=_rgba(tuple(int(c * 0.85) for c in t["biseau"])), width=1.4)
    p.line(18, 57.8, 56, 57.8, fill=_rgba(t["ombre"]), width=1.7)
    p.line(57.8, 20, 57.8, 56, fill=_rgba(t["ombre"]), width=1.4)
    p.rrect(13, 13, 51, 51, 5, fill=_rgba(t["panneau"]), outline=_rgba(t["panneau_bord"]), width=1.0)
    for cx, cy in ((9.5, 9.5), (54.5, 9.5), (9.5, 54.5), (54.5, 54.5)):
        p.circle(cx, cy, 1.3, fill=_rgba(t["rivet"]))

    if variant == 1:
        if theme == "foret":      # mousse / lianes
            for i in range(3):
                pts = [(20, 22 + i * 7), (30, 20 + i * 7 + (2 if i % 2 else -1)), (44, 22 + i * 7)]
                _poly_tuile(d, k, pts, t["motif"], 1.8)
            p.circle(23, 26, 1.2, fill=_rgba(t["bande"]))
            p.circle(40, 38, 1.0, fill=_rgba(t["bande_clair"]))
        elif theme == "desert":   # strates de grès
            for i in range(3):
                p.line(20, 23 + i * 8, 44, 23 + i * 8, fill=_rgba(t["motif"] if i % 2 == 0 else t["panneau_bord"]), width=2.0)
        elif theme == "volcan":   # fissure de lave incandescente
            _poly_tuile(d, k, [(21, 20), (30, 27), (26, 34), (40, 42)], t["motif"], 2.6)
            _poly_tuile(d, k, [(21, 20), (30, 27), (26, 34), (40, 42)], t["bande"], 1.0)
    elif variant == 2:            # bande lumineuse discrète aux couleurs du thème
        p.line(20, 32, 44, 32, fill=_rgba(t["bande"]), width=2.6)
        p.line(20, 32, 44, 32, fill=_rgba(t["bande_clair"]), width=0.9)
    elif variant == 3:            # fissure sombre
        _poly_tuile(d, k, [(21, 17), (30, 28), (27, 37)], t["sombre"], 1.5)
        _poly_tuile(d, k, [(30, 28), (41, 31)], t["sombre"], 1.2)
        if theme == "foret":
            p.circle(28, 36, 1.0, fill=_rgba(t["motif"]))
        elif theme == "volcan":
            p.circle(32, 33, 1.0, fill=_rgba(t["motif"]))

    return img.resize((size, size), Image.LANCZOS)


def mini_maze(cols=13, rows=7, seed=5):
    """Petit labyrinthe parfait (creusement) pour les aperçus. Retourne l'ensemble des cellules ouvertes."""
    rng = random.Random(seed)
    ouvert = {(1, 1)}
    pile = [(1, 1)]
    while pile:
        r, c = pile[-1]
        voisins = []
        for dr, dc in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            nr, nc = r + dr, c + dc
            if 1 <= nr < rows - 1 and 1 <= nc < cols - 1 and (nr, nc) not in ouvert:
                voisins.append((nr, nc, dr, dc))
        if voisins:
            nr, nc, dr, dc = rng.choice(voisins)
            ouvert.add((r + dr // 2, c + dc // 2))
            ouvert.add((nr, nc))
            pile.append((nr, nc))
        else:
            pile.pop()
    return ouvert


def render_corridor_preview(width=780, height=420, cell=60, seed=5, rays=215):
    """Aperçu « en jeu » : mini-labyrinthe éclairé par la lanterne de Bobo (noir total autour).

    Simule l'éclairage Godot (CanvasModulate nuit + PointLight2D ambre) pour la planche de design.
    """
    from PIL import ImageChops, ImageEnhance, ImageOps

    cols, rows = width // cell, height // cell
    ouvert = mini_maze(cols, rows, seed)
    scene = Image.new("RGBA", (width, height), (5, 8, 20, 255))

    for r in range(rows):
        for c in range(cols):
            x, y = c * cell, r * cell
            if (r, c) in ouvert:
                v = (r * 7 + c * 3) % 5
                if v == 2 and (r + c) % 3:
                    v = 0
                tuile = render_floor(v, cell)
            else:
                v = (r * 5 + c * 2) % 7
                if v == 2:
                    variant = 2
                elif v == 1:
                    variant = 1
                elif v == 4:
                    variant = 3
                else:
                    variant = 0
                tuile = render_wall(variant, cell)
            scene.alpha_composite(tuile, (x, y))

    # Bobo au centre (cellule ouverte la plus proche du centre)
    cible = (rows // 2, cols // 2)
    cellules = sorted(ouvert, key=lambda rc: (rc[0] - cible[0]) ** 2 + (rc[1] - cible[1]) ** 2)
    br, bc = cellules[0]
    bx, by = bc * cell + cell // 2, br * cell + cell // 2
    sprite = render_bobo("down", "idle", 58)
    scene.alpha_composite(sprite, (bx - 29, by - 29))

    scene_rgb = scene.convert("RGB")

    # --- simulation de l'éclairage ---------------------------------------
    def masque_radial(rayon, puissance=1.6):
        grad = ImageOps.invert(Image.radial_gradient("L")).resize((rayon * 2, rayon * 2), Image.BILINEAR)
        grad = grad.point(lambda v: int(255 * ((v / 255.0) ** puissance)))
        m = Image.new("L", (width, height), 0)
        m.paste(grad, (bx - rayon, by - rayon))
        return m

    clair = masque_radial(rays, 1.3)

    # version éclairée : plus lumineuse + teinte chaude (simule l'énergie d'une PointLight2D)
    eclaire = ImageEnhance.Brightness(scene_rgb).enhance(2.9)
    eclaire = ImageChops.multiply(eclaire, Image.new("RGB", (width, height), (255, 238, 210)))

    # ambiance quasi nulle hors lanterne (« noir total »)
    ambiance = ImageChops.multiply(scene_rgb, Image.new("RGB", (width, height), (16, 21, 40)))
    final = Image.composite(eclaire, ambiance, clair)

    # halo ambre ajouté par-dessus (screen)
    halo_m = masque_radial(int(rays * 0.8), 2.2).point(lambda v: int(v * 0.24))
    halo = ImageChops.multiply(Image.new("RGB", (width, height), (255, 184, 90)),
                               Image.merge("RGB", (halo_m, halo_m, halo_m)))
    final = ImageChops.screen(final, halo)

    # légère vignette sur les bords
    vignette = ImageOps.invert(Image.radial_gradient("L")).resize((width, height), Image.BILINEAR)
    vignette = vignette.point(lambda v: 150 + int(v * 105 / 255.0))
    final = ImageChops.multiply(final, Image.merge("RGB", (vignette, vignette, vignette)))
    return final


# ---------------------------------------------------------------------------
#  ENNEMIS D'OMBRE — versions corrompues du style de Bobo
#  (même langage visuel : corps arrondi, visière, oreillettes, antenne)
# ---------------------------------------------------------------------------
SHADOW_BODY = (34, 21, 64)
SHADOW_INNER = (48, 28, 86)
SHADOW_INNER2 = (72, 44, 116)
SHADOW_HI = (58, 36, 98)
MAGENTA = (255, 60, 172)
MAGENTA_DARK = (196, 40, 136)
PINK_LIGHT = (255, 209, 236)
VISOR_DARK = (14, 8, 28)
CORE_GOLD = (255, 209, 102)
CORE_PALE = (255, 243, 207)
BRAISE = (255, 92, 122)

ENEMY_KINDS = ("patrouilleur", "chasseur", "gardien")


def _enemy_feet(p, dy_l, dy_r, fill):
    p.rrect(19, 45.5 + dy_l, 30.5, 52.5 + dy_l, 2.6, fill=fill)
    p.rrect(33.5, 45.5 + dy_r, 45, 52.5 + dy_r, 2.6, fill=fill)


def render_enemy(kind="patrouilleur", frame=0, size=128):
    """Ennemi d'ombre dans le même style que Bobo (robot corrompu).

    kind  : patrouilleur, chasseur, gardien
    frame : 0 ou 1 (cycle de marche / pulsation)
    """
    W = int(round(size * SS))
    k = W / 64.0

    corps = _rgba(SHADOW_BODY)
    interieur = _rgba(SHADOW_INNER)
    contour = _rgba(MAGENTA)
    oreille = _rgba(MAGENTA_DARK)
    visiere = _rgba(VISOR_DARK)
    oeil = _rgba(PINK_LIGHT)
    pied = _rgba((62, 40, 100))

    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(base), k)
    halos = []

    if frame == 1:
        bob, dy_l, dy_r = -1.3, 0.8, -1.8
    else:
        bob, dy_l, dy_r = 0.0, -1.8, 0.8

    # =====================================================================
    #  PATROUILLEUR — Bobo corrompu : mêmes proportions, lanterne magenta
    # =====================================================================
    if kind == "patrouilleur":
        _enemy_feet(p, dy_l, dy_r, pied)
        # oreillettes
        p.rrect(8, 23 + bob, 14.5, 37 + bob, 2.6, fill=oreille)
        p.rrect(49.5, 23 + bob, 56, 37 + bob, 2.6, fill=oreille)
        # antenne
        p.line(32, 13.5 + bob, 32, 7.6 + bob, fill=contour, width=1.7)
        p.circle(32, 7.2 + bob, 2.6, fill=_rgba(PINK_LIGHT))
        # corps
        p.rrect(14, 13 + bob, 50, 47 + bob, 9.5, fill=corps, outline=contour, width=1.7)
        p.rrect(21, 16.2 + bob, 34, 18.9 + bob, 1.3, fill=_rgba(SHADOW_HI, 170))
        # visière
        p.rrect(20, 21 + bob, 44, 37 + bob, 6.2, fill=visiere, outline=contour, width=1.1)
        # yeux inclinés (air sournois)
        p.poly([(23.2, 28.3 + bob), (29.0, 30.0 + bob), (28.6, 33.7 + bob), (23.8, 32.1 + bob)], fill=oeil)
        p.poly([(40.8, 28.3 + bob), (35.0, 30.0 + bob), (35.4, 33.7 + bob), (40.2, 32.1 + bob)], fill=oeil)
        # petite bouche dentelée
        p.polyline([(28.0, 39.4 + bob), (30.1, 38.2 + bob), (32, 39.0 + bob),
                    (33.9, 38.2 + bob), (36.0, 39.4 + bob)], fill=_rgba(MAGENTA, 230), width=1.2)
        # lanterne corrompue (magenta)
        p.circle(32, 42.5 + bob, 4.4, fill=_rgba(MAGENTA))
        p.circle(32, 42.5 + bob, 2.0, fill=_rgba(PINK_LIGHT))

        halos += [(32, 32 + bob, 24, MAGENTA, 52),
                  (32, 42.5 + bob, 9.5, MAGENTA, 125),
                  (26, 31.5 + bob, 6, MAGENTA, 105),
                  (38, 31.5 + bob, 6, MAGENTA, 105),
                  (32, 7.2 + bob, 5, MAGENTA, 85)]

    # =====================================================================
    #  CHASSEUR — Bobo corrompu et affûté : ailettes, visière à crocs, braise
    # =====================================================================
    elif kind == "chasseur":
        # traînées de vitesse
        p.line(4, 34 + bob, 12, 33.5 + bob, fill=_rgba(MAGENTA, 165), width=1.4)
        p.line(52, 33.5 + bob, 60, 34 + bob, fill=_rgba(MAGENTA, 165), width=1.4)
        p.line(6, 43 + bob, 13, 41.5 + bob, fill=_rgba(MAGENTA, 100), width=1.2)
        p.line(51, 41.5 + bob, 58, 43 + bob, fill=_rgba(MAGENTA, 100), width=1.2)
        _enemy_feet(p, dy_l, dy_r, pied)
        # ailettes latérales pointues (remplacent les oreillettes)
        p.poly([(14.5, 24 + bob), (6.5, 12.5 + bob), (9.5, 28 + bob), (14.5, 33 + bob)],
               fill=oreille, outline=contour, width=1.5)
        p.poly([(49.5, 24 + bob), (57.5, 12.5 + bob), (54.5, 28 + bob), (49.5, 33 + bob)],
               fill=oreille, outline=contour, width=1.5)
        # antenne inclinée
        p.line(32, 13.5 + bob, 35.5, 6.5 + bob, fill=contour, width=1.7)
        p.circle(36.2, 5.6 + bob, 2.4, fill=_rgba(PINK_LIGHT))
        # corps
        p.rrect(15, 13 + bob, 49, 47 + bob, 9.5, fill=corps, outline=contour, width=1.7)
        p.rrect(22, 16.2 + bob, 35, 18.9 + bob, 1.3, fill=_rgba(SHADOW_HI, 170))
        # visière plus grande
        p.rrect(19.5, 20.5 + bob, 44.5, 38 + bob, 6.4, fill=visiere, outline=contour, width=1.1)
        # yeux en amande très inclinés
        p.poly([(22.6, 26.6 + bob), (29.6, 29.4 + bob), (28.9, 32.0 + bob), (22.3, 29.3 + bob)], fill=oeil)
        p.poly([(41.4, 26.6 + bob), (34.4, 29.4 + bob), (35.1, 32.0 + bob), (41.7, 29.3 + bob)], fill=oeil)
        # rangée de crocs
        for cx in (25.6, 28.9, 32.0, 35.1, 38.4):
            p.poly([(cx - 1.5, 33.5 + bob), (cx + 1.5, 33.5 + bob), (cx, 36.6 + bob)], fill=oeil)
        # braise sur le torse (lanterne rougeoyante)
        p.circle(32, 42.5 + bob, 4.6, fill=_rgba(BRAISE))
        p.circle(32, 42.5 + bob, 2.0, fill=_rgba(CORE_PALE))

        halos += [(32, 33 + bob, 26, MAGENTA, 62),
                  (32, 42.5 + bob, 10, BRAISE, 140),
                  (25.6, 29.4 + bob, 6, MAGENTA, 120),
                  (38.4, 29.4 + bob, 6, MAGENTA, 120),
                  (36.2, 5.6 + bob, 5, MAGENTA, 90),
                  (32, 35.6 + bob, 8, MAGENTA, 55)]

    # =====================================================================
    #  GARDIEN — Bobo massif : épaulettes, cornes courtes, cœur doré corrompu
    # =====================================================================
    else:
        pulse = 1.0 if frame == 1 else 0.0
        # cornes courtes et épaisses
        p.poly([(17, 16 + bob), (13.5, 5.5 + bob), (23, 12.5 + bob)], fill=corps, outline=contour, width=1.6)
        p.poly([(47, 16 + bob), (50.5, 5.5 + bob), (41, 12.5 + bob)], fill=corps, outline=contour, width=1.6)
        # petits pieds massifs
        p.rrect(17, 47 + dy_l, 30.5, 54.5 + dy_l, 2.8, fill=pied)
        p.rrect(33.5, 47 + dy_r, 47, 54.5 + dy_r, 2.8, fill=pied)
        # épaulettes (oreillettes massives)
        p.rrect(3.5, 22 + bob, 13, 40 + bob, 4.2, fill=oreille, outline=contour, width=1.6)
        p.rrect(51, 22 + bob, 60.5, 40 + bob, 4.2, fill=oreille, outline=contour, width=1.6)
        # antenne à bulle dorée
        p.line(32, 12 + bob, 32, 6.2 + bob, fill=contour, width=2.0)
        p.circle(32, 5.6 + bob, 3.0, fill=_rgba(CORE_GOLD))
        # corps massif
        p.rrect(11, 11 + bob, 53, 49 + bob, 11, fill=corps, outline=contour, width=2.0)
        p.rrect(15.5, 15 + bob, 48.5, 45 + bob, 8, fill=interieur, outline=_rgba((92, 58, 138)), width=1.0)
        p.rrect(21, 16.8 + bob, 34, 19.2 + bob, 1.2, fill=_rgba(SHADOW_HI, 200))
        # visière en fente
        p.rrect(19, 21 + bob, 45, 32.5 + bob, 5.4, fill=visiere, outline=contour, width=1.1)
        p.rrect(23.2, 24.2 + bob, 30.2, 28.4 + bob, 1.9, fill=oeil)
        p.rrect(33.8, 24.2 + bob, 40.8, 28.4 + bob, 1.9, fill=oeil)
        # cœur de lumière corrompu (doré + fissures magenta)
        p.circle(32, 39 + bob, 8.4, outline=_rgba((255, 209, 102), 170), width=1.3)
        p.circle(32, 39 + bob, 6.4 + 0.5 * pulse, fill=_rgba(CORE_GOLD))
        p.circle(32, 39 + bob, 3.0 + 0.3 * pulse, fill=_rgba(CORE_PALE))
        p.polyline([(28.0, 36.6 + bob), (32, 39.0 + bob), (30.4, 42.4 + bob)], fill=_rgba(MAGENTA), width=1.2)
        p.polyline([(32, 39.0 + bob), (36.6, 41.0 + bob)], fill=_rgba(MAGENTA), width=1.2)

        halos += [(32, 34 + bob, 31, MAGENTA, 64),
                  (32, 39 + bob, 17 + 2 * pulse, CORE_GOLD, 150),
                  (25.5, 26.3 + bob, 6, MAGENTA, 105),
                  (38.5, 26.3 + bob, 6, MAGENTA, 105),
                  (32, 5.6 + bob, 5.5, CORE_GOLD, 95)]

    glow = radial_glow(W, k, halos)
    img = Image.alpha_composite(glow, base)
    return img.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------------------
#  OBJETS — cœur de lumière, portail, pièges à pointes, laser, bloc, porte, levier
# ---------------------------------------------------------------------------
GOLD = (255, 209, 102)
GOLD_PALE = (255, 243, 207)
PORTAL = (56, 245, 165)
PORTAL_PALE = (200, 255, 230)
DANGER = (255, 92, 122)
DANGER_PALE = (255, 214, 220)
RAIL = (255, 200, 87)
ACIER = (22, 32, 63)
ACIER_FONCE = (14, 22, 46)
ACIER_CLAIR = (76, 102, 160)
BLEU_BORD = (77, 124, 255)


def _heart_points(cx, cy, s, n=54):
    pts = []
    for i in range(n):
        t = 2.0 * math.pi * i / n
        x = 16.0 * (math.sin(t) ** 3)
        y = -(13.0 * math.cos(t) - 5.0 * math.cos(2 * t) - 2.0 * math.cos(3 * t) - math.cos(4 * t))
        pts.append((cx + x * s, cy + y * s))
    return pts


def render_core(frame=0, size=128):
    """Cœur de lumière (collectible) — 2 images de pulsation (A / B)."""
    W = int(round(size * SS))
    k = W / 64.0
    s = 0.95 if frame == 0 else 1.04
    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(base), k)

    exterieur = _heart_points(32, 30, s)
    interieur = _heart_points(32, 29.5, s * 0.56)
    p.poly(exterieur, fill=_rgba(GOLD))
    p.polyline(exterieur + [exterieur[0]], fill=_rgba(GOLD_PALE), width=1.8)
    p.poly(interieur, fill=_rgba(GOLD_PALE))
    p.circle(29.6, 27.6, 2.2, fill=(255, 255, 255, 235))

    if frame == 0:
        etoiles = [(11, 14, 2.6), (52, 18, 2.0), (49, 50, 2.2)]
    else:
        etoiles = [(9, 20, 3.2), (54, 28, 2.6), (46, 54, 3.0), (16, 47, 2.0)]
    for ex, ey, r in etoiles:
        p.line(ex - r, ey, ex + r, ey, fill=_rgba(GOLD_PALE, 230), width=1.0)
        p.line(ex, ey - r, ex, ey + r, fill=_rgba(GOLD_PALE, 230), width=1.0)

    if frame == 0:
        halos = [(32, 30, 24, GOLD, 115), (32, 30, 13, GOLD_PALE, 115)]
    else:
        halos = [(32, 30, 28, GOLD, 140), (32, 30, 15, GOLD_PALE, 135)]

    glow = radial_glow(W, k, halos)
    return Image.alpha_composite(glow, base).resize((size, size), Image.LANCZOS)


def render_exit(state="locked", frame=0, size=128):
    """Portail de sortie : 'locked' (verrouillé) ou 'open' (ouvert, frame = rotation)."""
    W = int(round(size * SS))
    k = W / 64.0
    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(base), k)
    cx, cy = 32, 33

    if state == "locked":
        p.circle(cx, cy, 21.5, fill=_rgba((11, 25, 48)), outline=_rgba((31, 76, 102)), width=1.8)
        p.circle(cx, cy, 16.5, outline=_rgba((26, 60, 82)), width=1.0)
        for i in range(8):
            a0 = i * 45 + 10
            p.arc(cx, cy, 19.2, a0, a0 + 25, fill=_rgba((58, 112, 138)), width=2.0)
        p.circle(cx, cy, 12.5, fill=_rgba((7, 17, 32)), outline=_rgba((30, 66, 90)), width=1.4)
        # cadenas
        p.arc(cx, cy + 1.5, 4.6, 180, 360, fill=_rgba((120, 156, 180)), width=1.8)
        p.rrect(cx - 5.6, cy + 1.0, cx + 5.6, cy + 10.2, 2.2, fill=_rgba((110, 146, 172)),
                outline=_rgba((150, 186, 208)), width=1.0)
        p.circle(cx, cy + 5.0, 1.6, fill=_rgba((10, 22, 40)))
        p.line(cx, cy + 5.6, cx, cy + 8.2, fill=_rgba((10, 22, 40)), width=1.4)
        halos = [(cx, cy, 22, (60, 120, 150), 40)]
    else:
        p.circle(cx, cy, 21.5, fill=_rgba((8, 34, 30)), outline=_rgba(PORTAL), width=2.2)
        for i in range(8):
            a0 = i * 45 + frame * 22 + 4
            p.arc(cx, cy, 19.2, a0, a0 + 24, fill=_rgba(PORTAL_PALE), width=2.0)
        p.circle(cx, cy, 15.6, outline=_rgba(PORTAL, 200), width=1.2)
        p.circle(cx, cy, 13.0, fill=_rgba((10, 58, 46)))
        for i in range(3):
            a0 = i * 120 + frame * 30
            p.arc(cx, cy, 8.6, a0, a0 + 86, fill=_rgba(PORTAL_PALE, 235), width=2.2)
            p.arc(cx, cy, 4.6, a0 + 40, a0 + 140, fill=_rgba(PORTAL, 235), width=1.6)
        p.circle(cx, cy, 2.8, fill=_rgba(PORTAL_PALE))
        halos = [(cx, cy, 28, PORTAL, 130), (cx, cy, 14, PORTAL_PALE, 120)]

    glow = radial_glow(W, k, halos)
    return Image.alpha_composite(glow, base).resize((size, size), Image.LANCZOS)


def render_spikes(state="repos", frame=0, size=128):
    """Piège à pointes : 'repos', 'alerte' (pré-alerte, frame = clignotement) ou 'sorti'."""
    W = int(round(size * SS))
    k = W / 64.0
    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(base), k)
    trous = ((22.5, 23.5), (41.5, 23.5), (22.5, 42.5), (41.5, 42.5))
    halos = []

    # plaque
    p.rrect(5, 5, 59, 59, 9, fill=_rgba((14, 26, 54)), outline=_rgba((35, 64, 111)), width=1.6)
    p.rrect(10.5, 10.5, 53.5, 53.5, 6.5, fill=_rgba((10, 18, 38)), outline=_rgba((22, 41, 77)), width=1.2)

    # LED témoin
    led = (122, 42, 54)
    if state == "alerte":
        bright = (frame % 2 == 0)
        led = DANGER if bright else (150, 52, 66)
        if bright:
            halos.append((32, 14.2, 6.5, DANGER, 170))
    elif state == "sorti":
        led = DANGER
        halos.append((32, 14.2, 7.5, DANGER, 170))
    p.circle(32, 14.2, 2.0, fill=_rgba(led))

    for hx, hy in trous:
        if state == "sorti":
            p.circle(hx, hy + 1.2, 5.0, fill=_rgba((6, 10, 22)))
        else:
            p.circle(hx, hy, 3.6, fill=_rgba((5, 9, 20)), outline=_rgba((27, 48, 89)), width=1.0)

    if state == "alerte":
        bright = (frame % 2 == 0)
        for hx, hy in trous:
            p.circle(hx, hy, 3.7, outline=_rgba(DANGER if bright else (120, 44, 58)), width=1.4)
            if bright:
                halos.append((hx, hy, 7.5, DANGER, 85))

    if state == "sorti":
        for hx, hy in trous:
            halos.append((hx, hy - 2, 9.5, DANGER, 105))
            p.poly([(hx - 4.4, hy + 4.6), (hx + 4.4, hy + 4.6), (hx, hy - 10.2)],
                   fill=_rgba(DANGER_PALE), outline=_rgba(DANGER), width=1.4)
            p.poly([(hx - 1.8, hy + 3.4), (hx + 0.4, hy + 3.4), (hx, hy - 6.0)], fill=(255, 255, 255, 220))

    # liseré d'état
    p.rrect(10.5, 10.5, 53.5, 53.5, 6.5, fill=None,
            outline=_rgba((26, 48, 88) if state == "repos" else DANGER, 200), width=1.2)

    glow = radial_glow(W, k, halos)
    return Image.alpha_composite(glow, base).resize((size, size), Image.LANCZOS)


def render_laser(on=True, frame=0, size=128):
    """Émetteur mural + faisceau laser (horizontaux) : allumé ou éteint."""
    W = int(round(size * SS))
    k = W / 64.0
    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(base), k)
    halos = []
    ly = 34.0

    # rail de guidage discret
    for x0 in (26, 36, 46, 56):
        p.line(x0, ly, x0 + 5.5, ly, fill=_rgba(DANGER, 70 if on else 100), width=1.2)

    # émetteur mural (à gauche)
    p.rrect(2, 25.5, 9, 42.5, 2.4, fill=_rgba(ACIER_CLAIR), outline=_rgba(BLEU_BORD), width=1.4)
    p.rrect(7, 20.5, 23, 47.5, 5, fill=_rgba(ACIER), outline=_rgba(BLEU_BORD), width=1.7)
    p.rrect(9.5, 23.5, 13.5, 44.5, 1.5, fill=_rgba((36, 56, 102)))

    if on:
        p.circle(18.2, ly, 5.6, fill=_rgba(DANGER_PALE), outline=_rgba(DANGER), width=1.6)
        p.circle(18.2, ly, 2.6, fill=(255, 255, 255, 240))
        halos += [(18.2, ly, 12, DANGER, 170), (44, ly, 22, DANGER, 60), (58, ly, 14, DANGER, 55)]
    else:
        p.circle(18.2, ly, 5.2, fill=_rgba((40, 26, 44)), outline=_rgba((120, 48, 66)), width=1.4)
        p.circle(18.2, ly, 1.6, fill=_rgba((90, 46, 62)))

    img = Image.alpha_composite(radial_glow(W, k, halos), base)
    p2 = Pen(ImageDraw.Draw(img), k)

    if on:
        ly2 = ly + (0.35 if frame == 1 else 0.0)
        p2.line(23, ly2, 62, ly2, fill=_rgba(DANGER, 120), width=8.0)
        p2.line(23, ly2, 62, ly2, fill=_rgba(DANGER_PALE), width=3.6)
        p2.line(23, ly2, 62, ly2, fill=(255, 255, 255, 240), width=1.5)
        for sx in ((36, 47, 58) if frame == 0 else (31, 43, 54, 61)):
            p2.circle(sx, ly2, 1.5, fill=(255, 255, 255, 235))

    return img.resize((size, size), Image.LANCZOS)


def render_block(orientation="h", size=128):
    """Bloc mobile sur rail (horizontal ou vertical)."""
    W = int(round(size * SS))
    k = W / 64.0
    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(base), k)

    # rail
    p.rrect(0.5, 29.5, 63.5, 38.5, 4, fill=_rgba((16, 27, 58)), outline=_rgba((42, 68, 122)), width=1.2)
    for tx in range(7, 60, 8):
        p.line(tx, 31.5, tx, 36.5, fill=_rgba((51, 80, 143)), width=1.2)
    p.rrect(0.5, 26.5, 4.5, 41.5, 1.6, fill=_rgba(ACIER_CLAIR), outline=_rgba(BLEU_BORD), width=1.2)
    p.rrect(59.5, 26.5, 63.5, 41.5, 1.6, fill=_rgba(ACIER_CLAIR), outline=_rgba(BLEU_BORD), width=1.2)

    # bloc
    p.rrect(12, 12, 52, 52, 8.5, fill=_rgba((38, 55, 95)), outline=_rgba(RAIL), width=2.0)
    p.line(19, 16.6, 42, 16.6, fill=_rgba((92, 118, 176)), width=1.5)
    p.rrect(17, 17, 47, 47, 6, fill=_rgba((27, 42, 76)), outline=_rgba((58, 90, 154)), width=1.1)
    # chevrons ambre (sens du déplacement)
    p.polyline([(25.5, 25.5), (32, 32), (25.5, 38.5)], fill=_rgba(RAIL), width=3.0)
    p.polyline([(33.5, 25.5), (40, 32), (33.5, 38.5)], fill=_rgba(RAIL), width=3.0)
    # boulons
    for bx, by in ((16, 16), (48, 16), (16, 48), (48, 48)):
        p.circle(bx, by, 1.4, fill=_rgba((110, 134, 190)))

    img = Image.alpha_composite(radial_glow(W, k, [(32, 32, 31, RAIL, 44)]), base).resize((size, size), Image.LANCZOS)
    if orientation == "v":
        img = img.transpose(Image.Transpose.ROTATE_90)
    return img


def render_door(open_=False, size=128):
    """Porte de couloir : fermée (barrière d'énergie magenta) ou ouverte."""
    W = int(round(size * SS))
    k = W / 64.0
    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(base), k)
    halos = []

    # montants haut / bas
    p.rrect(4, 3.5, 60, 13, 4.5, fill=_rgba((34, 50, 90)), outline=_rgba(BLEU_BORD), width=1.7)
    p.rrect(4, 51, 60, 60.5, 4.5, fill=_rgba((34, 50, 90)), outline=_rgba(BLEU_BORD), width=1.7)
    p.line(9, 6.2, 36, 6.2, fill=_rgba((92, 118, 176)), width=1.3)
    p.line(9, 53.8, 36, 53.8, fill=_rgba((92, 118, 176)), width=1.3)

    # logements latéraux des barres
    p.rrect(4.5, 16, 11, 48, 2.2, fill=_rgba((20, 33, 64)), outline=_rgba((46, 76, 134)), width=1.2)
    p.rrect(53, 16, 59.5, 48, 2.2, fill=_rgba((20, 33, 64)), outline=_rgba((46, 76, 134)), width=1.2)

    if not open_:
        for y0 in (22.5, 31.5, 40.5):
            p.rrect(8, y0 - 3.2, 56, y0 + 3.2, 3.0, fill=_rgba(MAGENTA), outline=_rgba(PINK_LIGHT), width=1.0)
            p.line(12, y0 - 1.4, 52, y0 - 1.4, fill=_rgba(PINK_LIGHT, 235), width=1.2)
            halos.append((32, y0, 15, MAGENTA, 55))
        # verrou central
        p.circle(32, 32.5, 7.0, fill=_rgba((26, 15, 46)), outline=_rgba(PINK_LIGHT), width=1.5)
        p.arc(32, 31.0, 3.0, 180, 360, fill=_rgba(PINK_LIGHT), width=1.6)
        p.rrect(28.6, 30.8, 35.4, 36.8, 1.6, fill=_rgba(PINK_LIGHT))
        p.circle(32, 33.8, 1.1, fill=_rgba((26, 15, 46)))
        halos.append((32, 32.5, 26, MAGENTA, 46))
    else:
        for y0 in (21.5, 32, 42.5):
            p.rrect(8, y0 - 2.0, 15.5, y0 + 2.0, 2.0, fill=_rgba(MAGENTA, 200))
            p.rrect(48.5, y0 - 2.0, 56, y0 + 2.0, 2.0, fill=_rgba(MAGENTA, 200))
        for sx in (12.5, 51.5):
            p.circle(sx, 8.2, 1.9, fill=_rgba(PORTAL))
            p.circle(sx, 55.8, 1.9, fill=_rgba(PORTAL))
        halos += [(32, 32, 26, PORTAL, 60), (14, 32, 12, PORTAL, 70), (50, 32, 12, PORTAL, 70)]

    glow = radial_glow(W, k, halos)
    return Image.alpha_composite(glow, base).resize((size, size), Image.LANCZOS)


def render_lever(on=False, size=128):
    """Levier au sol : repos (manche à gauche, voyant éteint) ou activé (manche à droite, voyant vert)."""
    W = int(round(size * SS))
    k = W / 64.0
    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(base), k)
    halos = []
    cx, cy = 32, 38

    p.circle(cx, cy, 17.5, fill=_rgba((22, 38, 74)), outline=_rgba(BLEU_BORD), width=1.8)
    p.circle(cx, cy, 12.5, fill=_rgba((15, 27, 56)), outline=_rgba((44, 74, 134)), width=1.2)
    for a in range(0, 360, 90):
        bx = cx + math.cos(math.radians(a + 45)) * 15.0
        by = cy + math.sin(math.radians(a + 45)) * 15.0
        p.circle(bx, by, 1.3, fill=_rgba((92, 118, 176)))

    # voyant en haut de la base
    p.circle(cx, cy - 14.6, 2.2, fill=_rgba(PORTAL if on else (122, 42, 54)))
    if on:
        halos.append((cx, cy - 14.6, 7, PORTAL, 140))

    # manche
    ang = math.radians(-45 if on else -135)
    kx = cx + math.cos(ang) * 13.5
    ky = cy + math.sin(ang) * 13.5
    p.line(cx, cy, kx, ky, fill=_rgba((8, 14, 30)), width=6.4)
    p.line(cx, cy, kx, ky, fill=_rgba((109, 141, 201)), width=3.8)
    p.circle(cx, cy, 3.4, fill=_rgba((30, 48, 92)), outline=_rgba((109, 141, 201)), width=1.3)

    if on:
        p.circle(kx, ky, 4.9, fill=_rgba(PORTAL), outline=_rgba(PORTAL_PALE), width=1.4)
        p.circle(kx, ky, 1.9, fill=_rgba(PORTAL_PALE))
        halos.append((kx, ky, 10, PORTAL, 150))
    else:
        p.circle(kx, ky, 4.6, fill=_rgba((150, 110, 66)), outline=_rgba(RAIL), width=1.4)
        p.circle(kx - 1.2, ky - 1.2, 1.4, fill=_rgba((230, 196, 140)))

    glow = radial_glow(W, k, halos)
    return Image.alpha_composite(glow, base).resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------------------
#  INTERFACE — logo BOBO et icônes 64 × 64
# ---------------------------------------------------------------------------
FONT_DIR = r"C:\Windows\Fonts"


def _police(nom, taille):
    from PIL import ImageFont
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, nom), taille)
    except Exception:
        return ImageFont.load_default()


def render_logo(width=560, height=190):
    """Logo BOBO (fond transparent) : BOBO en dégradé ivoire → cyan avec halo, lanterne ambre, tagline."""
    S = 2
    WW, HH = width * S, height * S
    base = Image.new("RGBA", (WW, HH), (0, 0, 0, 0))

    # --- titre BOBO ---------------------------------------------------------
    f200 = _police("segoeuib.ttf", 200)
    w200 = f200.getlength("BOBO")
    fs = max(20, int(200 * (0.60 * WW) / max(1.0, w200)))
    font_titre = _police("segoeuib.ttf", fs)

    masque = Image.new("L", (WW, HH), 0)
    ImageDraw.Draw(masque).text((WW // 2, int(HH * 0.36)), "BOBO", font=font_titre, fill=255, anchor="mm")

    halo_m = masque.filter(ImageFilter.GaussianBlur(fs * 0.11)).point(lambda v: min(255, int(v * 1.55)))
    halo = Image.new("RGBA", (WW, HH), (0, 229, 255, 0))
    halo.putalpha(halo_m)
    base = Image.alpha_composite(base, halo)

    # dégradé vertical blanc → cyan pâle
    grad = Image.new("RGB", (WW, HH), (232, 244, 255))
    dg = ImageDraw.Draw(grad)
    y_haut, y_bas = int(HH * 0.36 - fs * 0.5), int(HH * 0.36 + fs * 0.5)
    for yy in range(HH):
        t = max(0.0, min(1.0, (yy - y_haut) / max(1, y_bas - y_haut)))
        dg.line([0, yy, WW, yy], fill=(int(255 + (150 - 255) * t),
                                       int(255 + (236 - 255) * t),
                                       255))
    texte = Image.new("RGBA", (WW, HH), (0, 0, 0, 0))
    texte.paste(grad, (0, 0), masque)
    base = Image.alpha_composite(base, texte)

    # --- soulignement bicolore ----------------------------------------------
    d = ImageDraw.Draw(base)
    y_l = int(HH * 0.715)
    l1, l2, gap = int(WW * 0.20), int(WW * 0.075), int(WW * 0.018)
    x_d = (WW - (l1 + l2 + gap)) // 2
    h_l = max(3, int(HH * 0.026))
    d.rounded_rectangle([x_d, y_l, x_d + l1, y_l + h_l], radius=h_l // 2, fill=_rgba(CYAN))
    d.rounded_rectangle([x_d + l1 + gap, y_l, x_d + l1 + gap + l2, y_l + h_l],
                        radius=h_l // 2, fill=_rgba(MAGENTA))

    # --- tagline --------------------------------------------------------------
    txt = "LABYRINTHE LUMIÈRE & OMBRES"
    f_tag = _police("seguisb.ttf", max(10, int(HH * 0.082)))
    esp = f_tag.size * 0.20
    largeurs = [f_tag.getlength(c) for c in txt]
    total = sum(largeurs) + esp * (len(txt) - 1)
    xx = (WW - total) / 2.0
    y_tag = int(HH * 0.865)
    mtag = Image.new("L", (WW, HH), 0)
    dt = ImageDraw.Draw(mtag)
    for c, lc in zip(txt, largeurs):
        dt.text((xx, y_tag), c, font=f_tag, fill=255, anchor="lm")
        xx += lc + esp
    halo_tag = mtag.filter(ImageFilter.GaussianBlur(f_tag.size * 0.18)).point(lambda v: int(v * 0.9))
    lt = Image.new("RGBA", (WW, HH), (255, 170, 60, 0))
    lt.putalpha(halo_tag)
    base = Image.alpha_composite(base, lt)
    ctag = Image.new("RGBA", (WW, HH), _rgba(AMBER, 0))
    ctag.putalpha(mtag)
    base = Image.alpha_composite(base, ctag)

    # --- étincelles -------------------------------------------------------------
    d = ImageDraw.Draw(base)
    for ex, ey, r in ((int(WW * 0.075), int(HH * 0.22), 8), (int(WW * 0.935), int(HH * 0.30), 6),
                      (int(WW * 0.89), int(HH * 0.09), 5), (int(WW * 0.11), int(HH * 0.56), 5)):
        d.line([ex - r, ey, ex + r, ey], fill=_rgba(GOLD_PALE, 220), width=max(2, int(S * 1.7)))
        d.line([ex, ey - r, ex, ey + r], fill=_rgba(GOLD_PALE, 220), width=max(2, int(S * 1.7)))

    return base.resize((width, height), Image.LANCZOS)


def render_icon(name, size=64):
    """Icône d'interface 64 × 64 (même famille visuelle que le jeu)."""
    W = int(round(size * SS))
    k = W / 64.0
    base = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(base), k)
    halos = []

    if name in ("vie_pleine", "vie_vide"):
        pts = _heart_points(32, 31, 0.92)
        if name == "vie_pleine":
            p.poly(pts, fill=_rgba((120, 240, 255)))
            p.polyline(pts + [pts[0]], fill=_rgba(CYAN_EYE), width=1.8)
            p.poly(_heart_points(32, 30.6, 0.5), fill=(255, 255, 255, 235))
            halos = [(32, 31, 24, CYAN, 95)]
        else:
            p.poly(pts, fill=_rgba((16, 26, 50)))
            p.polyline(pts + [pts[0]], fill=_rgba((60, 88, 128)), width=1.8)

    elif name == "flash":
        p.circle(32, 32, 8.5, fill=_rgba(GOLD_PALE))
        p.circle(32, 32, 5.4, fill=(255, 255, 255, 240))
        for i in range(8):
            a = math.radians(i * 45)
            r1, r2 = 12.5, (21.0 if i % 2 == 0 else 18.5)
            p.line(32 + math.cos(a) * r1, 32 + math.sin(a) * r1,
                   32 + math.cos(a) * r2, 32 + math.sin(a) * r2, fill=_rgba(AMBER), width=3.2)
        halos = [(32, 32, 27, AMBER, 115)]

    elif name == "furtif":
        p.ellipse(32, 32, 17, 10, fill=_rgba((14, 24, 50)), outline=_rgba((110, 134, 180)), width=2.2)
        p.circle(32, 32, 5.2, fill=_rgba((110, 134, 180)))
        p.line(12, 49, 52, 15, fill=_rgba(CYAN), width=3.4)
        halos = [(32, 32, 24, (60, 90, 150), 70)]

    elif name == "coeur":
        pts = _heart_points(32, 31, 0.95)
        p.poly(pts, fill=_rgba(GOLD))
        p.polyline(pts + [pts[0]], fill=_rgba(GOLD_PALE), width=1.8)
        p.poly(_heart_points(32, 30.6, 0.5), fill=_rgba(GOLD_PALE))
        halos = [(32, 31, 25, GOLD, 120)]

    elif name == "chrono":
        p.circle(32, 35, 15.5, fill=_rgba((10, 20, 42)), outline=_rgba(CYAN), width=2.6)
        p.rrect(27.5, 8.5, 36.5, 14.5, 2.0, fill=_rgba(CYAN))
        p.rrect(42.5, 14.5, 48.0, 19.5, 1.6, fill=_rgba(CYAN))
        p.line(32, 35, 32, 25.5, fill=_rgba(IVORY), width=2.8)
        p.line(32, 35, 40.5, 38.5, fill=_rgba(IVORY), width=2.8)
        p.circle(32, 35, 2.4, fill=_rgba(CYAN_EYE))
        halos = [(32, 35, 26, CYAN, 60)]

    elif name == "pause":
        p.rrect(19.5, 14, 28.5, 50, 3.2, fill=_rgba(CYAN_EYE), outline=_rgba(CYAN), width=1.6)
        p.rrect(35.5, 14, 44.5, 50, 3.2, fill=_rgba(CYAN_EYE), outline=_rgba(CYAN), width=1.6)
        halos = [(32, 32, 26, CYAN, 70)]

    elif name == "cadenas":
        p.arc(32, 26, 9.5, 180, 360, fill=_rgba(MAGENTA), width=3.2)
        p.rrect(15.5, 26, 48.5, 55, 6.5, fill=_rgba((40, 22, 72)), outline=_rgba(MAGENTA), width=2.6)
        p.circle(32, 38, 3.4, fill=_rgba(PINK_LIGHT))
        p.line(32, 39.5, 32, 46, fill=_rgba(PINK_LIGHT), width=2.8)
        halos = [(32, 38, 26, MAGENTA, 60)]

    elif name in ("son", "son_off"):
        p.poly([(9, 25), (19, 25), (31, 14), (31, 50), (19, 39), (9, 39)],
               fill=_rgba((20, 40, 80)), outline=_rgba(CYAN), width=2.2)
        p.arc(30, 32, 9.5, -55, 55, fill=_rgba(CYAN), width=2.6)
        p.arc(30, 32, 16.5, -50, 50, fill=_rgba(CYAN), width=2.6)
        if name == "son_off":
            p.line(12, 52, 52, 12, fill=_rgba(DANGER), width=3.6)
        halos = [(32, 32, 25, CYAN, 55)]

    elif name == "reglages":
        for i in range(8):
            a = math.radians(i * 45)
            p.line(32 + math.cos(a) * 13.5, 32 + math.sin(a) * 13.5,
                   32 + math.cos(a) * 19.5, 32 + math.sin(a) * 19.5, fill=_rgba(CYAN), width=5.0)
        p.circle(32, 32, 13.5, fill=_rgba((14, 26, 54)), outline=_rgba(CYAN), width=5.0)
        p.circle(32, 32, 5.0, fill=_rgba(CYAN_EYE))
        halos = [(32, 32, 26, CYAN, 60)]

    elif name == "langue":
        p.circle(32, 32, 17, fill=_rgba((14, 24, 50)), outline=_rgba(CYAN), width=2.6)
        p.ellipse(32, 32, 7.5, 17, outline=_rgba(CYAN), width=2.0)
        p.line(15, 32, 49, 32, fill=_rgba(CYAN), width=2.0)
        p.line(18, 22, 46, 22, fill=_rgba((0, 120, 150)), width=1.6)
        p.line(18, 42, 46, 42, fill=_rgba((0, 120, 150)), width=1.6)
        halos = [(32, 32, 25, CYAN, 55)]

    elif name == "plein_ecran":
        lg = 13
        for cx, cy, sx, sy in ((13, 13, 1, 1), (51, 13, -1, 1), (13, 51, 1, -1), (51, 51, -1, -1)):
            p.line(cx, cy, cx + sx * lg, cy, fill=_rgba(CYAN), width=3.6)
            p.line(cx, cy, cx, cy + sy * lg, fill=_rgba(CYAN), width=3.6)
        halos = [(32, 32, 27, CYAN, 55)]

    elif name == "retour":
        p.line(42, 32, 17, 32, fill=_rgba(CYAN_EYE), width=4.0)
        p.polyline([(27, 20), (15, 32), (27, 44)], fill=_rgba(CYAN_EYE), width=4.0)
        halos = [(28, 32, 24, CYAN, 60)]

    glow = radial_glow(W, k, halos)
    return Image.alpha_composite(glow, base).resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------------------
#  LOGO — 5 concepts de symbole (règles logo-design-generator : flat, 2-3 couleurs,
#  lisible à 16 px, testé en 1 couleur clair / sombre)
# ---------------------------------------------------------------------------
LOGO_NAVY = (11, 18, 48)
LOGO_IVORY = (232, 244, 255)
LOGO_AMBER = (255, 200, 87)
LOGO_LIGHT = (242, 246, 255)
LOGO_DARK_BG = (10, 17, 42)

LOGO_CONCEPTS = ("A", "B", "C", "D", "E")


def _logo_palette(mode):
    if mode == "color":
        return dict(outline=LOGO_NAVY, head=LOGO_IVORY, visor=LOGO_NAVY, eye=LOGO_IVORY,
                    lamp=LOGO_AMBER, hole=LOGO_NAVY, accent=LOGO_AMBER)
    if mode == "mono_light":
        return dict(outline=LOGO_NAVY, head=LOGO_NAVY, visor=LOGO_LIGHT, eye=LOGO_NAVY,
                    lamp=LOGO_NAVY, hole=LOGO_LIGHT, accent=LOGO_NAVY)
    return dict(outline=LOGO_IVORY, head=LOGO_IVORY, visor=LOGO_DARK_BG, eye=LOGO_IVORY,
                lamp=LOGO_IVORY, hole=LOGO_DARK_BG, accent=LOGO_IVORY)


def render_logo_symbol(concept, size=128, mode="color"):
    """Symbole de logo (sans texte) — concept A à E.

    mode : 'color' (fond sombre), 'mono_light' (1 couleur sur fond clair), 'mono_dark'.
    """
    W = int(round(size * SS))
    k = W / 64.0
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(img), k)
    c = _logo_palette(mode)

    if concept == "A":      # Mascotte Bobo (tête + antenne lanterne)
        p.line(32, 16.5, 32, 8.8, fill=_rgba(c["outline"]), width=3.2)
        p.circle(32, 7.2, 4.6, fill=_rgba(c["lamp"]))
        p.line(40.5, 5.6, 44, 2.7, fill=_rgba(c["accent"]), width=2.2)
        p.line(23.5, 5.6, 20, 2.7, fill=_rgba(c["accent"]), width=2.2)
        p.rrect(5.5, 26.5, 12.5, 41.5, 2.8, fill=_rgba(c["outline"]))
        p.rrect(51.5, 26.5, 58.5, 41.5, 2.8, fill=_rgba(c["outline"]))
        p.rrect(12, 15.5, 52, 53, 11.5, fill=_rgba(c["head"]), outline=_rgba(c["outline"]), width=3.0)
        p.rrect(19, 25.5, 45, 43, 7.6, fill=_rgba(c["visor"]))
        p.circle(26.2, 34.2, 3.8, fill=_rgba(c["eye"]))
        p.circle(37.8, 34.2, 3.8, fill=_rgba(c["eye"]))

    elif concept == "B":    # Lanterne B (lettre B en lumière + flamme)
        p.rrect(13, 9, 23.5, 55, 4.6, fill=_rgba(c["lamp"]))
        p.ellipse(36, 21.5, 15, 12.5, fill=_rgba(c["lamp"]))
        p.ellipse(37.5, 42.5, 16.5, 13, fill=_rgba(c["lamp"]))
        p.ellipse(36, 21.5, 6.3, 5.6, fill=_rgba(c["hole"]))
        p.ellipse(37.5, 42.5, 7.6, 6.2, fill=_rgba(c["hole"]))
        p.poly([(37.5, 38.4), (40.6, 42.5), (37.5, 46.6), (34.4, 42.5)], fill=_rgba(c["head"]))
        p.poly([(50, 3.2), (52.2, 8.4), (57.5, 10.4), (52.2, 12.4), (50, 17.6),
                (47.8, 12.4), (42.5, 10.4), (47.8, 8.4)], fill=_rgba(c["head"]))

    elif concept == "C":    # Cœur-labyrinthe (tuile ambre + cœur en négatif)
        p.rrect(6, 6, 58, 58, 13, fill=_rgba(c["lamp"]))
        p.polyline([(6, 19), (16, 19), (16, 10.5)], fill=_rgba(c["hole"]), width=3.2)
        p.polyline([(58, 45), (48, 45), (48, 53.5)], fill=_rgba(c["hole"]), width=3.2)
        pts = _heart_points(32, 30.5, 0.74)
        p.poly(pts, fill=_rgba(c["hole"]))
        p.circle(32, 31, 2.4, fill=_rgba(c["head"]))

    elif concept == "D":    # Yeux dans l'ombre (silhouette + deux yeux luisants)
        if mode == "color":
            p.line(32, 10, 32, 4.8, fill=_rgba(LOGO_IVORY), width=3.2)
            p.circle(32, 4.2, 3.6, fill=_rgba(LOGO_AMBER))
            p.rrect(8, 10, 56, 54, 13.5, fill=_rgba((27, 43, 85)), outline=_rgba(LOGO_IVORY), width=2.8)
            p.circle(23.5, 32.5, 5.4, fill=_rgba(LOGO_AMBER))
            p.circle(40.5, 32.5, 5.4, fill=_rgba(LOGO_AMBER))
        else:
            p.line(32, 10, 32, 4.8, fill=_rgba(c["outline"]), width=3.2)
            p.circle(32, 4.2, 3.6, fill=_rgba(c["lamp"]))
            p.rrect(8, 10, 56, 54, 13.5, fill=_rgba(c["head"]), outline=_rgba(c["outline"]), width=2.8)
            p.circle(23.5, 32.5, 5.4, fill=_rgba(c["hole"]))
            p.circle(40.5, 32.5, 5.4, fill=_rgba(c["hole"]))

    else:                   # E — Monogramme B + étincelle
        p.rrect(15, 10, 24.5, 54, 4.8, fill=_rgba(c["head"]))
        p.rrect(22, 11.5, 46.5, 31.5, 10, fill=None, outline=_rgba(c["head"]), width=7.2)
        p.rrect(22, 32.5, 49.5, 52.5, 10.2, fill=None, outline=_rgba(c["head"]), width=7.2)
        p.poly([(51, 2.4), (53.2, 7.6), (58.6, 9.8), (53.2, 12.0), (51, 17.2),
                (48.8, 12.0), (43.4, 9.8), (48.8, 7.6)], fill=_rgba(c["accent"]))

    return img.resize((size, size), Image.LANCZOS)


def render_logo_lockup(width=560, height=170, mode="dark", avec_tagline=True):
    """Logo BOBO choisi (concept A) : symbole Mascotte + wordmark BOBO plat + pastille lanterne.

    mode : 'dark' (ivoire / ambre pour fonds sombres) ou 'light' (monochrome nuit pour fonds clairs).
    """
    S = 2
    WW, HH = width * S, height * S
    img = Image.new("RGBA", (WW, HH), (0, 0, 0, 0))

    if mode == "light":
        col_texte = LOGO_NAVY
        col_dot = LOGO_NAVY
        sym_mode = "mono_light"
    else:
        col_texte = LOGO_IVORY
        col_dot = LOGO_AMBER
        sym_mode = "color"

    fs = int(HH * 0.56)
    font_word = _police("segoeuib.ttf", fs)
    mot = "BOBO"
    tw = font_word.getlength(mot)
    dot_r = HH * 0.055
    gap1 = HH * 0.10
    gap2 = HH * 0.045
    sym_size = int(HH * 0.80)
    total = sym_size + gap1 + tw + gap2 + dot_r * 2
    x0 = (WW - total) / 2.0
    y_sym = HH * (0.455 if avec_tagline else 0.5) - sym_size / 2.0

    img.alpha_composite(render_logo_symbol("A", sym_size, sym_mode), (int(x0), int(y_sym)))
    d = ImageDraw.Draw(img)
    y_texte = y_sym + sym_size * 0.54
    tx = x0 + sym_size + gap1
    d.text((tx, y_texte), mot, font=font_word, fill=_rgba(col_texte), anchor="lm")
    cx_d = tx + tw + gap2 + dot_r
    d.ellipse([cx_d - dot_r, y_texte - dot_r, cx_d + dot_r, y_texte + dot_r], fill=_rgba(col_dot))

    if avec_tagline:
        tag = "LABYRINTHE LUMIÈRE & OMBRES"
        f_tag = _police("seguisb.ttf", max(10, int(HH * 0.088)))
        esp = f_tag.size * 0.20
        lw = [f_tag.getlength(c) for c in tag]
        tot = sum(lw) + esp * (len(tag) - 1)
        xx = (WW - tot) / 2.0
        yy = HH * 0.87
        c_tag = _rgba(col_texte if mode == "light" else LOGO_AMBER)
        for c, largeur in zip(tag, lw):
            d.text((xx, yy), c, font=f_tag, fill=c_tag, anchor="lm")
            xx += largeur + esp

    return img.resize((width, height), Image.LANCZOS)


def render_app_icon(size=128):
    """Icône d'application : carré arrondi nuit + liseré ambre + symbole Mascotte."""
    W = size * 2
    k = W / 64.0
    canvas = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    p = Pen(ImageDraw.Draw(canvas), k)
    p.rrect(2, 2, 62, 62, 14, fill=_rgba(LOGO_DARK_BG), outline=_rgba(LOGO_AMBER), width=2.6)
    sym_size = int(W * 0.72)
    sym = render_logo_symbol("A", sym_size, "color")
    canvas.alpha_composite(sym, ((W - sym_size) // 2, (W - sym_size) // 2 - int(W * 0.015)))
    return canvas.resize((size, size), Image.LANCZOS)


def render_light_texture(size=512, power=1.9):
    """Texture de lumière radiale pour PointLight2D : blanc au centre → noir aux bords (RGB, alpha opaque)."""
    from PIL import ImageOps
    grad = ImageOps.invert(Image.radial_gradient("L")).resize((size, size), Image.BILINEAR)
    g = grad.point(lambda v: int(255 * ((v / 255.0) ** power)))
    return Image.merge("RGB", (g, g, g))


def render_vignette(size=512, power=2.4):
    """Vignette d'écran : centre transparent → coins bleu nuit opaques (RGBA) pour l'overlay de jeu."""
    from PIL import ImageOps
    grad = Image.radial_gradient("L").resize((size, size), Image.BILINEAR)
    alpha = grad.point(lambda v: int(235 * ((v / 255.0) ** power)))
    img = Image.new("RGBA", (size, size), (3, 5, 12, 0))
    img.putalpha(alpha)
    return img


def render_halo_alpha(size=512, power=1.6):
    """Halo radial avec transparence (RGBA blanc, alpha = dégradé) pour les halos d'interface."""
    from PIL import ImageOps
    grad = ImageOps.invert(Image.radial_gradient("L")).resize((size, size), Image.BILINEAR)
    alpha = grad.point(lambda v: int(255 * ((v / 255.0) ** power)))
    img = Image.new("RGBA", (size, size), (255, 255, 255, 0))
    img.putalpha(alpha)
    return img


def render_bouton_telecharger(texte="TÉLÉCHARGER", sous_titre="WINDOWS · 111 MO", width=620, height=118,
                              couleurs=None, desactive=False):
    """Bouton « pilule » de téléchargement (identité BOBO) : dégradé aux couleurs du logo
    (cyan #00E5FF → ivoire #E8F4FF → ambre #FFC857), texte bleu nuit et pastille avec icône à droite.
    Rendu ×3 puis réduit (bords lisses)."""
    S = 3
    W, H = width * S, height * S
    if couleurs is None:
        if desactive:
            couleurs = [(84, 96, 130), (120, 108, 150), (168, 128, 140)]
        else:
            couleurs = [CYAN, LOGO_IVORY, LOGO_AMBER]
    navy = LOGO_NAVY + (255,)
    # bande dégradée à 3 arrêts, étirée ensuite sur toute la hauteur
    bande = Image.new("RGB", (W, 1))
    for x in range(W):
        t = x / max(1, W - 1)
        if t < 0.5:
            c0, c1, u = couleurs[0], couleurs[1], t / 0.5
        else:
            c0, c1, u = couleurs[1], couleurs[2], (t - 0.5) / 0.5
        bande.putpixel((x, 0), tuple(int(c0[i] + (c1[i] - c0[i]) * u) for i in range(3)))
    grad = bande.resize((W, H))

    rayon = H // 2
    masque = Image.new("L", (W, H), 0)
    ImageDraw.Draw(masque).rounded_rectangle([0, 0, W - 1, H - 1], radius=rayon, fill=255)
    canvas = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    canvas.paste(grad, (0, 0), masque)

    # reflet supérieur (« verre »)
    reflet = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(reflet).rounded_rectangle([int(W * 0.02), int(H * 0.06), int(W * 0.98), int(H * 0.44)],
                                             radius=int(H * 0.19), fill=(255, 255, 255, 30))
    reflet.putalpha(Image.composite(reflet.getchannel("A"), Image.new("L", (W, H), 0), masque))
    canvas = Image.alpha_composite(canvas, reflet)

    d = ImageDraw.Draw(canvas)
    d.rounded_rectangle([S, S, W - 1 - S, H - 1 - S], radius=rayon - S,
                        outline=(255, 255, 255, 64), width=int(2 * S))

    # textes (gras, bleu nuit)
    f_main = _police("segoeuib.ttf", int(H * 0.30))
    f_sub = _police("segoeuib.ttf", int(H * 0.145))
    x_txt = int(H * 0.46)
    d.text((x_txt, int(H * 0.385)), texte, font=f_main, fill=navy, anchor="lm")
    d.text((x_txt + int(S * 1.5), int(H * 0.69)), sous_titre, font=f_sub, fill=LOGO_NAVY + (225,), anchor="lm")

    # pastille sombre + icône de téléchargement (flèche + bac), dégradée elle aussi
    cx, cy = W - int(H * 0.52), H // 2
    r = int(H * 0.35)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=LOGO_DARK_BG + (255,),
              outline=LOGO_IVORY + (90,), width=int(1.6 * S))
    icone = Image.new("L", (W, H), 0)
    di = ImageDraw.Draw(icone)

    def trait(points, largeur):
        di.line(points, fill=255, width=largeur, joint="curve")
        for (px_, py_) in points:
            di.ellipse([px_ - largeur / 2, py_ - largeur / 2, px_ + largeur / 2, py_ + largeur / 2], fill=255)

    u = H / 118.0
    # flèche vers le bas : hampe + pointe en V (traits fins, bouts arrondis)
    w_f = int(4.6 * u)
    trait([(cx, cy - int(23 * u)), (cx, cy + int(8 * u))], w_f)
    trait([(cx - int(10 * u), cy - int(2 * u)), (cx, cy + int(8.5 * u)), (cx + int(10 * u), cy - int(2 * u))], w_f)
    # bac en U, détaché de la pointe
    w_b = int(4.6 * u)
    trait([(cx - int(15 * u), cy + int(17 * u)), (cx - int(15 * u), cy + int(24 * u)),
           (cx + int(15 * u), cy + int(24 * u)), (cx + int(15 * u), cy + int(17 * u))], w_b)
    calque = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    calque.paste(grad, (0, 0), icone)
    canvas = Image.alpha_composite(canvas, calque)

    return canvas.resize((width, height), Image.LANCZOS)


if __name__ == "__main__":
    # test rapide : planche de contrôle 4 × 6
    sheet = Image.new("RGBA", (4 * 72, 6 * 72), (7, 11, 28, 255))
    for j, d in enumerate(DIRECTIONS):
        for i, ps in enumerate(POSES):
            im = render_bobo(d, ps, 64)
            sheet.alpha_composite(im, (j * 72 + 4, i * 72 + 4))
    sheet.save("bobo_test_sheet.png")
    print("OK -> bobo_test_sheet.png")


# ---------------------------------------------------------------------------
#  Contour sombre + ombre portée (icônes HUD lisibles sur tous les fonds)
# ---------------------------------------------------------------------------
def contour_ombre(img, padding=8, contour=3, blur=2.2, offset=(1.5, 2.5), ombre_alpha=0.55,
                  teinte=(4, 7, 16)):
    """Copie RGBA agrandie (padding) : contour sombre (dilatation) puis ombre portée douce derrière l'icône."""
    src = img.convert("RGBA")
    w, h = src.size
    W, H = w + padding * 2, h + padding * 2
    out = Image.new("RGBA", (W, H), (0, 0, 0, 0))
    a = src.getchannel("A")
    a_sh = a.filter(ImageFilter.GaussianBlur(blur)).point(lambda v: int(v * ombre_alpha))
    sh = Image.new("RGBA", (w, h), teinte + (255,))
    sh.putalpha(a_sh)
    out.alpha_composite(sh, (int(round(padding + offset[0])), int(round(padding + offset[1]))))
    a_out = a.filter(ImageFilter.MaxFilter(2 * contour + 1)).filter(ImageFilter.GaussianBlur(0.6))
    ol = Image.new("RGBA", (w, h), teinte + (255,))
    ol.putalpha(a_out)
    out.alpha_composite(ol, (padding, padding))
    out.alpha_composite(src, (padding, padding))
    return out
