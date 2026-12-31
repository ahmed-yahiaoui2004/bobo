# -*- coding: utf-8 -*-
"""Maquettes (proposition) — SFX de MARCHE de Bobo (pas du robot), déclinés par monde.
Exemples AVANT toute intégration dans le jeu : génère des WAV d'écoute dans docs/designs/16-sfx-marche/
et une planche docs/designs/16-sfx-marche-bobo.png (formes d'onde + descriptions + réglages proposés).
Usage : python tools/gen_mockups_sfx_marche.py
"""
import io
import math
import os
import random
import wave

from PIL import Image, ImageDraw

import gen_audio as ga

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "docs", "designs")
WAV_DIR = os.path.join(OUT, "16-sfx-marche")
FONT_DIR = r"C:\Windows\Fonts"
SR = ga.SR

TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)
ACCENTS = {"foret": (140, 236, 176), "desert": (255, 156, 206), "volcan": (255, 166, 96)}

_fonts = {}


def font(size, bold=True):
    key = (round(size * 2) / 2.0, bold)
    if key not in _fonts:
        name = "segoeuib.ttf" if bold else "segoeui.ttf"
        try:
            _fonts[key] = __import__("PIL.ImageFont", fromlist=["truetype"]).truetype(os.path.join(FONT_DIR, name), int(round(size)))
        except Exception:
            _fonts[key] = __import__("PIL.ImageFont", fromlist=["load_default"]).load_default()
    return _fonts[key]


# ---------------------------------------------------------------------------
#  Synthèse d'appoint (bruit filtré passe-bas / passe-haut, texture sable, grains)
# ---------------------------------------------------------------------------
def bruit_filtre(dur, vol, attack=0.003, release=None, lp=0.5, hp=0.0, seed=1):
    """Bruit blanc filtré (passe-bas lp 0..1 puis passe-haut hp 0..1), enveloppe attaque/relâche."""
    n = max(1, int(dur * SR))
    if release is None:
        release = dur
    rnd = random.Random(seed)
    out = []
    y_lp = 0.0
    y_hp = 0.0
    prev_x = 0.0
    for i in range(n):
        x = rnd.uniform(-1.0, 1.0)
        if lp < 1.0:
            y_lp += lp * (x - y_lp)
            x = y_lp
        if hp > 0.0:
            y_hp = hp * (y_hp + x - prev_x)
            prev_x = x
            x = y_hp
        t = i / SR
        env = 1.0
        if attack > 0.0 and t < attack:
            env = t / attack
        if release > 0.0 and t > dur - release:
            env *= max(0.0, (dur - t) / release)
        out.append(x * env * vol)
    return out


def grains(dur, positions, vol, hp=0.6, grain=0.007, seed=5):
    """Petits grains secs (sable / braise) : rafales de bruit aigu très courtes."""
    buf = ga.silence(dur)
    for k, p in enumerate(positions):
        g = bruit_filtre(grain, vol * (1.0 - 0.18 * k), 0.0008, grain, lp=1.0, hp=hp, seed=seed + k)
        ga.mix(buf, g, p)
    return buf


# ---------------------------------------------------------------------------
#  3 mondes × 2 variantes (A = pied gauche, B = pied droit)
# ---------------------------------------------------------------------------
def _rafales(dur, plans, seed=1):
    """Rafales de bruit filtré entrecoupées (froissement de feuilles) : plans = [(début, durée, vol, hp, lp, grain)]."""
    buf = ga.silence(dur)
    for k, (t0, d, vol, hp, lp, gr) in enumerate(plans):
        ga.mix(buf, bruit_filtre(d, vol, min(0.006, d * 0.25), d * 0.85, lp=lp, hp=hp, seed=seed + k * 5), t0)
    return buf


