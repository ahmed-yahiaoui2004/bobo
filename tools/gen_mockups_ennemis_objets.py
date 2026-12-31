# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — ENNEMIS & OBSTACLES : 3 propositions de style (à choisir avant intégration).
  Style 1 : Ombres néon (style actuel raffiné)   2 : Élémentaires d'ombre   3 : Drones & machines
Génère docs/designs/10-ennemis-obstacles-styles.png (+ 24 sprites individuels dans docs/designs/10-sprites/).
Usage : python tools/gen_mockups_ennemis_objets.py
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

FONT_DIR = r"C:\Windows\Fonts"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")
OUT_SPR = os.path.join(OUT, "10-sprites")
S = 2  # suréchantillonnage

TEXT = (232, 245, 255)
MUTED = (150, 168, 200)
DIM = (100, 114, 148)

OMBRE = (40, 24, 70)
OMBRE_F = (26, 15, 46)
MAG = (255, 60, 172)
VIO = (163, 133, 255)
IVOIRE = (232, 244, 255)
CYAN = (0, 229, 255)
COR = (255, 92, 122)
AMB = (255, 200, 87)
VERT = (56, 245, 165)
FEU_S = (46, 26, 84)
FEU_M = (112, 62, 196)
ROCH = (48, 37, 74)
ROCH_C = (116, 98, 166)
ACIER = (84, 100, 134)
ACIER_F = (46, 58, 86)
ACIER_C = (140, 160, 200)


def font(size, bold=True):
    name = "segoeuib.ttf" if bold else "segoeui.ttf"
    try:
        return ImageFont.truetype(os.path.join(FONT_DIR, name), int(round(size)))
    except Exception:
        return ImageFont.load_default()


def halo(img, cx, cy, r, color, strength=0.55, power=1.8):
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
    """Petit canevas 120×120 (coordonnées en pixels finaux, dessin à 2×)."""

    def __init__(self):
        self.w = 120 * S
        self.img = Image.new("RGBA", (self.w, self.w), (0, 0, 0, 0))
        self.d = ImageDraw.Draw(self.img)

    def rr(self, x0, y0, x1, y1, r, fill=None, outline=None, w=2.0):
        self.d.rounded_rectangle([x0 * S, y0 * S, x1 * S, y1 * S], radius=r * S, fill=fill, outline=outline, width=max(1, int(round(w * S))))

    def el(self, cx, cy, rx, ry, fill=None, outline=None, w=2.0):
        self.d.ellipse([(cx - rx) * S, (cy - ry) * S, (cx + rx) * S, (cy + ry) * S], fill=fill, outline=outline, width=max(1, int(round(w * S))))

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

    def glow(self, cx, cy, r, col, strength=0.55):
        halo(self.img, cx * S, cy * S, int(r * S), col, strength)

    def out(self, size=120):
        return self.img.resize((size, size), Image.LANCZOS)


# ---------------------------------------------------------------------------
#  STYLE 1 — Ombres néon (style actuel raffiné) : robots d'ombre corrompus
# ---------------------------------------------------------------------------
def s1_patrouilleur():
    c = Cv()
    c.rr(43, 94, 56, 106, 4, fill=OMBRE_F, outline=MAG, w=1.6)
    c.rr(64, 94, 77, 106, 4, fill=OMBRE_F, outline=MAG, w=1.6)
    c.rr(20, 62, 32, 80, 5, fill=OMBRE_F, outline=MAG, w=1.8)
    c.rr(88, 62, 100, 80, 5, fill=OMBRE_F, outline=MAG, w=1.8)
    c.rr(29, 50, 91, 98, 17, fill=OMBRE, outline=MAG, w=2.6)
    c.line([(60, 50), (60, 38)], MAG, w=2.2)
    c.ci(60, 34, 4.2, fill=VIO)
    c.glow(60, 34, 12, (160, 110, 255), 0.6)
    c.rr(40, 60, 80, 82, 10, fill=(18, 10, 36), outline=(150, 70, 170), w=1.4)
    c.ci(50, 71, 4.2, fill=IVOIRE)
    c.ci(70, 71, 4.2, fill=IVOIRE)
    c.ci(60, 90, 5.5, fill=VIO)
    c.glow(60, 90, 13, (160, 110, 255), 0.5)
    return c.out()


