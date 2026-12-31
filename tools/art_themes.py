# -*- coding: utf-8 -*-
"""Sprites de jeu (64×64) — ennemis & obstacles DÉCLINÉS PAR MONDE (Forêt / Désert / Volcan).
Style « Ombres néon » adapté à chaque environnement (voir docs/designs/11-ennemis-obstacles-par-monde.png).
Fonctions publiques : render_ennemi_theme(theme, kind, frame, size), render_pointes_theme, render_laser_theme,
render_bloc_theme, render_porte_theme, render_levier_theme. 100 % dessin vectoriel PIL (aucun asset externe).
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = 4  # suréchantillonnage (canvas logique 120 → 480 px, puis réduction Lanczos)

IVOIRE = (238, 248, 255)
COR = (255, 92, 122)   # couleur « danger » conservée pour la lisibilité
AMB = (255, 200, 87)

THEMES = {
    "foret": dict(
        body=(30, 56, 46), dark=(16, 34, 28), outline=(86, 214, 138), visor=(10, 24, 20),
        eye=IVOIRE, glow=(255, 214, 120), glow_rgb=(255, 200, 110), accent=(120, 240, 170),
        leaf=(96, 214, 130), leaf_hi=(186, 255, 200),
    ),
    "desert": dict(
        body=(66, 34, 66), dark=(34, 16, 40), outline=(255, 110, 170), visor=(24, 10, 30),
        eye=(255, 240, 250), glow=(255, 200, 100), glow_rgb=(255, 180, 100), accent=(255, 206, 110),
        leaf=(255, 150, 200), leaf_hi=(255, 214, 236),
    ),
    "volcan": dict(
        body=(58, 28, 28), dark=(28, 12, 14), outline=(255, 132, 62), visor=(20, 8, 8),
        eye=(255, 240, 214), glow=(255, 150, 60), glow_rgb=(255, 140, 60), accent=(255, 170, 70),
        leaf=(255, 140, 60), leaf_hi=(255, 216, 140),
    ),
}
THEMES_ORDER = ["foret", "desert", "volcan"]


def halo(img, cx, cy, r, color, strength=0.5, power=1.8):
    r = int(r)
    if r < 2:
        return
    size = 2 * r
    m = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(m)
    pas = 28
    for k in range(pas, 0, -1):
        rr = r * k / pas
        a = int(min(255, 255 * strength * ((1.0 - k / pas) ** power)))
        md.ellipse([r - rr, r - rr, r + rr, r + rr], fill=a)
    col = Image.new("RGB", (size, size), color)
    img.paste(col, (int(cx - r), int(cy - r)), m)


class Cv:
    def __init__(self):
        self.w = 120 * S
        self.img = Image.new("RGBA", (self.w, self.w), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def rr(self, x0, y0, x1, y1, r, fill=None, outline=None, w=2.0):
        self.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill, outline=outline,
                                 width=max(1, int(round(w * S))))

    def el(self, cx, cy, rx, ry, fill=None, outline=None, w=2.0):
        self.d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=fill, outline=outline,
                       width=max(1, int(round(w * S))))

    def ci(self, cx, cy, r, fill=None, outline=None, w=2.0):
        self.el(cx, cy, r, r, fill, outline, w)

    def poly(self, pts, fill=None, outline=None, w=0.0):
        pp = [(x * S, y * S) for x, y in pts]
        if fill is not None:
            self.d.polygon(pp, fill=fill)
        if outline is not None and w > 0:
            self.d.line(pp + [pp[0]], fill=outline, width=max(1, int(round(w * S))), joint="curve")

    def line(self, pts, fill, w=2.0):
        self.d.line([(x * S, y * S) for x, y in pts], fill=fill, width=max(1, int(round(w * S))), joint="curve")

    def glow(self, cx, cy, r, col, strength=0.5):
        halo(self.img, cx * S, cy * S, int(r * S), col, strength)

    def out(self, size=64):
        return self.img.resize((size, size), Image.LANCZOS)


# --- petits motifs de thème ---------------------------------------------------
def _feuille(c, x, y, ang, taille, t):
    pts = []
    for k in range(12):
        u = k / 11.0
        w = (1 - abs(2 * u - 1)) * taille * 0.42
        pts.append((u * taille, w))
    for k in range(12):
        u = 1 - k / 11.0
        w = (1 - abs(2 * u - 1)) * taille * 0.42
        pts.append((u * taille, -w))
    ca, sa = math.cos(ang), math.sin(ang)
    rp = [(x + px * ca - py * sa, y + px * sa + py * ca) for px, py in pts]
    c.poly(rp, fill=t["leaf"], outline=t["leaf_hi"], w=0.8)


def _croissant(c, x, y, r, col, bg):
    c.ci(x, y, r, fill=col)
    c.ci(x + r * 0.42, y - r * 0.18, r * 0.82, fill=bg)


def _braise(c, x, y, r, t):
    c.ci(x, y, r, fill=t["accent"])
    c.ci(x, y, r * 0.5, fill=(255, 236, 190))


# ---------------------------------------------------------------------------
#  Ennemis
# ---------------------------------------------------------------------------
def _patrouilleur(t, th, f):
    c = Cv()
    dy = -3.5 * f
    c.rr(43, 94, 56, 106, 4, fill=t["dark"], outline=t["outline"], w=1.6)
    c.rr(64, 94, 77, 106, 4, fill=t["dark"], outline=t["outline"], w=1.6)
    c.rr(20, 62, 32, 80, 5, fill=t["dark"], outline=t["outline"], w=1.8)
    c.rr(88, 62, 100, 80, 5, fill=t["dark"], outline=t["outline"], w=1.8)
    c.rr(29, 50, 91, 98, 17, fill=t["body"], outline=t["outline"], w=2.6)
    if th == "foret":
        c.line([(26, 64), (20, 52)], t["outline"], w=2.0)
        _feuille(c, 20, 52, -2.2, 15, t)
        _feuille(c, 20, 52, -0.9, 13, t)
        c.ci(60, 90, 5.5, fill=t["glow"])
    elif th == "desert":
        c.ci(60, 90, 5.5, fill=t["glow"])
        c.rr(40, 86, 80, 90, 2, fill=t["accent"])
    else:
        c.ci(60, 90, 5.5, fill=t["glow"])
        c.line([(36, 62), (42, 70), (38, 78)], t["outline"], w=1.4)
        c.line([(84, 86), (78, 92)], t["outline"], w=1.4)
    c.line([(60, 50), (60, 38 + dy)], t["outline"], w=2.2)
    c.ci(60, 34 + dy, 4.2, fill=t["glow"])
    c.glow(60, 34 + dy, 12, t["glow_rgb"], 0.6)
    if th == "foret":
        _feuille(c, 60, 30 + dy, -1.57, 14, t)
        _feuille(c, 60, 30 + dy, -0.45, 11, t)
    elif th == "desert":
        for a in (-2.5, -1.6, -0.7):
            c.line([(60, 34 + dy), (60 + 9 * math.cos(a), 34 + dy + 9 * math.sin(a))], t["accent"], w=1.4)
    c.rr(40, 60, 80, 82, 10, fill=t["visor"], outline=t["outline"], w=1.3)
    c.ci(50, 71, 4.2, fill=t["eye"])
    c.ci(70, 71, 4.2, fill=t["eye"])
    c.glow(60, 90, 13, t["glow_rgb"], 0.45 + 0.15 * f)
    if th == "volcan":
        c.line([(70, 52), (76, 58), (72, 64)], t["outline"], w=1.2)
    return c


def _chasseur(t, th, f):
    c = Cv()
    dy = -3.0 * f
    c.poly([(34, 42), (18, 16 + dy), (46, 32)], fill=t["dark"], outline=t["outline"], w=1.8)
    c.poly([(86, 42), (102, 16 + dy), (74, 32)], fill=t["dark"], outline=t["outline"], w=1.8)
    c.poly([(60, 16), (90, 44), (84, 76), (60, 88), (36, 76), (30, 44)], fill=t["body"], outline=t["outline"], w=2.6)
    if th == "foret":
        _feuille(c, 22, 20 + dy, -2.5, 15, t)
        _feuille(c, 98, 20 + dy, -0.6, 15, t)
        c.line([(46, 66), (40, 74)], t["outline"], w=1.4)
        c.line([(74, 66), (80, 74)], t["outline"], w=1.4)
    elif th == "desert":
        c.line([(32, 40), (60, 30), (88, 40)], t["accent"], w=1.8)
        c.ci(60, 22 + dy * 0.5, 2.4, fill=t["accent"])
    else:
        c.line([(40, 38), (48, 48), (42, 58)], t["outline"], w=1.5)
        c.line([(78, 60), (72, 70), (78, 80)], t["outline"], w=1.5)
        _braise(c, 34, 24 + dy * 0.5, 2.2, t)
        _braise(c, 88, 22 + dy * 0.5, 2.0, t)
    c.rr(43, 46, 77, 62, 8, fill=t["visor"], outline=t["outline"], w=1.3)
    c.el(60, 54, 10, 5, fill=t["eye"])
    c.ci(60, 54, 2.6, fill=COR if th != "foret" else (170, 40, 80))
    c.poly([(50, 74), (55, 84), (60, 74)], fill=t["eye"])
    c.poly([(60, 74), (65, 84), (70, 74)], fill=t["eye"])
    c.poly([(60, 74), (68, 82), (60, 92), (52, 82)], fill=t["glow"])
    c.glow(60, 84, 14, t["glow_rgb"], 0.4 + 0.2 * f)
    c.poly([(44, 86), (53, 84), (49, 102), (38, 102)], fill=t["dark"], outline=t["outline"], w=1.6)
    c.poly([(76, 86), (67, 84), (71, 102), (82, 102)], fill=t["dark"], outline=t["outline"], w=1.6)
    return c


def _gardien(t, th, f):
    c = Cv()
    dy = -2.5 * f
    c.rr(12, 50, 42, 76, 9, fill=t["body"], outline=t["outline"], w=2.4)
    c.rr(78, 50, 108, 76, 9, fill=t["body"], outline=t["outline"], w=2.4)
    c.rr(24, 42, 96, 106, 15, fill=t["body"], outline=t["outline"], w=2.8)
    c.ci(20, 86, 8.5, fill=t["dark"], outline=t["outline"], w=2.0)
    c.ci(100, 86, 8.5, fill=t["dark"], outline=t["outline"], w=2.0)
    if th == "foret":
        _feuille(c, 50, 14 + dy, -2.5, 16, t)
        _feuille(c, 60, 12 + dy, -1.57, 16, t)
        _feuille(c, 70, 14 + dy, -0.6, 16, t)
        _feuille(c, 16, 16 + dy, -2.6, 13, t)
        _feuille(c, 104, 16 + dy, -0.5, 13, t)
    elif th == "desert":
        c.poly([(60, 28 + dy), (51, 13 + dy), (60, 19 + dy), (69, 13 + dy)], fill=t["accent"])
        c.rr(14, 58, 40, 63, 2, fill=t["accent"])
        c.rr(80, 58, 106, 63, 2, fill=t["accent"])
    else:
        c.poly([(60, 28 + dy), (50, 12 + dy), (60, 19 + dy), (70, 12 + dy)], fill=t["outline"])
        c.line([(16, 54), (23, 62), (18, 70)], t["outline"], w=1.5)
        c.line([(104, 54), (97, 62), (102, 70)], t["outline"], w=1.5)
        c.line([(32, 96), (38, 104)], t["outline"], w=1.4)
        _braise(c, 110, 46 + dy, 2.0, t)
    c.rr(38, 26, 82, 58, 11, fill=t["dark"], outline=t["outline"], w=2.2)
    c.rr(48, 37, 72, 50, 6, fill=t["visor"], outline=t["outline"], w=1.2)
    c.ci(55, 43.5, 3.0, fill=t["eye"])
    c.ci(65, 43.5, 3.0, fill=t["eye"])
    c.rr(44, 64, 76, 94, 7, fill=t["dark"], outline=t["glow"], w=2.0)
    c.poly([(60, 70), (68, 79), (60, 90), (52, 79)], fill=t["glow"])
    c.glow(60, 80, 20, t["glow_rgb"], 0.45 + 0.2 * f)
    return c


def render_ennemi_theme(theme, kind, frame=0, size=64):
    """Sprite d'ennemi 64×64 du monde `theme` pour `kind` (patrouilleur / chasseur / gardien), image A (0) ou B (1)."""
    t = THEMES[theme]
    if kind == "patrouilleur":
        return _patrouilleur(t, theme, frame).out(size)
    if kind == "chasseur":
        return _chasseur(t, theme, frame).out(size)
    return _gardien(t, theme, frame).out(size)


