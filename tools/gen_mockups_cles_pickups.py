# -*- coding: utf-8 -*-
"""Maquettes (proposition) — CLÉS à la place des cœurs (portail) + pickups d'armes à identité propre + SFX de clés.
Exemples AVANT toute intégration dans le jeu. Génère docs/designs/23-cles-et-pickups-armes.png
et des WAV d'écoute dans docs/designs/23-sfx-cles/.
Usage : python tools/gen_mockups_cles_pickups.py
"""
import math
import os
import random
import wave

from PIL import Image, ImageDraw, ImageFilter

import art
import gen_audio as ga
import gen_mockups_marche as gm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")
WAV_DIR = os.path.join(OUT, "23-sfx-cles")
SPR = os.path.join(ROOT, "assets", "sprites")
UI = os.path.join(ROOT, "assets", "ui", "icones")

TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)
font = gm.font

# (corps, clair, sombre, contour, halo, motif)
PAL_KEYS = {
    "foret": dict(nom="Clé Sylvestre", corps=(86, 200, 130), clair=(190, 255, 205), sombre=(30, 90, 60),
                  contour=(8, 22, 16), halo=(120, 240, 170)),
    "desert": dict(nom="Clé du Crépuscule", corps=(255, 206, 110), clair=(255, 242, 196), sombre=(150, 96, 40),
                   contour=(44, 18, 30), halo=(255, 200, 110)),
    "volcan": dict(nom="Clé de Lave", corps=(255, 150, 70), clair=(255, 220, 156), sombre=(120, 50, 30),
                   contour=(26, 10, 8), halo=(255, 140, 60)),
}


def _leaf_poly(cx, cy, r, ang):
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


def _star4(d, x, y, r, col, S, alpha=1.0):
    a = int(255 * alpha)
    pts = []
    for k in range(8):
        ang = k * math.pi / 4.0
        rr = r if k % 2 == 0 else r * 0.34
        pts.append(((x + math.cos(ang) * rr) * S, (y + math.sin(ang) * rr) * S))
    d.polygon(pts, fill=col + (a,))


def _ko(d, x, y, r, col, S, outline=None, w=1.4):
    """Losange (contour éventuel)."""
    pts = [(x, y - r), (x + r, y), (x, y + r), (x - r, y)]
    pp = [(px * S, py * S) for px, py in pts]
    if outline is not None:
        d.line(pp + [pp[0]], fill=outline, width=int(w * S), joint="curve")
    d.polygon(pp, fill=col)


# ---------------------------------------------------------------------------
#  Clés (2 images A/B par monde) — 64 unités, rotation ~-34°
# ---------------------------------------------------------------------------
def render_cle(theme, frame=0, size=120):
    p = PAL_KEYS[theme]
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
    # reflets
    d.line([(27 * S, 31.4 * S), (57 * S, 31.4 * S)], fill=p["clair"], width=int(1.1 * S))
    d.arc([(16 - 10.0) * S, (32 - 10.0) * S, (16 + 10.0) * S, (32 + 10.0) * S], 195, 262, fill=p["clair"],
          width=int(1.4 * S))
    # motif du monde
    if theme == "foret":
        d.polygon([(x * S, y * S) for x, y in _leaf_poly(16.2, 32.0, 6.4, -0.55)], fill=(140, 240, 175))
        d.line([(11.6 * S, 33.4 * S), (20.4 * S, 30.4 * S)], fill=(20, 70, 46), width=int(0.8 * S))
        d.polygon([(x * S, y * S) for x, y in _leaf_poly(10.2, 24.2, 4.6, -1.9)], fill=(120, 240, 170))
    elif theme == "desert":
        d.arc([(16 - 5.8) * S, (32 - 5.8) * S, (16 + 5.8) * S, (32 + 5.8) * S], 40, 262, fill=p["clair"],
              width=int(2.2 * S))
        _star4(d, 32.0, 24.0, 2.6, p["clair"], S)
    else:
        _ko(d, 16.0, 32.0, 5.6, p["clair"], S)
        d.ellipse([(16 - 2.2) * S, (32 - 2.2) * S, (16 + 2.2) * S, (32 + 2.2) * S], fill=(255, 240, 200, 255))
        d.line([(36.5 * S, 30.2 * S), (39.0 * S, 32.0 * S), (36.5 * S, 33.8 * S)], fill=p["clair"], width=int(1.0 * S))
        d.line([(47.5 * S, 29.8 * S), (50.0 * S, 32.0 * S)], fill=p["clair"], width=int(1.0 * S))
    # éclats (A/B)
    if frame == 0:
        _star4(d, 45.0, 16.0, 3.2, p["clair"], S)
        _star4(d, 18.0, 50.0, 2.2, p["clair"], S, 0.8)
    else:
        _star4(d, 43.5, 13.5, 4.0, p["clair"], S)
        _star4(d, 20.5, 51.5, 2.8, p["clair"], S, 0.9)
        _star4(d, 52.0, 36.0, 2.2, p["clair"], S, 0.8)
    ang = -34.0 + (2.5 if frame == 1 else 0.0)
    lay = lay.rotate(ang, resample=Image.BICUBIC, center=(W / 2.0, W / 2.0))
    small = lay.resize((size, size), Image.LANCZOS)
    glow = art.radial_glow(size, size / 64.0, [(32, 32, 27, p["halo"], 105 + 40 * frame)])
    return Image.alpha_composite(glow, small)