def s1_chasseur():
    c = Cv()
    c.poly([(34, 42), (18, 16), (46, 32)], fill=OMBRE_F, outline=MAG, w=1.8)
    c.poly([(86, 42), (102, 16), (74, 32)], fill=OMBRE_F, outline=MAG, w=1.8)
    c.poly([(60, 16), (90, 44), (84, 76), (60, 88), (36, 76), (30, 44)], fill=OMBRE, outline=MAG, w=2.6)
    c.rr(43, 46, 77, 62, 8, fill=(18, 10, 36), outline=(150, 70, 170), w=1.3)
    c.el(60, 54, 10, 5, fill=(255, 235, 246))
    c.ci(60, 54, 2.6, fill=(170, 30, 104))
    c.poly([(50, 74), (55, 84), (60, 74)], fill=(255, 210, 230))
    c.poly([(60, 74), (65, 84), (70, 74)], fill=(255, 210, 230))
    c.poly([(60, 74), (68, 82), (60, 92), (52, 82)], fill=COR)
    c.glow(60, 84, 14, (255, 90, 110), 0.5)
    c.poly([(44, 86), (53, 84), (49, 102), (38, 102)], fill=OMBRE_F, outline=MAG, w=1.6)
    c.poly([(76, 86), (67, 84), (71, 102), (82, 102)], fill=OMBRE_F, outline=MAG, w=1.6)
    return c.out()


def s1_gardien():
    c = Cv()
    c.rr(12, 50, 42, 76, 9, fill=OMBRE, outline=MAG, w=2.4)
    c.rr(78, 50, 108, 76, 9, fill=OMBRE, outline=MAG, w=2.4)
    c.rr(24, 42, 96, 106, 15, fill=OMBRE, outline=MAG, w=2.8)
    c.ci(20, 86, 8.5, fill=OMBRE_F, outline=MAG, w=2.0)
    c.ci(100, 86, 8.5, fill=OMBRE_F, outline=MAG, w=2.0)
    c.poly([(60, 28), (50, 12), (60, 19), (70, 12)], fill=(255, 120, 200))
    c.rr(38, 26, 82, 58, 11, fill=OMBRE_F, outline=MAG, w=2.2)
    c.rr(48, 37, 72, 50, 6, fill=(18, 10, 36), outline=(150, 70, 170), w=1.2)
    c.ci(55, 43.5, 3.0, fill=IVOIRE)
    c.ci(65, 43.5, 3.0, fill=IVOIRE)
    c.rr(44, 64, 76, 94, 7, fill=OMBRE_F, outline=VIO, w=2.0)
    c.poly([(60, 70), (68, 79), (60, 90), (52, 79)], fill=VIO)
    c.glow(60, 80, 20, (160, 120, 255), 0.55)
    return c.out()


def s1_pointes():
    c = Cv()
    c.rr(12, 86, 108, 106, 6, fill=(30, 20, 52), outline=MAG, w=2.0)
    for (x, tip) in ((26, 50), (49, 38), (71, 38), (94, 50)):
        c.poly([(x - 8, 88), (x, tip), (x + 8, 88)], fill=(60, 38, 98), outline=(205, 84, 176), w=1.5)
        c.poly([(x - 4, tip + 12), (x, tip), (x + 4, tip + 12)], fill=COR)
    c.glow(60, 62, 34, (255, 90, 120), 0.25)
    return c.out()