# ---------------------------------------------------------------------------
#  Obstacles
# ---------------------------------------------------------------------------
def render_pointes_theme(theme, state="repos", frame=0, size=64):
    """Pointes : 'repos' (rentrées), 'alerte' (sortie partielle + clignotement frame 0/1), 'sorti' (sorties)."""
    t = THEMES[theme]
    c = Cv()
    c.rr(12, 86, 108, 106, 6, fill=t["dark"], outline=t["outline"], w=2.0)
    if theme == "desert":
        for x in (24, 48, 72, 96):
            c.rr(x - 4, 94, x + 4, 100, 2, fill=t["accent"])
    for (x, tip_full) in ((26, 50), (49, 38), (71, 38), (94, 50)):
        if state == "repos":
            c.rr(x - 7, 80, x + 7, 88, 3, fill=t["body"], outline=t["outline"], w=1.6)
            c.ci(x, 84, 1.6, fill=t["outline"])
        else:
            tip = tip_full if state == "sorti" else tip_full + 30
            c.poly([(x - 8, 88), (x, tip), (x + 8, 88)], fill=t["body"], outline=t["outline"], w=1.6)
            tip_col = COR if state == "sorti" else ((255, 190, 110) if frame == 0 else (255, 236, 160))
            c.poly([(x - 4, tip + 12), (x, tip), (x + 4, tip + 12)], fill=tip_col)
            if theme == "foret":
                _feuille(c, x - 6, 84, -0.3, 9, t)
            elif theme == "volcan":
                _braise(c, x - 5, 82, 1.8, t)
    if state == "alerte":
        c.glow(60, 66, 34, (255, 190, 90), 0.35 + 0.35 * frame)
    elif state == "sorti":
        c.glow(60, 62, 34, (255, 90, 120), 0.3)
    return c.out(size)


