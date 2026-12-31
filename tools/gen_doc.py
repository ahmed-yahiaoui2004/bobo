# -*- coding: utf-8 -*-
"""
BOBO — Générateur du cahier de projet PDF.
Usage : python tools/gen_doc.py
Sortie : docs/BOBO_Cahier_de_Projet.pdf
Dépendance : reportlab (pip install reportlab)
"""
import os
import random

from reportlab.lib import colors
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.pdfmetrics import registerFontFamily
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (BaseDocTemplate, Frame, KeepTogether, NextPageTemplate,
                                PageBreak, PageTemplate, Paragraph, Spacer, Table, TableStyle)

# ---------------------------------------------------------------------------
#  Polices (polices système Windows)
# ---------------------------------------------------------------------------
FONTS = r"C:\Windows\Fonts"
pdfmetrics.registerFont(TTFont("UI", os.path.join(FONTS, "segoeui.ttf")))
pdfmetrics.registerFont(TTFont("UI-Bold", os.path.join(FONTS, "segoeuib.ttf")))
pdfmetrics.registerFont(TTFont("UI-Italic", os.path.join(FONTS, "segoeuii.ttf")))
pdfmetrics.registerFont(TTFont("UI-Semi", os.path.join(FONTS, "seguisb.ttf")))
pdfmetrics.registerFont(TTFont("Mono", os.path.join(FONTS, "consola.ttf")))
pdfmetrics.registerFont(TTFont("Mono-Bold", os.path.join(FONTS, "consolab.ttf")))
pdfmetrics.registerFont(TTFont("Sym", os.path.join(FONTS, "seguisym.ttf")))
registerFontFamily("UI", normal="UI", bold="UI-Bold", italic="UI-Italic", boldItalic="UI-Bold")
registerFontFamily("Mono", normal="Mono", bold="Mono-Bold", italic="Mono", boldItalic="Mono-Bold")

# ---------------------------------------------------------------------------
#  Palette
# ---------------------------------------------------------------------------
NAVY = HexColor("#0B1230")
NAVY2 = HexColor("#070B1C")
NAVY_LIGHT = HexColor("#131C3F")
CYAN = HexColor("#0891B2")
CYAN_BRIGHT = HexColor("#22D3EE")
AMBER = HexColor("#D97706")
AMBER_BRIGHT = HexColor("#FFC857")
MAGENTA = HexColor("#DB2777")
GREEN = HexColor("#059669")
RED = HexColor("#DC2626")
INK = HexColor("#1F2937")
MUTED = HexColor("#64748B")
IVORY = HexColor("#E8F4FF")
BORDER = HexColor("#CBD5E1")
ZEBRA = HexColor("#F3F6FA")

PAGE_W, PAGE_H = A4
M = 42
CONTENT_W = PAGE_W - 2 * M

DATE_DOC = "31 décembre 2026"
VERSION = "1.0"

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
OUT_PDF = os.path.join(BASE_DIR, "..", "docs", "BOBO_Cahier_de_Projet.pdf")


# ---------------------------------------------------------------------------
#  Styles de paragraphes
# ---------------------------------------------------------------------------
def ps(name, **kw):
    base = dict(fontName="UI", fontSize=9.4, leading=13.4, textColor=INK, spaceAfter=0)
    base.update(kw)
    return ParagraphStyle(name, **base)


STY = {
    "body": ps("body", spaceAfter=4),
    "body_tight": ps("body_tight", spaceAfter=1.5),
    "small": ps("small", fontSize=8.2, leading=11, textColor=MUTED),
    "h1": ps("h1", fontName="UI-Bold", fontSize=16.5, leading=20, textColor=NAVY),
    "h2": ps("h2", fontName="UI-Semi", fontSize=11.2, leading=14, textColor=CYAN, spaceBefore=6, spaceAfter=2.5),
    "bullet": ps("bullet", leftIndent=13, bulletIndent=2, spaceAfter=2.6),
    "cell": ps("cell", fontSize=7.9, leading=10.2),
    "cell_bold": ps("cell_bold", fontName="UI-Semi", fontSize=7.9, leading=10.2, textColor=NAVY),
    "th": ps("th", fontName="UI-Bold", fontSize=7.9, leading=10, textColor=colors.white),
    "cell_c": ps("cell_c", fontSize=7.9, leading=10.2, alignment=TA_CENTER),
}


# ---------------------------------------------------------------------------
#  Aides de construction
# ---------------------------------------------------------------------------
def P(text, style="body"):
    return Paragraph(text, STY[style])


def bullets(items):
    return [Paragraph(t, STY["bullet"], bulletText="•") for t in items]


def section(num, title):
    chip = Table([[Paragraph(num, ParagraphStyle("chip", fontName="UI-Bold", fontSize=13,
                                                  leading=16, textColor=colors.white,
                                                  alignment=TA_CENTER))]],
                 colWidths=[32], rowHeights=[24])
    chip.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), CYAN),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 2),
    ]))
    t = Table([[chip, Paragraph(title, STY["h1"])]], colWidths=[40, CONTENT_W - 40])
    t.setStyle(TableStyle([
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 0), ("RIGHTPADDING", (0, 0), (-1, -1), 0),
        ("TOPPADDING", (0, 0), (-1, -1), 0), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
        ("LINEBELOW", (0, 0), (-1, -1), 1.1, AMBER_BRIGHT),
    ]))
    return [Spacer(1, 13), t, Spacer(1, 5)]


def h2(text):
    return Paragraph(text, STY["h2"])


def table(rows, widths, header=True, centre=(), bold_first=False, font_size=7.9):
    """rows : liste de listes de chaînes (la 1re ligne = en-tête si header=True)."""
    data = []
    for i, row in enumerate(rows):
        ligne = []
        for j, cell in enumerate(row):
            if i == 0 and header:
                st = STY["th"]
            elif j in centre:
                st = ParagraphStyle("cc", parent=STY["cell_c"], fontSize=font_size, leading=font_size * 1.3)
            elif bold_first and j == 0:
                st = ParagraphStyle("cb", parent=STY["cell_bold"], fontSize=font_size, leading=font_size * 1.3)
            else:
                st = ParagraphStyle("cd", parent=STY["cell"], fontSize=font_size, leading=font_size * 1.3)
            ligne.append(Paragraph(str(cell), st) if not isinstance(cell, Paragraph) else cell)
        data.append(ligne)
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    cmds = [
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (-1, -1), 5), ("RIGHTPADDING", (0, 0), (-1, -1), 5),
        ("TOPPADDING", (0, 0), (-1, -1), 3.0), ("BOTTOMPADDING", (0, 0), (-1, -1), 3.6),
    ]
    start = 0
    if header:
        cmds += [
            ("BACKGROUND", (0, 0), (-1, 0), NAVY),
            ("LINEBELOW", (0, 0), (-1, 0), 1.0, CYAN_BRIGHT),
            ("TOPPADDING", (0, 0), (-1, 0), 5), ("BOTTOMPADDING", (0, 0), (-1, 0), 5),
        ]
        start = 1
    for i in range(start, len(data)):
        if (i - start) % 2 == 1:
            cmds.append(("BACKGROUND", (0, i), (-1, i), ZEBRA))
        cmds.append(("LINEBELOW", (0, i), (-1, i), 0.4, BORDER))
    t.setStyle(TableStyle(cmds))
    return t


