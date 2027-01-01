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


# ---------------------------------------------------------------------------
#  BOSS de fin de monde (Forêt / Désert / Volcan) : 2 images A/B (128 px)
# ---------------------------------------------------------------------------
def _arc(c, cx, cy, r, a0, a1, color, w=3.0, steps=16):
    pts = []
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    c.line(pts, color, w=w)


def _boss_foret(t, f):
    """Gardien Sylvestre (Forêt) : colosse d'écorce et de mousse, bois de cerf feuillus."""
    c = Cv()
    dy = -3.5 * f
    c.rr(28, 102, 52, 116, 5, fill=t["dark"], outline=t["outline"], w=2.0)
    c.rr(68, 102, 92, 116, 5, fill=t["dark"], outline=t["outline"], w=2.0)
    c.rr(6, 72, 30, 96, 8, fill=t["body"], outline=t["outline"], w=2.2)
    c.rr(90, 72, 114, 96, 8, fill=t["body"], outline=t["outline"], w=2.2)
    c.rr(8, 48, 40, 78, 11, fill=t["dark"], outline=t["outline"], w=2.6)
    c.rr(80, 48, 112, 78, 11, fill=t["dark"], outline=t["outline"], w=2.6)
    c.rr(22, 46, 98, 110, 18, fill=t["body"], outline=t["outline"], w=3.0)
    c.rr(32, 52, 88, 104, 12, outline=t["outline"], w=1.0)
    # écorce
    c.line([(29, 58), (37, 66), (31, 76)], t["dark"], w=1.8)
    c.line([(91, 62), (85, 72), (92, 82)], t["dark"], w=1.8)
    c.line([(30, 98), (38, 104)], t["dark"], w=1.4)
    # feuilles sur les épaules
    for (x, y, a, sz) in ((12, 48, -2.5, 15), (22, 48, -1.9, 13), (108, 48, -0.64, 15), (98, 48, -1.2, 13)):
        _feuille(c, x, y, a, sz, t)
    # tête + bois
    c.rr(38, 26, 82, 58, 12, fill=t["dark"], outline=t["outline"], w=2.4)
    c.line([(60, 28), (60, 15 + dy)], t["outline"], w=2.6)
    c.line([(44, 28), (36, 17 + dy), (26, 12 + dy)], t["outline"], w=3.0)
    c.line([(76, 28), (84, 17 + dy), (94, 12 + dy)], t["outline"], w=3.0)
    for (x, y, a, sz) in ((26, 12 + dy, -2.5, 17), (26, 12 + dy, -1.5, 14), (94, 12 + dy, -0.64, 17),
                          (94, 12 + dy, -1.64, 14), (60, 15 + dy, -1.57, 16), (60, 15 + dy, -0.7, 13), (60, 15 + dy, -2.44, 13)):
        _feuille(c, x, y, a, sz, t)
    c.rr(47, 37, 73, 49, 6, fill=t["visor"], outline=t["outline"], w=1.3)
    c.ci(54, 43, 3.4, fill=t["eye"])
    c.ci(66, 43, 3.4, fill=t["eye"])
    # cœur de poitrine
    c.rr(44, 64, 76, 96, 8, fill=t["dark"], outline=t["glow"], w=2.2)
    c.poly([(60, 70), (69, 80), (60, 92), (51, 80)], fill=t["glow"])
    c.glow(60, 80, 24, t["glow_rgb"], 0.45 + 0.2 * f)
    if f:
        c.ci(18, 40, 2.2, fill=t["glow"])
        c.ci(104, 36, 1.8, fill=t["leaf_hi"])
    return c