def render_laser_theme(theme, on=True, frame=0, size=64):
    """Laser : émetteur mural à gauche + faisceau vers la droite (clignotement des tirets selon frame)."""
    t = THEMES[theme]
    c = Cv()
    c.rr(10, 42, 46, 82, 9, fill=t["dark"], outline=t["outline"], w=2.2)
    if theme == "foret":
        c.line([(16, 50), (22, 58), (16, 66)], t["outline"], w=1.4)
        c.ci(40, 47, 2.4, fill=t["accent"])
    elif theme == "desert":
        c.line([(16, 50), (40, 50)], t["accent"], w=1.6)
        c.line([(16, 74), (40, 74)], t["accent"], w=1.6)
        c.ci(40, 78, 2.2, fill=t["accent"])
    else:
        c.line([(16, 52), (22, 60), (16, 68)], t["outline"], w=1.5)
        c.line([(40, 48), (34, 56)], t["outline"], w=1.3)
    if on:
        c.ci(48, 62, 10, fill=(60, 20, 42), outline=COR, w=2.4)
        c.ci(48, 62, 4.6, fill=COR)
        c.glow(52, 62, 22, (255, 90, 110), 0.55)
        dec = 0 if frame == 0 else 4
        for x in (64 + dec, 84 + dec):
            c.line([(x, 62), (x + 10, 62)], COR, w=5.0)
            c.line([(x, 62), (x + 10, 62)], (255, 200, 210), w=1.6)
    else:
        c.ci(48, 62, 10, fill=(40, 18, 30), outline=(120, 48, 62), w=2.2)
        c.ci(48, 62, 4.2, fill=(150, 50, 62))
    return c.out(size)