def s1_laser():
    c = Cv()
    c.rr(10, 42, 46, 82, 9, fill=(30, 20, 52), outline=MAG, w=2.2)
    c.line([(16, 50), (16, 74)], (120, 70, 150), w=1.6)
    c.ci(48, 62, 10, fill=(60, 20, 42), outline=COR, w=2.4)
    c.ci(48, 62, 4.6, fill=COR)
    c.glow(52, 62, 22, (255, 90, 110), 0.55)
    for x in (64, 82, 100):
        c.line([(x, 62), (x + 10, 62)], COR, w=5.0)
        c.line([(x, 62), (x + 10, 62)], (255, 200, 210), w=1.6)
    return c.out()


def s1_bloc():
    c = Cv()
    c.rr(14, 18, 106, 102, 9, fill=(28, 24, 60), outline=(132, 100, 190), w=2.4)
    c.rr(22, 26, 98, 94, 5, outline=(74, 60, 126), w=1.6)
    for x in (36, 56, 76):
        c.line([(x, 42), (x + 14, 60), (x, 78)], MAG, w=4.2)
        c.line([(x, 42), (x + 14, 60), (x, 78)], (255, 170, 225), w=1.2)
    for (x, y) in ((21, 25), (99, 25), (21, 95), (99, 95)):
        c.ci(x, y, 1.8, fill=(150, 120, 210))
    return c.out()


def s1_porte():
    c = Cv()
    c.rr(6, 28, 22, 106, 5, fill=(30, 20, 52), outline=MAG, w=2.0)
    c.rr(98, 28, 114, 106, 5, fill=(30, 20, 52), outline=MAG, w=2.0)
    for y in (46, 64, 82):
        c.line([(22, y), (98, y)], MAG, w=5.0)
        c.line([(22, y), (98, y)], (255, 205, 236), w=1.8)
        c.glow(60, y, 16, (255, 80, 190), 0.35)
    return c.out()


def s1_levier():
    c = Cv()
    c.poly([(26, 106), (94, 106), (84, 84), (36, 84)], fill=(30, 20, 52), outline=MAG, w=2.0)
    c.rr(44, 88, 76, 99, 4, fill=(16, 10, 30))
    c.line([(60, 92), (74, 46)], (150, 112, 205), w=6.5)
    c.ci(76, 42, 8.5, fill=AMB, outline=(255, 244, 208), w=2.0)
    c.glow(76, 42, 17, (255, 200, 90), 0.5)
    return c.out()


# ---------------------------------------------------------------------------
#  STYLE 2 — Élémentaires d'ombre (spectres, molosse, golem ; cristaux & ronces)
# ---------------------------------------------------------------------------
def s2_patrouilleur():
    c = Cv()
    c.glow(60, 62, 40, (140, 86, 240), 0.45)
    c.el(46, 96, 6, 9, fill=FEU_S)
    c.el(72, 95, 6, 9, fill=FEU_S)
    c.el(60, 99, 5, 8, fill=FEU_S)
    c.poly([(60, 10), (76, 46), (44, 46)], fill=FEU_S)
    c.el(60, 64, 23, 27, fill=FEU_S)
    c.poly([(60, 26), (69, 50), (51, 50)], fill=FEU_M)
    c.el(60, 68, 13, 16, fill=FEU_M)
    c.ci(52, 66, 3.8, fill=IVOIRE)
    c.ci(68, 66, 3.8, fill=IVOIRE)
    c.glow(52, 66, 7, (255, 255, 255), 0.5)
    c.glow(68, 66, 7, (255, 255, 255), 0.5)
    return c.out()