def callout(text, bg="#EAF7FB", bar=CYAN, text_style="body"):
    t = Table([[Paragraph(text, STY[text_style])]], colWidths=[CONTENT_W])
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), HexColor(bg)),
        ("LINEBEFORE", (0, 0), (0, -1), 3.2, bar),
        ("LEFTPADDING", (0, 0), (-1, -1), 10), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 7),
    ]))
    return t


def rule_box(title, symb, main_color, row_bg, border_color, items):
    """items : liste de (code, texte)."""
    rows = [[Paragraph(f'<font name="Sym" color="#FFFFFF">{symb}</font>&nbsp;&nbsp;{title}',
                       ParagraphStyle("rbt", fontName="UI-Bold", fontSize=10, leading=13,
                                      textColor=colors.white)), ""]]
    for code, txt in items:
        rows.append([Paragraph(code, ParagraphStyle("rb", fontName="UI-Bold", fontSize=8.6,
                                                    leading=11, textColor=colors.white,
                                                    alignment=TA_CENTER)),
                     Paragraph(txt, ParagraphStyle("rt", fontName="UI", fontSize=8.8,
                                                   leading=11.9, textColor=INK))])
    t = Table(rows, colWidths=[34, CONTENT_W - 34], repeatRows=1)
    cmds = [
        ("SPAN", (0, 0), (1, 0)),
        ("BACKGROUND", (0, 0), (-1, 0), main_color),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 1), (0, -1), 2), ("RIGHTPADDING", (0, 1), (0, -1), 2),
        ("LEFTPADDING", (0, 0), (1, 0), 10),
        ("LEFTPADDING", (1, 1), (1, -1), 8), ("RIGHTPADDING", (1, 1), (1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, 0), 6), ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
        ("TOPPADDING", (0, 1), (-1, -1), 4.2), ("BOTTOMPADDING", (0, 1), (-1, -1), 4.8),
        ("LINEBELOW", (0, 0), (-1, 0), 1.4, main_color),
    ]
    for i in range(1, len(rows)):
        cmds += [
            ("BACKGROUND", (0, i), (0, i), main_color),
            ("BACKGROUND", (1, i), (1, i), HexColor(row_bg)),
            ("LINEBELOW", (0, i), (-1, i), 1.6, colors.white),
        ]
    t.setStyle(TableStyle(cmds))
    return t


def blend(c1, c2, t):
    return colors.Color(c1.red + (c2.red - c1.red) * t,
                        c1.green + (c2.green - c1.green) * t,
                        c1.blue + (c2.blue - c1.blue) * t)


# ---------------------------------------------------------------------------
#  Couverture (dessinée au canvas)
# ---------------------------------------------------------------------------
def _draw_bobo(c, cx, cy, s=1.0):
    """Petit robot-lanterne stylisé (mascotte de couverture)."""
    def sc(v):
        return v * s

    # ombre au sol
    c.setFillColor(HexColor("#03060F"))
    c.ellipse(cx - sc(52), cy - sc(56), cx + sc(52), cy - sc(38), fill=1, stroke=0)

    # pieds
    c.setFillColor(HexColor("#B9D6EA"))
    c.roundRect(cx - sc(30), cy - sc(46), sc(22), sc(12), sc(4), fill=1, stroke=0)
    c.roundRect(cx + sc(8), cy - sc(46), sc(22), sc(12), sc(4), fill=1, stroke=0)

    # oreilles / oreillettes
    c.setFillColor(HexColor("#22D3EE"))
    c.roundRect(cx - sc(52), cy - sc(14), sc(10), sc(26), sc(4), fill=1, stroke=0)
    c.roundRect(cx + sc(42), cy - sc(14), sc(10), sc(26), sc(4), fill=1, stroke=0)

    # antenne
    c.setStrokeColor(CYAN_BRIGHT)
    c.setLineWidth(sc(2.4))
    c.line(cx, cy + sc(38), cx, cy + sc(56))
    for r, a in ((14, 0.14), (9, 0.26)):
        c.setFillColor(AMBER_BRIGHT)
        c.setFillAlpha(a)
        c.circle(cx, cy + sc(62), sc(r), fill=1, stroke=0)
    c.setFillAlpha(1)
    c.setFillColor(AMBER_BRIGHT)
    c.circle(cx, cy + sc(62), sc(6), fill=1, stroke=0)

    # corps
    c.setFillColor(IVORY)
    c.roundRect(cx - sc(43), cy - sc(38), sc(86), sc(76), sc(18), fill=1, stroke=0)
    c.setStrokeColor(HexColor("#00B7D6"))
    c.setLineWidth(sc(2.2))
    c.roundRect(cx - sc(43), cy - sc(38), sc(86), sc(76), sc(18), fill=0, stroke=1)

    # reflet
    c.setFillColor(HexColor("#FFFFFF"))
    c.setFillAlpha(0.55)
    c.roundRect(cx - sc(35), cy + sc(26), sc(44), sc(5), sc(2.5), fill=1, stroke=0)
    c.setFillAlpha(1)

    # visière
    c.setFillColor(HexColor("#061226"))
    c.roundRect(cx - sc(31), cy + sc(2), sc(62), sc(28), sc(11), fill=1, stroke=0)
    c.setStrokeColor(HexColor("#00B7D6"))
    c.setLineWidth(sc(1.2))
    c.roundRect(cx - sc(31), cy + sc(2), sc(62), sc(28), sc(11), fill=0, stroke=1)

    # yeux
    for ex in (cx - sc(14), cx + sc(14)):
        c.setFillColor(HexColor("#7DF9FF"))
        c.setFillAlpha(0.25)
        c.circle(ex, cy + sc(16), sc(10), fill=1, stroke=0)
        c.setFillAlpha(1)
        c.setFillColor(HexColor("#B9FBFF"))
        c.circle(ex, cy + sc(16), sc(5), fill=1, stroke=0)
        c.setFillColor(HexColor("#FFFFFF"))
        c.circle(ex + sc(1.4), cy + sc(17.6), sc(1.7), fill=1, stroke=0)

    # lanterne sur le torse
    c.setFillColor(AMBER_BRIGHT)
    c.setFillAlpha(0.25)
    c.circle(cx, cy - sc(17), sc(15), fill=1, stroke=0)
    c.setFillAlpha(1)
    c.setFillColor(HexColor("#FFB020"))
    c.circle(cx, cy - sc(17), sc(6.5), fill=1, stroke=0)
    c.setFillColor(HexColor("#FFF3CF"))
    c.circle(cx, cy - sc(17), sc(3), fill=1, stroke=0)