def render_bloc_theme(theme, horizontal=True, size=64):
    """Bloc mobile (caisse / roche / bloc à chevrons du monde) — chevrons à l'horizontale ou à la verticale."""
    t = THEMES[theme]
    c = Cv()
    c.rr(14, 18, 106, 102, 9, fill=t["dark"], outline=t["outline"], w=2.4)
    c.rr(22, 26, 98, 94, 5, outline=t["outline"], w=1.2)
    for x in (36, 56, 76):
        c.line([(x, 42), (x + 14, 60), (x, 78)], t["glow"], w=4.2)
        c.line([(x, 42), (x + 14, 60), (x, 78)], t["leaf_hi"], w=1.2)
    if theme == "foret":
        _feuille(c, 22, 30, -2.5, 11, t)
        c.ci(60, 88, 2.4, fill=t["accent"])
    elif theme == "desert":
        _croissant(c, 26, 88, 5.0, t["accent"], t["dark"])
    else:
        _braise(c, 26, 88, 2.4, t)
        _braise(c, 94, 30, 2.0, t)
    for (x, y) in ((21, 25), (99, 25), (21, 95), (99, 95)):
        c.ci(x, y, 1.8, fill=t["outline"])
    img = c.out(size)
    if not horizontal:
        img = img.rotate(-90, resample=Image.BICUBIC)
    return img