# ---------------------------------------------------------------------------
#  Pickups d'armes — identité propre à chaque arme (plus de cœurs)
# ---------------------------------------------------------------------------
def render_pickup(kind, frame=0, size=120):
    S = 6
    W = 64 * S
    lay = Image.new("RGBA", (W, W), (0, 0, 0, 0))
    d = ImageDraw.Draw(lay)
    if kind == "pistolet":
        # Éclair doré : étoile à 4 branches dorée + éclair sombre au centre
        col, hi, edge, halo = (255, 214, 110), (255, 248, 214), (8, 12, 24), (255, 214, 110)

        def star(r, colr, k=0.42):
            pts = []
            for i in range(8):
                ang = i * math.pi / 4.0 - math.pi / 2.0
                rr = r if i % 2 == 0 else r * k
                pts.append(((32 + math.cos(ang) * rr) * S, (32 + math.sin(ang) * rr) * S))
            d.polygon(pts, fill=colr)
        star(30.0, edge, 0.46)
        star(25.0, col, 0.44)
        star(14.0, hi, 0.56)
        # éclair sombre au centre
        d.polygon([(34.5 * S, 13.5 * S), (40.5 * S, 13.5 * S), (36.0 * S, 26.5 * S), (42.0 * S, 26.5 * S),
                   (27.5 * S, 50.5 * S), (31.5 * S, 34.0 * S), (26.0 * S, 34.0 * S)], fill=(70, 40, 6, 255))
        for (x, y, r) in ((50, 18, 2.8), (14, 26, 2.2), (48, 48, 2.4)) if frame == 0 else ((51, 16, 3.2), (13, 24, 2.8), (50, 50, 2.8)):
            _star4(d, x, y, r, hi, S)
    elif kind == "givre":
        # Nuage de givre : nuage bleu-blanc + flocon dedans + petits cristaux qui tombent
        col, hi, edge, halo = (176, 224, 255), (236, 250, 255), (10, 22, 44), (140, 220, 255)

        def cloud(grow):
            for (cx, cy, r) in ((22, 30, 11), (32, 24, 13.5), (43, 30, 11)):
                rr = r + grow
                d.ellipse([(cx - rr) * S, (cy - rr) * S, (cx + rr) * S, (cy + rr) * S], fill=edge)
            d.rounded_rectangle([(12 - grow) * S, (30 - grow * 0.4) * S, (50 + grow) * S, (43 + grow) * S],
                                radius=int((8 + grow) * S), fill=edge)
        cloud(1.8)
        for (cx, cy, r) in ((22, 30, 11), (32, 24, 13.5), (43, 30, 11)):
            d.ellipse([(cx - r) * S, (cy - r) * S, (cx + r) * S, (cy + r) * S], fill=col)
        d.rounded_rectangle([12 * S, 30 * S, 50 * S, 43 * S], radius=int(8 * S), fill=col)
        # ombre bleue bas du nuage + reflet clair haut
        d.ellipse([23 * S, 34 * S, 43 * S, 41 * S], fill=(150, 205, 245, 255))
        d.ellipse([24 * S, 17 * S, 38 * S, 27 * S], fill=hi)
        # flocon au centre
        fx, fy = 32.0, 33.0
        for k in range(6):
            ang = k * math.pi / 3.0
            x1, y1 = fx + math.cos(ang) * 6.4, fy + math.sin(ang) * 6.4
            d.line([(fx * S, fy * S), (x1 * S, y1 * S)], fill=(40, 96, 156), width=int(1.6 * S))
        for (x, y, r) in ((20, 50, 2.6), (33, 54, 3.0), (47, 49, 2.4)) if frame == 0 else ((18, 51, 3.0), (34, 55, 2.6), (48, 50, 2.8)):
            for k in range(3):
                ang = k * math.pi / 3.0
                d.line([((x - math.cos(ang) * r) * S, (y - math.sin(ang) * r) * S),
                        ((x + math.cos(ang) * r) * S, (y + math.sin(ang) * r) * S)], fill=(210, 240, 255), width=int(1.1 * S))
    else:
        # Orbe de choc : roche de basalte ronde + arcs de choc orange + fissure
        col, hi, edge, halo = (62, 32, 26), (255, 220, 156), (8, 4, 4), (255, 140, 60)
        d.ellipse([9 * S, 13 * S, 55 * S, 59 * S], fill=edge)
        d.ellipse([12 * S, 16 * S, 52 * S, 56 * S], fill=col)
        d.arc([14 * S, 18 * S, 50 * S, 54 * S], 200, 280, fill=(96, 52, 40), width=int(2.0 * S))
        # arcs de choc orange (côté droit)
        for rr, w, a in ((8.0, 2.6, 235), (14.0, 2.2, 180), (19.5, 1.8, 130)):
            d.arc([(32 - rr) * S, (36 - rr) * S, (32 + rr) * S, (36 + rr) * S], -62, 62, fill=halo + (a,), width=int(w * S))
        # cœur lumineux + fissure
        d.ellipse([26.5 * S, 30.5 * S, 37.5 * S, 41.5 * S], fill=(255, 150, 70, 255))
        d.ellipse([29.2 * S, 33.2 * S, 34.8 * S, 38.8 * S], fill=(255, 236, 190, 255))
        d.line([(22 * S, 26 * S), (27 * S, 30 * S), (24 * S, 35 * S)], fill=halo, width=int(1.8 * S))
        d.line([(44 * S, 43 * S), (40 * S, 40 * S), (43 * S, 35 * S)], fill=halo, width=int(1.8 * S))
        if frame == 1:
            _star4(d, 50.0, 20.0, 3.0, hi, S)
            _star4(d, 15.0, 46.0, 2.2, hi, S, 0.8)
    small = lay.resize((size, size), Image.LANCZOS)
    glow = art.radial_glow(size, size / 64.0, [(32, 32, 27, halo, 85 + 35 * frame)])
    return Image.alpha_composite(glow, small)


