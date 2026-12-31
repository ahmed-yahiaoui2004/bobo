# -*- coding: utf-8 -*-
"""Maquettes (planche de design) — ANIMATION DE MARCHE de Bobo : le robot bouge + effets de pas.
Exemples AVANT toute modification du code de jeu. Génère docs/designs/13-animation-marche-bobo.png
Usage : python tools/gen_mockups_marche.py
"""
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

import art

FONT_DIR = r"C:\Windows\Fonts"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")

TEXT = (232, 245, 255)
MUTED = (150, 168, 200)
DESC = (168, 184, 214)
CYAN = (86, 232, 255)
AMBER = (255, 196, 90)
PALE = (210, 230, 245)
AMB_FOND = (255, 206, 120)

CELL = 132
SPR = 108
CELL_PETITE = 85
GAP = 14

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


# --- géométrie d'une vignette ---------------------------------------------------
# Le sprite Bobo (64 logique) a les pieds vers y = 53/64 ; on ancre le bas du sprite
# pour que l'écrasement / l'étirement garde les pieds au sol.
def _pied_y(c, s):
    return (c - s) // 2 + s * 53.0 / 64.0


def _with_alpha(img, a):
    out = img.copy()
    out.putalpha(img.getchannel("A").point(lambda v: int(v * a)))
    return out


def _tinted(img, color):
    r, g, b, a = img.split()
    r = r.point(lambda v: int(v * color[0] / 255.0))
    g = g.point(lambda v: int(v * color[1] / 255.0))
    b = b.point(lambda v: int(v * color[2] / 255.0))
    return Image.merge("RGBA", (r, g, b, a))


def _halo(cell, cx, cy, r, color, alpha, blur=None):
    if alpha <= 0.0:
        return
    layer = Image.new("RGBA", cell.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - r, cy - r, cx + r, cy + r], fill=color + (int(255 * min(1.0, alpha)),))
    layer = layer.filter(ImageFilter.GaussianBlur(blur if blur is not None else max(1.0, r * 0.45)))
    cell.alpha_composite(layer)


def _fond(c, s):
    cell = Image.new("RGBA", (c, c), (0, 0, 0, 0))
    d = ImageDraw.Draw(cell)
    d.rounded_rectangle([0, 0, c - 1, c - 1], radius=14, fill=(12, 18, 36, 255), outline=(32, 44, 78, 255), width=2)
    return cell


def _coller(cell, im, px, py):
    px, py = int(round(px)), int(round(py))
    # alpha_composite exige des coordonnées positives : on recadre si besoin
    sx, sy = max(0, -px), max(0, -py)
    dx, dy = max(0, px), max(0, py)
    w = min(im.width - sx, cell.width - dx)
    h = min(im.height - sy, cell.height - dy)
    if w <= 0 or h <= 0:
        return
    cell.alpha_composite(im.crop((sx, sy, sx + w, sy + h)), (dx, dy))


def _anneau(cell, cx, cy, rx, ry, alpha, color=CYAN, width=2):
    if alpha <= 0.0:
        return
    layer = Image.new("RGBA", cell.size, (0, 0, 0, 0))
    d = ImageDraw.Draw(layer)
    d.ellipse([cx - rx, cy - ry, cx + rx, cy + ry], outline=color + (int(255 * min(1.0, alpha)),), width=width)
    layer = layer.filter(ImageFilter.GaussianBlur(0.8))
    cell.alpha_composite(layer)


def _poussiere(cell, fx, fy, side, specs, amp, color=PALE):
    for dx, dy, r, a in specs:
        _halo(cell, fx + side * dx, fy - dy, r, color, a * amp, blur=max(1.0, r * 0.55))


# pose, décalage vertical, inclinaison (°), échelle x, échelle y, poussière (contact/passage), alpha anneau
PHASES = [
    ("walk1", -2.0, 3.2, 0.975, 1.045, 0, 0.55),
    ("idle", 2.0, 1.0, 1.035, 0.960, 1, 0.30),
    ("walk2", -2.0, 3.2, 0.975, 1.045, 0, 0.55),
    ("idle", 2.0, 1.0, 1.035, 0.960, 1, 0.30),
]
PUFFS = [
    [(3.0, 1.5, 5.5, 0.62), (10.0, 4.5, 4.6, 0.44), (17.0, 8.5, 3.6, 0.28)],
    [(7.0, 3.0, 5.0, 0.34), (15.0, 7.0, 4.0, 0.24), (22.0, 11.5, 3.0, 0.14)],
]