def _boss_desert(t, f):
    """Gardien du Crépuscule (Désert) : pharaon d'ombre, croissant d'or et bandes dorées."""
    c = Cv()
    dy = -3.5 * f
    c.rr(28, 96, 92, 116, 10, fill=t["dark"], outline=t["outline"], w=2.2)
    c.rr(8, 76, 28, 96, 8, fill=t["dark"], outline=t["outline"], w=2.2)
    c.rr(92, 76, 112, 96, 8, fill=t["dark"], outline=t["outline"], w=2.2)
    c.rr(8, 48, 38, 74, 9, fill=t["body"], outline=t["outline"], w=2.6)
    c.rr(82, 48, 112, 74, 9, fill=t["body"], outline=t["outline"], w=2.6)
    c.rr(24, 46, 96, 104, 16, fill=t["body"], outline=t["outline"], w=3.0)
    # bandes dorées
    c.rr(12, 54, 34, 58, 2, fill=t["accent"])
    c.rr(86, 54, 108, 58, 2, fill=t["accent"])
    c.rr(92, 62, 108, 65, 1.5, fill=t["accent"])
    c.rr(28, 98, 92, 102, 2, fill=t["accent"])
    c.line([(28, 62), (44, 70)], t["accent"], w=1.4)
    c.line([(92, 62), (76, 70)], t["accent"], w=1.4)
    for (x, y) in ((40, 60), (80, 60), (60, 100)):
        c.ci(x, y, 1.6, fill=t["accent"])
    # tête + visière
    c.rr(38, 26, 82, 58, 12, fill=t["dark"], outline=t["outline"], w=2.4)
    c.rr(46, 37, 74, 49, 7, fill=t["visor"], outline=t["outline"], w=1.3)
    c.el(54, 43, 4.2, 2.6, fill=t["eye"])
    c.el(66, 43, 4.2, 2.6, fill=t["eye"])
    # croissant d'or (couronne) + pointes latérales
    _arc(c, 60, 27, 18, -165, -15, t["accent"], w=4.6)
    _arc(c, 40, 30 + dy * 0.6, 12, -175, -55, t["accent"], w=3.0)
    _arc(c, 80, 30 + dy * 0.6, 12, -125, -5, t["accent"], w=3.0)
    c.poly([(60, 4 + dy), (64, 10 + dy), (60, 16 + dy), (56, 10 + dy)], fill=t["accent"])
    c.glow(60, 10 + dy, 14, (255, 200, 110), 0.30 + 0.15 * f)
    # cœur de poitrine
    c.rr(44, 64, 76, 94, 8, fill=t["dark"], outline=t["glow"], w=2.2)
    c.poly([(60, 70), (68, 79), (60, 90), (52, 79)], fill=t["glow"])
    c.glow(60, 79, 24, t["glow_rgb"], 0.45 + 0.2 * f)
    if f:
        c.ci(16, 44, 1.8, fill=t["accent"])
        c.ci(104, 42, 1.6, fill=t["accent"])
    return c