def s2_chasseur():
    c = Cv()
    c.glow(86, 52, 22, (220, 70, 160), 0.5)
    c.line([(28, 68), (14, 58), (7, 44)], FEU_S, w=7)
    for lx in (40, 54, 70, 80):
        c.line([(lx, 74), (lx - 2, 102)], FEU_S, w=6)
    c.el(56, 64, 31, 17, fill=FEU_S)
    for pts in ([(36, 56), (44, 34), (52, 54)], [(52, 54), (62, 30), (70, 54)], [(68, 54), (78, 36), (82, 58)]):
        c.poly(pts, fill=FEU_M, outline=(190, 120, 255), w=1.0)
    c.poly([(76, 46), (83, 28), (90, 46)], fill=FEU_S)
    c.poly([(84, 46), (93, 28), (98, 52)], fill=FEU_S)
    c.el(88, 54, 15, 12, fill=FEU_M)
    c.poly([(94, 50), (113, 58), (96, 64)], fill=FEU_S)
    c.ci(92, 52, 3.0, fill=(255, 240, 248))
    c.glow(92, 52, 8, (255, 120, 210), 0.6)
    return c.out()


def s2_gardien():
    c = Cv()
    c.poly([(22, 102), (16, 64), (34, 40), (56, 28), (82, 38), (102, 58), (98, 102)],
           fill=ROCH, outline=ROCH_C, w=2.4)
    c.poly([(34, 40), (56, 28), (60, 58), (40, 66)], fill=(62, 49, 94))
    c.poly([(60, 58), (82, 38), (102, 58), (84, 74)], fill=(54, 43, 84))
    c.poly([(40, 66), (60, 58), (84, 74), (62, 86)], fill=(38, 29, 62))
    c.poly([(28, 84), (24, 108), (44, 108), (46, 86)], fill=(40, 30, 64))
    c.poly([(74, 86), (78, 108), (98, 108), (94, 82)], fill=(40, 30, 64))
    c.line([(46, 76), (54, 88), (48, 98)], VIO, w=2.2)
    c.line([(82, 58), (74, 68)], VIO, w=2.0)
    c.ci(48, 56, 4.2, fill=IVOIRE)
    c.ci(72, 56, 4.2, fill=IVOIRE)
    c.glow(60, 58, 24, (160, 120, 255), 0.45)
    return c.out()


def s2_pointes():
    c = Cv()
    c.el(60, 104, 38, 8, fill=(30, 20, 50))
    c.glow(60, 66, 36, (160, 100, 255), 0.35)
    for pts, fac in (
        ([(34, 104), (26, 66), (40, 42), (50, 72), (46, 104)], [(40, 42), (44, 72), (34, 104), (30, 70)]),
        ([(72, 104), (68, 64), (80, 40), (90, 70), (90, 104)], [(80, 40), (84, 72), (72, 104), (74, 66)]),
        ([(48, 104), (52, 50), (62, 16), (72, 52), (76, 104)], [(62, 16), (68, 56), (58, 104), (58, 54)]),
    ):
        c.poly(pts, fill=(74, 50, 128), outline=(180, 150, 255), w=1.8)
        c.poly(fac, fill=(104, 78, 170))
    c.poly([(58, 28), (62, 16), (66, 28)], fill=COR)
    c.poly([(37, 52), (40, 42), (44, 52)], fill=COR)
    c.poly([(77, 50), (80, 40), (84, 50)], fill=COR)
    return c.out()


def s2_laser():
    c = Cv()
    c.glow(40, 62, 34, (150, 100, 255), 0.5)
    c.poly([(18, 62), (38, 32), (58, 62), (38, 92)], fill=(92, 64, 156), outline=(196, 168, 255), w=2.2)
    c.poly([(18, 62), (38, 32), (38, 62)], fill=(130, 100, 204))
    c.poly([(38, 62), (58, 62), (38, 92)], fill=(66, 46, 122))
    c.ci(38, 62, 5, fill=(255, 210, 235))
    for x in (66, 84, 102):
        c.line([(x, 62), (x + 10, 62)], COR, w=5.0)
        c.line([(x, 62), (x + 10, 62)], (255, 200, 210), w=1.6)
    return c.out()


