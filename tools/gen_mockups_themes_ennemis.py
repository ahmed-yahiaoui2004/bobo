# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — ENNEMIS & OBSTACLES adaptés à chaque monde (style « Ombres néon »).
  Monde 1 · AUBE (Forêt)   : ombres sylvestres (vert mousse, feuilles, lucioles)
  Monde 2 · CRÉPUSCULE (Désert) : ombres du désert (prune, or, rose)
  Monde 3 · ÉCLIPSE (Volcan) : ombres de lave (basalte, braises, fissures)
Génère docs/designs/11-ennemis-obstacles-par-monde.png (+ sprites dans docs/designs/11-sprites/).
Usage : python tools/gen_mockups_themes_ennemis.py
"""
import os
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = r"C:\Windows\Fonts"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")
OUT_SPR = os.path.join(OUT, "11-sprites")
S = 2

TEXT = (232, 245, 255)
MUTED = (150, 168, 200)
IVOIRE = (238, 248, 255)
COR = (255, 92, 122)   # couleur « danger » conservée (pointes, laser) pour la lisibilité
AMB = (255, 200, 87)


def font(size, bold=True):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), int(round(size)))
    except Exception:
        return ImageFont.load_default()


def halo(img, cx, cy, r, color, strength=0.5, power=1.8):
    r = int(r)
    if r < 2:
        return
    size = 2 * r
    m = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(m)
    pas = 32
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

    def out(self, size=120):
        return self.img.resize((size, size), Image.LANCZOS)


# --- palettes par monde -----------------------------------------------------
THEMES = {
    "foret": dict(
        nom="Forêt", monde="MONDE 1 · AUBE", col=(255, 199, 87),
        body=(30, 56, 46), dark=(16, 34, 28), outline=(86, 214, 138), visor=(10, 24, 20),
        eye=IVOIRE, glow=(255, 214, 120), glow_rgb=(255, 200, 110), accent=(120, 240, 170),
        leaf=(96, 214, 130), leaf_hi=(186, 255, 200),
        desc="Ombres sylvestres : corps vert mousse, liserés émeraude, feuilles sur les antennes et épaulières, lucioles ambrées.",
    ),
    "desert": dict(
        nom="Désert", monde="MONDE 2 · CRÉPUSCULE", col=(255, 92, 194),
        body=(66, 34, 66), dark=(34, 16, 40), outline=(255, 110, 170), visor=(24, 10, 30),
        eye=(255, 240, 250), glow=(255, 200, 100), glow_rgb=(255, 180, 100), accent=(255, 206, 110),
        leaf=(255, 150, 200), leaf_hi=(255, 214, 236),
        desc="Ombres du désert : prune et sable, liserés rose vif, ornements dorés (croissants, anneaux), soleil bas.",
    ),
    "volcan": dict(
        nom="Volcan", monde="MONDE 3 · ÉCLIPSE", col=(163, 133, 255),
        body=(58, 28, 28), dark=(28, 12, 14), outline=(255, 132, 62), visor=(20, 8, 8),
        eye=(255, 240, 214), glow=(255, 150, 60), glow_rgb=(255, 140, 60), accent=(255, 170, 70),
        leaf=(255, 140, 60), leaf_hi=(255, 216, 140),
        desc="Ombres de lave : basalte sombre, liserés orange incandescents, fissures et braises, cœur de lave.",
    ),
}


def feuille(c, x, y, ang, taille, t):
    """Petite feuille (ellipse inclinée approximée par un polygone) pour le thème forêt."""
    pts = []
    for k in range(12):
        u = k / 11.0
        w = (1 - abs(2 * u - 1)) * taille * 0.42
        pts.append((x + u * taille, y + w))
    for k in range(12):
        u = 1 - k / 11.0
        w = (1 - abs(2 * u - 1)) * taille * 0.42
        pts.append((x + u * taille, y - w))
    # rotation
    import math
    ca, sa = math.cos(ang), math.sin(ang)
    rp = [(x + (px - x) * ca - (py - y) * sa, y + (px - x) * sa + (py - y) * ca) for px, py in pts]
    c.poly(rp, fill=t["leaf"], outline=t["leaf_hi"], w=0.8)


def croissant(c, x, y, r, col, bg):
    c.ci(x, y, r, fill=col)
    c.ci(x + r * 0.42, y - r * 0.18, r * 0.82, fill=bg)


def braise(c, x, y, r, t):
    c.ci(x, y, r, fill=t["accent"])
    c.ci(x, y, r * 0.5, fill=(255, 236, 190))


# ---------------------------------------------------------------------------
#  Ennemis (style « Ombres néon » adapté au monde)
# ---------------------------------------------------------------------------
def patrouilleur(t, th):
    c = Cv()
    c.rr(43, 94, 56, 106, 4, fill=t["dark"], outline=t["outline"], w=1.6)
    c.rr(64, 94, 77, 106, 4, fill=t["dark"], outline=t["outline"], w=1.6)
    c.rr(20, 62, 32, 80, 5, fill=t["dark"], outline=t["outline"], w=1.8)
    c.rr(88, 62, 100, 80, 5, fill=t["dark"], outline=t["outline"], w=1.8)
    c.rr(29, 50, 91, 98, 17, fill=t["body"], outline=t["outline"], w=2.6)
    if th == "foret":
        c.line([(26, 64), (20, 52)], t["outline"], w=2.0)
        feuille(c, 20, 52, -2.2, 15, t)
        feuille(c, 20, 52, -0.9, 13, t)
        c.ci(60, 90, 5.5, fill=t["glow"])
    elif th == "desert":
        c.ci(60, 90, 5.5, fill=t["glow"])
        croissant(c, 60, 90, 4.2, t["accent"], t["body"]) if False else None
        c.rr(40, 86, 80, 90, 2, fill=t["accent"])
    else:
        c.ci(60, 90, 5.5, fill=t["glow"])
        c.line([(36, 62), (42, 70), (38, 78)], t["outline"], w=1.4)
        c.line([(84, 86), (78, 92)], t["outline"], w=1.4)
    c.line([(60, 50), (60, 38)], t["outline"], w=2.2)
    c.ci(60, 34, 4.2, fill=t["glow"])
    c.glow(60, 34, 12, t["glow_rgb"], 0.6)
    if th == "foret":
        feuille(c, 60, 30, -1.57, 14, t)
        feuille(c, 60, 30, -0.45, 11, t)
    elif th == "desert":
        for a in ((-2.5, -1.6, -0.7)):
            c.line([(60, 34), (60 + 9 * __import__("math").cos(a), 34 + 9 * __import__("math").sin(a))], t["accent"], w=1.4)
    c.rr(40, 60, 80, 82, 10, fill=t["visor"], outline=t["outline"], w=1.3)
    c.ci(50, 71, 4.2, fill=t["eye"])
    c.ci(70, 71, 4.2, fill=t["eye"])
    c.glow(60, 90, 13, t["glow_rgb"], 0.5)
    if th == "volcan":
        c.line([(70, 52), (76, 58), (72, 64)], t["outline"], w=1.2)
    return c.out()


def chasseur(t, th):
    c = Cv()
    c.poly([(34, 42), (18, 16), (46, 32)], fill=t["dark"], outline=t["outline"], w=1.8)
    c.poly([(86, 42), (102, 16), (74, 32)], fill=t["dark"], outline=t["outline"], w=1.8)
    c.poly([(60, 16), (90, 44), (84, 76), (60, 88), (36, 76), (30, 44)], fill=t["body"], outline=t["outline"], w=2.6)
    if th == "foret":
        feuille(c, 22, 20, -2.5, 15, t)
        feuille(c, 98, 20, -0.6, 15, t)
        c.line([(46, 66), (40, 74)], t["outline"], w=1.4)
        c.line([(74, 66), (80, 74)], t["outline"], w=1.4)
    elif th == "desert":
        c.line([(32, 40), (60, 30), (88, 40)], t["accent"], w=1.8)
        c.ci(60, 22, 2.4, fill=t["accent"])
    else:
        c.line([(40, 38), (48, 48), (42, 58)], t["outline"], w=1.5)
        c.line([(78, 60), (72, 70), (78, 80)], t["outline"], w=1.5)
        braise(c, 34, 24, 2.2, t)
        braise(c, 88, 22, 2.0, t)
    c.rr(43, 46, 77, 62, 8, fill=t["visor"], outline=t["outline"], w=1.3)
    c.el(60, 54, 10, 5, fill=t["eye"])
    c.ci(60, 54, 2.6, fill=COR if th != "foret" else (170, 40, 80))
    c.poly([(50, 74), (55, 84), (60, 74)], fill=t["eye"])
    c.poly([(60, 74), (65, 84), (70, 74)], fill=t["eye"])
    c.poly([(60, 74), (68, 82), (60, 92), (52, 82)], fill=t["glow"])
    c.glow(60, 84, 14, t["glow_rgb"], 0.5)
    c.poly([(44, 86), (53, 84), (49, 102), (38, 102)], fill=t["dark"], outline=t["outline"], w=1.6)
    c.poly([(76, 86), (67, 84), (71, 102), (82, 102)], fill=t["dark"], outline=t["outline"], w=1.6)
    return c.out()


def gardien(t, th):
    c = Cv()
    c.rr(12, 50, 42, 76, 9, fill=t["body"], outline=t["outline"], w=2.4)
    c.rr(78, 50, 108, 76, 9, fill=t["body"], outline=t["outline"], w=2.4)
    c.rr(24, 42, 96, 106, 15, fill=t["body"], outline=t["outline"], w=2.8)
    c.ci(20, 86, 8.5, fill=t["dark"], outline=t["outline"], w=2.0)
    c.ci(100, 86, 8.5, fill=t["dark"], outline=t["outline"], w=2.0)
    if th == "foret":
        feuille(c, 50, 14, -2.5, 16, t)
        feuille(c, 60, 12, -1.57, 16, t)
        feuille(c, 70, 14, -0.6, 16, t)
        feuille(c, 16, 16, -2.6, 13, t)
        feuille(c, 104, 16, -0.5, 13, t)
        c.ci(60, 80, 5.5, fill=t["glow"])
    elif th == "desert":
        c.poly([(60, 28), (51, 13), (60, 19), (69, 13)], fill=t["accent"])
        c.rr(14, 58, 40, 63, 2, fill=t["accent"])
        c.rr(80, 58, 106, 63, 2, fill=t["accent"])
        c.poly([(60, 70), (68, 79), (60, 90), (52, 79)], fill=t["glow"])
    else:
        c.poly([(60, 28), (50, 12), (60, 19), (70, 12)], fill=t["outline"])
        c.line([(16, 54), (23, 62), (18, 70)], t["outline"], w=1.5)
        c.line([(104, 54), (97, 62), (102, 70)], t["outline"], w=1.5)
        c.line([(32, 96), (38, 104)], t["outline"], w=1.4)
        c.poly([(60, 70), (68, 79), (60, 90), (52, 79)], fill=t["glow"])
        braise(c, 110, 46, 2.0, t)
    c.rr(38, 26, 82, 58, 11, fill=t["dark"], outline=t["outline"], w=2.2)
    c.rr(48, 37, 72, 50, 6, fill=t["visor"], outline=t["outline"], w=1.2)
    c.ci(55, 43.5, 3.0, fill=t["eye"])
    c.ci(65, 43.5, 3.0, fill=t["eye"])
    c.rr(44, 64, 76, 94, 7, fill=t["dark"], outline=t["glow"], w=2.0)
    if th == "foret":
        c.poly([(60, 70), (68, 79), (60, 90), (52, 79)], fill=t["glow"])
    c.glow(60, 80, 20, t["glow_rgb"], 0.55)
    return c.out()


# ---------------------------------------------------------------------------
#  Obstacles adaptés (danger = corail conservé ; le reste suit le monde)
# ---------------------------------------------------------------------------
def pointes(t, th):
    c = Cv()
    c.rr(12, 86, 108, 106, 6, fill=t["dark"], outline=t["outline"], w=2.0)
    if th == "desert":
        for x in (24, 48, 72, 96):
            c.rr(x - 4, 94, x + 4, 100, 2, fill=t["accent"])
    for (x, tip) in ((26, 50), (49, 38), (71, 38), (94, 50)):
        c.poly([(x - 8, 88), (x, tip), (x + 8, 88)], fill=t["body"], outline=t["outline"], w=1.6)
        c.poly([(x - 4, tip + 12), (x, tip), (x + 4, tip + 12)], fill=COR)
        if th == "foret":
            feuille(c, x - 6, 84, -0.3, 9, t)
        elif th == "volcan":
            braise(c, x - 5, 82, 1.8, t)
    c.glow(60, 62, 34, (255, 90, 120), 0.25)
    return c.out()


def laser(t, th):
    c = Cv()
    c.rr(10, 42, 46, 82, 9, fill=t["dark"], outline=t["outline"], w=2.2)
    if th == "foret":
        c.line([(16, 50), (22, 58), (16, 66)], t["outline"], w=1.4)
        c.ci(40, 47, 2.4, fill=t["accent"])
    elif th == "desert":
        c.line([(16, 50), (40, 50)], t["accent"], w=1.6)
        c.line([(16, 74), (40, 74)], t["accent"], w=1.6)
        c.ci(40, 78, 2.2, fill=t["accent"])
    else:
        c.line([(16, 52), (22, 60), (16, 68)], t["outline"], w=1.5)
        c.line([(40, 48), (34, 56)], t["outline"], w=1.3)
    c.ci(48, 62, 10, fill=(60, 20, 42), outline=COR, w=2.4)
    c.ci(48, 62, 4.6, fill=COR)
    c.glow(52, 62, 22, (255, 90, 110), 0.55)
    for x in (64, 82, 100):
        c.line([(x, 62), (x + 10, 62)], COR, w=5.0)
        c.line([(x, 62), (x + 10, 62)], (255, 200, 210), w=1.6)
    return c.out()


def bloc(t, th):
    c = Cv()
    c.rr(14, 18, 106, 102, 9, fill=t["dark"], outline=t["outline"], w=2.4)
    c.rr(22, 26, 98, 94, 5, outline=t["outline"], w=1.2)
    for x in (36, 56, 76):
        c.line([(x, 42), (x + 14, 60), (x, 78)], t["glow"], w=4.2)
        c.line([(x, 42), (x + 14, 60), (x, 78)], t["leaf_hi"], w=1.2)
    if th == "foret":
        feuille(c, 22, 30, -2.5, 11, t)
        c.ci(60, 88, 2.4, fill=t["accent"])
    elif th == "desert":
        croissant(c, 26, 88, 5.0, t["accent"], t["dark"])
    else:
        braise(c, 26, 88, 2.4, t)
        braise(c, 94, 30, 2.0, t)
    for (x, y) in ((21, 25), (99, 25), (21, 95), (99, 95)):
        c.ci(x, y, 1.8, fill=t["outline"])
    return c.out()


def porte(t, th):
    c = Cv()
    c.rr(6, 28, 22, 106, 5, fill=t["dark"], outline=t["outline"], w=2.0)
    c.rr(98, 28, 114, 106, 5, fill=t["dark"], outline=t["outline"], w=2.0)
    for y in (46, 64, 82):
        c.line([(22, y), (98, y)], t["glow"], w=5.0)
        c.line([(22, y), (98, y)], t["leaf_hi"], w=1.8)
        c.glow(60, y, 16, t["glow_rgb"], 0.35)
    if th == "foret":
        feuille(c, 14, 26, -2.4, 11, t)
        feuille(c, 106, 26, -0.7, 11, t)
    elif th == "desert":
        croissant(c, 60, 33, 4.2, t["accent"], (0, 0, 0, 0)) if False else c.ci(60, 36, 3.0, fill=t["accent"])
    else:
        braise(c, 14, 20, 2.0, t)
        braise(c, 106, 20, 2.0, t)
    return c.out()


def levier(t, th):
    c = Cv()
    c.poly([(26, 106), (94, 106), (84, 84), (36, 84)], fill=t["dark"], outline=t["outline"], w=2.0)
    c.rr(44, 88, 76, 99, 4, fill=(14, 10, 22))
    c.line([(60, 92), (74, 46)], t["outline"], w=6.5)
    c.ci(76, 42, 8.5, fill=AMB if th != "volcan" else t["glow"], outline=(255, 244, 208), w=2.0)
    c.glow(76, 42, 17, (255, 200, 90), 0.5)
    if th == "foret":
        feuille(c, 36, 82, -2.5, 12, t)
        feuille(c, 84, 82, -0.6, 12, t)
    elif th == "desert":
        c.rr(40, 92, 80, 96, 2, fill=t["accent"])
    else:
        braise(c, 34, 80, 2.2, t)
    return c.out()


ITEMS = [("Patrouilleur", patrouilleur), ("Chasseur", chasseur), ("Gardien", gardien), ("Pointes", pointes),
         ("Laser", laser), ("Bloc mobile", bloc), ("Porte", porte), ("Levier", levier)]
ORDER = ["foret", "desert", "volcan"]


def composer(imgs):
    W = 640
    cell_w = 150
    cell_h = 120
    haut = 96
    bloc_h = 46 + 2 * (cell_h + 28) + 14
    H = haut + 3 * bloc_h + 12
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((24, 44), "BOBO  ·  Ennemis & obstacles adaptés à chaque monde", font=font(22), fill=TEXT, anchor="ls")
    d.text((24, 74), "Style « Ombres néon » décliné pour Forêt / Désert / Volcan — même gameplay, mêmes hitbox.",
           font=font(12.5, False), fill=MUTED, anchor="ls")
    for r, th in enumerate(ORDER):
        t = THEMES[th]
        y0 = haut + r * bloc_h
        col = t["col"]
        d.rounded_rectangle([20, y0, W - 20, y0 + bloc_h - 10], radius=16, fill=(14, 19, 40), outline=col, width=2)
        d.text((36, y0 + 22), t["monde"], font=font(13), fill=col, anchor="ls")
        d.text((36, y0 + 40), t["nom"], font=font(21), fill=TEXT, anchor="ls")
        # description à droite de l'en-tête (2 lignes max)
        mots, lignes, cur = t["desc"].split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(11.5, False)) > 360 and cur:
                lignes.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            lignes.append(cur)
        for li, l in enumerate(lignes[:2]):
            d.text((200, y0 + 20 + li * 14), l, font=font(11.5, False), fill=(168, 184, 214), anchor="ls")
        for j, (label, img) in enumerate(imgs[th]):
            cx = 24 + (j % 4) * cell_w
            cy = y0 + 54 + (j // 4) * (cell_h + 28)
            d.rounded_rectangle([cx, cy, cx + cell_w - 14, cy + cell_h], radius=14, fill=(10, 14, 30), outline=(34, 46, 82), width=1)
            sheet.paste(img.convert("RGB"), (cx + 8, cy), img.getchannel("A"))
            d.text((cx + (cell_w - 14) / 2, cy + cell_h + 14), label, font=font(12.5), fill=TEXT, anchor="mm")
    os.makedirs(OUT_SPR, exist_ok=True)
    chemin = os.path.join(OUT, "11-ennemis-obstacles-par-monde.png")
    sheet.save(chemin)
    return chemin


def main():
    os.makedirs(OUT_SPR, exist_ok=True)
    imgs = {}
    for th in ORDER:
        t = THEMES[th]
        lst = []
        for label, fn in ITEMS:
            img = fn(t, th)
            lst.append((label, img))
            img.save(os.path.join(OUT_SPR, th + "_" + label.lower().replace(" ", "_") + ".png"))
        imgs[th] = lst
    chemin = composer(imgs)
    print("Planche generee :", chemin)
    print("Sprites individuels dans :", OUT_SPR)


if __name__ == "__main__":
    main()