def _boss_volcan(t, f):
    """Colosse de Lave (Volcan) : basalte massif, couronne de pics et fissures rougeoyantes."""
    c = Cv()
    dy = -3.0 * f
    c.rr(26, 102, 52, 116, 5, fill=t["dark"], outline=t["outline"], w=2.0)
    c.rr(68, 102, 94, 116, 5, fill=t["dark"], outline=t["outline"], w=2.0)
    c.rr(2, 74, 26, 98, 8, fill=t["dark"], outline=t["outline"], w=2.4)
    c.rr(94, 74, 118, 98, 8, fill=t["dark"], outline=t["outline"], w=2.4)
    c.rr(2, 46, 36, 80, 9, fill=t["body"], outline=t["outline"], w=3.2)
    c.rr(84, 46, 118, 80, 9, fill=t["body"], outline=t["outline"], w=3.2)
    c.rr(18, 42, 102, 112, 18, fill=t["body"], outline=t["outline"], w=3.4)
    # fissures de lave (torse, épaules, bras)
    for ligne in ([(24, 56), (33, 64), (25, 74), (35, 82)], [(96, 58), (87, 68), (95, 78), (85, 88)],
                  [(7, 54), (15, 62), (9, 71)], [(113, 56), (105, 64), (111, 73)], [(8, 84), (16, 90)]):
        c.line(ligne, t["outline"], w=2.6)
        c.line(ligne, t["glow"], w=1.0)
    # tête + visière + yeux fâchés
    c.rr(38, 26, 82, 58, 12, fill=t["dark"], outline=t["outline"], w=2.4)
    c.rr(46, 36, 74, 50, 6, fill=t["visor"], outline=t["outline"], w=1.3)
    c.poly([(50, 39), (58, 42), (58, 47), (50, 45)], fill=t["eye"])
    c.poly([(70, 39), (62, 42), (62, 47), (70, 45)], fill=t["eye"])
    # couronne de basalte (pics)
    c.poly([(42, 28), (35, 7 + dy * 0.4), (49, 20), (54, 2 + dy * 0.4), (60, 18), (66, 2 + dy * 0.4),
            (71, 20), (85, 7 + dy * 0.4), (78, 28)], fill=t["dark"], outline=t["outline"], w=2.4)
    c.poly([(54, 2 + dy * 0.4), (60, 18), (66, 2 + dy * 0.4)], fill=t["glow"])
    # cœur de poitrine + fissure qui descend
    c.rr(44, 64, 76, 96, 7, fill=t["dark"], outline=t["glow"], w=2.2)
    c.poly([(60, 70), (68, 80), (60, 92), (52, 80)], fill=t["glow"])
    c.line([(60, 96), (58, 103), (62, 110)], t["outline"], w=2.2)
    c.line([(60, 96), (58, 103), (62, 110)], t["glow"], w=0.9)
    c.glow(60, 80, 26, t["glow_rgb"], 0.50 + 0.2 * f)
    _braise(c, 112, 44, 2.4, t)
    _braise(c, 12, 42, 2.2, t)
    if f:
        _braise(c, 102, 36, 1.8, t)
        _braise(c, 20, 34, 1.6, t)
    return c


BOSS_FN = {"foret": _boss_foret, "desert": _boss_desert, "volcan": _boss_volcan}
BOSS_INFO = {
    "foret": dict(nom="Gardien Sylvestre", pv=3, invoc="2 Patrouilleurs", rythme="lent (0,60 s / case)"),
    "desert": dict(nom="Gardien du Crépuscule", pv=4, invoc="2 Chasseurs", rythme="vif (0,50 s / case)"),
    "volcan": dict(nom="Colosse de Lave", pv=5, invoc="1 Patrouilleur + 1 Gardien", rythme="charges (0,55 s puis pointe)"),
}




def render_boss_theme(theme, frame=0, size=128):
    """Boss du monde `theme` (foret / desert / volcan), image A (0) ou B (1)."""
    t = THEMES[theme]
    fn = {"foret": _boss_foret, "desert": _boss_desert, "volcan": _boss_volcan}[theme]
    return fn(t, frame).out(size)


# ---------------------------------------------------------------------------
#  Icônes d'armes (HUD) + cœurs d'armes (pickups)
# ---------------------------------------------------------------------------
COULEURS_ARMES = {"pistolet": (255, 214, 110), "givre": (140, 220, 255), "marteau": (255, 150, 70)}