def render_porte_theme(theme, open_=False, size=64):
    """Porte : poteaux + 3 barreaux d'énergie (fermée) ou barreaux éteints/écartés (ouverte)."""
    t = THEMES[theme]
    c = Cv()
    c.rr(6, 28, 22, 106, 5, fill=t["dark"], outline=t["outline"], w=2.0)
    c.rr(98, 28, 114, 106, 5, fill=t["dark"], outline=t["outline"], w=2.0)
    if theme == "foret":
        _feuille(c, 14, 26, -2.4, 11, t)
        _feuille(c, 106, 26, -0.7, 11, t)
    elif theme == "desert":
        c.ci(60, 36, 3.0, fill=t["accent"])
    else:
        _braise(c, 14, 20, 2.0, t)
        _braise(c, 106, 20, 2.0, t)
    if not open_:
        for y in (46, 64, 82):
            c.line([(22, y), (98, y)], t["glow"], w=5.0)
            c.line([(22, y), (98, y)], t["leaf_hi"], w=1.8)
            c.glow(60, y, 16, t["glow_rgb"], 0.35)
    else:
        dim = tuple(int(v * 0.32 + 20) for v in t["glow"])
        for y in (46, 64, 82):
            c.line([(22, y), (38, y)], dim, w=3.2)
            c.line([(82, y), (98, y)], dim, w=3.2)
    return c.out(size)


def render_levier_theme(theme, on=False, size=64):
    """Levier : poignée à gauche (repos) ou basculée à droite avec halo ambre (activé)."""
    t = THEMES[theme]
    c = Cv()
    c.poly([(26, 106), (94, 106), (84, 84), (36, 84)], fill=t["dark"], outline=t["outline"], w=2.0)
    c.rr(44, 88, 76, 99, 4, fill=(14, 10, 22))
    if theme == "foret":
        _feuille(c, 36, 82, -2.5, 12, t)
        _feuille(c, 84, 82, -0.6, 12, t)
    elif theme == "desert":
        c.rr(40, 92, 80, 96, 2, fill=t["accent"])
    else:
        _braise(c, 34, 80, 2.2, t)
    if on:
        c.line([(60, 92), (76, 46)], t["outline"], w=6.5)
        c.ci(78, 42, 9.0, fill=t["glow"] if theme == "volcan" else AMB, outline=(255, 244, 208), w=2.0)
        c.glow(78, 42, 20, (255, 200, 90), 0.6)
    else:
        c.line([(60, 92), (46, 48)], t["outline"], w=6.5)
        c.ci(44, 44, 8.5, fill=tuple(int(v * 0.62) for v in AMB), outline=(200, 170, 110), w=1.8)
    return c.out(size)


def main():
    # test rapide : planche de contrôle 3 thèmes × 8 sprites (non utilisée par le jeu)
    imgs = []
    for th in THEMES_ORDER:
        row = [render_ennemi_theme(th, k, 0) for k in ("patrouilleur", "chasseur", "gardien")]
        row += [render_pointes_theme(th, "sorti", 0), render_laser_theme(th, True, 0), render_bloc_theme(th, True),
                render_porte_theme(th, False), render_levier_theme(th, True)]
        imgs.append(row)
    sheet = Image.new("RGB", (8 * 70 + 10, 3 * 70 + 10), (10, 14, 30))
    for r, row in enumerate(imgs):
        for j, im in enumerate(row):
            sheet.paste(im.convert("RGB"), (10 + j * 70, 10 + r * 70), im.getchannel("A"))
    out = os.path.join(ROOT, "docs", "designs", "11-sprites", "_controle_64.png")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out)
    print("Controle sprites 64 :", out)


if __name__ == "__main__":
    main()