def vignette_marche(direction="left", phase=0, intensite=1.0, poussiere=True, anneau=True, lanterne=True,
                    trainee=False, c=CELL, s=SPR):
    """Vignette d'une image du cycle de marche, effets compris (dessinés à titre d'exemple)."""
    cell = _fond(c, s)
    pose, shift, rot, sx, sy, dust_i, ralpha = PHASES[phase % 4]
    amp = intensite
    rot_f = rot * amp
    if direction in ("down", "up"):
        rot_f = 0.0
    elif direction == "right":
        rot_f = -rot_f
    side = 1 if direction == "left" else (-1 if direction == "right" else 0)

    base = art.render_bobo(direction, pose, s)
    w, h = base.size
    sx_f = 1.0 + (sx - 1.0) * amp
    sy_f = 1.0 + (sy - 1.0) * amp
    nw, nh = max(4, int(round(w * sx_f))), max(4, int(round(h * sy_f)))
    im = base.resize((nw, nh), Image.LANCZOS)
    if abs(rot_f) > 0.01:
        im = im.rotate(rot_f, resample=Image.BICUBIC, center=(nw / 2.0, nh / 2.0))
    px = (c - nw) / 2.0
    py = _pied_y(c, s) - (53.0 / 64.0) * nh + shift * amp
    fy = _pied_y(c, s) - 2.0
    cx = c / 2.0

    # --- effets derrière le robot ---
    if anneau and side != 0:
        rx = 16.0 + (10.0 if dust_i == 0 else 18.0) * 0.6
        _anneau(cell, cx, fy + 1.0, rx, rx * 0.34, ralpha * amp)
        if dust_i == 0 and amp >= 0.9:
            _anneau(cell, cx, fy + 1.0, rx * 1.5, rx * 0.34 * 1.5, ralpha * amp * 0.35)
    if poussiere and side != 0:
        fx = cx + side * s * 0.13
        _poussiere(cell, fx, fy + 1.0, side, PUFFS[dust_i], amp)
    # traînée fantôme (variante B) : 2 images rémanentes cyan derrière le robot
    if trainee:
        for k, off in enumerate((13.0, 25.0)):
            fant = _with_alpha(_tinted(im, (90, 200, 255)), (0.30 if k == 0 else 0.15) * amp)
            fant = fant.filter(ImageFilter.GaussianBlur(0.6))
            _coller(cell, fant, px + (side if side != 0 else 1) * off, py + (shift * amp * 0.5))

    # --- lanterne : petite pulsation ambre au contact (derrière le sprite puis devant en voile léger) ---
    if lanterne and amp > 0.0:
        pulse = 1.0 if dust_i == 0 else 0.38
        lx = cx + (0.0 if direction in ("down", "up") else (-s * 0.135 if direction == "left" else s * 0.135))
        ly = fy - s * 0.175 + shift * amp * 0.6
        _halo(cell, lx, ly, 15.0 * amp, AMB_FOND, 0.30 * pulse * amp, blur=5.0 * max(0.6, amp))

    _coller(cell, im, px, py)

    # voile ambre devant (très léger) pour lire la lanterne qui s'allume
    if lanterne and amp > 0.0:
        pulse = 1.0 if dust_i == 0 else 0.30
        lx = cx + (0.0 if direction in ("down", "up") else (-s * 0.135 if direction == "left" else s * 0.135))
        ly = fy - s * 0.175 + shift * amp * 0.6
        _halo(cell, lx, ly, 5.0 * max(0.7, amp), AMB_FOND, 0.55 * pulse * amp, blur=2.2 * max(0.7, amp))

    d = ImageDraw.Draw(cell)
    d.rounded_rectangle([0, 0, c - 1, c - 1], radius=14, outline=(32, 44, 78, 255), width=2)
    return cell.convert("RGB")


def vignette_simple(direction, pose, c=CELL, s=SPR):
    """Vignette sans transformation ni effet (pour montrer l'existant)."""
    cell = _fond(c, s)
    base = art.render_bobo(direction, pose, s)
    _coller(cell, base, (c - base.width) / 2.0, (c - base.height) / 2.0)
    d = ImageDraw.Draw(cell)
    d.rounded_rectangle([0, 0, c - 1, c - 1], radius=14, outline=(32, 44, 78, 255), width=2)
    return cell.convert("RGB")