def render_icone_arme(kind, size=64):
    """Icône d'arme (transparente) : Pistolet = éclair doré, Givre = flocon, Marteau = ondes."""
    s = size * 4
    im = Image.new("RGBA", (s, s), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    c = s / 2.0
    col = COULEURS_ARMES[kind] + (255,)
    if kind == "pistolet":
        d.line([(s * 0.14, c), (s * 0.86, c)], fill=col, width=max(2, int(s * 0.09)))
        d.polygon([(s * 0.86, c), (s * 0.62, c - s * 0.17), (s * 0.66, c), (s * 0.62, c + s * 0.17)], fill=col)
        d.ellipse([s * 0.08, c - s * 0.08, s * 0.26, c + s * 0.08], fill=(255, 248, 220, 255))
    elif kind == "givre":
        for k in range(6):
            a = k * math.pi / 3
            x1, y1 = c + math.cos(a) * s * 0.40, c + math.sin(a) * s * 0.40
            d.line([(c, c), (x1, y1)], fill=col, width=max(2, int(s * 0.055)))
            bx, by = c + math.cos(a) * s * 0.26, c + math.sin(a) * s * 0.26
            for da in (0.6, -0.6):
                d.line([(bx, by), (bx + math.cos(a + da) * s * 0.13, by + math.sin(a + da) * s * 0.13)],
                       fill=col, width=max(2, int(s * 0.045)))
        d.ellipse([c - s * 0.08, c - s * 0.08, c + s * 0.08, c + s * 0.08], fill=(240, 252, 255, 255))
    else:  # marteau : ondes
        for r, w in ((s * 0.42, 0.07), (s * 0.30, 0.08), (s * 0.18, 0.09)):
            d.arc([c - r, c - r, c + r, c + r], -60, 60, fill=col, width=max(2, int(s * w)))
        d.ellipse([c - s * 0.09, c - s * 0.09, c + s * 0.09, c + s * 0.09], fill=(255, 236, 200, 255))
    return im.resize((size, size), Image.LANCZOS)


def render_coeur_arme(kind, size=64):
    """Cœur d'arme (pickup) : cœur coloré (or / bleu glacé / orange) avec contour sombre et glyphe."""
    S2 = 4
    W = 64 * S2
    col = COULEURS_ARMES[kind]
    img = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    def coeur(scale, colr, dy=0.0):
        P = lambda x, y: ((32 + (x - 32) * scale) * S2, (32 + dy + (y - 32) * scale) * S2)
        r = 13.0 * scale * S2
        for cx, cy in ((21.0, 26.0), (43.0, 26.0)):
            px, py = P(cx, cy)
            d.ellipse([px - r, py - r, px + r, py + r], fill=colr)
        d.polygon([P(9.5, 31.0), P(54.5, 31.0), P(32.0, 56.5)], fill=colr)

    coeur(1.20, (6, 10, 22, 255), dy=1.2)
    coeur(1.0, col + (255,))
    hl = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    ImageDraw.Draw(hl).ellipse([19.5 * S2, 17.5 * S2, 26.5 * S2, 22.5 * S2], fill=(255, 255, 255, 165))
    img.alpha_composite(hl)
    d = ImageDraw.Draw(img)
    g = (28, 20, 10, 235)
    wv = max(2, int(2.2 * S2))
    if kind == "pistolet":  # éclair
        d.polygon([(32 * S2, 26 * S2), (40 * S2, 26 * S2), (35 * S2, 32 * S2), (41 * S2, 32 * S2),
                   (28 * S2, 44 * S2), (32 * S2, 35 * S2), (27 * S2, 35 * S2)], fill=g)
    elif kind == "givre":  # flocon
        for k in range(3):
            a = k * math.pi / 3 + 0.3
            d.line([((32 - math.cos(a) * 9) * S2, (35 - math.sin(a) * 9) * S2),
                    ((32 + math.cos(a) * 9) * S2, (35 + math.sin(a) * 9) * S2)], fill=g, width=wv)
        d.ellipse([(32 - 2.4) * S2, (35 - 2.4) * S2, (32 + 2.4) * S2, (35 + 2.4) * S2], fill=g)
    else:  # marteau : ondes
        for r in (5.0, 9.0):
            d.arc([(32 - r) * S2, (35 - r) * S2, (32 + r) * S2, (35 + r) * S2], -70, 70, fill=g, width=wv)
        d.ellipse([(32 - 2.6) * S2, (35 - 2.6) * S2, (32 + 2.6) * S2, (35 + 2.6) * S2], fill=g)
    return img.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------------------
#  Clés (objets à collecter pour ouvrir le portail) & pickups d'armes (identité propre)
# ---------------------------------------------------------------------------
CLES_PAL = {
    "foret": dict(corps=(86, 200, 130), clair=(190, 255, 205), sombre=(30, 90, 60), contour=(8, 22, 16), halo=(120, 240, 170)),
    "desert": dict(corps=(255, 206, 110), clair=(255, 242, 196), sombre=(150, 96, 40), contour=(44, 18, 30), halo=(255, 200, 110)),
    "volcan": dict(corps=(255, 150, 70), clair=(255, 220, 156), sombre=(120, 50, 30), contour=(26, 10, 8), halo=(255, 140, 60)),
    "hud": dict(corps=(255, 214, 110), clair=(255, 244, 200), sombre=(150, 100, 40), contour=(30, 18, 10), halo=(255, 214, 110)),
}


def _etoile4(d, x, y, r, col, S, alpha=1.0):
    a = int(255 * alpha)
    pts = []
    for k in range(8):
        ang = k * math.pi / 4.0
        rr = r if k % 2 == 0 else r * 0.34
        pts.append(((x + math.cos(ang) * rr) * S, (y + math.sin(ang) * rr) * S))
    d.polygon(pts, fill=col + (a,))


def _feuille_poly(cx, cy, r, ang):
    pts = []
    ca, sa = math.cos(ang), math.sin(ang)
    for k in range(12):
        u = k / 11.0
        w = (1 - abs(2 * u - 1)) * r * 0.55
        pts.append((u * r * 1.9, w))
    for k in range(12):
        u = 1 - k / 11.0
        w = (1 - abs(2 * u - 1)) * r * 0.55
        pts.append((u * r * 1.9, -w))
    return [(cx + px * ca - py * sa - r * 0.95 * ca, cy + px * sa + py * ca - r * 0.95 * sa) for px, py in pts]


def render_cle_theme(theme="foret", frame=0, size=64):
    """Clé à collecter (thème foret / desert / volcan, ou « hud » pour l'icône du HUD), image A (0) ou B (1)."""
    p = CLES_PAL.get(theme, CLES_PAL["foret"])
    S = 6
    W = 64 * S
    lay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)

    def key(col_edge, grow=0.0):
        r = 10.6 + grow
        cx, cy = 16.0, 32.0
        d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], outline=col_edge,
                  width=int((4.8 + grow * 1.6) * S))
        x0, x1 = cx + r - 1.0, 58.0 + grow
        d.rounded_rectangle([x0 * S, (cy - 2.7 - grow * 0.5) * S, x1 * S, (cy + 2.7 + grow * 0.5) * S],
                            radius=int((2.3 + grow * 0.5) * S), fill=col_edge)
        d.rounded_rectangle([(42.0 - grow * 0.5) * S, cy * S, (46.6 + grow * 0.5) * S, (cy + 10.0 + grow) * S],
                            radius=int(1.5 * S), fill=col_edge)
        d.rounded_rectangle([(50.0 - grow * 0.5) * S, cy * S, (54.0 + grow * 0.5) * S, (cy + 7.0 + grow) * S],
                            radius=int(1.5 * S), fill=col_edge)

    key(p["contour"], grow=1.7)
    key(p["corps"], grow=0.0)
    d.line([(27 * S, 31.4 * S), (57 * S, 31.4 * S)], fill=p["clair"], width=int(1.1 * S))
    d.arc([(16 - 10.0) * S, (32 - 10.0) * S, (16 + 10.0) * S, (32 + 10.0) * S], 195, 262, fill=p["clair"], width=int(1.4 * S))
    if theme == "foret":
        d.polygon([(x * S, y * S) for x, y in _feuille_poly(16.2, 32.0, 6.4, -0.55)], fill=(140, 240, 175))
        d.line([(11.6 * S, 33.4 * S), (20.4 * S, 30.4 * S)], fill=(20, 70, 46), width=int(0.8 * S))
        d.polygon([(x * S, y * S) for x, y in _feuille_poly(10.2, 24.2, 4.6, -1.9)], fill=(120, 240, 170))
    elif theme == "desert":
        d.arc([(16 - 5.8) * S, (32 - 5.8) * S, (16 + 5.8) * S, (32 + 5.8) * S], 40, 262, fill=p["clair"], width=int(2.2 * S))
        _etoile4(d, 32.0, 24.0, 2.6, p["clair"], S)
    elif theme == "volcan":
        d.polygon([(16 * S, 26.4 * S), (21.6 * S, 32 * S), (16 * S, 37.6 * S), (10.4 * S, 32 * S)], fill=p["clair"])
        d.ellipse([(16 - 2.2) * S, (32 - 2.2) * S, (16 + 2.2) * S, (32 + 2.2) * S], fill=(255, 240, 200, 255))
        d.line([(36.5 * S, 30.2 * S), (39.0 * S, 32.0 * S), (36.5 * S, 33.8 * S)], fill=p["clair"], width=int(1.0 * S))
        d.line([(47.5 * S, 29.8 * S), (50.0 * S, 32.0 * S)], fill=p["clair"], width=int(1.0 * S))
    else:  # hud : simple losange
        d.polygon([(16 * S, 27.0 * S), (21.0 * S, 32 * S), (16 * S, 37.0 * S), (11.0 * S, 32 * S)], fill=p["clair"])
    if frame == 0:
        _etoile4(d, 45.0, 16.0, 3.2, p["clair"], S)
        _etoile4(d, 18.0, 50.0, 2.2, p["clair"], S, 0.8)
    else:
        _etoile4(d, 43.5, 13.5, 4.0, p["clair"], S)
        _etoile4(d, 20.5, 51.5, 2.8, p["clair"], S, 0.9)
        _etoile4(d, 52.0, 36.0, 2.2, p["clair"], S, 0.8)
    ang = -34.0 + (2.5 if frame == 1 else 0.0)
    lay = lay.rotate(ang, resample=Image.BICUBIC, center=(W / 2.0, W / 2.0))
    small = lay.resize((size, size), Image.LANCZOS)
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    halo(glow, size / 2.0, size / 2.0, int(size * 0.46), p["halo"], 0.42 + 0.16 * frame)
    return Image.alpha_composite(glow, small)