def s2_bloc():
    c = Cv()
    c.glow(60, 60, 46, (120, 84, 220), 0.35)
    c.poly([(20, 64), (32, 30), (62, 18), (94, 34), (102, 66), (84, 96), (46, 100), (26, 86)],
           fill=(50, 38, 78), outline=ROCH_C, w=2.4)
    c.poly([(32, 30), (62, 18), (66, 48), (42, 58)], fill=(66, 52, 100))
    c.poly([(66, 48), (94, 34), (102, 66), (82, 76)], fill=(56, 45, 86))
    c.poly([(42, 58), (66, 48), (82, 76), (58, 88)], fill=(40, 30, 64))
    c.line([(44, 64), (52, 74), (48, 84)], VIO, w=2.0)
    c.line([(82, 50), (76, 62)], VIO, w=1.8)
    c.ci(30, 108, 3.0, fill=(60, 46, 96))
    c.ci(98, 108, 2.4, fill=(60, 46, 96))
    return c.out()


def s2_porte():
    c = Cv()
    c.rr(8, 26, 22, 106, 6, fill=(30, 20, 50), outline=(140, 70, 170), w=2.0)
    c.rr(98, 26, 112, 106, 6, fill=(30, 20, 50), outline=(140, 70, 170), w=2.0)
    for (pts, wd) in (
        ([(22, 46), (44, 38), (62, 50), (82, 40), (98, 48)], 6.5),
        ([(22, 66), (40, 74), (60, 62), (82, 72), (98, 64)], 6.0),
        ([(22, 86), (46, 90), (64, 82), (98, 88)], 6.0),
    ):
        c.line(pts, (74, 30, 98), w=wd)
        c.line(pts, (178, 74, 158), w=1.8)
    for (x, y) in ((34, 34), (50, 48), (74, 36), (90, 52), (32, 62), (52, 72), (72, 68), (90, 80), (36, 82)):
        c.poly([(x - 4, y + 4), (x + 4, y + 2), (x + 1, y - 6)], fill=(150, 60, 140))
    c.glow(60, 64, 40, (200, 60, 170), 0.3)
    return c.out()


def s2_levier():
    c = Cv()
    c.poly([(40, 106), (36, 46), (48, 24), (64, 18), (80, 34), (82, 106)],
           fill=(50, 40, 80), outline=ROCH_C, w=2.2)
    c.poly([(48, 24), (64, 18), (66, 46), (50, 48)], fill=(66, 54, 100))
    c.glow(60, 64, 26, (255, 190, 90), 0.45)
    c.poly([(60, 46), (72, 64), (60, 86), (48, 64)], fill=(26, 18, 44), outline=AMB, w=2.2)
    c.ci(60, 64, 5.5, fill=AMB)
    c.line([(52, 96), (60, 100), (68, 96)], (140, 120, 190), w=1.6)
    return c.out()


# ---------------------------------------------------------------------------
#  STYLE 3 — Drones & machines (acier, acier bleuté, voyants cyan / corail / ambre)
# ---------------------------------------------------------------------------
def s3_patrouilleur():
    c = Cv()
    c.line([(42, 36), (44, 44)], ACIER_C, w=2.4)
    c.line([(78, 36), (76, 44)], ACIER_C, w=2.4)
    c.el(30, 30, 15, 4.5, fill=ACIER_F, outline=ACIER_C, w=1.8)
    c.el(90, 30, 15, 4.5, fill=ACIER_F, outline=ACIER_C, w=1.8)
    c.line([(60, 42), (60, 28)], ACIER_C, w=2.4)
    c.ci(60, 25, 3.2, fill=AMB)
    c.glow(60, 25, 8, (255, 200, 90), 0.5)
    c.ci(60, 64, 26, fill=ACIER, outline=ACIER_C, w=2.6)
    c.ci(60, 64, 11, fill=ACIER_F, outline=CYAN, w=2.4)
    c.ci(60, 64, 4.6, fill=CYAN)
    c.glow(60, 64, 16, (0, 220, 255), 0.55)
    c.ci(60, 96, 3.0, fill=AMB)
    return c.out()