def draw_cover(canvas, doc):
    c = canvas
    c.saveState()

    # fond
    c.setFillColor(NAVY2)
    c.rect(0, 0, PAGE_W, PAGE_H, fill=1, stroke=0)

    # grille discrète
    c.setStrokeColor(HexColor("#0C152E"))
    c.setLineWidth(0.5)
    for x in range(0, int(PAGE_W) + 1, 26):
        c.line(x, 0, x, PAGE_H)
    for y in range(0, int(PAGE_H) + 1, 26):
        c.line(0, y, PAGE_W, y)

    # étoiles / poussières
    rnd = random.Random(7)
    for _ in range(85):
        x = rnd.uniform(0, PAGE_W)
        y = rnd.uniform(0, PAGE_H)
        r = rnd.choice([0.5, 0.6, 0.8, 1.0, 1.3])
        c.setFillColor(rnd.choice([HexColor("#8FA3C8"), HexColor("#FFD166"), HexColor("#22D3EE")]))
        c.setFillAlpha(rnd.uniform(0.18, 0.55))
        c.circle(x, y, r, fill=1, stroke=0)
    c.setFillAlpha(1)

    # grand halo de lanterne
    cx, cy, R = 432, 648, 212
    for i in range(64, 0, -1):
        r = R * i / 64.0
        t = (1.0 - i / 64.0) ** 2.0 * 0.94
        c.setFillColor(blend(NAVY2, AMBER_BRIGHT, t))
        c.circle(cx, cy, r, fill=1, stroke=0)

    # rayons
    c.setStrokeColor(HexColor("#FFE7B0"))
    c.setStrokeAlpha(0.10)
    c.setLineWidth(1.2)
    for k in range(12):
        import math
        a = k * math.pi / 6.0 + 0.26
        c.line(cx + math.cos(a) * 70, cy + math.sin(a) * 70,
               cx + math.cos(a) * 250, cy + math.sin(a) * 250)
    c.setStrokeAlpha(1)

    _draw_bobo(c, cx, cy, 1.08)

    # bandeau supérieur
    c.setFont("UI-Semi", 8.6)
    c.setFillColor(CYAN_BRIGHT)
    c.drawString(54, 760, "C A H I E R   D E   P R O J E T   ·   V E R S I O N   1 . 0")
    c.setStrokeColor(HexColor("#1F3A6B"))
    c.setLineWidth(0.8)
    c.line(54, 750, PAGE_W - 54, 750)
    c.setFont("UI", 8.4)
    c.setFillColor(HexColor("#8FA3C8"))
    c.drawRightString(PAGE_W - 54, 760, "Document de référence du projet")

    # titre avec halo
    for ox, oy in ((3, -3), (-3, 3), (2, 3), (4, 1), (-2, 2)):
        c.setFillColor(HexColor("#0B3B55"))
        c.setFont("UI-Bold", 100)
        c.drawString(52 + ox, 590 + oy, "BOBO")
    c.setFillColor(IVORY)
    c.setFont("UI-Bold", 100)
    c.drawString(52, 590, "BOBO")
    # liseré cyan sous le titre
    c.setFillColor(CYAN_BRIGHT)
    c.rect(54, 568, 150, 4, fill=1, stroke=0)
    c.setFillColor(MAGENTA)
    c.rect(210, 568, 44, 4, fill=1, stroke=0)

    # sous-titre
    c.setFillColor(AMBER_BRIGHT)
    c.setFont("UI-Semi", 23)
    c.drawString(54, 524, "Labyrinthe lumière & ombres")

    # pitch
    c.setFillColor(HexColor("#C7D6F0"))
    c.setFont("UI", 11.3)
    c.drawString(54, 488, "Un petit robot-lanterne perdu dans des labyrinthes plongés dans le noir.")
    c.drawString(54, 470, "Sa lumière révèle le chemin. Les ombres le traquent.")
    c.drawString(54, 452, "Retrouve tous les cœurs de lumière et trouve la sortie.")

    # badges
    badges = [("GODOT 4.7.2", CYAN), ("PC + ANDROID", HexColor("#7C3AED")),
              ("FR / EN", MAGENTA), ("15 STAGES", AMBER)]
    x = 54
    for txt, col in badges:
        w = pdfmetrics.stringWidth(txt, "UI-Bold", 7.6) + 18
        c.setFillColor(HexColor("#0D1633"))
        c.roundRect(x, 396, w, 20, 6, fill=1, stroke=0)
        c.setStrokeColor(col)
        c.setLineWidth(1.0)
        c.roundRect(x, 396, w, 20, 6, fill=0, stroke=1)
        c.setFillColor(IVORY)
        c.setFont("UI-Bold", 7.6)
        c.drawString(x + 9, 402.5, txt)
        x += w + 8

    # panneau d'informations
    px, py, pw, ph = 54, 126, PAGE_W - 108, 234
    c.setFillColor(HexColor("#0C1430"))
    c.roundRect(px, py, pw, ph, 14, fill=1, stroke=0)
    c.setStrokeColor(HexColor("#21396A"))
    c.setLineWidth(1.1)
    c.roundRect(px, py, pw, ph, 14, fill=0, stroke=1)

    # colonne gauche
    c.setFont("UI-Bold", 8.2)
    c.setFillColor(AMBER_BRIGHT)
    c.drawString(px + 20, py + ph - 26, "DANS CE DOCUMENT")
    c.setFont("UI", 10.4)
    c.setFillColor(IVORY)
    left = ["Présentation du jeu et gameplay",
            "Direction artistique « Light and Shadow »",
            "Les 15 stages (3 mondes × 5)",
            "Architecture technique du projet",
            "Règles que je suis toujours",
            "Règles que je ne fais jamais",
            "Validation des designs, jalons, tests",
            "Risques, replis et page de validation"]
    for i, txt in enumerate(left):
        yy = py + ph - 48 - i * 19.5
        c.setFillColor(CYAN_BRIGHT)
        c.circle(px + 24, yy + 3.2, 1.6, fill=1, stroke=0)
        c.setFillColor(HexColor("#D5E3FA"))
        c.setFont("UI", 9.6)
        c.drawString(px + 33, yy, txt)

    # séparateur vertical
    c.setStrokeColor(HexColor("#1F3A6B"))
    c.setLineWidth(0.8)
    c.line(px + 292, py + 22, px + 292, py + ph - 22)

    # colonne droite : fiches
    infos = [("MOTEUR", "Godot 4.7.2 · GDScript"),
             ("PLATEFORMES", "PC Windows · Android"),
             ("LANGUES", "Français · English"),
             ("CONTENU", "3 mondes × 5 stages"),
             ("SUIVI", "Designs validés un par un"),
             ("IDENTIFIANT", "ahmed-yahiaoui2004/bobo")]
    for i, (lab, val) in enumerate(infos):
        yy = py + ph - 26 - i * 31
        c.setFont("UI-Bold", 7.2)
        c.setFillColor(CYAN_BRIGHT)
        c.drawString(px + 310, yy, lab)
        c.setFont("UI-Semi", 9.7)
        c.setFillColor(IVORY)
        c.drawString(px + 310, yy - 12.5, val)

    # pied de page
    c.setStrokeColor(HexColor("#1F3A6B"))
    c.setLineWidth(0.8)
    c.line(54, 96, PAGE_W - 54, 96)
    c.setFont("UI", 8.6)
    c.setFillColor(HexColor("#8FA3C8"))
    c.drawString(54, 76, f"Version {VERSION}  —  {DATE_DOC}")
    c.setFillColor(AMBER_BRIGHT)
    c.setFont("UI-Semi", 8.6)
    c.drawRightString(PAGE_W - 54, 76, "Statut : à valider par l’utilisateur")
    c.setFont("UI", 7.9)
    c.setFillColor(HexColor("#6F84AB"))
    c.drawString(54, 58, "Auteur : Ahmed Yahiaoui  —  Réalisation : assistant IA  —  Dépôt prévu : github.com/ahmed-yahiaoui2004/bobo")

    c.restoreState()


