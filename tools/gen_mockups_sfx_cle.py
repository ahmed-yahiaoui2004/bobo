# -*- coding: utf-8 -*-
"""Maquettes (proposition) — NOUVEAU SON quand on obtient une clé (remplace « cle_ramassee »).
3 candidats WAV à écouter + planche docs/designs/25-nouveau-sfx-cle.png.
Exemples AVANT intégration. Usage : python tools/gen_mockups_sfx_cle.py
"""
import math
import os
import wave
import array

from PIL import Image, ImageDraw

import gen_audio as ga

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "docs", "designs", "25-nouveau-sfx-cle")
OUT_IMG = os.path.join(ROOT, "docs", "designs", "25-nouveau-sfx-cle.png")

import gen_mockups_marche as gm

font = gm.font
TEXT = (232, 245, 255)
DESC = (168, 184, 214)
MUTED = (150, 168, 200)
AMB = (255, 199, 87)


def _ecrire(nom, buf):
    os.makedirs(OUT_DIR, exist_ok=True)
    chemin = os.path.join(OUT_DIR, nom + ".wav")
    ga.write_wav(chemin, buf, 0.85)
    return chemin


def candidat_a():
    """A · Cling-cling métallique : deux pings de trousseau + étincelle (0,42 s)."""
    b = ga.silence(0.42)
    for depart, base, v in ((0.0, 2093.0, 0.34), (0.085, 2637.0, 0.24)):
        ga.mix(b, ga.tone(base, 0.24, "sine", v, 0.001, 0.21), depart)
        ga.mix(b, ga.tone(base * 1.5, 0.20, "sine", v * 0.55, 0.001, 0.18), depart + 0.003)
        ga.mix(b, ga.tone(base * 2.0, 0.16, "sine", v * 0.30, 0.001, 0.145), depart + 0.005)
        ga.mix(b, ga.tone(base * 0.5, 0.16, "tri", v * 0.45, 0.001, 0.14), depart)
        ga.mix(b, ga.bruit_filtre(0.025, 0.16, 0.0006, 0.02, lp=1.0, hp=0.62, seed=81 + int(depart * 100)), depart)
    ga.mix(b, ga.tone(3136, 0.16, "sine", 0.10, 0.002, 0.14), 0.17)
    ga.mix(b, ga.tone(4186, 0.14, "sine", 0.06, 0.002, 0.12), 0.20)
    return b


def candidat_b():
    """B · Double note cristalline : E6 → B6, claire et joyeuse (0,32 s)."""
    b = ga.silence(0.32)
    ga.mix(b, ga.tone(1318.5, 0.13, "tri", 0.30, 0.002, 0.10), 0.0)
    ga.mix(b, ga.tone(2637.0, 0.10, "sine", 0.10, 0.002, 0.08), 0.0)
    ga.mix(b, ga.tone(1975.5, 0.21, "tri", 0.34, 0.002, 0.17), 0.075)
    ga.mix(b, ga.tone(3951.0, 0.16, "sine", 0.11, 0.002, 0.13), 0.075)
    ga.mix(b, ga.tone(988.0, 0.18, "sine", 0.10, 0.002, 0.15), 0.075)
    ga.mix(b, ga.bruit_filtre(0.018, 0.10, 0.0005, 0.014, lp=1.0, hp=0.66, seed=83), 0.075)
    return b


def candidat_c():
    """C · Arpège magique : C6-E6-G6-C7 montant + souffle scintillant (0,44 s)."""
    b = ga.silence(0.44)
    notes = (1046.5, 1318.5, 1568.0, 2093.0)
    for i, f in enumerate(notes):
        dep = i * 0.05
        ga.mix(b, ga.tone(f, 0.20, "tri", 0.26, 0.002, 0.15), dep)
        ga.mix(b, ga.tone(f * 2.0, 0.15, "sine", 0.10, 0.002, 0.12), dep + 0.004)
    ga.mix(b, ga.bruit_filtre(0.34, 0.055, 0.06, 0.26, lp=0.45, hp=0.35, seed=84), 0.10)
    ga.mix(b, ga.tone(3136, 0.20, "sine", 0.07, 0.003, 0.17), 0.19)
    ga.mix(b, ga.tone(4186, 0.18, "sine", 0.05, 0.003, 0.15), 0.23)
    return b


