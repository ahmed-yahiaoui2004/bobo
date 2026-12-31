# -*- coding: utf-8 -*-
"""
BOBO — Générateur audio (100 % synthèse Python, aucune dépendance externe).
Produit les effets sonores (SFX) et 4 musiques en boucle dans assets/audio/.

Usage : python tools/gen_audio.py
"""
import array
import math
import os
import random
import wave

SR = 44100
BASE = os.path.dirname(os.path.abspath(__file__))
AUDIO = os.path.abspath(os.path.join(BASE, "..", "assets", "audio"))

NOTES = {"C": 0, "C#": 1, "D": 2, "D#": 3, "E": 4, "F": 5, "F#": 6, "G": 7, "G#": 8, "A": 9, "A#": 10, "B": 11}
_debit_sfx = {"n": 0}
_debit_mus = {"n": 0}


# ---------------------------------------------------------------------------
#  Moteur de synthèse
# ---------------------------------------------------------------------------
def freq(note):
    if isinstance(note, (int, float)):
        return float(note)
    p, o = note[:-1], int(note[-1])
    midi = 12 * (o + 1) + NOTES[p]
    return 440.0 * (2.0 ** ((midi - 69) / 12.0))


def tone(f, dur, wave_="sine", vol=0.5, attack=0.005, release=0.04, slide=0.0, vib=0.0, duty=0.5, seed=1):
    n = max(1, int(dur * SR))
    out = [0.0] * n
    ph = 0.0
    two_pi = 2.0 * math.pi
    rnd = random.Random(seed)
    for i in range(n):
        t = i / SR
        ff = f * (1.0 + slide * (t / max(dur, 1e-6)))
        if vib:
            ff += vib * math.sin(two_pi * 5.5 * t)
        ph += two_pi * ff / SR
        if wave_ == "sine":
            v = math.sin(ph)
        elif wave_ == "tri":
            v = (2.0 / math.pi) * math.asin(math.sin(ph))
        elif wave_ == "saw":
            v = 2.0 * ((ph / two_pi) % 1.0) - 1.0
        elif wave_ == "square":
            v = 1.0 if (ph / two_pi) % 1.0 < duty else -1.0
        else:
            v = rnd.uniform(-1.0, 1.0)
        env = 1.0
        if attack > 0 and t < attack:
            env = t / attack
        if release > 0 and t > dur - release:
            env *= max(0.0, (dur - t) / release)
        out[i] = v * env * vol
    return out


def silence(dur):
    return [0.0] * max(1, int(dur * SR))


def mix(buf, samples, start=0.0, wrap=False):
    n = len(buf)
    s0 = int(start * SR)
    for i, v in enumerate(samples):
        idx = s0 + i
        if wrap:
            buf[idx % n] += v
        elif 0 <= idx < n:
            buf[idx] += v


