# -*- coding: utf-8 -*-
"""
BOBO — Planche de contrôle audio : waveformes réelles des 24 SFX et des 4 musiques.
Sortie : docs/designs/07-audio.png     Usage : python tools/gen_audio_sheet.py
"""
import array
import os
import wave

from PIL import Image, ImageDraw

import gen_designs as gd

BASE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.abspath(os.path.join(BASE, "..", "assets", "audio"))
SORTIE = os.path.abspath(os.path.join(BASE, "..", "docs", "designs", "07-audio.png"))

CYAN = (0, 229, 255)
AMBER = (255, 200, 87)
MAGENTA = (255, 60, 172)
DANGER = (255, 92, 122)
VERT = (56, 245, 165)
VIOLET = (160, 130, 255)

SFX = [
    ("clic", "Clic de bouton (interface)", CYAN),
    ("retour", "Retour / fermeture d'écran", CYAN),
    ("survol", "Survol d'un bouton", CYAN),
    ("pas", "Pas de Bobo (très discret)", AMBER),
    ("coeur", "Cœur de lumière ramassé", AMBER),
    ("coeur_tous", "Tous les cœurs trouvés (portail)", AMBER),
    ("portail_ouvre", "Le portail s'ouvre", VERT),
    ("sortie_prise", "Entrée dans le portail (stage réussi)", VERT),
    ("flash", "Flash : onde de lumière", AMBER),
    ("flash_pret", "Flash de nouveau prêt", AMBER),
    ("furtif_on", "Mode furtif activé", CYAN),
    ("furtif_off", "Mode furtif désactivé", CYAN),
    ("degat", "Bobo touché (−1 vie)", DANGER),
    ("defaite", "Éclipse totale (stage échoué)", DANGER),
    ("ennemi_etourdi", "Ennemi étourdi par le Flash", MAGENTA),
    ("ennemi_apparait", "Un ennemi apparaît", MAGENTA),
    ("ennemi_alerte", "Chasseur qui repère Bobo", MAGENTA),
    ("pointes_alerte", "Pointes : pré-alerte", DANGER),
    ("pointes_sortie", "Pointes qui sortent", DANGER),
    ("laser", "Faisceau laser allumé", DANGER),
    ("levier", "Levier actionné", VERT),
    ("porte_ouvre", "Porte qui s'ouvre", VERT),
    ("bloc", "Bloc mobile en mouvement", AMBER),
    ("victoire", "Jingle de fin de stage", VERT),
]

MUSIQUES = [
    ("musique_menu", "Menu principal — nappe ambient", "80 BPM · boucle 24,00 s", AMBER),
    ("musique_monde1", "Monde 1 · AUBE — lumineux, arpèges", "100 BPM · boucle 19,20 s", VERT),
    ("musique_monde2", "Monde 2 · CRÉPUSCULE — mystérieux", "112 BPM · boucle 17,14 s", MAGENTA),
    ("musique_monde3", "Monde 3 · ÉCLIPSE — tendu, rapide", "126 BPM · boucle 15,24 s", (190, 140, 255)),
]


def lire_wav(chemin):
    with wave.open(chemin, "rb") as w:
        n = w.getnframes()
        sr = w.getframerate()
        data = array.array("h")
        data.frombytes(w.readframes(n))
    return data, sr


def vague(d, x, y, w, h, chemin, col):
    """Dessine la waveforme réelle d'un WAV dans un cadre arrondi."""
    data, sr = lire_wav(chemin)
    d.rounded_rectangle([x, y, x + w, y + h], radius=6, fill=(8, 13, 29, 255),
                        outline=(27, 51, 96, 255), width=1)
    n = len(data)
    mid = y + h / 2.0
    nb = w - 8
    for i in range(nb):
        a = int(i * n / nb)
        b = min(n, int((i + 1) * n / nb))
        if b <= a:
            continue
        seg = data[a:b]
        mn, mx = min(seg) / 32767.0, max(seg) / 32767.0
        amp = h / 2.0 - 4
        d.line([x + 4 + i, mid - mx * amp, x + 4 + i, mid - mn * amp], fill=col, width=1)