def _onde(buf, largeur, hauteur):
    img = Image.new("RGB", (largeur, hauteur), (12, 18, 36))
    d = ImageDraw.Draw(img)
    d.line([(0, hauteur // 2), (largeur, hauteur // 2)], fill=(34, 48, 82), width=1)
    n = len(buf)
    pas = max(1, n // largeur)
    for x in range(largeur):
        a = x * pas
        b = min(n, a + pas)
        if a >= n:
            break
        seg = buf[a:b]
        v = max(abs(s) for s in seg)
        h = int(v * (hauteur // 2 - 4))
        if h > 0:
            d.line([(x, hauteur // 2 - h), (x, hauteur // 2 + h)], fill=AMB)
    return img


def composer(bufs):
    W = 1080
    M = 20
    H = 640
    sheet = Image.new("RGB", (W, H), (10, 14, 30))
    d = ImageDraw.Draw(sheet)
    d.text((M, 42), "BOBO  ·  Nouveau son quand on obtient une clé — 3 propositions (avant intégration)", font=font(21), fill=TEXT, anchor="ls")
    d.text((M, 72), "Le son actuel « cle_ramassee » (grelot court) serait remplacé par celui que tu choisis. Les 3 restent différents du jingle « toutes les clés ».",
           font=font(11.5, False), fill=MUTED, anchor="ls")

    cartes = [
        ("A", "Cling-cling métallique", "Deux pings de trousseau + étincelle — côté « clé en métal », 0,42 s", "25-sfx-cle/A-cling-cling.wav"),
        ("B", "Double note cristalline", "E6 → B6 montant, clair et joyeux — côté « bonus obtenu », 0,32 s", "25-sfx-cle/B-double-note.wav"),
        ("C", "Arpège magique", "C6-E6-G6-C7 rapide + souffle scintillant — plus riche, 0,44 s", "25-sfx-cle/C-arpege-magique.wav"),
    ]
    for i, (tag, titre, desc, fname) in enumerate(cartes):
        y = 100 + i * 138
        d.rounded_rectangle([M, y, W - M, y + 120], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
        d.rounded_rectangle([M + 16, y + 18, M + 68, y + 70], radius=12, fill=(24, 36, 66), outline=(90, 120, 170), width=2)
        d.text((M + 42, y + 44), tag, font=font(24), fill=AMB, anchor="mm")
        d.text((M + 86, y + 34), titre, font=font(16), fill=TEXT, anchor="ls")
        d.text((M + 86, y + 58), desc, font=font(10.5, False), fill=DESC, anchor="ls")
        d.text((M + 86, y + 80), "Écouter : docs/designs/" + fname, font=font(10, False), fill=AMB, anchor="ls")
        onde = _onde(bufs[i], 440, 92)
        sheet.paste(onde, (W - M - 460, y + 14))
        d.rectangle([W - M - 460, y + 14, W - M - 20, y + 106], outline=(40, 54, 92), width=1)

    yf = 100 + 3 * 138 + 14
    d.rounded_rectangle([M, yf, W - M, yf + 100], radius=14, fill=(12, 18, 36), outline=(40, 54, 92), width=2)
    d.text((M + 18, yf + 24), "À faire", font=font(14), fill=TEXT, anchor="ls")
    d.text((M + 18, yf + 46), "Écoute les 3 WAV et dis-moi lequel tu veux (A, B, C, ou un mélange). Je l'intègre dans tools/gen_audio.py, je régénère", font=font(10.5, False), fill=DESC, anchor="ls")
    d.text((M + 18, yf + 63), "cle_ramassee.wav, puis je reconstruis BOBO.exe / BOBO.apk en local (sans push) et je relance le jeu pour que tu l'entendes en vrai.", font=font(10.5, False), fill=DESC, anchor="ls")
    d.text((M + 18, yf + 82), "Maquette seule : le son du jeu n'est pas encore modifié.", font=font(10, False), fill=MUTED, anchor="ls")

    os.makedirs(os.path.dirname(OUT_IMG), exist_ok=True)
    sheet.save(OUT_IMG)
    return OUT_IMG


def main():
    bufs = [candidat_a(), candidat_b(), candidat_c()]
    noms = ["A-cling-cling", "B-double-note", "C-arpege-magique"]
    for nom, buf in zip(noms, bufs):
        print("WAV :", _ecrire(nom, buf))
    print("Planche :", composer(bufs))


if __name__ == "__main__":
    main()