def write_wav(chemin, buf, peak=0.85):
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    m = max(1e-9, max(abs(v) for v in buf))
    k = peak / m
    data = array.array("h", (max(-32767, min(32767, int(v * k * 32767))) for v in buf))
    with wave.open(chemin, "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(SR)
        w.writeframes(data.tobytes())
    return chemin


def _sfx(nom, buf, peak=0.85):
    write_wav(os.path.join(AUDIO, "sfx", nom + ".wav"), buf, peak)
    _debit_sfx["n"] += 1


def _mus(nom, buf, peak=0.80):
    write_wav(os.path.join(AUDIO, "music", nom + ".wav"), buf, peak)
    _debit_mus["n"] += 1


# ---------------------------------------------------------------------------
#  Effets sonores (SFX)
# ---------------------------------------------------------------------------
def generer_sfx():
    # --- interface ---------------------------------------------------------
    b = silence(0.09); mix(b, tone(980, 0.08, "square", 0.25, 0.002, 0.05, slide=-0.35, duty=0.3)); _sfx("clic", b)
    b = silence(0.11); mix(b, tone(560, 0.10, "tri", 0.3, 0.003, 0.07, slide=-0.25)); _sfx("retour", b)
    b = silence(0.12); mix(b, tone(720, 0.10, "tri", 0.3, 0.003, 0.06, slide=0.35)); _sfx("survol", b)

    # --- Bobo ----------------------------------------------------------------
    b = silence(0.06)
    mix(b, tone(170, 0.05, "sine", 0.3, 0.002, 0.03, slide=-0.3))
    mix(b, tone(0, 0.025, "noise", 0.10, 0.001, 0.02, seed=3))
    _sfx("pas", b)

    # cœur ramassé : petit arpège montant
    b = silence(0.42)
    for i, n in enumerate(("E6", "G6", "C7")):
        mix(b, tone(freq(n), 0.20, "sine", 0.32, 0.004, 0.14), i * 0.075)
        mix(b, tone(freq(n), 0.18, "tri", 0.14, 0.004, 0.12), i * 0.075)
    _sfx("coeur", b)

    # tous les cœurs : arpège plus long + scintillement
    b = silence(0.80)
    for i, n in enumerate(("C5", "E5", "G5", "C6", "E6", "G6")):
        mix(b, tone(freq(n), 0.30, "tri", 0.26, 0.005, 0.20), i * 0.07)
        mix(b, tone(freq(n) * 2, 0.14, "sine", 0.08, 0.003, 0.10), i * 0.07)
    _sfx("coeur_tous", b)

    # portail qui s'ouvre
    b = silence(0.95)
    mix(b, tone(200, 0.55, "sine", 0.28, 0.02, 0.15, slide=2.2))
    mix(b, tone(400, 0.55, "tri", 0.14, 0.05, 0.20, slide=1.6))
    for i, n in enumerate(("C6", "E6", "G6", "C7")):
        mix(b, tone(freq(n), 0.22, "sine", 0.20, 0.004, 0.16), 0.38 + i * 0.065)
    _sfx("portail_ouvre", b)

    # entrée dans le portail (stage réussi)
    b = silence(1.05)
    for i, n in enumerate(("C5", "E5", "G5", "C6", "E6")):
        mix(b, tone(freq(n), 0.42, "tri", 0.28, 0.006, 0.30), i * 0.085)
        mix(b, tone(freq(n), 0.20, "sine", 0.12, 0.004, 0.14), i * 0.085)
    mix(b, tone(freq("C6"), 0.45, "sine", 0.16, 0.05, 0.4, vib=4.0), 0.42)
    _sfx("sortie_prise", b)

    # flash : souffle + montée lumineuse
    b = silence(0.55)
    mix(b, tone(0, 0.45, "noise", 0.30, 0.01, 0.38, seed=5))
    mix(b, tone(520, 0.40, "sine", 0.26, 0.01, 0.22, slide=1.9))
    mix(b, tone(1040, 0.35, "tri", 0.12, 0.02, 0.25, slide=1.2))
    for i, n in enumerate(("G6", "C7", "E7")):
        mix(b, tone(freq(n), 0.18, "sine", 0.12, 0.004, 0.13), 0.10 + i * 0.05)
    _sfx("flash", b)

    b = silence(0.20); mix(b, tone(1180, 0.16, "tri", 0.26, 0.004, 0.12)); mix(b, tone(1770, 0.12, "sine", 0.12, 0.004, 0.09)); _sfx("flash_pret", b)

    # mode furtif
    b = silence(0.30)
    mix(b, tone(760, 0.20, "sine", 0.26, 0.01, 0.12, slide=-0.55))
    mix(b, tone(0, 0.18, "noise", 0.08, 0.03, 0.14, seed=8))
    _sfx("furtif_on", b)
    b = silence(0.30)
    mix(b, tone(420, 0.20, "sine", 0.26, 0.01, 0.12, slide=0.65))
    _sfx("furtif_off", b)

    # dégât
    b = silence(0.55)
    mix(b, tone(0, 0.28, "noise", 0.34, 0.002, 0.24, seed=11))
    mix(b, tone(92, 0.38, "sine", 0.42, 0.003, 0.28, slide=-0.45))
    mix(b, tone(240, 0.16, "square", 0.18, 0.003, 0.10, slide=-0.3, duty=0.4))
    _sfx("degat", b)

    # échec (éclipse totale)
    b = silence(1.25)
    for i, n in enumerate(("A3", "F3", "D3", "A2")):
        mix(b, tone(freq(n), 0.42, "saw", 0.22, 0.01, 0.25), i * 0.20)
        mix(b, tone(freq(n) / 2, 0.50, "sine", 0.28, 0.02, 0.35), i * 0.20)
    _sfx("defaite", b)

    # --- ennemis -------------------------------------------------------------
    b = silence(0.42)
    mix(b, tone(540, 0.34, "tri", 0.28, 0.01, 0.22, slide=-0.55, vib=14.0))
    mix(b, tone(810, 0.30, "sine", 0.14, 0.01, 0.20, slide=-0.5, vib=18.0))
    _sfx("ennemi_etourdi", b)

    b = silence(0.50)
    mix(b, tone(130, 0.42, "saw", 0.24, 0.06, 0.28, slide=-0.25))
    mix(b, tone(0, 0.42, "noise", 0.14, 0.10, 0.32, seed=21))
    _sfx("ennemi_apparait", b)

    b = silence(0.36)
    mix(b, tone(660, 0.13, "square", 0.24, 0.004, 0.05, duty=0.35))
    mix(b, tone(880, 0.15, "square", 0.24, 0.004, 0.06, duty=0.35), 0.15)
    _sfx("ennemi_alerte", b)

    # --- obstacles -----------------------------------------------------------
    b = silence(0.07); mix(b, tone(1480, 0.05, "square", 0.22, 0.001, 0.03, duty=0.25)); _sfx("pointes_alerte", b)
    b = silence(0.22)
    mix(b, tone(0, 0.09, "noise", 0.28, 0.001, 0.07, seed=31))
    mix(b, tone(320, 0.12, "tri", 0.30, 0.002, 0.08, slide=0.8))
    _sfx("pointes_sortie", b)

    b = silence(0.22)
    mix(b, tone(880, 0.18, "saw", 0.20, 0.004, 0.10, slide=0.15))
    mix(b, tone(0, 0.14, "noise", 0.10, 0.004, 0.10, seed=41))
    _sfx("laser", b)

    b = silence(0.28)
    mix(b, tone(190, 0.10, "square", 0.22, 0.003, 0.06, duty=0.4, slide=-0.2))
    mix(b, tone(0, 0.10, "noise", 0.16, 0.002, 0.08, seed=51), 0.01)
    mix(b, tone(140, 0.16, "tri", 0.20, 0.004, 0.10, slide=0.25), 0.08)
    _sfx("levier", b)

    b = silence(0.80)
    mix(b, tone(180, 0.42, "tri", 0.24, 0.03, 0.16, slide=0.8))
    mix(b, tone(0, 0.40, "noise", 0.08, 0.05, 0.30, seed=61))
    for i, n in enumerate(("E6", "G6", "C7")):
        mix(b, tone(freq(n), 0.22, "sine", 0.18, 0.004, 0.16), 0.36 + i * 0.07)
    _sfx("porte_ouvre", b)

    b = silence(0.42)
    mix(b, tone(68, 0.30, "sine", 0.42, 0.02, 0.18, slide=0.1))
    mix(b, tone(0, 0.10, "noise", 0.10, 0.005, 0.08, seed=71), 0.10)
    _sfx("bloc", b)

    # --- fin de stage --------------------------------------------------------
    b = silence(1.50)
    for i, n in enumerate(("C5", "E5", "G5", "C6")):
        mix(b, tone(freq(n), 0.26, "tri", 0.30, 0.008, 0.10), i * 0.15)
        mix(b, tone(freq(n) * 2, 0.16, "sine", 0.10, 0.004, 0.10), i * 0.15)
    for n in ("C5", "E5", "G5", "C6", "E6"):
        mix(b, tone(freq(n), 0.70, "tri", 0.16, 0.02, 0.55), 0.68)
    mix(b, tone(freq("C6"), 0.75, "sine", 0.14, 0.02, 0.6, vib=3.0), 0.68)
    _sfx("victoire", b)


# ---------------------------------------------------------------------------
#  Musiques en boucle (fondus repliés par wrap → boucle sans clic)
# ---------------------------------------------------------------------------
def _pluck(buf, note, t, dur, wave_="tri", vol=0.10, attack=0.006, release=0.10, slide=0.0, vib=0.0):
    mix(buf, tone(freq(note), dur, wave_, vol, attack, release, slide, vib), t, wrap=True)


def _pad(buf, notes, t, dur, wave_="tri", vol=0.05, attack=0.5, release=0.9):
    for n in notes:
        mix(buf, tone(freq(n), dur, wave_, vol, attack, release), t, wrap=True)


def _kick(buf, t, vol=0.30):
    mix(buf, tone(105, 0.16, "sine", vol, 0.002, 0.12, slide=-0.55), t, wrap=True)


def _hat(buf, t, vol=0.03, seed=1):
    mix(buf, tone(0, 0.035, "noise", vol, 0.001, 0.03, seed=seed), t, wrap=True)


def _snare(buf, t, vol=0.08, seed=2):
    mix(buf, tone(0, 0.11, "noise", vol, 0.001, 0.09, seed=seed), t, wrap=True)


def musique_menu():
    """Menu — nappe ambient, 80 BPM, 8 mesures (24 s)."""
    bpm, bars = 80, 8
    beat = 60.0 / bpm
    bar = 4 * beat
    buf = [0.0] * int(round(bars * bar * SR))
    prog = [("Am", ("A2", ("A4", "C5", "E5", "C5"))),
            ("F", ("F2", ("F4", "A4", "C5", "A4"))),
            ("C", ("C3", ("C5", "E5", "G5", "E5"))),
            ("G", ("G2", ("G4", "B4", "D5", "B4"))),
            ("Am", ("A2", ("A4", "C5", "E5", "C5"))),
            ("F", ("F2", ("F4", "A4", "C5", "A4"))),
            ("C", ("C3", ("C5", "E5", "G5", "E5"))),
            ("G", ("G2", ("G4", "B4", "D5", "B4")))]
    pads = {"Am": ("A2", "C3", "E3"), "F": ("F2", "A2", "C3"), "C": ("C3", "E3", "G3"), "G": ("G2", "B2", "D3")}
    for i, (nom, (basse, arp)) in enumerate(prog):
        t0 = i * bar
        _pluck(buf, basse, t0, bar * 0.92, "sine", 0.20, 0.30, 0.8)
        _pad(buf, pads[nom], t0, bar * 0.96, "tri", 0.048, 0.7, 1.1)
        for k in range(8):
            _pluck(buf, arp[k % 4], t0 + k * beat / 2, 0.34, "sine", 0.075, 0.008, 0.28)
        if i % 2 == 1:
            _pluck(buf, arp[2].replace("4", "5").replace("5", "6") if False else arp[2], t0 + 2.5 * beat, 0.5, "sine", 0.05, 0.02, 0.4, vib=3.0)
    _mus("musique_menu", buf, 0.80)


def musique_monde1():
    """Monde 1 — AUBE : lumineux, 100 BPM, 8 mesures (19,2 s)."""
    bpm, bars = 100, 8
    beat = 60.0 / bpm
    bar = 4 * beat
    buf = [0.0] * int(round(bars * bar * SR))
    prog = [("A2", ("A4", "C5", "E5", "C5", "A4", "E5", "G5", "E5")),
            ("F2", ("F4", "A4", "C5", "A4", "F4", "C5", "E5", "C5")),
            ("C3", ("C5", "E5", "G5", "E5", "C5", "G5", "E6", "G5")),
            ("G2", ("G4", "B4", "D5", "B4", "G4", "D5", "E5", "D5")),
            ("A2", ("A4", "C5", "E5", "C5", "A4", "E5", "G5", "E5")),
            ("F2", ("F4", "A4", "C5", "A4", "F4", "C5", "E5", "C5")),
            ("C3", ("C5", "E5", "G5", "E5", "C5", "G5", "E6", "G5")),
            ("G2", ("G4", "B4", "D5", "B4", "G4", "B4", "D5", "B4"))]
    for i, (basse, arp) in enumerate(prog):
        t0 = i * bar
        for k in range(8):
            t = t0 + k * beat / 2
            if k % 2 == 0:
                _pluck(buf, basse if k < 4 else basse.replace("2", "3").replace("3", "3"), t, 0.30, "sine", 0.20, 0.006, 0.18)
            _pluck(buf, arp[k], t, 0.30, "tri", 0.095, 0.005, 0.14)
            if k % 2 == 1:
                _hat(buf, t, 0.035, seed=100 + i * 8 + k)
        _kick(buf, t0, 0.24)
        _kick(buf, t0 + 2 * beat, 0.20)
        if i % 2 == 0:
            _pluck(buf, arp[0], t0 + 3.5 * beat, 0.5, "sine", 0.05, 0.02, 0.4, vib=2.5)
    _mus("musique_monde1", buf, 0.80)


def musique_monde2():
    """Monde 2 — CRÉPUSCULE : mystérieux, 112 BPM, 8 mesures (~17,1 s)."""
    bpm, bars = 112, 8
    beat = 60.0 / bpm
    bar = 4 * beat
    buf = [0.0] * int(round(bars * bar * SR))
    prog = [("D2", ("D4", "F4", "A4", "F4", "D4", "A4", "C5", "A4"), ("D3", "F3", "A3")),
            ("D2", ("D4", "F4", "A4", "F4", "D4", "A4", "D5", "A4"), ("D3", "F3", "A3")),
            ("A#1", ("A#3", "D4", "F4", "D4", "A#3", "F4", "A4", "F4"), ("A#2", "D3", "F3")),
            ("G1", ("G3", "A#3", "D4", "A#3", "G3", "D4", "F4", "D4"), ("G2", "A#2", "D3")),
            ("D2", ("D4", "F4", "A4", "F4", "D4", "A4", "C5", "A4"), ("D3", "F3", "A3")),
            ("A1", ("A3", "C#4", "E4", "C#4", "A3", "E4", "G4", "E4"), ("A2", "C#3", "E3")),
            ("A#1", ("A#3", "D4", "F4", "D4", "A#3", "F4", "A4", "F4"), ("A#2", "D3", "F3")),
            ("A1", ("A3", "C#4", "E4", "C#4", "A3", "E4", "A4", "E4"), ("A2", "C#3", "E3"))]
    for i, (basse, arp, pad) in enumerate(prog):
        t0 = i * bar
        for k in range(8):
            t = t0 + k * beat / 2
            _pluck(buf, basse if k % 2 == 0 else basse.replace("1", "2").replace("2", "2"), t, 0.22, "saw", 0.085 if k % 2 == 0 else 0.06, 0.004, 0.12)
            _pluck(buf, arp[k], t, 0.28, "tri", 0.085, 0.006, 0.16, vib=2.0)
            _hat(buf, t, 0.028, seed=200 + i * 8 + k)
        _pad(buf, pad, t0, bar * 0.95, "tri", 0.042, 0.8, 1.0)
        _kick(buf, t0, 0.22)
        _kick(buf, t0 + 2 * beat, 0.18)
        _snare(buf, t0 + 2 * beat, 0.045, seed=250 + i)
    _mus("musique_monde2", buf, 0.80)


def musique_monde3():
    """Monde 3 — ÉCLIPSE : tendu et rapide, 126 BPM, 8 mesures (~15,2 s)."""
    bpm, bars = 126, 8
    beat = 60.0 / bpm
    bar = 4 * beat
    buf = [0.0] * int(round(bars * bar * SR))
    motifs = [
        ("A1", ("A4", "C5", "E5", "A5", "E5", "C5", "E5", "C5")),
        ("A1", ("A4", "C5", "E5", "A5", "G5", "E5", "C5", "E5")),
        ("F1", ("F4", "A4", "C5", "F5", "C5", "A4", "C5", "A4")),
        ("G1", ("G4", "B4", "D5", "G5", "D5", "B4", "D5", "B4")),
        ("A1", ("A4", "C5", "E5", "A5", "E5", "C5", "E5", "C5")),
        ("E1", ("E4", "G#4", "B4", "E5", "B4", "G#4", "B4", "G#4")),
        ("F1", ("F4", "A4", "C5", "F5", "C5", "A4", "C5", "A4")),
        ("E1", ("E4", "G#4", "B4", "E5", "D5", "B4", "G#4", "B4")),
    ]
    for i, (basse, arp) in enumerate(motifs):
        t0 = i * bar
        for k in range(8):
            t = t0 + k * beat / 2
            b2 = basse if k % 4 != 3 else basse.replace("1", "2").replace("2", "2")
            _pluck(buf, b2, t, 0.20, "saw", 0.12, 0.004, 0.10)
            _pluck(buf, arp[k], t, 0.22, "square", 0.05, 0.004, 0.10, )
            _pluck(buf, arp[k].replace("4", "5"), t + 0.012, 0.16, "tri", 0.045, 0.003, 0.09)
            _hat(buf, t, 0.03, seed=300 + i * 8 + k)
        for b_ in range(4):
            _kick(buf, t0 + b_ * beat, 0.26 if b_ % 2 == 0 else 0.20)
        _snare(buf, t0 + beat, 0.07, seed=350 + i)
        _snare(buf, t0 + 3 * beat, 0.07, seed=360 + i)
        _pad(buf, (mod := ("A3", "C4", "E4")) if i % 2 == 0 else ("F3", "A3", "C4"), t0, bar * 0.95, "saw", 0.028, 0.25, 0.5)
    _mus("musique_monde3", buf, 0.80)


def main():
    generer_sfx()
    musique_menu()
    musique_monde1()
    musique_monde2()
    musique_monde3()
    print(f"Audio genere : {_debit_sfx['n']} SFX + {_debit_mus['n']} musiques dans {AUDIO}")


if __name__ == "__main__":
    main()