def pas_foret(variante="A"):
    """Forêt : froissement de FEUILLES dominant + petit toc de BOIS doux + brindille qui craque."""
    k = 1.0 if variante == "A" else 1.06
    s = 11 if variante == "A" else 23
    b = ga.silence(0.115)
    # toc de bois creux, doux
    ga.mix(b, ga.tone(360 * k, 0.045, "tri", 0.30, 0.002, 0.040, slide=-0.18), 0.0)
    ga.mix(b, ga.tone(182 * k, 0.040, "sine", 0.14, 0.002, 0.034, slide=-0.1), 0.0)
    # froissement de feuilles en 3 rafales (texture organique, dominant)
    ga.mix(b, _rafales(0.110, [(0.004, 0.075, 0.34, 0.40, 1.0, 1), (0.028, 0.060, 0.26, 0.58, 1.0, 1),
                               (0.060, 0.045, 0.16, 0.70, 1.0, 1)], seed=s), 0.0)
    # brindille qui craque (2 petits craquements graves)
    ga.mix(b, grains(0.095, (0.010, 0.052) if variante == "A" else (0.018, 0.061), 0.12, hp=0.28, grain=0.004, seed=s + 9), 0.0)
    return b


def pas_desert(variante="A"):
    """Désert : long SOUFFLE de sable aérien (attaque douce, traîne), aucun clic, pluie de grains fins."""
    k = 1.0 if variante == "A" else 0.94
    s = 31 if variante == "A" else 43
    b = ga.silence(0.135)
    # souffle principal : bruit médium-aigu doux qui s'ouvre puis retombe
    ga.mix(b, bruit_filtre(0.125, 0.40, 0.022, 0.100, lp=0.36, hp=0.30, seed=s), 0.0)
    ga.mix(b, bruit_filtre(0.100, 0.26, 0.016, 0.084, lp=0.60, hp=0.46, seed=s + 2), 0.010)
    # à peine un effleurement (pas de thud)
    ga.mix(b, ga.tone(230 * k, 0.030, "sine", 0.10, 0.006, 0.024), 0.0)
    # sable qui s'écoule : pluie de 8 micro-grains étalés
    ga.mix(b, grains(0.128, (0.016, 0.028, 0.040, 0.052, 0.066, 0.080, 0.095, 0.110), 0.060, hp=0.78, grain=0.004, seed=s + 5), 0.0)
    return b


def pas_volcan(variante="A"):
    """Volcan : CLAC de pierre sec et clair (basalte) + thud rocheux bref + crépitement de braise."""
    k = 1.0 if variante == "A" else 0.92
    s = 51 if variante == "A" else 67
    b = ga.silence(0.105)
    # clac de pierre : attaque ultra-sèche, composante claire + harmonique
    ga.mix(b, ga.tone(1350 * k, 0.018, "tri", 0.38, 0.0008, 0.015, slide=-0.30), 0.0)
    ga.mix(b, ga.tone(2300 * k, 0.010, "sine", 0.18, 0.0008, 0.008), 0.0)
    ga.mix(b, bruit_filtre(0.012, 0.28, 0.0006, 0.010, lp=1.0, hp=0.55, seed=s), 0.0)
    # thud rocheux court et bas
    ga.mix(b, ga.tone(95 * k, 0.060, "sine", 0.34, 0.0015, 0.052, slide=-0.25), 0.002)
    # crépitement de braise : pops nets et espacés + léger grésillement
    ga.mix(b, grains(0.098, (0.020, 0.033, 0.047, 0.061, 0.076), 0.085, hp=0.80, grain=0.005, seed=s + 3), 0.0)
    ga.mix(b, bruit_filtre(0.060, 0.075, 0.012, 0.045, lp=1.0, hp=0.85, seed=s + 11), 0.020)
    return b