def s3_chasseur():
    c = Cv()
    c.poly([(24, 60), (6, 76), (38, 80)], fill=ACIER_F, outline=ACIER_C, w=1.6)
    c.poly([(96, 60), (114, 76), (82, 80)], fill=ACIER_F, outline=ACIER_C, w=1.6)
    c.poly([(60, 20), (98, 62), (60, 86), (22, 62)], fill=ACIER, outline=ACIER_C, w=2.6)
    c.poly([(60, 20), (98, 62), (60, 62)], fill=(104, 122, 160))
    c.poly([(50, 86), (60, 108), (70, 86)], fill=AMB)
    c.glow(60, 98, 14, (255, 190, 90), 0.5)
    c.ci(60, 60, 10.5, fill=ACIER_F, outline=COR, w=2.6)
    c.ci(60, 60, 4.6, fill=COR)
    c.glow(60, 60, 17, (255, 80, 90), 0.55)
    return c.out()


def s3_gardien():
    c = Cv()
    c.rr(8, 46, 36, 72, 7, fill=ACIER, outline=ACIER_C, w=2.4)
    c.rr(84, 46, 112, 72, 7, fill=ACIER, outline=ACIER_C, w=2.4)
    c.line([(13, 56), (31, 56)], COR, w=3.0)
    c.line([(89, 56), (107, 56)], COR, w=3.0)
    c.rr(22, 40, 98, 108, 13, fill=ACIER, outline=ACIER_C, w=2.8)
    c.rr(40, 20, 80, 52, 9, fill=ACIER_F, outline=ACIER_C, w=2.2)
    c.rr(46, 30, 74, 42, 5, fill=(16, 20, 34))
    c.ci(54, 36, 2.8, fill=COR)
    c.ci(66, 36, 2.8, fill=COR)
    c.glow(54, 36, 7, (255, 80, 90), 0.5)
    c.glow(66, 36, 7, (255, 80, 90), 0.5)
    c.rr(40, 62, 80, 98, 7, fill=ACIER_F, outline=ACIER_C, w=2.0)
    c.ci(60, 78, 8, fill=ACIER, outline=ACIER_C, w=1.8)
    c.ci(60, 78, 4.6, fill=AMB)
    c.glow(60, 78, 16, (255, 200, 90), 0.5)
    return c.out()


def s3_pointes():
    c = Cv()
    c.rr(8, 84, 112, 106, 5, fill=ACIER_F, outline=ACIER_C, w=2.2)
    for x in (18, 102):
        c.ci(x, 95, 2.4, fill=ACIER_C)
    for x in (34, 52, 70, 88):
        c.rr(x - 7, 88, x + 7, 93, 2, fill=AMB)
    for (x, tip) in ((26, 48), (48, 36), (72, 36), (94, 48)):
        c.poly([(x - 8, 86), (x, tip), (x + 8, 86)], fill=ACIER, outline=ACIER_C, w=1.7)
        c.line([(x, tip + 2), (x, 84)], (150, 172, 212), w=1.6)
    c.glow(60, 60, 30, (255, 90, 110), 0.17)
    return c.out()


def s3_laser():
    c = Cv()
    c.rr(8, 40, 46, 84, 6, fill=ACIER, outline=ACIER_C, w=2.2)
    for i in range(4):
        c.rr(12 + i * 8, 44, 17 + i * 8, 50, 1, fill=AMB if i % 2 == 0 else ACIER_F)
    for y in (70, 75, 80):
        c.line([(16, y), (30, y)], ACIER_F, w=1.6)
    c.ci(48, 62, 10.5, fill=ACIER_F, outline=COR, w=2.6)
    c.ci(48, 62, 4.6, fill=COR)
    c.glow(52, 62, 20, (255, 90, 110), 0.5)
    for x in (66, 84, 102):
        c.line([(x, 62), (x + 10, 62)], COR, w=5.0)
        c.line([(x, 62), (x + 10, 62)], (255, 200, 210), w=1.6)
    return c.out()


