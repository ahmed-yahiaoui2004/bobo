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


# Les 6 sons sont désormais dans tools/gen_audio.py (intégrés au jeu) : on réutilise la même synthèse.
bruit_filtre = ga.bruit_filtre
grains = ga.grains_secs
pas_foret = ga.pas_foret
pas_desert = ga.pas_desert
pas_volcan = ga.pas_volcan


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
    wavs = {}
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
    d.text((24, y + 18), "Avant (v1.1) — pas.wav", font=font(15), fill=TEXT, anchor="ls")
    for i, l in enumerate(["Un seul son de pas (60 ms, sinus 170 Hz qui descend + bruit blanc), jamais joué.",
                           "Supprimé et remplacé par les 6 sons ci-dessous (intégrés au jeu)."]):
        d.text((24, y + 42 + i * 14.5), l, font=font(11.5, False), fill=DESC, anchor="ls")
    actuel = ga.silence(0.06)
    ga.mix(actuel, ga.tone(170, 0.05, "sine", 0.3, 0.002, 0.03, slide=-0.3))
    ga.mix(actuel, ga.tone(0, 0.025, "noise", 0.10, 0.001, 0.02, seed=3))
    _onde(d, 320, y + 8, 680, 86, actuel, (150, 168, 200), "actuel : pas.wav",
          "%d ms · 170 Hz + bruit" % round(duree_ms(actuel)))
    d.text((320, y + 110), "Remplacé par 2 variantes par monde (ci-dessous), jouées au contact du pas, jamais au passage.",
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
    d.text((44, y + 26), "Intégration (validée et faite — Session 35)", font=font(15), fill=TEXT, anchor="ls")
    puces = [
        "Joué à chaque contact de pas de Bobo (exactement au même instant que la poussière / feuilles / braises) — jamais au passage.",
        "Variante A puis B en alternance (pied gauche / droit), pitch aléatoire ±4 % et volume conseillé −14 dB pour rester discret.",
        "Cadence max : 7,5 pas/s (une case = 0,133 s) → Forêt ~110 ms, Désert ~130 ms, Volcan ~100 ms : Assez courts pour rester lisibles sans mitraillette.",
        "6 WAV (~9–12 Ko chacun) dans assets/audio/sfx/ (tools/gen_audio.py) + Audio.gd (pitch) + Robot.gd : pas_<monde>_a/b ; l'ancien pas.wav est supprimé — 27 SFX + 4 musiques = 31 WAV.",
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