# ---------------------------------------------------------------------------
#  Pages de contenu (en-tête / pied de page)
# ---------------------------------------------------------------------------
def draw_content(canvas, doc):
    c = canvas
    c.saveState()
    c.setFont("UI-Semi", 8)
    c.setFillColor(MUTED)
    c.drawString(M, PAGE_H - 30, "BOBO — Cahier de projet v" + VERSION)
    c.drawRightString(PAGE_W - M, PAGE_H - 30, "Labyrinthe lumière & ombres")
    c.setStrokeColor(BORDER)
    c.setLineWidth(0.6)
    c.line(M, PAGE_H - 36, PAGE_W - M, PAGE_H - 36)
    c.line(M, 38, PAGE_W - M, 38)
    c.setFont("UI", 7.8)
    c.setFillColor(MUTED)
    c.drawString(M, 27, "Document de référence — toute modification nécessite l’accord de l’utilisateur (règle N6).")
    c.setFont("UI-Semi", 8.3)
    c.setFillColor(NAVY)
    c.drawRightString(PAGE_W - M, 27, f"Page {doc.page}")
    c.restoreState()


# ---------------------------------------------------------------------------
#  Contenu
# ---------------------------------------------------------------------------
def build_story():
    story = []
    A = story.append
    X = story.extend

    # ================= 1. PRÉSENTATION =================
    X(section("01", "Présentation du jeu"))
    A(callout(
        "<b>BOBO</b> est un petit robot-lanterne perdu dans des labyrinthes plongés dans le noir. "
        "Sa lumière révèle le chemin ; les ombres le traquent. Il doit retrouver tous les "
        "<b>cœurs de lumière</b> pour ouvrir la sortie et s’échapper du labyrinthe.",
        bg="#FFF8E6", bar=AMBER_BRIGHT))
    A(Spacer(1, 7))
    A(table([
        ["Élément", "Choix retenu"],
        ["Titre / héros", "Le jeu s’appelle <b>BOBO</b> et le robot-lanterne s’appelle aussi <b>Bobo</b>."],
        ["Genre", "Action-puzzle <b>lumière &amp; ombres</b>, 2D vue de dessus, labyrinthe."],
        ["Moteur", "<b>Godot 4.7.2 stable</b> (GDScript, renderer <font name='Mono'>gl_compatibility</font>)."],
        ["Plateformes", "PC (Windows) et Android, à partir du même projet. Export prévu : <font name='Mono'>.exe</font> + <font name='Mono'>.apk</font>."],
        ["Écrans", "Responsive : <b>paysage et portrait</b> (base 1280 × 720, interface en containers)."],
        ["Langues", "<b>Français + anglais</b> (détection automatique + sélecteur dans les réglages)."],
        ["Contenu", "<b>3 mondes × 5 stages = 15 labyrinthes</b> (vertical slice complet et fini)."],
        ["Session", "Hors-ligne, sauvegarde locale (progression, records, réglages). Aucun compte, aucun serveur."],
        ["Origine", "Évolution autonome de l’idée « Robot Navigateur v2 — Neon Grid » (Python/Tkinter). "
                    "Les algorithmes BFS/A* ne sont plus une obligation : A* sert au déplacement au tap et à l’IA des chasseurs."],
        ["Dépôts existants", "<font name='Mono'>ghanouyns/robot-nav</font> et <font name='Mono'>ahmed-yahiaoui2004/gestion-robot_v2</font> : "
                             "<b>intacts</b> (voir règle N1)."],
    ], [92, CONTENT_W - 92], bold_first=True))
    A(Spacer(1, 4))
    A(P("Ce document est le <b>contrat de travail</b> du projet : il fixe le plan, les règles que je suis "
        "systématiquement, celles que je ne fais jamais, et la méthode de validation des designs. "
        "Toute modification du présent cahier nécessite l’accord préalable de l’utilisateur.", "small"))

    # ================= 2. GAMEPLAY =================
    X(section("02", "Gameplay et boucle de jeu"))
    A(h2("2.1  Boucle d’un stage"))
    for t in [
        "<b>Départ</b> — Bobo apparaît au point de départ d’un labyrinthe généré aléatoirement, plongé dans le noir.",
        "<b>Exploration</b> — seule la <b>lanterne de Bobo</b> révèle les murs et le sol autour de lui ; la caméra le suit de près et, hors de sa lumière, c’est le <b>noir total</b> (aucune mémoire, pas de mini-carte).",
        "<b>Cœurs</b> — Bobo doit retrouver <b>tous les cœurs de lumière</b> (3 à 6 selon le stage), placés <b>aléatoirement</b> dans des impasses et recoins du labyrinthe.",
        "<b>Escalade</b> — chaque cœur ramassé rend les ombres plus dangereuses : les ennemis accélèrent et de nouveaux apparaissent loin de Bobo.",
        "<b>Sortie</b> — quand tous les cœurs sont trouvés, le <b>portail de sortie</b> (placé loin du départ) s’ouvre ; l’atteindre termine le stage.",
        "<b>Déblocage</b> — un stage réussi débloque le suivant ; le monde suivant s’ouvre avec <b>3 stages terminés sur 5</b>.",
    ]:
        A(Paragraph(t, STY["bullet"], bulletText="•"))
    A(Spacer(1, 3))

    A(h2("2.2  Règles et paramètres"))
    A(table([
        ["Élément", "Règle du jeu"],
        ["Labyrinthe", "Généré par algorithme <b>à chaque partie</b> (nouveau labyrinthe et nouveaux cœurs à chaque tentative)."],
        ["Taille", "<b>Progressive</b> : d’environ 21 × 15 cases au premier stage jusqu’à ~45 × 33 au dernier."],
        ["Cœurs de lumière", "<b>3 à 6</b> selon le stage, placés au hasard dans des impasses / cellules éloignées et espacées."],
        ["Sortie", "Placée à l’endroit le plus éloigné du départ ; <b>verrouillée</b> tant que des cœurs manquent."],
        ["Détecteur de proximité", "Pulsation / vignette qui s’intensifie quand Bobo approche d’un cœur, puis flèche discrète vers le cœur le plus proche après quelques secondes de recherche."],
        ["Vies", "<b>3 vies</b> par stage. Touché = −1 vie, brève invulnérabilité, recul. <b>Les cœurs déjà ramassés restent acquis.</b> 0 vie = stage échoué → réessayer (nouveau labyrinthe)."],
        ["Flash", "Onde de lumière (rayon ~3,5 cases) qui <b>étourdit 3 s et repousse</b> les ennemis. Recharge ~4 s (jauge dans le HUD)."],
        ["Mode furtif", "Bobo <b>éteint sa lanterne</b> : vision minuscule, vitesse légèrement réduite, mais les Chasseurs et Gardiens ne le détectent plus à distance (seulement au contact). Bascule libre."],
        ["Étoiles / score", "<b>Pas d’étoiles.</b> Terminer suffit à débloquer le stage suivant. Le meilleur temps est conservé à titre indicatif."],
        ["Mode Laboratoire", "<b>Non</b> : uniquement le jeu (aucun écran BFS/A*)."],
    ], [102, CONTENT_W - 102], bold_first=True))

    A(h2("2.3  Contrôles"))
    A(table([
        ["Action", "PC", "Mobile (tactile)", "Manette"],
        ["Se déplacer", "Clic sur une case (chemin A*), ZQSD / WASD / flèches", "Tap sur une case (A*) + joystick virtuel", "Stick ou croix directionnelle"],
        ["Flash", "Espace ou E", "Bouton « Flash »", "A"],
        ["Mode furtif", "Maj ou F", "Bouton « Furtif »", "X"],
        ["Pause", "Échap", "Bouton pause", "Start"],
        ["Plein écran", "F11 / Alt + Entrée", "—", "—"],
    ], [64, 165, 165, CONTENT_W - 394], bold_first=True))
    A(P("Le tap-to-move calcule le chemin avec <b>A*</b> sur la grille ; si un bloc mobile ou une porte modifie le chemin, l’itinéraire est recalculé.", "small"))

    A(h2("2.4  Ennemis (IA)"))
    A(table([
        ["Ennemi", "Comportement", "Détection", "Réponse de Bobo"],
        ["<b>Patrouilleur</b>", "Suit les couloirs du labyrinthe, tourne aux intersections, vitesse lente à moyenne.", "Contact", "Esquiver, Flash"],
        ["<b>Chasseur</b>", "Poursuit Bobo avec <b>A*</b> dans les couloirs ; abandonne après ~3 s sans le voir et retourne patrouiller.", "Rayon d’environ 6 cases", "Flash, mode furtif, esquive"],
        ["<b>Gardien</b>", "Monte la garde autour d’un cœur (petite ronde) ; s’active quand Bobo approche.", "Courte portée autour du cœur", "Flash, furtif, timing"],
    ], [62, 220, 104, CONTENT_W - 386], bold_first=True))
    A(Spacer(1, 3))
    A(callout("<b>Escalade :</b> à chaque cœur ramassé, la vitesse des ennemis augmente et un ennemi supplémentaire apparaît "
              "loin de Bobo. Le nombre d’ennemis de départ dépend du stage (voir tableau des 15 stages).",
              bg="#FDF2F8", bar=MAGENTA))

    A(h2("2.5  Obstacles"))
    A(table([
        ["Obstacle", "Comportement", "Effet sur Bobo"],
        ["<b>Pièges à pointes</b>", "Dalles qui sortent et rentrent en rythme (avec pré-alerte lumineuse).", "Toucher une pointe sortie = −1 vie."],
        ["<b>Faisceaux laser</b>", "Émetteurs muraux ; faisceaux qui s’allument et s’éteignent en rythme.", "Traverser un faisceau actif = −1 vie."],
        ["<b>Blocs mobiles</b>", "Blocs qui glissent sur un rail et bloquent les couloirs ; A* en tient compte.", "Bloquent le passage (pas de dégât)."],
        ["<b>Portes + leviers</b>", "Une porte ferme un couloir ; un levier à trouver dans le labyrinthe l’ouvre.", "Le levier ouvre la ou les portes associées."],
    ], [82, 262, CONTENT_W - 344], bold_first=True))

    # ================= 3. DIRECTION ARTISTIQUE =================
    X(section("03", "Direction artistique « Light and Shadow »"))
    A(P("Tous les graphismes et tous les sons sont <b>générés par des scripts</b> (Python + Pillow pour les images, "
        "synthèse audio pour les sons et musiques). Aucun asset externe n’est utilisé."))
    A(h2("3.1  Principes"))
    X(bullets([
        "<b>Clair-obscur</b> : nuit profonde, lumière chaude de la lanterne, halos doux, ombres marquées.",
        "<b>Lumières réelles Godot 2D</b> : <font name='Mono'>CanvasModulate</font> (nuit), <font name='Mono'>PointLight2D</font> "
        "(lanterne, flash, lasers, portail) et <font name='Mono'>LightOccluder2D</font> sur les murs pour de vraies ombres portées.",
        "<b>Noir total</b> hors de la lumière de Bobo : le joueur ne voit que ce que sa lanterne éclaire.",
        "<b>Lisibilité d’abord</b> : les dangers (pointes, lasers) et les cœurs ont une lueur reconnaissable, même dans le noir.",
        "Style géométrique et vectoriel lissé (suréchantillonnage ×3), cohérent sur PC et mobile.",
    ]))
    A(h2("3.2  Palette de référence"))
    A(table([
        ["Rôle", "Couleur", "Code"],
        ["Fond / nuit", "Bleu nuit profond", "#050816 → #0B1230"],
        ["Sol", "Bleu ardoise sombre", "#0C1530"],
        ["Murs", "Bleu nuit + arêtes", "#16203F / #2C3E6B"],
        ["Bobo", "Ivoire + lanterne ambre + halo cyan", "#E8F4FF · #FFC857 · #00E5FF"],
        ["Cœurs de lumière", "Or / ambre", "#FFD166"],
        ["Portail de sortie", "Vert néon", "#38F5A5"],
        ["Ennemis d’ombre", "Violet nuit + contour magenta + yeux blancs", "#1A0F2E · #FF3CAC"],
        ["Dangers", "Rouge corail", "#FF5C7A"],
    ], [92, 240, CONTENT_W - 332], bold_first=True))

    A(h2("3.3  Éléments à produire"))
    A(table([
        ["Famille", "Contenu"],
        ["Personnages", "Bobo (4 directions, marche, flash, furtif, dégât) · Patrouilleur · Chasseur · Gardien."],
        ["Objets", "Cœur de lumière (pulsation) · portail fermé / ouvert · levier · porte · piège à pointes (repos / sorti) · bloc mobile · émetteur laser + faisceau."],
        ["Décors", "Tuiles de sol (variantes) · murs avec bords et angles automatiques · motifs de couloir."],
        ["Effets", "Textures de halo (lanterne, flash) · particules (étincelles, poussière, ondes) · vignette · brouillard."],
        ["Interface", "Logo BOBO · icônes (vies, flash, furtif, cœurs, chrono, pause, son, cadenas) · boutons et panneaux · fonds des écrans."],
        ["Audio", "~20 effets sonores (pas, collecte, flash, impact, porte, clic, victoire, défaite…) + 4 musiques en boucle (menu, mondes 1, 2, 3) · volumes réglables · bouton mute."],
    ], [82, CONTENT_W - 82], bold_first=True))
    A(Spacer(1, 3))
    A(P("Les choix esthétiques précis (palette définitive, look de Bobo, apparence des ennemis, ambiance lumineuse) "
        "sont présentés en image et validés par l’utilisateur avant toute intégration (voir section 08).", "small"))

    # ================= 4. LES 15 STAGES =================
    X(section("04", "Les 15 stages (3 mondes × 5)"))
    A(P("Légende : <b>P</b> = Patrouilleur · <b>C</b> = Chasseur (A*) · <b>G</b> = Gardien. "
        "Les nombres d’ennemis et les tailles sont des valeurs de départ, ajustées pendant la phase d’équilibrage."))
    rows = [["Monde", "Stage", "Taille", "Cœurs", "Ennemis", "Nouveauté / obstacles"]]
    stages = [
        ("AUBE", "1-1", "21 × 15", "3", "—", "Premiers pas dans le noir : labyrinthe seul, aucun ennemi."),
        ("AUBE", "1-2", "23 × 15", "3", "1 P", "Les premiers rôdeurs : arrivée des Patrouilleurs."),
        ("AUBE", "1-3", "25 × 17", "3", "1 P + 1 C", "Le chasseur : premier Chasseur (poursuite A*)."),
        ("AUBE", "1-4", "25 × 17", "4", "2 P + 1 C", "Éteindre la lumière : découverte du mode furtif."),
        ("AUBE", "1-5", "27 × 19", "4", "2 P + 1 C", "Pièges d’ombre : arrivée des pièges à pointes."),
        ("CRÉPUSCULE", "2-1", "29 × 21", "4", "2 P + 1 C + 1 G", "Les gardiens : un Gardien défend un cœur."),
        ("CRÉPUSCULE", "2-2", "31 × 21", "4", "2 P + 1 C + 1 G", "Engrenages : arrivée des blocs mobiles."),
        ("CRÉPUSCULE", "2-3", "33 × 23", "5", "2 P + 2 C + 1 G", "Zone minée : pointes + chasseurs."),
        ("CRÉPUSCULE", "2-4", "35 × 25", "5", "3 P + 2 C + 1 G", "Derrière la porte : portes + leviers."),
        ("CRÉPUSCULE", "2-5", "37 × 25", "5", "3 P + 2 C + 2 G", "Le crépuscule : pointes, blocs et portes combinés."),
        ("ÉCLIPSE", "3-1", "39 × 27", "5", "3 P + 2 C + 2 G", "Lignes de feu : arrivée des faisceaux laser."),
        ("ÉCLIPSE", "3-2", "41 × 27", "5", "3 P + 3 C + 2 G", "Danse des ombres : lasers + blocs mobiles."),
        ("ÉCLIPSE", "3-3", "41 × 29", "5", "4 P + 3 C + 2 G", "Le dédale : pointes + lasers + leviers."),
        ("ÉCLIPSE", "3-4", "43 × 31", "6", "4 P + 4 C + 2 G", "Course contre l’ombre : tous les dangers, rythme accru."),
        ("ÉCLIPSE", "3-5", "45 × 33", "6", "5 P + 4 C + 3 G", "Le Réveil de l’Ombre : final, toutes les mécaniques au maximum."),
    ]
    for monde, st, taille, coeurs, ennemis, nouv in stages:
        rows.append([f"<b>{monde}</b>", f"<b>{st}</b>", taille, coeurs, ennemis, nouv])
    A(table(rows, [66, 32, 46, 38, 74, CONTENT_W - 256], centre=(1, 2, 3)))
    A(Spacer(1, 3))
    A(P("Chaque monde est introduit par une carte (nom, ambiance, nouveau mécanisme). La fin du monde 3 affiche un écran de fin "
        "et les crédits. Progression : linéaire souple (3 stages terminés sur 5 ouvrent le monde suivant).", "small"))

    # ================= 5. ARCHITECTURE =================
    X(section("05", "Architecture technique"))
    A(P("Le projet est un nouveau projet Godot 4.7.2 indépendant, stocké localement dans "
        "<font name='Mono'>…\\projet\\bobo</font> et publié sur le dépôt <b>ahmed-yahiaoui2004/bobo</b>."))
    arbre = (
        "bobo/\n"
        "├── project.godot · export_presets.cfg · README.md\n"
        "├── assets/        sprites/ · audio/ · ui/\n"
        "├── src/\n"
        "│   ├── autoload/  Game.gd (état, progression) · Save.gd · Audio.gd · Loc.gd\n"
        "│   ├── core/      Grid.gd · Pathfinder.gd (A*) · MazeGenerator.gd · GridMover.gd · Stage.gd\n"
        "│   ├── actors/    Robot.gd · Sentinel.gd (Patrouilleur, Chasseur, Gardien)\n"
        "│   │              Core.gd · ExitGate.gd · Spikes.gd · Laser.gd · MovingBlock.gd · Door.gd · Lever.gd\n"
        "│   ├── ui/        Title · StageSelect · Hud · TouchControls · Pause · Settings\n"
        "│   │              StageComplete · StageFailed · WorldIntro · Credits\n"
        "│   └── fx/        Lighting.gd · Particles.gd · ScreenShake.gd\n"
        "├── scenes/        Main.tscn · Title.tscn · StageSelect.tscn · Stage.tscn · UI/…\n"
        "├── levels/        worlds.gd  (paramètres des 15 stages : taille, cœurs, ennemis, obstacles)\n"
        "├── locales/       fr.csv · en.csv\n"
        "├── tests/         run_tests.gd (tests automatiques headless)\n"
        "├── tools/         gen_assets.py · gen_audio.py · gen_doc.py  (générateurs reproductibles)\n"
        "├── docs/          BOBO_Cahier_de_Projet.pdf · captures/\n"
        "└── builds/        windows/BOBO.exe · android/BOBO.apk"
    )
    code = Table([[Paragraph(arbre.replace(" ", "&nbsp;").replace("\n", "<br/>"),
                             ParagraphStyle("code", fontName="Mono", fontSize=7.3, leading=10.4,
                                            textColor=HexColor("#D5E3FA")))]], colWidths=[CONTENT_W])
    code.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), NAVY),
        ("LEFTPADDING", (0, 0), (-1, -1), 12), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
        ("TOPPADDING", (0, 0), (-1, -1), 9), ("BOTTOMPADDING", (0, 0), (-1, -1), 9),
    ]))
    A(code)
    A(Spacer(1, 6))
    A(h2("5.1  Modules clés"))
    X(bullets([
        "<b>MazeGenerator</b> : labyrinthe parfait (algorithme de creusement) + quelques boucles dans les grands labyrinthes pour permettre l’esquive ; graine aléatoire à chaque partie (graine imposée dans les tests).",
        "<b>Pathfinder</b> : A* sur la grille (déplacement au tap, Chasseurs) ; validation des chemins dans les tests.",
        "<b>Stage</b> : construit le labyrinthe à partir des paramètres du stage, place cœurs et sortie, fait apparaître ennemis et obstacles.",
        "<b>Actors</b> : un script par entité (Bobo, sentinelles, cœurs, portail, pointes, lasers, blocs, portes, leviers).",
        "<b>Autoload</b> : <font name='Mono'>Game</font> (état et progression), <font name='Mono'>Save</font> (user://save.json), "
        "<font name='Mono'>Audio</font> (musique + SFX + mute), <font name='Mono'>Loc</font> (FR/EN).",
        "<b>UI responsive</b> : containers et ancres ; HUD en haut, joystick virtuel à gauche, boutons Flash/Furtif à droite ; "
        "grille recadrée selon le ratio (paysage ou portrait).",
    ]))
    A(h2("5.2  Extensibilité (« possibilité d’améliorer plus tard »)"))
    X(bullets([
        "Les <b>15 stages sont des données</b> (taille, nombre de cœurs, ennemis de départ, obstacles activés, coefficients de difficulté) : ajouter un stage = ajouter une entrée dans <font name='Mono'>levels/worlds.gd</font>.",
        "Chaque entité (ennemi, obstacle, pouvoir) est un <b>script isolé</b> : ajouter un nouvel ennemi ou obstacle = un nouveau script + une entrée dans le registre d’apparition.",
        "Les générateurs d’assets (<font name='Mono'>tools/</font>) sont <b>reproductibles</b> : couleurs, tailles et sons se modifient en haut des scripts puis se régénèrent.",
        "Le <b>README</b> expliquera « comment ajouter un stage, un ennemi, un obstacle, une langue ».",
    ]))

    # ================= 6. RÈGLES TOUJOURS =================
    X(section("06", "Règles que je suis toujours"))
    A(P("Ces règles s’appliquent à chaque intervention sur le projet, sans exception.", "small"))
    A(Spacer(1, 5))
    A(rule_box("RÈGLES QUE JE SUIS TOUJOURS", "✓", GREEN, "#F0FBF6", "#BBE5D0", [
        ("T1", "<b>Valider chaque design avec l’utilisateur.</b> Dès que je génère un personnage, un ennemi, un objet, une tuile, "
               "un logo, un écran ou un effet, je le présente en image et j’attends son acceptation avant de continuer."),
        ("T2", "<b>Respecter le plan et le périmètre validés :</b> 15 stages (3 mondes × 5), 3 à 6 cœurs, 3 vies, Flash + mode furtif, "
               "pointes, lasers, blocs mobiles, portes + leviers, FR/EN, PC + Android, pas de mode Laboratoire, pas d’étoiles."),
        ("T3", "<b>Assets 100 % générés par scripts</b> (graphismes, logo, sons, musiques) : aucun fichier externe."),
        ("T4", "<b>Tester avant de dire « terminé » :</b> tests automatiques headless, captures d’écran, lancement réel des builds."),
        ("T5", "<b>Commits clairs et réguliers</b> sur le dépôt <font name='Mono'>bobo</font> à chaque jalon, avec un README à jour."),
        ("T6", "<b>Demander l’autorisation</b> de l’utilisateur avant tout téléchargement lourd "
               "(templates d’export ~1 Go, SDK Android ~1-2 Go)."),
        ("T7", "<b>Travailler uniquement dans le nouveau projet</b> <font name='Mono'>bobo</font> : dossier local "
               "<font name='Mono'>…\\projet\\bobo</font> et dépôt <font name='Mono'>ahmed-yahiaoui2004/bobo</font>."),
        ("T8", "<b>Code propre, commenté et extensible :</b> stages décrits par données, entités isolées dans des scripts séparés."),
        ("T9", "<b>Signaler honnêtement</b> les limites, les risques et les échecs éventuels, sans enjoliver."),
        ("T10", "<b>Inviter ghanouyns comme collaborateur</b> du dépôt <font name='Mono'>bobo</font> (comme pour "
                "<font name='Mono'>gestion-robot_v2</font>)."),
    ]))

    # ================= 7. RÈGLES JAMAIS =================
    X(section("07", "Règles que je ne fais jamais"))
    A(P("Ces interdits sont absolus : si une demande ou une situation semble l’exiger, je m’arrête et je demande l’accord de l’utilisateur.", "small"))
    A(Spacer(1, 5))
    A(rule_box("RÈGLES QUE JE NE FAIS JAMAIS", "✗", RED, "#FEF3F2", "#F5C2C0", [
        ("N1", "<b>Ne jamais toucher aux dépôts existants :</b> <font name='Mono'>ghanouyns/robot-nav</font> et "
               "<font name='Mono'>ahmed-yahiaoui2004/gestion-robot_v2</font> (ni commit, ni push, ni suppression, ni modification)."),
        ("N2", "<b>Ne jamais passer à l’élément suivant</b> sans l’acceptation explicite du design en cours."),
        ("N3", "<b>Ne jamais utiliser d’assets externes</b> (images, polices, sons, musiques) ni de bibliothèques payantes."),
        ("N4", "<b>Ne jamais copier</b> du code, des graphismes ou des sons d’un jeu ou d’un tiers (plagiat)."),
        ("N5", "<b>Ne jamais pousser sur GitHub</b> sans avoir vérifié que le jeu démarre et que les tests passent."),
        ("N6", "<b>Ne jamais modifier le plan, les règles ou le périmètre</b> sans l’accord préalable de l’utilisateur."),
        ("N7", "<b>Ne jamais écrire « terminé »</b> sans test réel effectué."),
        ("N8", "<b>Ne jamais installer de gros outils</b> ni télécharger de gros fichiers sans autorisation."),
        ("N9", "<b>Ne jamais mettre de secrets</b> (jetons, clés d’accès, mots de passe) dans le dépôt."),
        ("N10", "<b>Ne jamais produire de contenu violent, choquant ou payant :</b> le jeu reste tout public, hors-ligne, "
                "sans compte ni serveur."),
    ]))

    # ================= 8. VALIDATION DES DESIGNS =================
    X(section("08", "Workflow de validation des designs"))
    A(callout("<b>Règle d’or :</b> à chaque étape, je génère, je montre l’image, je m’arrête. "
              "L’utilisateur répond « OK » (je continue) ou donne ses corrections (je refais et je re-présente). "
              "Aucune étape suivante n’est lancée sans un « OK » explicite.", bg="#FFF8E6", bar=AMBER_BRIGHT))
    A(Spacer(1, 6))
    A(table([
        ["#", "Étape", "Ce qui est présenté à l’utilisateur", "Décision attendue"],
        ["1", "<b>Bobo</b>", "Planche du robot-lanterne : 4 directions + poses (marche, flash, furtif, dégât).", "OK / corrections"],
        ["2", "<b>Décor &amp; palette</b>", "Tuiles de sol, murs, aperçu d’un couloir éclairé, palette définitive.", "OK / corrections"],
        ["3", "<b>Ennemis</b>", "Planche Patrouilleur, Chasseur, Gardien (silhouettes d’ombre).", "OK / corrections"],
        ["4", "<b>Objets</b>", "Cœur de lumière, portail, pointes, laser, bloc mobile, porte, levier.", "OK / corrections"],
        ["5", "<b>Interface</b>", "Logo BOBO, icônes du HUD, boutons, écrans (titre, sélection, réglages…).", "OK / corrections"],
        ["6", "<b>Ambiance en jeu</b>", "Capture d’un labyrinthe éclairé : lanterne, noir total, ombres portées.", "OK / corrections"],
        ["7", "<b>Code du jeu</b>", "Démo jouable (déplacement, labyrinthe, cœurs, ennemis, pouvoirs, obstacles).", "Retours de jeu"],
        ["8", "<b>Tests &amp; captures</b>", "Rapport de tests + captures de tous les écrans (paysage et portrait).", "Validation"],
        ["9", "<b>Builds</b>", "Fichier <font name='Mono'>BOBO.exe</font> et, si possible, <font name='Mono'>BOBO.apk</font>.", "Test utilisateur"],
        ["10", "<b>Dépôt &amp; invitation</b>", "Dépôt public <font name='Mono'>ahmed-yahiaoui2004/bobo</font> + invitation à ghanouyns.", "Acceptation"],
    ], [22, 78, CONTENT_W - 100 - 86, 86], centre=(0,)))

    # ================= 9. PLANNING =================
    X(section("09", "Planning et jalons"))
    A(table([
        ["Jalon", "Contenu", "Livrable"],
        ["J0", "Rédaction et validation de ce cahier de projet.", "PDF dans <font name='Mono'>docs/</font>"],
        ["J1", "Squelette Godot 4.7.2, arborescence, import headless.", "Projet qui s’ouvre"],
        ["J2", "Générateurs d’assets (sprites, UI, logo) et d’audio (SFX, musiques).", "PNG + WAV générés"],
        ["J3", "Labyrinthe, lumières/ombres, caméra, déplacement (tap, clavier, manette, joystick).", "Démo jouable"],
        ["J4", "Cœurs, sortie, détecteur de proximité, flash, furtif, vies.", "Boucle de jeu complète"],
        ["J5", "Ennemis (Patrouilleur, Chasseur A*, Gardien) + escalade par cœur.", "IA fonctionnelle"],
        ["J6", "Obstacles (pointes, lasers, blocs, portes/leviers) + 15 stages + équilibrage.", "15 stages jouables"],
        ["J7", "Menus, HUD, pause, réglages, FR/EN, sauvegarde, fin et crédits.", "Jeu complet"],
        ["J8", "Polish, tests automatiques, captures, corrections.", "Rapport de tests"],
        ["J9", "Builds <font name='Mono'>.exe</font> et <font name='Mono'>.apk</font> (téléchargements autorisés au préalable).", "Builds testés"],
        ["J10", "Dépôt GitHub <font name='Mono'>bobo</font>, invitation ghanouyns, README, récapitulatif final.", "Projet livré"],
    ], [38, CONTENT_W - 38 - 112, 112], centre=(0,), bold_first=True))

    # ================= 10. TESTS =================
    X(section("10", "Tests et critères d’acceptation"))
    X(bullets([
        "<b>Générateur de labyrinthe</b> : labyrinthe toujours connexe, tous les cœurs et la sortie accessibles, entités placées hors des murs — testé sur des centaines de labyrinthes par taille (graines variées).",
        "<b>A*</b> : chemins valides et optimaux sur des grilles de test, aucun passage par un mur ou un bloc.",
        "<b>IA</b> : le Chasseur poursuit Bobo puis abandonne et retourne à sa ronde ; le mode furtif empêche la détection à distance ; le Flash étourdit et repousse.",
        "<b>Règles de jeu</b> : 3 vies, cœurs conservés après un dégât, sortie verrouillée tant qu’il reste un cœur, défaite à 0 vie, nouveau labyrinthe à chaque tentative.",
        "<b>Progression et sauvegarde</b> : stage réussi → stage suivant débloqué ; monde suivant ouvert à 3 stages / 5 ; sauvegarde relue correctement au redémarrage.",
        "<b>Localisation</b> : aucune clé manquante entre FR et EN ; changement de langue immédiat.",
        "<b>Captures</b> : tous les écrans vérifiés en paysage et en portrait.",
        "<b>Builds</b> : <font name='Mono'>BOBO.exe</font> lancé sans erreur ; <font name='Mono'>BOBO.apk</font> validé (signature, manifeste) si compilé.",
        "<b>Performance</b> : 60 images/s sur PC, pas de fuite après 20 changements de stage répétés.",
    ]))

    # ================= 11. RISQUES =================
    X(section("11", "Risques et solutions de repli"))
    A(table([
        ["Risque", "Solution de repli"],
        ["L’export <b>APK</b> échoue (SDK Android, templates, signature).", "Livrer le <font name='Mono'>.exe</font> + le projet Godot prêt à exporter + la procédure exacte d’export Android."],
        ["Téléchargement des templates (~1 Go) ou du SDK Android (~1-2 Go) refusé ou trop lent.", "Le projet reste 100 % fonctionnel dans l’éditeur Godot ; l’utilisateur exporte lui-même quand il le souhaite."],
        ["Le style « fait par scripts » est plus géométrique qu’une illustration peinte à la main.", "Parti pris assumé : style vectoriel lumineux et cohérent, validé design par design avec l’utilisateur."],
        ["« Jeu professionnel » = attentes très larges.", "Cible réaliste : un <b>vertical slice fini</b> (15 stages, menus complets, audio, sauvegarde, builds), pas un AAA."],
        ["Un design ne plaît pas.", "Correction et nouvelle présentation avant toute intégration (règle T1 / N2)."],
        ["Dérive du périmètre (nouvelles idées en cours de route).", "Toute évolution passe par l’accord de l’utilisateur et une mise à jour de ce cahier (règle N6)."],
    ], [210, CONTENT_W - 210], bold_first=True))

    # ================= 12. VALIDATION =================
    X(section("12", "Validation du document"))
    A(P("En validant ce document, l’utilisateur accepte le plan de jeu, les règles de travail (T1 à T10) et les interdits "
        "(N1 à N10) décrits ci-dessus. Toute modification ultérieure devra être acceptée par les deux parties."))
    A(Spacer(1, 8))
    case = Table([["", Paragraph("Lu et approuvé — l’utilisateur", STY["cell_bold"])]],
                 colWidths=[16, 150], rowHeights=[18])
    case.setStyle(TableStyle([
        ("BOX", (0, 0), (0, 0), 1.1, NAVY),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("LEFTPADDING", (0, 0), (0, 0), 0), ("RIGHTPADDING", (0, 0), (0, 0), 0),
        ("LEFTPADDING", (1, 0), (1, 0), 8),
    ]))
    A(case)
    A(Spacer(1, 12))
    A(table([
        ["Date", "Nom et signature de l’utilisateur", "Pour le développement"],
        [DATE_DOC, "", "Assistant IA — plan et règles proposés"],
        ["", "", ""],
    ], [96, 230, CONTENT_W - 326], header=True))
    A(Spacer(1, 4))
    A(P("Page laissée volontairement pour signature. Une fois ce document approuvé, le développement démarre par l’étape 1 "
        "de la section 08 : la présentation du design de Bobo.", "small"))

    return story