PROPOSITIONS = [
    ("foret", "Forêt", "pas_foret",
     "« Fchh-toc » : froissement de FEUILLES en 3 rafales (dominant) + petit toc de bois creux 360 Hz + brindille qui craque.",
     "~110 ms · 3 rafales HP 40/58/70 % · toc bois 360 Hz · craquements graves"),
    ("desert", "Désert", "pas_desert",
     "« Fchhh » long et aérien : SOUFFLE de sable (attaque douce, traîne) + pluie de grains fins, AUCUN clic, presque pas de thud.",
     "~130 ms · souffle LP 36 % / HP 30 % · 8 grains HP 78 % · effleurement 230 Hz"),
    ("volcan", "Volcan", "pas_volcan",
     "« Tchak-crck » : CLAC de pierre sec et clair (1,35 + 2,3 kHz) + thud rocheux 95 Hz + crépitement de braise (5 pops + grésillement).",
     "~100 ms · clic 1,35 / 2,3 kHz · thud 95 Hz · 5 pops HP 80 % + grésillement HP 85 %"),
]


def ecrire_wav(nom, buf, peak=0.80):
    os.makedirs(WAV_DIR, exist_ok=True)
    chemin = os.path.join(WAV_DIR, nom + ".wav")
    ga.write_wav(chemin, buf, peak)
    return chemin


def lire_wav(chemin):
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


def duree_ms(buf):
    return len(buf) * 1000.0 / SR


