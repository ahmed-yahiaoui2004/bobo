# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — ENVIRONNEMENTS DES MONDES (proposition avant intégration).
  Monde 1 · AUBE        → Forêt
  Monde 2 · CRÉPUSCULE  → Désert
  Monde 3 · ÉCLIPSE     → Option 1 : Caverne de cristal   /   Option 2 : Volcan
Génère docs/designs/09-environnements-mondes.png + les 4 scènes individuelles (720×300).
Usage : python tools/gen_mockups_environnements.py
"""
import math
import os
import random
from PIL import Image, ImageDraw, ImageFont, ImageOps

FONT_DIR = r"C:\Windows\Fonts"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")
SW, SH = 720, 300

TEXT = (232, 245, 255)
MUTED = (150, 168, 200)
DIM = (105, 120, 152)

_fonts = {}


def font(size, bold=True):
    key = (round(size), bold)
    if key not in _fonts:
        name = "segoeuib.ttf" if bold else "segoeui.ttf"
        try:
            _fonts[key] = ImageFont.truetype(os.path.join(FONT_DIR, name), int(round(size)))
        except Exception:
            _fonts[key] = ImageFont.load_default()
    return _fonts[key]


def vgrad(w, h, stops):
    """Dégradé vertical multi-arrêts : stops = [(t, (r, g, b)), ...] triés par t croissant."""
    img = Image.new("RGB", (w, h))
    d = ImageDraw.Draw(img)
    for y in range(h):
        t = y / max(1, h - 1)
        c = stops[-1][1]
        for k in range(len(stops) - 1):
            t0, c0 = stops[k]
            t1, c1 = stops[k + 1]
            if t0 <= t <= t1:
                u = (t - t0) / max(1e-6, t1 - t0)
                c = tuple(int(round(c0[i] + (c1[i] - c0[i]) * u)) for i in range(3))
                break
        d.line([(0, y), (w, y)], fill=c)
    return img


def halo(img, cx, cy, r, color, strength=1.0, power=1.8):
    """Halo radial doux, strictement circulaire (zéro au bord du rayon) : dégradé par cercles concentriques."""
    r = int(r)
    if r < 2:
        return
    size = 2 * r
    m = Image.new("L", (size, size), 0)
    md = ImageDraw.Draw(m)
    pas = 48
    for k in range(pas, 0, -1):
        rr = r * k / pas
        t = 1.0 - k / pas
        a = int(min(255, 255 * strength * (t ** power)))
        md.ellipse([r - rr, r - rr, r + rr, r + rr], fill=a)
    col = Image.new("RGB", (size, size), color)
    img.paste(col, (int(cx - r), int(cy - r)), m)


def etoiles(d, rng, n, ymax, base, col):
    for _ in range(n):
        x, y = rng.uniform(0, SW), rng.uniform(0, ymax)
        r = rng.uniform(0.6, 1.7)
        c = tuple(int(col[i] * rng.uniform(0.45, 1.0)) for i in range(3))
        d.ellipse([x - r, y - r, x + r, y + r], fill=c)


def poser_bobo(img, x, y, size=96, flip=False):
    sp = Image.open(os.path.join(ROOT, "assets", "sprites", "bobo", "bobo_right_idle.png")).convert("RGBA")
    if flip:
        sp = sp.transpose(Image.FLIP_LEFT_RIGHT)
    sp = sp.resize((size, size), Image.LANCZOS)
    img.paste(sp, (int(x), int(y)), sp)


# ---------------------------------------------------------------------------
#  MONDE 1 · AUBE — Forêt
# ---------------------------------------------------------------------------
def scene_foret():
    rng = random.Random(11)
    img = vgrad(SW, SH, [(0, (5, 14, 24)), (0.45, (10, 28, 36)), (0.72, (44, 52, 40)), (0.86, (120, 86, 44)), (1, (10, 22, 20))])
    etoiles(ImageDraw.Draw(img), rng, 40, 110, (90, 110, 140), (200, 220, 255))
    halo(img, 360, 236, 270, (255, 170, 80), 0.80, 1.7)
    halo(img, 360, 232, 86, (255, 214, 140), 0.9, 2.2)
    d = ImageDraw.Draw(img)
    # collines lointaines
    pts = [(0, SH)]
    for x in range(0, SW + 1, 10):
        pts.append((x, 214 + 12 * math.sin(x * 0.011 + 0.8) + 5 * math.sin(x * 0.03)))
    pts.append((SW, SH))
    d.polygon(pts, fill=(10, 34, 38))
    # arbres lointains (petits, clair)
    for _ in range(16):
        x = rng.uniform(0, SW)
        sapin(d, x, 240, rng.uniform(34, 52), rng.uniform(16, 24), (8, 28, 32))
    # arbres moyens + proches
    for _ in range(11):
        x = rng.uniform(0, SW)
        h = rng.uniform(86, 132)
        col = rng.choice([(8, 24, 28), (7, 20, 25), (9, 28, 30)])
        base = 264
        if rng.random() < 0.7:
            sapin(d, x, base, h, h * 0.5, col)
        else:
            feuillu(d, x, base, h, h * 0.72, col)
    # sol
    d.rectangle([0, 262, SW, SH], fill=(6, 18, 20))
    d.polygon([(0, 300), (0, 272), (200, 268), (420, 276), (720, 266), (720, 300)], fill=(7, 22, 23))
    # touffes d'herbe
    for _ in range(70):
        x = rng.uniform(0, SW)
        y = rng.uniform(266, 300)
        h = rng.uniform(3, 8)
        d.line([(x, y), (x - 2, y - h)], fill=(14, 44, 36), width=1)
        d.line([(x, y), (x + 2, y - h * 0.8)], fill=(14, 44, 36), width=1)
    # lucioles
    for _ in range(14):
        x = rng.uniform(30, SW - 30)
        y = rng.uniform(150, 268)
        halo(img, x, y, 12, (255, 214, 120), 0.7, 2.0)
        ImageDraw.Draw(img).ellipse([x - 1.6, y - 1.6, x + 1.6, y + 1.6], fill=(255, 236, 170))
    # Bobo + lanterne
    halo(img, 178, 252, 150, (255, 190, 100), 0.9, 1.9)
    poser_bobo(img, 128, 186, 96)
    return img


def sapin(d, x, base, h, w, col):
    for k in range(3):
        top = base - h + k * h * 0.22
        bot = base - h * 0.60 + k * h * 0.22
        half = w * 0.5 * (0.55 + 0.23 * k)
        d.polygon([(x - half, bot), (x + half, bot), (x, top)], fill=col)
    d.rectangle([x - w * 0.05, base - h * 0.24, x + w * 0.05, base], fill=col)


def feuillu(d, x, base, h, w, col):
    d.rectangle([x - w * 0.06, base - h * 0.45, x + w * 0.06, base], fill=col)
    d.ellipse([x - w * 0.5, base - h, x + w * 0.5, base - h * 0.32], fill=col)
    d.ellipse([x - w * 0.36, base - h * 1.08, x + w * 0.22, base - h * 0.6], fill=col)


# ---------------------------------------------------------------------------
#  MONDE 2 · CRÉPUSCULE — Désert
# ---------------------------------------------------------------------------
def scene_desert():
    rng = random.Random(23)
    img = vgrad(SW, SH, [(0, (22, 8, 40)), (0.38, (62, 18, 74)), (0.62, (150, 44, 110)), (0.80, (236, 96, 132)), (1, (30, 10, 34))])
    etoiles(ImageDraw.Draw(img), rng, 46, 110, (110, 90, 150), (230, 210, 255))
    halo(img, 476, 208, 210, (255, 110, 150), 0.75, 1.8)
    d = ImageDraw.Draw(img)
    # soleil bas
    d.ellipse([476 - 56, 208 - 56, 476 + 56, 208 + 56], fill=(255, 176, 120))
    d.ellipse([476 - 40, 208 - 40, 476 + 40, 208 + 40], fill=(255, 212, 160))
    # mesas lointaines
    for (x, w, h) in [(60, 120, 34), (300, 90, 26), (620, 140, 40), (204, 60, 18)]:
        d.polygon([(x - w / 2 - 10, 232), (x - w / 2, 232 - h), (x + w / 2, 232 - h), (x + w / 2 + 10, 232)], fill=(52, 16, 62))
    # dunes (3 plans)
    dune(d, 232, 26, 0.010, 0.4, (70, 22, 76))
    dune(d, 256, 22, 0.014, 2.1, (44, 14, 52))
    dune(d, 280, 18, 0.019, 4.0, (28, 9, 36))
    d.rectangle([0, 284, SW, SH], fill=(24, 8, 30))
    # cactus en ombre
    cactus(d, 600, 292, 88, (16, 6, 22))
    cactus(d, 80, 292, 64, (16, 6, 22))
    # petits cailloux / étoiles de sable
    for _ in range(40):
        x, y = rng.uniform(0, SW), rng.uniform(286, 300)
        d.point((x, y), fill=(90, 44, 70))
    halo(img, 196, 256, 140, (255, 120, 170), 0.85, 1.9)
    poser_bobo(img, 148, 190, 96)
    return img


def dune(d, base, amp, freq, phase, col, w=SW, h=SH):
    pts = [(0, h)]
    for x in range(0, w + 1, 8):
        y = base + amp * math.sin(x * freq + phase) + amp * 0.4 * math.sin(x * freq * 2.3 + phase * 1.7)
        pts.append((x, y))
    pts.append((w, h))
    d.polygon(pts, fill=col)


def cactus(d, x, base, h, col):
    tw = max(9, int(h * 0.17))
    d.rounded_rectangle([x - tw / 2, base - h, x + tw / 2, base], radius=tw / 2, fill=col)
    aw = tw * 0.9
    d.rounded_rectangle([x - tw / 2 - aw, base - h * 0.52, x - tw / 2 + 2, base - h * 0.52 + tw], radius=tw / 2, fill=col)
    d.rounded_rectangle([x - tw / 2 - aw, base - h * 0.78, x - tw / 2 - aw + tw, base - h * 0.52 + tw / 2], radius=tw / 2, fill=col)
    d.rounded_rectangle([x + tw / 2 - 2, base - h * 0.40, x + tw / 2 + aw, base - h * 0.40 + tw], radius=tw / 2, fill=col)
    d.rounded_rectangle([x + tw / 2 + aw - tw, base - h * 0.64, x + tw / 2 + aw, base - h * 0.40 + tw / 2], radius=tw / 2, fill=col)


# ---------------------------------------------------------------------------
#  MONDE 3 · ÉCLIPSE — Option 1 : Caverne de cristal
# ---------------------------------------------------------------------------
def scene_cristal():
    rng = random.Random(37)
    img = vgrad(SW, SH, [(0, (9, 8, 30)), (0.55, (20, 14, 52)), (1, (30, 18, 66))])
    # éclipse lointaine dans une ouverture de la grotte
    halo(img, 360, 92, 170, (150, 110, 255), 0.8, 1.9)
    d = ImageDraw.Draw(img)
    d.ellipse([360 - 62, 92 - 62, 360 + 62, 92 + 62], outline=(200, 184, 255), width=5)
    d.ellipse([360 - 50, 92 - 50, 360 + 50, 92 + 50], fill=(12, 8, 30))
    d.arc([360 - 62, 92 - 62, 360 + 62, 92 + 62], 200, 340, fill=(255, 255, 255), width=5)
    # stalactites (plafond)
    for _ in range(12):
        x = rng.uniform(0, SW)
        w = rng.uniform(26, 54)
        h = rng.uniform(34, 84)
        d.polygon([(x - w / 2, 0), (x + w / 2, 0), (x + rng.uniform(-6, 6), h)], fill=(14, 10, 38))
    # parois / sol
    d.polygon([(0, SH), (0, 176), (44, 168), (70, 214), (110, 250), (0, 280)], fill=(14, 10, 40))
    d.polygon([(SW, SH), (SW, 176), (676, 168), (650, 214), (610, 250), (SW, 280)], fill=(14, 10, 40))
    d.rectangle([0, 264, SW, SH], fill=(16, 11, 44))
    # amas de cristaux à gauche et à droite
    for (cx, base, items) in [
        (86, 300, [(-34, 120, 30), (4, 168, 38), (40, 108, 28), (70, 72, 22)]),
        (636, 300, [(-64, 76, 22), (-32, 112, 28), (4, 164, 38), (40, 128, 32)]),
    ]:
        for (dx, h, w) in items:
            halo(img, cx + dx, base - h * 0.55, h * 0.9, (130, 96, 255), 0.55, 2.0)
            cristal(d, cx + dx, base, h, w, (118, 92, 220), (186, 166, 255), (66, 48, 148), lean=dx * 0.0012)
    # éclats au sol
    for _ in range(12):
        x = rng.uniform(140, 580)
        h = rng.uniform(14, 34)
        cristal(d, x, 300, h, h * 0.42, (98, 76, 190), (170, 150, 250), (56, 40, 128), lean=rng.uniform(-0.2, 0.2))
    # poussières cyan
    for _ in range(16):
        x, y = rng.uniform(40, SW - 40), rng.uniform(110, 270)
        halo(img, x, y, 9, (120, 220, 255), 0.7, 2.0)
    halo(img, 250, 250, 150, (160, 130, 255), 0.85, 1.9)
    poser_bobo(img, 202, 184, 96)
    return img


def cristal(d, x, base, h, w, c_main, c_hi, c_dark, lean=0.0):
    tx = x + lean * h
    pts = [(x - w * 0.5, base), (x + w * 0.5, base), (tx + w * 0.42, base - h * 0.78), (tx, base - h), (tx - w * 0.42, base - h * 0.78)]
    d.polygon(pts, fill=c_main)
    d.polygon([(x - w * 0.5, base), (tx, base - h), (tx - w * 0.42, base - h * 0.78)], fill=c_hi)
    d.polygon([(x + w * 0.5, base), (tx, base - h), (tx + w * 0.42, base - h * 0.78)], fill=c_dark)


# ---------------------------------------------------------------------------
#  MONDE 3 · ÉCLIPSE — Option 2 : Volcan
# ---------------------------------------------------------------------------
def scene_volcan():
    rng = random.Random(51)
    img = vgrad(SW, SH, [(0, (12, 6, 14)), (0.45, (44, 14, 26)), (0.74, (104, 30, 24)), (1, (20, 8, 14))])
    etoiles(ImageDraw.Draw(img), rng, 40, 100, (120, 70, 60), (255, 190, 150))
    halo(img, 360, 92, 250, (255, 110, 50), 0.78, 1.8)
    d = ImageDraw.Draw(img)
    # cône volcanique
    d.polygon([(84, 264), (636, 264), (432, 76), (360, 94), (296, 76)], fill=(24, 10, 16))
    d.polygon([(296, 76), (360, 94), (432, 76), (404, 66), (360, 80), (318, 66)], fill=(40, 16, 20))
    # cratère incandescent
    d.polygon([(322, 84), (360, 96), (398, 84), (360, 106)], fill=(255, 150, 56))
    halo(img, 360, 92, 60, (255, 190, 90), 0.95, 2.2)
    # coulées de lave
    for (pts, wd) in [
        ([(352, 100), (330, 152), (296, 200), (262, 250), (250, 264)], 8),
        ([(366, 100), (392, 150), (430, 196), (470, 240), (486, 264)], 7),
        ([(360, 106), (356, 170), (370, 222), (360, 264)], 5),
        ([(330, 152), (300, 170)], 5), ([(430, 196), (462, 196)], 4),
    ]:
        d.line(pts, fill=(255, 120, 44), width=wd, joint="curve")
        d.line(pts, fill=(255, 190, 90), width=max(2, wd // 3), joint="curve")
    # sol + rivière de lave
    d.rectangle([0, 262, SW, SH], fill=(20, 8, 14))
    d.polygon([(0, 300), (0, 276), (120, 270), (240, 284), (380, 272), (520, 286), (640, 272), (720, 280), (720, 300)], fill=(255, 104, 40))
    d.polygon([(0, 300), (0, 288), (140, 284), (300, 292), (470, 284), (640, 290), (720, 288), (720, 300)], fill=(255, 180, 86))
    halo(img, 360, 284, 230, (255, 110, 40), 0.5, 2.0)
    # braises
    for _ in range(20):
        x, y = rng.uniform(40, SW - 40), rng.uniform(60, 250)
        halo(img, x, y, 8, (255, 140, 60), 0.7, 2.0)
    halo(img, 520, 252, 140, (255, 140, 80), 0.85, 1.9)
    poser_bobo(img, 474, 186, 96)
    return img


# ---------------------------------------------------------------------------
#  Mini-tuiles (aperçu de style de sol / mur par thème) et palettes
# ---------------------------------------------------------------------------
def mini_tuile(size, fond, bord, motif, accent, kind):
    """Tuile stylisée : 'sol' (dalle plate) ou 'mur' (bloc)."""
    S = 4
    w = size * S
    img = Image.new("RGBA", (w, w), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    r = int(w * 0.18)
    d.rounded_rectangle([w * 0.03, w * 0.03, w * 0.97, w * 0.97], radius=r, fill=fond, outline=bord, width=int(w * 0.035))
    if kind == "mur":
        d.rounded_rectangle([w * 0.16, w * 0.16, w * 0.84, w * 0.84], radius=int(w * 0.1), fill=tuple(max(0, c - 14) for c in fond),
                            outline=tuple(min(255, c + 30) for c in bord), width=int(w * 0.025))
        d.line([(w * 0.2, w * 0.11), (w * 0.8, w * 0.11)], fill=tuple(min(255, c + 40) for c in bord), width=int(w * 0.028))
    if motif == "feuilles":
        for (cx, cy, s) in [(0.36, 0.42, 0.14), (0.62, 0.60, 0.16), (0.40, 0.72, 0.10)]:
            d.arc([w * (cx - s), w * (cy - s * 0.6), w * (cx + s), w * (cy + s * 0.6)], 200, 20, fill=accent, width=int(w * 0.03))
    elif motif == "sable":
        for k in range(3):
            y = w * (0.32 + k * 0.16)
            pts = [(w * 0.16 + i * w * 0.034, y + math.sin(i * 0.9 + k) * w * 0.035) for i in range(20)]
            d.line(pts, fill=accent, width=int(w * 0.028), joint="curve")
    elif motif == "facettes":
        d.line([(w * 0.26, w * 0.80), (w * 0.52, w * 0.22), (w * 0.76, w * 0.74)], fill=accent, width=int(w * 0.03), joint="curve")
        d.line([(w * 0.52, w * 0.22), (w * 0.56, w * 0.70)], fill=tuple(min(255, c + 40) for c in accent), width=int(w * 0.022))
    elif motif == "lave":
        pts = [(w * 0.2, w * 0.3), (w * 0.42, w * 0.5), (w * 0.38, w * 0.66), (w * 0.64, w * 0.8), (w * 0.8, w * 0.62)]
        d.line(pts, fill=accent, width=int(w * 0.045), joint="curve")
        d.line(pts, fill=(255, 214, 140), width=int(w * 0.016), joint="curve")
    return img.resize((size, size), Image.LANCZOS)


CONCEPTS = [
    dict(monde="MONDE 1  ·  AUBE", theme="Forêt", accent=(255, 199, 87), fichier="09-env-foret.png",
         desc="Aube dans les bois : sapins et feuillus en silhouette, sol mousseux, lucioles ambrées. Ambiance fraîche et mystérieuse.",
         pal=dict(sol=(12, 36, 34), mur=(20, 36, 46), accent=(255, 199, 87), lumiere=(255, 176, 92)),
         tuiles=("feuilles", (12, 36, 34), (26, 74, 62), (30, 64, 56), (64, 160, 110)),
         scene=scene_foret),
    dict(monde="MONDE 2  ·  CRÉPUSCULE", theme="Désert", accent=(255, 92, 194), fichier="09-env-desert.png",
         desc="Crépuscule sur les dunes : sable rose, mesas et cactus en ombre chinoise, soleil bas magenta.",
         pal=dict(sol=(44, 22, 40), mur=(56, 26, 40), accent=(255, 92, 194), lumiere=(255, 140, 170)),
         tuiles=("sable", (44, 22, 40), (104, 46, 72), (66, 32, 50), (214, 120, 140)),
         scene=scene_desert),
    dict(monde="MONDE 3  ·  ÉCLIPSE  —  option 1", theme="Caverne de cristal", accent=(163, 133, 255), fichier="09-env-cristal.png",
         desc="Caverne de cristaux violets, éclipse dans une ouverture de la grotte, reflets cyan sur les parois.",
         pal=dict(sol=(22, 18, 52), mur=(30, 24, 66), accent=(163, 133, 255), lumiere=(150, 200, 255)),
         tuiles=("facettes", (22, 18, 52), (74, 62, 148), (34, 28, 74), (163, 133, 255)),
         scene=scene_cristal),
    dict(monde="MONDE 3  ·  ÉCLIPSE  —  option 2", theme="Volcan", accent=(255, 140, 70), fichier="09-env-volcan.png",
         desc="Cône volcanique, coulées et rivière de lave, braises dans un ciel de cendres.",
         pal=dict(sol=(30, 14, 18), mur=(38, 18, 22), accent=(255, 140, 70), lumiere=(255, 190, 100)),
         tuiles=("lave", (30, 14, 18), (92, 40, 32), (44, 22, 24), (255, 130, 50)),
         scene=scene_volcan),
]


def composer(scenes):
    W = 1250
    ligne_h = 300 + 26
    haut = 118
    H = haut + len(CONCEPTS) * ligne_h + 14
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((40, 54), "BOBO  ·  Environnements des mondes — exemples avant intégration", font=font(32), fill=TEXT, anchor="ls")
    d.text((40, 90), "Chaque monde aurait son décor et sa palette. Choisis pour le Monde 3 : option 1 (Caverne de cristal) ou option 2 (Volcan).",
           font=font(17, False), fill=MUTED, anchor="ls")
    for k, (c, scene) in enumerate(zip(CONCEPTS, scenes)):
        y = haut + k * ligne_h
        sheet.paste(scene, (40, y))
        d.rectangle([39, y - 1, 40 + SW, y + SH], outline=(40, 56, 96), width=1)
        xi = 40 + SW + 34
        acc = c["accent"]
        d.text((xi, y + 24), c["monde"], font=font(15), fill=acc, anchor="ls")
        d.text((xi, y + 68), c["theme"], font=font(36), fill=TEXT, anchor="ls")
        # description sur 3 lignes max
        mots, lignes, cur = c["desc"].split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(15, False)) > 400 and cur:
                lignes.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            lignes.append(cur)
        for li, l in enumerate(lignes[:3]):
            d.text((xi, y + 100 + li * 23), l, font=font(15, False), fill=(170, 184, 214), anchor="ls")
        # palette
        yp = y + 186
        d.text((xi, yp - 10), "PALETTE", font=font(11), fill=DIM, anchor="ls")
        for n, (lab, key) in enumerate([("Sol", "sol"), ("Mur", "mur"), ("Accent", "accent"), ("Lumière", "lumiere")]):
            x = xi + n * 58
            d.rounded_rectangle([x, yp, x + 46, yp + 46], radius=10, fill=c["pal"][key], outline=(120, 140, 180), width=1)
            d.text((x + 23, yp + 60), lab, font=font(11, False), fill=MUTED, anchor="ms")
        # aperçu tuiles (sol, mur)
        motif, fond, bord, motif_c, accent = c["tuiles"]
        xt = xi + 250
        d.text((xt, yp - 10), "TUILES EN JEU", font=font(11), fill=DIM, anchor="ls")
        t1 = mini_tuile(58, fond, bord, motif, motif_c, "sol")
        t2 = mini_tuile(58, tuple(min(255, v + 14) for v in fond), bord, motif, motif_c, "mur")
        sheet.paste(t1, (xt, yp), t1)
        sheet.paste(t2, (xt + 66, yp), t2)
        d.text((xt + 29, yp + 72), "Sol", font=font(11, False), fill=MUTED, anchor="ms")
        d.text((xt + 95, yp + 72), "Mur", font=font(11, False), fill=MUTED, anchor="ms")
    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "09-environnements-mondes.png")
    sheet.save(chemin)
    return chemin


def main():
    os.makedirs(OUT, exist_ok=True)
    scenes = []
    for c in CONCEPTS:
        img = c["scene"]()
        img.save(os.path.join(OUT, c["fichier"]))
        scenes.append(img)
    chemin = composer(scenes)
    print("Planche generee :", chemin)
    print("Scenes :", ", ".join(c["fichier"] for c in CONCEPTS))


if __name__ == "__main__":
    main()
