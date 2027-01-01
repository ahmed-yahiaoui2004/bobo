# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — BOSS de fin de monde : Gardien Sylvestre / du Crépuscule / Colosse de Lave.
Exemples AVANT toute intégration dans le jeu. Génère docs/designs/17-boss-par-monde.png
Usage : python tools/gen_mockups_boss.py
"""
import math
import os

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter

import art
import art_themes as at
import art_themes as thm
import gen_mockups_marche as gm
import gen_mockups_marche_mondes as gmm

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")

TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)
ACC = {"foret": (140, 236, 176), "desert": (255, 156, 206), "volcan": (255, 166, 96)}
LV = {"foret": (120, 240, 170), "desert": (255, 140, 196), "volcan": (255, 150, 60)}

font = gm.font


def _arc(c, cx, cy, r, a0, a1, color, w=3.0, steps=16):
    pts = []
    for k in range(steps + 1):
        a = math.radians(a0 + (a1 - a0) * k / steps)
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    c.line(pts, color, w=w)


# ---------------------------------------------------------------------------
#  Les 3 boss (canvas 120 logique, style « Ombres néon »)
# ---------------------------------------------------------------------------
def _boss_foret(t, f):
    """Gardien Sylvestre (Forêt) : colosse d'écorce et de mousse, bois de cerf feuillus."""
    c = thm.Cv()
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
        thm._feuille(c, x, y, a, sz, t)
    # tête + bois
    c.rr(38, 26, 82, 58, 12, fill=t["dark"], outline=t["outline"], w=2.4)
    c.line([(60, 28), (60, 15 + dy)], t["outline"], w=2.6)
    c.line([(44, 28), (36, 17 + dy), (26, 12 + dy)], t["outline"], w=3.0)
    c.line([(76, 28), (84, 17 + dy), (94, 12 + dy)], t["outline"], w=3.0)
    for (x, y, a, sz) in ((26, 12 + dy, -2.5, 17), (26, 12 + dy, -1.5, 14), (94, 12 + dy, -0.64, 17),
                          (94, 12 + dy, -1.64, 14), (60, 15 + dy, -1.57, 16), (60, 15 + dy, -0.7, 13), (60, 15 + dy, -2.44, 13)):
        thm._feuille(c, x, y, a, sz, t)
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
    c = thm.Cv()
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
    c = thm.Cv()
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
    thm._braise(c, 112, 44, 2.4, t)
    thm._braise(c, 12, 42, 2.2, t)
    if f:
        thm._braise(c, 102, 36, 1.8, t)
        thm._braise(c, 20, 34, 1.6, t)
    return c


BOSS_FN = {"foret": _boss_foret, "desert": _boss_desert, "volcan": _boss_volcan}
BOSS_INFO = {
    "foret": dict(nom="Gardien Sylvestre", pv=3, invoc="2 Patrouilleurs", rythme="lent (0,60 s / case)"),
    "desert": dict(nom="Gardien du Crépuscule", pv=4, invoc="2 Chasseurs", rythme="vif (0,50 s / case)"),
    "volcan": dict(nom="Colosse de Lave", pv=5, invoc="1 Patrouilleur + 1 Gardien", rythme="charges (0,55 s puis pointe)"),
}


def render_boss(theme, frame=0, hurt=False, size=128):
    t = thm.THEMES[theme]
    img = BOSS_FN[theme](t, frame).out(size)
    if hurt:
        r, g, b, a = img.split()
        rgb = Image.merge("RGB", (r, g, b))
        blanc = Image.new("RGB", img.size, (255, 255, 255))
        rgb = Image.blend(rgb, blanc, 0.55)
        img = Image.merge("RGBA", (*rgb.split(), a))
    return img


def _eclats(img, color=(255, 255, 255)):
    """Petits éclats blancs autour d'un sprite (état « touché »)."""
    d = ImageDraw.Draw(img)
    w, h = img.size
    for (x0, y0, x1, y1) in ((0.06, 0.30, 0.16, 0.22), (0.86, 0.24, 0.96, 0.16), (0.82, 0.78, 0.94, 0.84),
                             (0.08, 0.66, 0.18, 0.74), (0.48, 0.02, 0.52, -0.04)):
        d.line([(x0 * w, y0 * h), (x1 * w, y1 * h)], fill=color, width=2)
    return img