# ---------------------------------------------------------------------------
#  SFX de clés (nouveaux — pas les sons « cœur » de la v1.1) : aperçus à écouter
# ---------------------------------------------------------------------------
def _sfx_cle_ramassee():
    b = ga.silence(0.26)
    ga.mix(b, ga.tone(2093, 0.10, "tri", 0.30, 0.001, 0.075))
    ga.mix(b, ga.tone(2637, 0.09, "sine", 0.22, 0.001, 0.07), 0.012)
    ga.mix(b, ga.tone(1568, 0.12, "sine", 0.20, 0.001, 0.09), 0.0)
    ga.mix(b, ga.bruit_filtre(0.03, 0.22, 0.0006, 0.026, lp=1.0, hp=0.62, seed=71), 0.0)
    ga.mix(b, ga.tone(240, 0.05, "sine", 0.14, 0.002, 0.04, slide=-0.3), 0.0)
    return b


def _sfx_toutes_cles():
    b = ga.silence(0.60)
    # petit jingle de trousseau (4 grelots rapides)
    for i, f in enumerate((1976, 2349, 2637, 3136)):
        ga.mix(b, ga.tone(f, 0.11, "tri", 0.26, 0.001, 0.085), i * 0.045)
        ga.mix(b, ga.tone(f * 1.5, 0.07, "sine", 0.12, 0.001, 0.055), i * 0.045 + 0.006)
    # accord montant + souffle de portail
    for i, n in enumerate(("E6", "G6", "B6")):
        ga.mix(b, ga.tone(ga.freq(n), 0.30, "sine", 0.22, 0.004, 0.22), 0.16 + i * 0.055)
    ga.mix(b, ga.bruit_filtre(0.42, 0.13, 0.06, 0.34, lp=0.5, hp=0.3, seed=72), 0.12)
    ga.mix(b, ga.tone(392, 0.30, "tri", 0.14, 0.004, 0.24), 0.20)
    return b