def s3_bloc():
    c = Cv()
    c.rr(14, 18, 106, 102, 7, fill=ACIER, outline=ACIER_C, w=2.6)
    c.rr(24, 28, 96, 92, 4, outline=ACIER_F, w=2.0)
    for i in range(5):
        x = 28 + i * 15
        c.poly([(x, 42), (x + 8, 42), (x + 1, 30), (x - 7, 30)], fill=AMB)
    c.rr(26, 28, 94, 44, 3, fill=None, outline=ACIER_F, w=1.6)
    c.ci(60, 66, 12, fill=ACIER_F, outline=ACIER_C, w=2.0)
    c.ci(60, 66, 5, fill=AMB)
    c.glow(60, 66, 16, (255, 200, 90), 0.4)
    for (x, y) in ((19, 23), (101, 23), (19, 97), (101, 97)):
        c.ci(x, y, 2.0, fill=ACIER_C)
    return c.out()


def s3_porte():
    c = Cv()
    c.rr(4, 24, 18, 106, 4, fill=ACIER_F, outline=ACIER_C, w=2.2)
    c.rr(102, 24, 116, 106, 4, fill=ACIER_F, outline=ACIER_C, w=2.2)
    c.rr(4, 24, 116, 38, 4, fill=ACIER, outline=ACIER_C, w=2.2)
    c.rr(18, 68, 102, 76, 3, fill=ACIER, outline=ACIER_C, w=1.6)
    for x in (32, 48, 64, 80, 96):
        c.rr(x - 4.5, 38, x + 4.5, 98, 3, fill=ACIER, outline=ACIER_C, w=1.5)
        c.poly([(x - 5.5, 98), (x, 110), (x + 5.5, 98)], fill=ACIER, outline=ACIER_C, w=1.3)
    return c.out()


def s3_levier():
    c = Cv()
    c.rr(28, 82, 92, 106, 6, fill=ACIER, outline=ACIER_C, w=2.2)
    c.rr(42, 86, 78, 99, 4, fill=(20, 26, 42))
    c.line([(60, 92), (76, 46)], ACIER_C, w=7.5)
    c.line([(60, 92), (76, 46)], (100, 118, 154), w=4.0)
    c.ci(78, 42, 9.5, fill=AMB, outline=(255, 244, 208), w=2.0)
    c.glow(78, 42, 18, (255, 200, 90), 0.5)
    c.ci(36, 94, 2.2, fill=ACIER_C)
    c.ci(84, 94, 2.2, fill=ACIER_C)
    return c.out()


# ---------------------------------------------------------------------------
#  Planche
# ---------------------------------------------------------------------------
STYLES = [
    dict(lettre="1", nom="Ombres néon", col=MAG,
         desc="Le style actuel raffiné : robots d'ombre « Bobo corrompu », contours magenta plus nets, silhouettes plus distinctes.",
         items=[("Patrouilleur", s1_patrouilleur), ("Chasseur", s1_chasseur), ("Gardien", s1_gardien),
                ("Pointes", s1_pointes), ("Laser", s1_laser), ("Bloc mobile", s1_bloc), ("Porte", s1_porte), ("Levier", s1_levier)]),
    dict(lettre="2", nom="Élémentaires d'ombre", col=VIO,
         desc="Créatures d'ombre : feu follet, molosse spectral, golem d'obsidienne. Obstacles en cristaux, ronces et totem.",
         items=[("Patrouilleur", s2_patrouilleur), ("Chasseur", s2_chasseur), ("Gardien", s2_gardien),
                ("Pointes", s2_pointes), ("Laser", s2_laser), ("Bloc mobile", s2_bloc), ("Porte", s2_porte), ("Levier", s2_levier)]),
    dict(lettre="3", nom="Drones & machines", col=CYAN,
         desc="Drones mécaniques en acier : drone à hélices, drone de chasse, mécha. Obstacles industriels (herse, caisse, projecteur).",
         items=[("Patrouilleur", s3_patrouilleur), ("Chasseur", s3_chasseur), ("Gardien", s3_gardien),
                ("Pointes", s3_pointes), ("Laser", s3_laser), ("Bloc mobile", s3_bloc), ("Porte", s3_porte), ("Levier", s3_levier)]),
]