def render_pickup_arme(kind="pistolet", frame=0, size=64):
    """Pickup d'arme à identité propre (plus de cœur) : Pistolet = Éclair doré, Givre = Nuage de givre,
    Marteau = Orbe de choc. Image A (0) ou B (1)."""
    S = 6
    W = 64 * S
    lay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if kind == "pistolet":
        col, hi_, halo_c = (255, 214, 110), (255, 248, 214), (255, 214, 110)

        def star(r, colr, k=0.42):
            pts = []
            for i in range(8):
                ang = i * math.pi / 4.0 - math.pi / 2.0
                rr = r if i % 2 == 0 else r * k
                pts.append(((32 + math.cos(ang) * rr) * S, (32 + math.sin(ang) * rr) * S))
            d.polygon(pts, fill=colr)
        star(30.0, (8, 12, 24), 0.46)
        star(25.0, col, 0.44)
        star(14.0, hi_, 0.56)
        d.polygon([(34.5 * S, 13.5 * S), (40.5 * S, 13.5 * S), (36.0 * S, 26.5 * S), (42.0 * S, 26.5 * S),
                   (27.5 * S, 50.5 * S), (31.5 * S, 34.0 * S), (26.0 * S, 34.0 * S)], fill=(70, 40, 6, 255))
        for (x, y, r) in (((50, 18, 2.8), (14, 26, 2.2), (48, 48, 2.4)) if frame == 0 else ((51, 16, 3.2), (13, 24, 2.8), (50, 50, 2.8))):
            _etoile4(d, x, y, r, hi_, S)
    elif kind == "givre":
        col, hi_, halo_c, edge = (176, 224, 255), (236, 250, 255), (140, 220, 255), (10, 22, 44)
        for (cx, cy, r) in ((22, 30, 12.8), (32, 24, 15.3), (43, 30, 12.8)):
            d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=edge)
        d.rounded_rectangle([10.2 * S, 28.6 * S, 51.8 * S, 44.8 * S], radius=int(9.8 * S), fill=edge)
        for (cx, cy, r) in ((22, 30, 11), (32, 24, 13.5), (43, 30, 11)):
            d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=col)
        d.rounded_rectangle([12 * S, 30 * S, 50 * S, 43 * S], radius=int(8 * S), fill=col)
        d.ellipse([23 * S, 34 * S, 43 * S, 41 * S], fill=(150, 205, 245, 255))
        d.ellipse([24 * S, 17 * S, 38 * S, 27 * S], fill=hi_)
        fx, fy = 32.0, 33.0
        for k in range(6):
            ang = k * math.pi / 3.0
            d.line([(fx * S, fy * S), ((fx + math.cos(ang) * 6.4) * S, (fy + math.sin(ang) * 6.4) * S)],
                   fill=(40, 96, 156), width=int(1.6 * S))
        for (x, y, r) in (((20, 50, 2.6), (33, 54, 3.0), (47, 49, 2.4)) if frame == 0 else ((18, 51, 3.0), (34, 55, 2.6), (48, 50, 2.8))):
            for k in range(3):
                ang = k * math.pi / 3.0
                d.line([((x - math.cos(ang) * r) * S, (y - math.sin(ang) * r) * S),
                        ((x + math.cos(ang) * r) * S, (y + math.sin(ang) * r) * S)], fill=(210, 240, 255), width=int(1.1 * S))
    else:
        col, hi_, halo_c, edge = (62, 32, 26), (255, 220, 156), (255, 140, 60), (8, 4, 4)
        d.ellipse([9 * S, 13 * S, 55 * S, 59 * S], fill=edge)
        d.ellipse([12 * S, 16 * S, 52 * S, 56 * S], fill=col)
        d.arc([14 * S, 18 * S, 50 * S, 54 * S], 200, 280, fill=(96, 52, 40), width=int(2.0 * S))
        for rr, w, a in ((8.0, 2.6, 235), (14.0, 2.2, 180), (19.5, 1.8, 130)):
            d.arc([(32 - rr) * S, (36 - rr) * S, (32 + rr) * S, (36 + rr) * S], -62, 62, fill=halo_c + (a,), width=int(w * S))
        d.ellipse([26.5 * S, 30.5 * S, 37.5 * S, 41.5 * S], fill=(255, 150, 70, 255))
        d.ellipse([29.2 * S, 33.2 * S, 34.8 * S, 38.8 * S], fill=(255, 236, 190, 255))
        d.line([(22 * S, 26 * S), (27 * S, 30 * S), (24 * S, 35 * S)], fill=halo_c, width=int(1.8 * S))
        d.line([(44 * S, 43 * S), (40 * S, 40 * S), (43 * S, 35 * S)], fill=halo_c, width=int(1.8 * S))
        if frame == 1:
            _etoile4(d, 50.0, 20.0, 3.0, hi_, S)
            _etoile4(d, 15.0, 46.0, 2.2, hi_, S, 0.8)
    small = lay.resize((size, size), Image.LANCZOS)
    glow = Image.new("RGBA", (size, size), (0, 0, 0, 0))
    halo(glow, size / 2.0, size / 2.0, int(size * 0.46), halo_c, 0.34 + 0.14 * frame)
    return Image.alpha_composite(glow, small)