# ---------------------------------------------------------------------------
#  Construction du document
# ---------------------------------------------------------------------------
def main():
    os.makedirs(os.path.dirname(os.path.abspath(OUT_PDF)), exist_ok=True)

    doc = BaseDocTemplate(
        os.path.abspath(OUT_PDF),
        pagesize=A4,
        leftMargin=M, rightMargin=M, topMargin=46, bottomMargin=46,
        title="BOBO — Cahier de projet v" + VERSION,
        author="Ahmed Yahiaoui",
        subject="Labyrinthe lumière & ombres — plan, règles et interdits",
        creator="tools/gen_doc.py",
    )

    frame_cover = Frame(0, 0, PAGE_W, PAGE_H, id="cover",
                        leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)
    frame_content = Frame(M, 52, CONTENT_W, PAGE_H - 52 - 50, id="content",
                          leftPadding=0, rightPadding=0, topPadding=0, bottomPadding=0)

    doc.addPageTemplates([
        PageTemplate(id="cover", frames=[frame_cover], onPage=draw_cover),
        PageTemplate(id="content", frames=[frame_content], onPage=draw_content),
    ])

    story = [NextPageTemplate("content"), Spacer(1, 1), PageBreak()]
    story += build_story()
    doc.build(story)
    print("PDF genere :", os.path.abspath(OUT_PDF))
    print("Taille : %.1f Ko" % (os.path.getsize(os.path.abspath(OUT_PDF)) / 1024.0))


if __name__ == "__main__":
    main()