def composer(sprites):
    W = 1480
    cell_w = 152
    cell_h = 120
    lig_h = 176
    haut = 104
    H = haut + 3 * lig_h + 16
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((24, 46), "BOBO  ·  Ennemis & obstacles — propositions de nouveau design (à choisir avant intégration)",
           font=font(28), fill=TEXT, anchor="ls")
    d.text((24, 80), "3 styles · même gameplay dans tous les cas (vitesses, détections, dégâts inchangés) · les animations seront ajoutées après ton choix.",
           font=font(15, False), fill=MUTED, anchor="ls")
    for r, (st, spr) in enumerate(zip(STYLES, sprites)):
        y = haut + r * lig_h
        col = st["col"]
        d.rounded_rectangle([24, y - 4, 216, y + 168], radius=16, fill=(16, 22, 46), outline=col, width=2)
        d.rounded_rectangle([38, y + 10, 78, y + 50], radius=10, fill=col)
        d.text((58, y + 30), st["lettre"], font=font(24), fill=(11, 18, 48), anchor="mm")
        d.text((88, y + 26), "Style " + st["lettre"], font=font(13, False), fill=MUTED, anchor="ls")
        tn = 16
        while tn > 11 and d.textlength(st["nom"], font=font(tn)) > 120:
            tn -= 1
        d.text((88, y + 46), st["nom"], font=font(tn), fill=col, anchor="ls")
        # description (mots) dans la carte
        mots, lignes, cur = st["desc"].split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(11.5, False)) > 170 and cur:
                lignes.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            lignes.append(cur)
        for li, l in enumerate(lignes[:6]):
            d.text((36, y + 78 + li * 14.5), l, font=font(11.5, False), fill=(168, 184, 214), anchor="ls")
        x0 = 232
        for j, (label, img) in enumerate(spr):
            cx = x0 + j * cell_w
            if j == 3:
                d.line([(cx - 6, y + 4), (cx - 6, y + cell_h + 34)], fill=(40, 56, 96), width=1)
            d.rounded_rectangle([cx, y, cx + cell_w - 16, y + cell_h], radius=14, fill=(14, 19, 40), outline=(34, 46, 82), width=1)
            sheet.paste(img.convert("RGB"), (cx + 8, y), img.getchannel("A"))
            d.text((cx + (cell_w - 16) / 2, y + cell_h + 16), label, font=font(13, True), fill=TEXT, anchor="mm")
    os.makedirs(OUT, exist_ok=True)
    os.makedirs(OUT_SPR, exist_ok=True)
    chemin = os.path.join(OUT, "10-ennemis-obstacles-styles.png")
    sheet.save(chemin)
    return chemin


def main():
    os.makedirs(OUT_SPR, exist_ok=True)
    sprites = []
    for st in STYLES:
        imgs = []
        for label, fn in st["items"]:
            img = fn()
            imgs.append((label, img))
            nom = "s" + st["lettre"] + "_" + label.lower().replace(" ", "_") + ".png"
            img.save(os.path.join(OUT_SPR, nom))
        sprites.append(imgs)
    chemin = composer(sprites)
    print("Planche generee :", chemin)
    print("Sprites individuels dans :", OUT_SPR)


if __name__ == "__main__":
    main()