def _onde(d, x, y, w, h, samples, couleur, titre, sous_titre=None):
    """Boîte à onde : waveform (min/max par colonne) + titre + durée."""
    d.rounded_rectangle([x, y, x + w, y + h], radius=10, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    cx, cy = x + w / 2.0, y + h / 2.0
    d.line([x + 8, cy, x + w - 8, cy], fill=(30, 42, 74), width=1)
    n = len(samples)
    span = w - 16
    amp = h / 2.0 - 10
    for col in range(int(span)):
        i0 = int(col * n / span)
        i1 = max(i0 + 1, int((col + 1) * n / span))
        seg = samples[i0:min(n, i1)]
        if not seg:
            continue
        lo, hi = min(seg), max(seg)
        d.line([x + 8 + col, cy - hi * amp, x + 8 + col, cy - lo * amp], fill=couleur, width=1)
    d.text((x + 10, y + 8), titre, font=font(12), fill=TEXT, anchor="lm")
    if sous_titre:
        d.text((x + w - 10, y + 8), sous_titre, font=font(10.5, False), fill=MUTED, anchor="rm")


def composer():
    # --- génération des WAV d'écoute ---
    wavs = {"actuel": os.path.join(ROOT, "assets", "audio", "sfx", "pas.wav")}
    for theme, _nom, fn, _desc, _specs in PROPOSITIONS:
        for v in ("A", "B"):
            buf = {"pas_foret": pas_foret, "pas_desert": pas_desert, "pas_volcan": pas_volcan}[fn](v)
            chemin = ecrire_wav("%s_pas_%s" % (theme, v.lower()), buf)
            wavs["%s_%s" % (theme, v)] = chemin

    # --- planche ---
    W = 1080
    LIGNE = 148
    HAUT = 128
    H = HAUT + LIGNE * (1 + len(PROPOSITIONS)) + 158
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((24, 44), "BOBO  ·  SFX proposés pour la marche du robot — pas de Bobo par monde (exemples avant intégration)",
           font=font(21), fill=TEXT, anchor="ls")
    d.text((24, 78), "3 mondes × 2 variantes (A = pied gauche, B = pied droit), 100 % synthèse Python · écoute : docs/designs/16-sfx-marche/*.wav · aucun code de jeu modifié",
           font=font(12), fill=MUTED, anchor="ls")

    y = HAUT
    # ligne « aujourd'hui »
    d.text((24, y + 18), "Aujourd'hui — pas.wav", font=font(15), fill=TEXT, anchor="ls")
    for i, l in enumerate(["Un seul son de pas (60 ms, sinus 170 Hz qui descend + bruit blanc).",
                           "Il existe dans assets/audio/sfx/ mais n'est joué nulle part dans le code."]):
        d.text((24, y + 42 + i * 14.5), l, font=font(11.5, False), fill=DESC, anchor="ls")
    actuel = lire_wav(wavs["actuel"])
    _onde(d, 320, y + 8, 680, 86, actuel, (150, 168, 200), "actuel : pas.wav",
          "%d ms · 170 Hz + bruit" % round(duree_ms(actuel)))
    d.text((320, y + 110), "Proposition : le remplacer par 2 variantes par monde (ci-dessous), jouées au contact du pas, jamais au passage.",
           font=font(11, False), fill=MUTED, anchor="ls")
    y += LIGNE

    titres = {"foret": "MONDE 1 · AUBE — Forêt", "desert": "MONDE 2 · CRÉPUSCULE — Désert",
              "volcan": "MONDE 3 · ÉCLIPSE — Volcan"}
    for theme, nom, fn, desc, specs in PROPOSITIONS:
        acc = ACCENTS[theme]
        tm = titres[theme]
        tt = 15
        while tt > 11 and d.textlength(tm, font=font(tt)) > 272:
            tt -= 1
        d.text((24, y + 18), tm, font=font(tt), fill=acc, anchor="ls")
        mots, lignes, cur = desc.split(), [], ""
        for m in mots:
            test = (cur + " " + m).strip()
            if d.textlength(test, font=font(11.5, False)) > 266 and cur:
                lignes.append(cur)
                cur = m
            else:
                cur = test
        if cur:
            lignes.append(cur)
        yy = y + 42
        for l in lignes[:4]:
            d.text((24, yy), l, font=font(11.5, False), fill=DESC, anchor="ls")
            yy += 14.5
        # specs repliées sur 2 lignes max
        mots2, lignes2, cur2 = specs.replace(" · ", " · ").split(" "), [], ""
        for m in mots2:
            test = (cur2 + " " + m).strip()
            if d.textlength(test, font=font(10.5, False)) > 266 and cur2:
                lignes2.append(cur2)
                cur2 = m
            else:
                cur2 = test
        if cur2:
            lignes2.append(cur2)
        yy += 4
        for l in lignes2[:2]:
            d.text((24, yy), l, font=font(10.5, False), fill=MUTED, anchor="ls")
            yy += 13.5
        for j, v in enumerate(("A", "B")):
            samples = lire_wav(wavs["%s_%s" % (theme, v)])
            _onde(d, 320 + j * 348, y + 8, 332, 86, samples, acc,
                  "%s · variante %s (%s)" % (nom, v, "pied gauche" if v == "A" else "pied droit"),
                  "%d ms" % round(duree_ms(samples)))
            d.text((320 + j * 348 + 6, y + 106), "docs/designs/16-sfx-marche/%s_pas_%s.wav" % (theme, v.lower()),
                   font=font(10, False), fill=MUTED, anchor="ls")
        y += LIGNE

    # --- intégration proposée ---
    d.rounded_rectangle([24, y + 4, W - 24, y + 148], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((44, y + 26), "Intégration proposée (après ta validation)", font=font(15), fill=TEXT, anchor="ls")
    puces = [
        "Joué à chaque contact de pas de Bobo (exactement au même instant que la poussière / feuilles / braises) — jamais au passage.",
        "Variante A puis B en alternance (pied gauche / droit), pitch aléatoire ±4 % et volume conseillé −14 dB pour rester discret.",
        "Cadence max : 7,5 pas/s (une case = 0,133 s) → Forêt ~110 ms, Désert ~130 ms, Volcan ~100 ms : Assez courts pour rester lisibles sans mitraillette.",
        "6 WAV (~9–12 Ko chacun) ajoutés à assets/audio/sfx/ par tools/gen_audio.py ; l'ancien pas.wav n'est plus utilisé. Choix : Forêt / Désert / Volcan, ou 1 seul son universel.",
    ]
    for i, p in enumerate(puces):
        d.text((48, y + 52 + i * 22), "•  " + p, font=font(11.5, False), fill=DESC, anchor="ls")

    os.makedirs(OUT, exist_ok=True)
    chemin = os.path.join(OUT, "16-sfx-marche-bobo.png")
    sheet.save(chemin)
    return chemin, wavs


def main():
    chemin, wavs = composer()
    print("Planche generee :", chemin)
    for k, p in wavs.items():
        print("  wav", k, "->", p)


if __name__ == "__main__":
    main()