def _lire_wav(chemin):
    with wave.open(chemin, "rb") as w:
        n = w.getnframes()
        data = w.readframes(n)
    vals = []
    for i in range(0, len(data), 2):
        v = data[i] | (data[i + 1] << 8)
        if v >= 32768:
            v -= 65536
        vals.append(v / 32768.0)
    return vals


def _onde(d, x, y, w, h, samples, couleur, titre, sous):
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    cy = y + h / 2.0 + 6
    d.line([x + 10, cy, x + w - 10, cy], fill=(30, 42, 74), width=1)
    n = len(samples)
    span = w - 20
    amp = h / 2.0 - 24
    for col in range(int(span)):
        i0 = int(col * n / span)
        i1 = max(i0 + 1, int((col + 1) * n / span))
        seg = samples[i0:min(n, i1)]
        if not seg:
            continue
        lo, hi = min(seg), max(seg)
        d.line([x + 10 + col, cy - hi * amp, x + 10 + col, cy - lo * amp], fill=couleur, width=1)
    d.text((x + 10, y + 10), titre, font=font(11.5), fill=TEXT, anchor="lm")
    d.text((x + w - 10, y + 10), sous, font=font(9.5, False), fill=MUTED, anchor="rm")


# ---------------------------------------------------------------------------
#  Planche
# ---------------------------------------------------------------------------
def _cell(img, c=120):
    cell = Image.new("RGBA", (c, c), (12, 18, 36, 255))
    im = img.resize((c - 8, c - 8), Image.LANCZOS)
    cell.alpha_composite(im, (4, 4))
    d = ImageDraw.Draw(cell)
    d.rounded_rectangle([0, 0, c - 1, c - 1], radius=14, outline=(32, 44, 78), width=2)
    return cell.convert("RGB")