def composer():
    W = 1080
    GAUCHE = 320
    HAUT = 122
    GAP_Y = 14
    cell2 = 85
    gap2 = 7

    rows = []

    # 0) aujourd'hui : 2 images, aucun effet
    rows.append((
        "Aujourd'hui — 2 images",
        "La marche actuelle (walk1 / walk2) : seuls les pieds se lèvent de 2 px et le corps oscille de ~1,8 px. Aucun effet, pas de vrai balancement.",
        [(vignette_simple("left", "walk1"), "walk1"), (vignette_simple("left", "walk2"), "walk2")],
    ))

    # 1) proposition : cycle 4 temps + effets
    rows.append((
        "Proposition — cycle de marche en 4 temps",
        "4 images (les 2 existantes + 2 retravaillées avec balancement des pieds) : le corps rebondit, s'étire et s'écrase, s'incline vers l'avant ; l'antenne suit. À chaque pas : poussière, anneau au sol, lanterne qui pulse.",
        [
            (vignette_marche("left", 0), "contact A · 0,00 s"),
            (vignette_marche("left", 1), "passage · 0,07 s"),
            (vignette_marche("left", 2), "contact B · 0,14 s"),
            (vignette_marche("left", 3), "passage · 0,21 s"),
        ],
    ))

    # 2) les 4 directions (contact + passage)
    f4 = []
    for d, nom in (("down", "face"), ("up", "dos"), ("left", "profil G"), ("right", "profil D")):
        for ph in (0, 1):
            v = vignette_marche(d, ph, poussiere=False, anneau=False, c=CELL, s=SPR)
            f4.append((v.resize((cell2, cell2), Image.LANCZOS), f"{nom} · {'contact' if ph == 0 else 'passage'}"))
    rows.append((
        "Les 4 directions",
        "Même rebond + étirement / écrasement dans les 4 directions ; en profil, léger penché vers l'avant (3,2° au contact, 1° au passage).",
        f4,
    ))

    # 3) effets de pas — détail
    rows.append((
        "Effets de pas — gros plan",
        "Poussière soulevée derrière le pied arrière, anneau lumineux cyan au sol, pulsation ambre de la lanterne au contact ; traînée fantôme réservée à la variante B.",
        [
            (vignette_marche("left", 0, poussiere=True, anneau=False, lanterne=False), "Poussière"),
            (vignette_marche("left", 0, poussiere=False, anneau=True, lanterne=False), "Anneau au sol"),
            (vignette_marche("left", 0, poussiere=False, anneau=False, lanterne=True), "Lanterne qui pulse"),
            (vignette_marche("left", 2, poussiere=True, anneau=True, trainee=True), "Traînée (variante B)"),
        ],
    ))

    # 4) intensité au choix
    rows.append((
        "Intensité au choix",
        "A · sobre = moitiés d'amplitude (rebond 1 px, poussière discrète, pas de traînée) ; B · marquée = celle de la planche (rebond 2 px, inclinaison 3,2°, poussière + anneau + lanterne).",
        [
            (vignette_marche("left", 0, intensite=0.5, trainee=False), "A · sobre (contact)"),
            (vignette_marche("left", 1, intensite=0.5, trainee=False), "A · sobre (passage)"),
            (vignette_marche("left", 0, intensite=1.0, trainee=True), "B · marquée (contact)"),
            (vignette_marche("left", 1, intensite=1.0, trainee=False), "B · marquée (passage)"),
        ],
    ))

    # --- hauteur totale ---
    ys = []
    y = HAUT
    for titre, desc, frames in rows:
        tcell = frames[0][0].height
        ys.append(y)
        y += tcell + 34 + GAP_Y
    H = y + 6

    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((24, 44), "BOBO  ·  Animation de marche proposée — le robot bouge + effets de pas (exemples avant intégration)",
           font=font(21), fill=TEXT, anchor="ls")
    d.text((24, 78), "Aucun changement de gameplay (vitesse 7,5 cases/s, hitbox et règles identiques) · 4 images au lieu de 2 · piste d'effets purement visuelle",
           font=font(12.5, False), fill=MUTED, anchor="ls")

    for (titre, desc, frames), y in zip(rows, ys):
        tn = 15
        while tn > 11 and d.textlength(titre, font=font(tn)) > 272:
            tn -= 1
        d.text((24, y + 18), titre, font=font(tn), fill=TEXT, anchor="ls")
        mots, lignes, cur = desc.split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(11.5, False)) > 270 and cur:
                lignes.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            lignes.append(cur)
        for li, l in enumerate(lignes[:7]):
            d.text((24, y + 42 + li * 14.5), l, font=font(11.5, False), fill=DESC, anchor="ls")
        x = GAUCHE
        petit = frames[0][0].height < CELL
        pas = gap2 if petit else 10
        for img, cap in frames:
            sheet.paste(img, (x, y))
            d.text((x + img.width / 2, y + img.height + 13), cap, font=font(11 if petit else 11.5, False), fill=MUTED, anchor="mm")
            x += img.width + pas

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "13-animation-marche-bobo.png")
    sheet.save(chemin)
    return chemin


def main():
    chemin = composer()
    print("Planche generee :", chemin)


if __name__ == "__main__":
    main()