def main():
    W, H = 990, 1336
    img = gd.fond(W, H, graine=83)
    d = ImageDraw.Draw(img)

    gd.texte(d, (30, 24), gd.espacer("ANNEXE · AUDIO"), gd.f_monob(12), CYAN)
    gd.texte(d, (W - 30, 24), "24 SFX + 4 musiques  ·  WAV 44,1 kHz · 16 bits", gd.f_mono(12), AMBER, anchor="ra")
    d.text((30, 44), "EFFETS SONORES & MUSIQUES", font=gd.f_bold(36), fill=gd.TXT)
    w_t = d.textlength("EFFETS SONORES & MUSIQUES", font=gd.f_bold(36))
    d.text((30 + w_t + 14, 57), "100 % synthèse Python — aucun son externe", font=gd.f_semi(18), fill=AMBER)
    d.text((30, 96), "Waveformes réelles des fichiers de assets/audio/  ·  dossier à écouter : assets\\audio\\sfx et assets\\audio\\music",
           font=gd.f_ui(12.5), fill=gd.TXT_DIM)
    d.line([30, 122, W - 30, 122], fill=gd.PANEL_LINE, width=1)
    d.line([30, 122, 150, 122], fill=CYAN, width=3)

    # --- SFX ----------------------------------------------------------------
    y = 138
    gd.texte(d, (30, y), gd.espacer("EFFETS SONORES (SFX)"), gd.f_monob(11), CYAN)
    gd.texte(d, (W - 30, y), "24 fichiers  ·  durée et waveforme réelles", gd.f_ui(11), gd.TXT_DIM, anchor="ra")

    cw, ch, gx, gy = 225, 112, 10, 10
    for i, (nom, desc, col) in enumerate(SFX):
        cx = 30 + (i % 4) * (cw + gx)
        cy = y + 20 + (i // 4) * (ch + gy)
        d.rounded_rectangle([cx, cy, cx + cw, cy + ch], radius=12, fill=gd.PANEL, outline=gd.PANEL_LINE, width=1)
        d.ellipse([cx + 12, cy + 12, cx + 22, cy + 22], fill=(col[0], col[1], col[2], 255))
        d.text((cx + 28, cy + 8), nom, font=gd.f_monob(12), fill=gd.TXT)
        chemin = os.path.join(AUDIO, "sfx", nom + ".wav")
        data, sr = lire_wav(chemin)
        duree = len(data) / sr
        gd.texte(d, (cx + cw - 10, cy + 17), f"{duree * 1000:.0f} ms", gd.f_mono(9), gd.TXT_DIM, anchor="rm")
        d.text((cx + 12, cy + 29), desc, font=gd.f_ui(9), fill=gd.TXT_DIM)
        vague(d, cx + 10, cy + 46, cw - 20, 56, chemin, col)

    # --- musiques -----------------------------------------------------------
    ym = y + 20 + 6 * (ch + gy) + 16
    gd.texte(d, (30, ym), gd.espacer("MUSIQUES EN BOUCLE"), gd.f_monob(11), CYAN)
    gd.texte(d, (W - 30, ym), "4 pistes  ·  boucle sans clic (queues repliées)", gd.f_ui(11), gd.TXT_DIM, anchor="ra")
    mh = 88
    for i, (nom, desc, info, col) in enumerate(MUSIQUES):
        cy = ym + 20 + i * (mh + 8)
        d.rounded_rectangle([30, cy, W - 30, cy + mh], radius=12, fill=gd.PANEL, outline=gd.PANEL_LINE, width=1)
        d.rounded_rectangle([30, cy, 36, cy + mh], radius=3, fill=(col[0], col[1], col[2], 255))
        d.text((50, cy + 10), nom, font=gd.f_monob(13), fill=gd.TXT)
        d.text((50, cy + 30), desc, font=gd.f_ui(11), fill=gd.TXT_DIM)
        d.text((50, cy + 52), info, font=gd.f_mono(9), fill=(col[0], col[1], col[2], 255))
        vague(d, 264, cy + 12, W - 30 - 264 - 14, mh - 24, os.path.join(AUDIO, "music", nom + ".wav"), col)

    gd.texte(d, (30, H - 20), "Généré par tools/gen_audio_sheet.py  —  audio 100 % synthétisé (projet BOBO).",
             gd.f_ui(11), (127, 149, 189, 255), anchor="lm")

    os.makedirs(os.path.dirname(SORTIE), exist_ok=True)
    img.convert("RGB").save(SORTIE)
    print("Planche audio generee :", SORTIE, img.size)


if __name__ == "__main__":
    main()