def _cell(img, c=128, radius=14, ring=None):
    """Vignette : fond sombre, sprite centré (image RGBA), bord arrondi, halo au sol optionnel."""
    cell = Image.new("RGBA", (c, c), (12, 18, 36, 255))
    d = ImageDraw.Draw(cell)
    if ring is not None:
        rx, ry = c * 0.30, c * 0.085
        cx, cy = c / 2.0, c * 0.83
        d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=ring + (150,), width=2)
        d.ellipse([cx - rx * 0.62, cy - ry * 0.62, cx + rx * 0.62, cy + ry * 0.62], outline=ring + (90,), width=1)
    im = img if img.mode == "RGBA" else img.convert("RGBA")
    cell.alpha_composite(im, ((c - im.width) // 2, (c - im.height) // 2 - 2))
    gmm._masque_arrondi(cell, radius=radius)
    return cell.convert("RGB")


def composer():
    W = 1080
    GAUCHE = 300
    CELL = 128
    LIGNE = 178
    HAUT = 122

    sheet_h = HAUT + LIGNE * 3 + 36 + 132 + 40 + 206 + 150 + 20
    sheet = Image.new("RGB", (W, sheet_h), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((24, 44), "BOBO  ·  BOSS de fin de monde — proposition : Gardien Sylvestre / du Crépuscule / Colosse de Lave",
           font=font(20), fill=TEXT, anchor="ls")
    d.text((24, 78), "Phase 2 du stage x-5 (après avoir pris le portail) · 15 stages inchangés · mêmes commandes, le Flash = seule arme · exemples avant intégration",
           font=font(12), fill=MUTED, anchor="ls")

    y = HAUT
    for th in ("foret", "desert", "volcan"):
        info = BOSS_INFO[th]
        acc = ACC[th]
        titre = {"foret": "MONDE 1 · AUBE — Forêt", "desert": "MONDE 2 · CRÉPUSCULE — Désert",
                 "volcan": "MONDE 3 · ÉCLIPSE — Volcan"}[th]
        d.text((24, y + 18), titre, font=font(13), fill=acc, anchor="ls")
        d.text((24, y + 40), info["nom"], font=font(17), fill=TEXT, anchor="ls")
        lignes = ["%d PV  ·  invoque %s" % (info["pv"], info["invoc"]),
                  "Rythme : %s" % info["rythme"],
                  "1 Flash = −1 PV · étourdi 1,5 s · invulnérable 2 s après le coup",
                  "Flash sur une ombre invoquée = éliminée (1 PV)"]
        for i, l in enumerate(lignes):
            d.text((24, y + 66 + i * 16), l, font=font(11, False), fill=DESC if i else MUTED, anchor="ls")
        # 3 vignettes : A repos, B souffle, touché
        sprites = [(render_boss(th, 0), "A · repos"), (render_boss(th, 1), "B · souffle / menace"),
                   (_eclats(render_boss(th, 0, hurt=True)), "touché (invulnérable)")]
        for j, (im, cap) in enumerate(sprites):
            x = GAUCHE + j * (CELL + 14)
            sheet.paste(_cell(im, CELL, ring=LV[th]), (x, y))
            d.text((x + CELL / 2, y + CELL + 12), cap, font=font(11, False), fill=MUTED, anchor="mm")
        y += LIGNE

    # --- Déroulé du combat (exemple sur le Désert) ---
    d.text((24, y + 8), "Déroulé du combat (exemple : Désert)", font=font(15), fill=TEXT, anchor="ls")
    etapes = [
        ("1 · Entrée dans l'arène", "entre", "Bobo arrive par le bas, le boss attend au centre"),
        ("2 · Flash sur le boss", "flash", "−1 PV, étourdi 1,5 s, invulnérable 2 s (il blanchit)"),
        ("3 · Ombres invoquées", "invoc", "Flash les élimine (1 PV) ; 4 ombres max à l'écran"),
        ("4 · Boss vaincu", "mort", "gerbe de particules, portail ouvert → MISSION ACCOMPLIE"),
    ]
    cc = 132
    for j, (titre_e, mode, sous) in enumerate(etapes):
        x = GAUCHE + j * (cc + 10)
        cell = gmm._fond_monde(cc, "desert")
        if mode == "entre":
            b = render_boss("desert", 0, size=62)
            cell.alpha_composite(b, ((cc - 62) // 2, 12))
            bo = art.render_bobo("up", "idle", 46)
            cell.alpha_composite(bo, ((cc - 46) // 2, cc - 50))
        elif mode == "flash":
            b = _eclats(render_boss("desert", 0, hurt=True, size=70))
            cell.alpha_composite(b, (cc - 78, 18))
            bo = art.render_bobo("right", "flash", 48)
            cell.alpha_composite(bo, (8, cc - 52))
            dd = ImageDraw.Draw(cell)
            dd.arc([cc - 76, 26, cc + 2, 104], -70, 70, fill=(255, 236, 150, 220), width=3)
        elif mode == "invoc":
            b = render_boss("desert", 1, size=58)
            cell.alpha_composite(b, ((cc - 58) // 2, 6))
            for (px, py, kind) in ((6, cc - 48, "chasseur"), (cc - 44, cc - 46, "chasseur")):
                e = at.render_ennemi_theme("desert", kind, 0, 40)
                cell.alpha_composite(e, (px, py))
        else:
            b = render_boss("desert", 0, size=58)
            r, g, bl, a = b.split()
            a = a.point(lambda v: int(v * 0.35))
            b = Image.merge("RGBA", (r, g, bl, a))
            cell.alpha_composite(b, ((cc - 58) // 2, 10))
            dd = ImageDraw.Draw(cell)
            for k in range(10):
                ang = k * math.tau / 10
                dd.ellipse([cc / 2 + math.cos(ang) * 26 - 3, 46 + math.sin(ang) * 20 - 3,
                            cc / 2 + math.cos(ang) * 26 + 3, 46 + math.sin(ang) * 20 + 3], fill=(255, 160, 210, 230))
            bo = art.render_bobo("right", "flash", 46)
            cell.alpha_composite(bo, ((cc - 46) // 2, cc - 50))
        gmm._masque_arrondi(cell, radius=12)
        sheet.paste(cell.convert("RGB"), (x, y + 26))
        fs = 11
        while fs > 8 and d.textlength(titre_e, font=font(fs)) > cc:
            fs -= 0.5
        d.text((x, y + 26 + cc + 12), titre_e, font=font(fs), fill=TEXT, anchor="ls")
        # sous-texte replié
        mots, l2, cur = sous.split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(9.5, False)) > cc - 4 and cur:
                l2.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            l2.append(cur)
        for i, l in enumerate(l2[:2]):
            d.text((x, y + 26 + cc + 26 + i * 11.5), l, font=font(9.5, False), fill=MUTED, anchor="ls")
    y += 36 + cc + 40

    # --- HUD boss ---
    d.text((24, y + 8), "HUD pendant le combat", font=font(15), fill=TEXT, anchor="ls")
    for i, l in enumerate(["Nom du boss + pips de PV (losanges) en haut au centre,",
                           "sous la barre de HUD existante (paysage) ;",
                           "en portrait : compact, aligné dans la barre du haut.",
                           "Les pips s'éteignent à chaque Flash réussi."]):
        d.text((24, y + 32 + i * 15), l, font=font(11, False), fill=DESC, anchor="ls")
    for k, th in enumerate(("foret", "desert", "volcan")):
        info = BOSS_INFO[th]
        yy = y + 12 + k * 62
        acc = ACC[th]
        bx, bw, bh = GAUCHE, 520, 48
        d.rounded_rectangle([bx, yy, bx + bw, yy + bh], radius=14, fill=(10, 17, 36), outline=(32, 52, 92), width=2)
        d.text((bx + 16, yy + bh // 2 + 1), info["nom"].upper(), font=font(12.5), fill=acc, anchor="lm")
        n = info["pv"]
        restants = n - (0 if th == "foret" else (1 if th == "desert" else 2))  # exemple de PV restants
        for p in range(n):
            cx = bx + bw - 26 - p * 22
            cy = yy + bh // 2
            col = LV[th] if p < restants else (58, 70, 96)
            pts = [(cx, cy - 8), (cx + 8, cy), (cx, cy + 8), (cx - 8, cy)]
            d.polygon(pts, fill=col)
            if p < restants:
                d.polygon([(cx - 3, cy - 3), (cx + 3, cy - 3), (cx, cy + 2)], fill=(255, 255, 255))
    y += 206

    # --- Notes d'intégration ---
    d.rounded_rectangle([24, y, W - 24, y + 128], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((44, y + 22), "Intégration prévue (après validation de la planche)", font=font(15), fill=TEXT, anchor="ls")
    puces = [
        "Assets 100 % générés par scripts : 3 boss × 3 images (A, B, touché) + 1 musique de boss + 4 SFX (apparition, touché, invocation, vaincu).",
        "Nouveau Boss.gd (même famille que Sentinel : flashable, contact = −1 vie + recul) ; arène = petite salle fermée du monde, mêmes tuiles/décor.",
        "Les 15 stages et leurs règles restent inchangés ; le boss n'existe qu'après le portail de x-5, puis écran MISSION ACCOMPLIE normal.",
        "Tests : 2 237 + J3–J7 inchangés, nouvel autotest J8 (3 Flash sur le boss du monde 1 → vaincu → victoire), captures, rebuilds.",
    ]
    for i, p in enumerate(puces):
        d.text((48, y + 46 + i * 19), "•  " + p, font=font(11, False), fill=DESC, anchor="ls")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "17-boss-par-monde.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