def composer():
    W = 1080
    M = 20
    CELL = 120

    # --- WAV d'écoute ---
    os.makedirs(WAV_DIR, exist_ok=True)
    b1 = _sfx_cle_ramassee()
    b2 = _sfx_toutes_cles()
    w1 = os.path.join(WAV_DIR, "cle_ramassee.wav")
    w2 = os.path.join(WAV_DIR, "toutes_cles.wav")
    ga.write_wav(w1, b1, 0.80)
    ga.write_wav(w2, b2, 0.80)

    # --- hauteurs ---
    HAUT = 104
    y = HAUT
    # Section 1 : clés
    y_cl = y + 26
    y_sfx = y_cl + 3 * (CELL + 16) + 38
    SFX_H = 128
    y_arm = y_sfx + SFX_H + 34
    ARM_H = 296
    y_hud = y_arm + ARM_H + 36
    HUD_H = 92
    y_foot = y_hud + HUD_H + 12
    FOOT = 118
    H = y_foot + FOOT + 16

    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((M, 42), "BOBO  ·  Proposition — Clés à la place des cœurs (portail) & pickups d'armes à identité propre",
           font=font(21), fill=TEXT, anchor="ls")
    d.text((M, 74), "Exemples AVANT intégration · tout le reste reste comme en v1.1 (règles, portail, ennemis, HUD, armes) · nouveaux sons de clé : aperçus dans docs/designs/23-sfx-cles/",
           font=font(11.5), fill=MUTED, anchor="ls")

    d.text((M, y + 10), "1 · Les cœurs de lumière à collecter deviennent des CLÉS (pour ouvrir le portail) — une clé par monde, 2 images A/B",
           font=font(14.5), fill=TEXT, anchor="ls")
    heart = Image.open(os.path.join(SPR, "objets", "coeur_a.png")).convert("RGBA")
    descs = {
        "foret": "Clé Sylvestre : laiton vert mousse, anneau orné d'une feuille et d'une jeune pousse, reflets vert clair.",
        "desert": "Clé du Crépuscule : or rose, anneau orné d'un croissant et d'une étoile, reflets dorés.",
        "volcan": "Clé de Lave : cuivre basalte, anneau en losange avec braise au centre, fissures rougeoyantes.",
    }
    acc = {"foret": (140, 236, 176), "desert": (255, 156, 206), "volcan": (255, 166, 96)}
    for th in ("foret", "desert", "volcan"):
        yy = y_cl
        d.text((M, yy + 16), PAL_KEYS[th]["nom"], font=font(13.5), fill=acc[th], anchor="ls")
        mots, l2, cur = descs[th].split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(10.5, False)) > 250 and cur:
                l2.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            l2.append(cur)
        for i, l in enumerate(l2[:4]):
            d.text((M, yy + 38 + i * 14), l, font=font(10.5, False), fill=DESC, anchor="ls")
        d.text((M, yy + 38 + len(l2[:4]) * 14 + 6), "Même rôle que le cœur : à ramasser pour ouvrir le portail.", font=font(10, False), fill=MUTED, anchor="ls")
        for j, (img, cap) in enumerate(((render_cle(th, 0), "A · repos"), (render_cle(th, 1), "B · scintille"),
                                        (heart, "remplace : cœur v1.1"))):
            x = 300 + j * (CELL + 12)
            sheet.paste(_cell(img, CELL), (x, yy))
            d.text((x + CELL / 2, yy + CELL + 11), cap, font=font(10.5, False), fill=MUTED, anchor="mm")
        y_cl += CELL + 16

    # Section 2 : SFX clés
    d.text((M, y_sfx - 8), "2 · Nouveaux sons de clé (les autres sons — pas, dégâts, armes, boss… — restent ceux de la v1.1)", font=font(14.5), fill=TEXT, anchor="ls")
    _onde(d, M, y_sfx + 6, 508, 96, _lire_wav(w1), (255, 214, 110), "cle_ramassee.wav — clé ramassée",
          "grelot métallique + clic · 0,26 s")
    _onde(d, M + 532, y_sfx + 6, 508, 96, _lire_wav(w2), (140, 236, 176), "toutes_cles.wav — toutes les clés",
          "jingle de trousseau montant + souffle de portail · 0,60 s")
    d.text((M, y_sfx + 112), "À écouter : docs/designs/23-sfx-cles/cle_ramassee.wav et toutes_cles.wav — ni l'un ni l'autre ne réutilise « coeur » / « coeur_tous » de la v1.1.",
           font=font(10, False), fill=MUTED, anchor="ls")

    # Section 3 : pickups d'armes à identité propre
    d.text((M, y_arm - 8), "3 · Pickups d'armes : une identité visuelle propre à chaque arme (plus de cœurs d'armes)", font=font(14.5), fill=TEXT, anchor="ls")
    armes = [
        dict(kind="pistolet", nom="Éclair doré", col=(255, 214, 110), sous="Pistolet de lumière — Monde 1",
             desc="Étoile à 4 branches dorée avec un éclair sombre au centre et de petites étincelles. Remplace cœur_arme_pistolet."),
        dict(kind="givre", nom="Nuage de givre", col=(140, 220, 255), sous="Souffle de givre — Monde 2",
             desc="Petit nuage bleu-blanc avec un flocon dessiné dedans et 3 cristaux qui tombent. Remplace cœur_arme_givre."),
        dict(kind="marteau", nom="Orbe de choc", col=(255, 150, 70), sous="Marteau — Monde 3",
             desc="Roche de basalte ronde avec arcs de choc orange, cœur de braise et fissures. Remplace cœur_arme_marteau."),
    ]
    for i, a in enumerate(armes):
        x0 = M + i * 352
        d.rounded_rectangle([x0, y_arm, x0 + 336, y_arm + ARM_H], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
        d.text((x0 + 12, y_arm + 20), a["nom"], font=font(14.5), fill=a["col"], anchor="ls")
        d.text((x0 + 12, y_arm + 38), a["sous"], font=font(10.5, False), fill=MUTED, anchor="ls")
        AC = 108
        for j, (img, cap) in enumerate(((render_pickup(a["kind"], 0), "A"), (render_pickup(a["kind"], 1), "B"))):
            cx = x0 + 16 + j * (AC + 8)
            sheet.paste(_cell(img, AC), (cx, y_arm + 52))
            d.text((cx + AC / 2, y_arm + 52 + AC + 10), cap, font=font(10.5, False), fill=MUTED, anchor="mm")
        # petit aperçu « taille en jeu »
        sx = x0 + 16 + 2 * (AC + 8) + 4
        sheet.paste(_cell(render_pickup(a["kind"], 1), 68), (sx, y_arm + 74))
        d.text((sx + 34, y_arm + 74 + 68 + 8), "taille en jeu", font=font(8.5, False), fill=MUTED, anchor="mm")
        mots, l2, cur = a["desc"].split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(10.5, False)) > 308 and cur:
                l2.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            l2.append(cur)
        for k, l in enumerate(l2[:4]):
            d.text((x0 + 12, y_arm + 52 + AC + 30 + k * 14), l, font=font(10.5, False), fill=DESC, anchor="ls")

    # Section 4 : HUD compteur
    y_hud_t = y_hud
    d.text((M, y_hud_t - 4), "4 · HUD : seul le compteur change (l'icône cœur devient une clé, même position, même taille)", font=font(14.5), fill=TEXT, anchor="ls")
    hud_y = y_hud_t + 22
    # maquette HUD avant/après
    box = Image.new("RGBA", (620, 62), (12, 18, 36, 255))
    bd = ImageDraw.Draw(box)
    bd.rounded_rectangle([0, 0, 619, 61], radius=12, outline=(40, 54, 92), width=2)
    # avant
    hc = Image.open(os.path.join(UI, "hud_coeur.png")).convert("RGBA").resize((38, 38), Image.LANCZOS)
    box.alpha_composite(hc, (24, 11))
    bd = ImageDraw.Draw(box)
    bd.text((66, 32), "0 / 4", font=font(21), fill=(232, 245, 255), anchor="lm")
    bd.text((190, 32), "v1.1 (cœur)", font=font(10.5, False), fill=MUTED, anchor="lm")
    # après
    key_ic = render_cle("foret", 0, 64)
    key_ic = art.contour_ombre(key_ic, padding=8, contour=3, blur=2.2).resize((48, 48), Image.LANCZOS)
    box.alpha_composite(key_ic, (330, 7))
    bd = ImageDraw.Draw(box)
    bd.text((382, 32), "0 / 4", font=font(21), fill=(232, 245, 255), anchor="lm")
    bd.text((506, 32), "nouveau : clé", font=font(10.5, False), fill=(140, 236, 176), anchor="lm")
    sheet.paste(box.convert("RGB"), (M, hud_y))
    d.text((M + 632, hud_y + 14), "Le reste du HUD (sans panneau, contour + ombre, arme, chrono, pause,", font=font(10, False), fill=MUTED, anchor="ls")
    d.text((M + 632, hud_y + 30), "icônes de vie du boss) ne change pas.", font=font(10, False), fill=MUTED, anchor="ls")

    # Footer
    d.rounded_rectangle([M, y_foot, W - M, y_foot + FOOT], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((M + 20, y_foot + 20), "Règles proposées", font=font(14.5), fill=TEXT, anchor="ls")
    puces = [
        "Stages : les cœurs de lumière à collecter pour ouvrir le portail sont remplacés par des clés (même rôle, mêmes règles : toutes les clés → portail ouvert ; « 3 clés sur 5 » ouvrent le monde suivant).",
        "Sons : nouveau son à chaque clé ramassée (cle_ramassee) et nouveau son quand toutes les clés sont réunies (toutes_cles) — différents de « coeur » / « coeur_tous » de la v1.1 ; tous les autres sons restent identiques à la v1.1.",
        "Armes : les pickups ne sont plus des cœurs — Pistolet = Éclair doré, Givre = Nuage de givre, Marteau = Orbe de choc (2 images A/B, halo + pulsation en jeu, mêmes effets d'apparition / expiration).",
        "Les cœurs de SOIN de l'arène de boss restent des cœurs (jaunes) ; seul le compteur de progression des stages passe du cœur à la clé. Aucun changement de gameplay.",
        "Maquette seule : aucun code de jeu modifié pour l'instant (à valider avant intégration).",
    ]
    for i, p in enumerate(puces):
        d.text((M + 24, y_foot + 42 + i * 15.5), "•  " + p, font=font(10, False), fill=DESC, anchor="ls")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "23-cles-et-pickups-armes.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
