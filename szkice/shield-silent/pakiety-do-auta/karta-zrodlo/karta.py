"""Karta A6 do pakietu Start: czarny Kreativekarton, tylko biały toner (kolor dodatkowy „White”).

Dwa warianty: A (najskromniejszy), B (z większym rysunkiem). Rysunek techniczny auta z boku
(rysunek-auto-szkielet.png z rysunek.py) zamieniany na kontury wektorowe, bez obrazów w PDF.

Uruchom: /home/agent/narzedzia/pdf/bin/python -I karta.py [folder wyjściowy] [logo.png]
Wynik:  karta-wariant-A.pdf, karta-wariant-B.pdf (do druku, 2 strony 111x154 mm ze spadem 3 mm, wszystko w krzywych)
        podglad-A.pdf, podglad-B.pdf (czarne tło, biel RGB, tylko do obejrzenia i renderu PNG)
"""
import os
import sys

import cv2
import numpy as np
import qrcode
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from PIL import Image
from reportlab.lib.colors import CMYKColorSep, Color
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.pdfgen.canvas import FILL_EVEN_ODD, FILL_NON_ZERO

D = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else D
BLEED = 3 * mm
W, H = 105 * mm, 148 * mm
PW, PH = W + 2 * BLEED, H + 2 * BLEED
REVIEW = "https://g.page/r/CYDUKff9IAXnEBM/review"
LOGO = sys.argv[2] if len(sys.argv) > 2 else os.path.join(D, "logo.png")

FONTS = {k: TTFont(os.path.join(D, "fonts", f"Inter-{k}.ttf")) for k in ("Black", "Bold", "SemiBold", "Medium", "Regular")}


class RLPen(BasePen):
    """Kontury glifu fontTools -> ścieżka reportlab (krzywe kwadratowe zamieniane na sześcienne)."""

    def __init__(self, glyphset, path, x, y, s):
        super().__init__(glyphset)
        self.p, self.x, self.y, self.s = path, x, y, s
        self.cur = (0, 0)

    def t(self, pt):
        return self.x + pt[0] * self.s, self.y + pt[1] * self.s

    def _moveTo(self, pt):
        self.p.moveTo(*self.t(pt)); self.cur = pt

    def _lineTo(self, pt):
        self.p.lineTo(*self.t(pt)); self.cur = pt

    def _curveToOne(self, a, b, c):
        self.p.curveTo(*self.t(a), *self.t(b), *self.t(c)); self.cur = c

    def _qCurveToOne(self, a, b):
        p0 = self.cur
        c1 = (p0[0] + 2 / 3 * (a[0] - p0[0]), p0[1] + 2 / 3 * (a[1] - p0[1]))
        c2 = (b[0] + 2 / 3 * (a[0] - b[0]), b[1] + 2 / 3 * (a[1] - b[1]))
        self._curveToOne(c1, c2, b)

    def _closePath(self):
        self.p.close()


class Karta:
    def __init__(self, c, preview):
        self.c = c
        self.preview = preview
        # Kolor dodatkowy „White”; zamiennik CMYK tylko do wyświetlenia (szary), drukarnia używa separacji White.
        self.ink = Color(0.965, 0.957, 0.937) if preview else CMYKColorSep(0, 0, 0, 0.35, spotName="White", density=1)

    # ---------- rysowanie ----------
    def fill(self):
        self.c.setFillColor(self.ink)

    def stroke(self, w):
        self.c.setStrokeColor(self.ink)
        self.c.setLineWidth(w)

    def text_width(self, s, font, size, track=0):
        f = FONTS[font]
        cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
        w = sum(hmtx[cmap.get(ord(ch), cmap.get(ord("?")))][0] for ch in s) * size / upm
        return w + track * size * max(len(s) - 1, 0)

    def text(self, s, x, y, size, font="Regular", track=0.0, align="l"):
        """Tekst w krzywych. x, y w punktach strony; track w em."""
        f = FONTS[font]
        cmap, hmtx, upm, gs = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm, f.getGlyphSet()
        sc = size / upm
        w = self.text_width(s, font, size, track)
        if align == "c":
            x -= w / 2
        elif align == "r":
            x -= w
        p = self.c.beginPath()
        for ch in s:
            g = cmap.get(ord(ch), cmap.get(ord("?")))
            gs[g].draw(RLPen(gs, p, x, y, sc))
            x += hmtx[g][0] * sc + track * size
        self.fill()
        self.c.drawPath(p, stroke=0, fill=1, fillMode=FILL_NON_ZERO)
        return w

    def line(self, x1, y1, x2, y2, w=0.5, dash=None):
        self.stroke(w)
        self.c.setDash(*(dash or ([], 0)))
        self.c.line(x1, y1, x2, y2)
        self.c.setDash([], 0)

    def box(self, x, y, s=2.6 * mm, w=0.6):
        self.stroke(w)
        self.c.rect(x, y, s, s, stroke=1, fill=0)

    def check(self, x, y, label, size=7.2):
        self.box(x, y - 0.55 * mm, 2.6 * mm)
        self.text(label, x + 4.0 * mm, y, size, "Medium")

    def logo(self, cx, top, width):
        """Logo jako wektor w kolorze White: maska 3x (ok. 1080 dpi) zamieniona na prostokąty wierszami."""
        im = Image.open(LOGO).convert("RGBA")
        im = im.crop(im.getchannel("A").getbbox())
        big = im.resize((im.width * 3, im.height * 3), Image.LANCZOS)
        r, g, b, a = big.split()
        lum = Image.merge("RGB", (r, g, b)).convert("L")
        ink = Image.composite(Image.eval(lum, lambda v: 255 - v), Image.new("L", big.size, 0), a)
        px = ink.load()
        bw, bh = big.size
        h = width * bh / bw
        x0, y0 = cx - width / 2, top - h
        sx, sy = width / bw, h / bh
        p = self.c.beginPath()
        for row in range(bh):
            col = 0
            while col < bw:
                if px[col, row] > 110:
                    st = col
                    while col < bw and px[col, row] > 110:
                        col += 1
                    p.rect(x0 + st * sx, y0 + (bh - row - 1) * sy - 0.03, (col - st) * sx, sy + 0.06)
                else:
                    col += 1
        self.fill()
        self.c.drawPath(p, stroke=0, fill=1, fillMode=FILL_NON_ZERO)
        return h

    # ---------- strony ----------
    def bg(self):
        if self.preview:
            self.c.setFillColor(Color(0.03, 0.035, 0.035))
            self.c.rect(0, 0, PW, PH, stroke=0, fill=1)



# ---------- układ: współrzędne w mm od lewego górnego rogu formatu netto (linii cięcia) ----------
L_MM, R_MM = 9.0, 96.0


def X(xmm):
    return BLEED + xmm * mm


def Y(ymm):
    return PH - BLEED - ymm * mm


# ---------- rysunek auta ----------
SZKIELET = os.path.join(D, "rysunek-auto-szkielet.png")
RYS_S, RYS_OX, RYS_OY = 2, 130, 270  # jak w rysunek.py

# Strefy na rysunku (współrzędne oryginału 1536x1024).
STREFY = {
    "maska": (468, 452),
    "drzwi": (700, 560),
    "drzwi_tyl": (995, 560),
    "nadkola": (400, 532),
    "nadkola_tyl": (1190, 530),
    "podloga": (850, 650),
    "bagaznik": (1290, 440),
    "dach": (905, 318),
}


def rysunek(k, cx, top, width, kreska_mm=0.2, znaczniki=(), r_mm=1.75):
    """Auto z boku cienką białą kreską. znaczniki: [(numer, klucz strefy)]. Zwraca wysokość w pt."""
    sk = cv2.imread(SZKIELET, cv2.IMREAD_GRAYSCALE)
    hpx, wpx = sk.shape
    pt_px = width / wpx                       # pt na piksel
    d = max(1, int(round(kreska_mm * mm / pt_px)))
    if d % 2 == 0:
        d += 1
    m = cv2.dilate(sk, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (d, d)))
    pos = []
    for n, key in znaczniki:
        ox, oy = STREFY[key]
        px, py = (ox - RYS_OX) * RYS_S, (oy - RYS_OY) * RYS_S
        cv2.circle(m, (px, py), int((r_mm + 0.8) * mm / pt_px), 0, -1)   # wycięcie pod znacznik
        pos.append((n, px, py))
    height = hpx * pt_px
    x0, y0 = cx - width / 2, top           # y0 = góra rysunku (pt)
    cont, _ = cv2.findContours(m, cv2.RETR_CCOMP, cv2.CHAIN_APPROX_SIMPLE)
    p = k.c.beginPath()
    for cnt in cont:
        pts = cnt.reshape(-1, 2)
        if len(pts) < 3:
            continue
        p.moveTo(x0 + (pts[0][0] + 0.5) * pt_px, y0 - (pts[0][1] + 0.5) * pt_px)
        for qx, qy in pts[1:]:
            p.lineTo(x0 + (qx + 0.5) * pt_px, y0 - (qy + 0.5) * pt_px)
        p.close()
    k.fill()
    k.c.drawPath(p, stroke=0, fill=1, fillMode=FILL_EVEN_ODD)
    for n, px, py in pos:
        zx, zy = x0 + px * pt_px, y0 - py * pt_px
        k.stroke(0.55)
        k.c.circle(zx, zy, r_mm * mm, stroke=1, fill=0)
        k.text(str(n), zx, zy - 1.75, 5.0, "Bold", 0, "c")
    return height


def qr(k, x, y, size):
    """QR ciemny na jasnym: drukujemy biel (strefa ciszy + jasne moduły), ciemne moduły zostają czarnym papierem."""
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    q.add_data(REVIEW)
    q.make(fit=True)
    m = q.get_matrix()
    n = len(m)
    quiet = 2
    total = n + 2 * quiet
    cell = size / total
    c = k.c
    p = c.beginPath()
    for r in range(total):
        cc = 0
        while cc < total:
            mr, mc = r - quiet, cc - quiet
            light = not (0 <= mr < n and 0 <= mc < n and m[mr][mc])
            if light:
                start = cc
                while cc < total:
                    mr2, mc2 = r - quiet, cc - quiet
                    if 0 <= mr2 < n and 0 <= mc2 < n and m[mr2][mc2]:
                        break
                    cc += 1
                # lekkie nachodzenie, żeby nie było szczelin między wierszami
                p.rect(x + start * cell, y + size - (r + 1) * cell - 0.06, (cc - start) * cell, cell + 0.12)
            else:
                cc += 1
    k.fill()
    c.drawPath(p, stroke=0, fill=1, fillMode=FILL_NON_ZERO)
    return n


# ---------- wspólne elementy tyłu ----------
def naglowek_tylu(k):
    k.text("TWOJE AUTO", X(L_MM), Y(13), 9.0, "Black", 0.12)
    k.text("SHIELD & SILENT", X(R_MM), Y(12.8), 5.4, "SemiBold", 0.32, "r")
    y = Y(22)
    k.text("Auto", X(L_MM), y, 6.4, "Regular")
    k.line(X(L_MM + 7), y - 0.6 * mm, X(L_MM + 55), y - 0.6 * mm, 0.4)
    k.text("Data", X(L_MM + 60), y, 6.4, "Regular")
    k.line(X(L_MM + 67), y - 0.6 * mm, X(R_MM), y - 0.6 * mm, 0.4)


def checks(k, items, ymm, cols, colw_mm, size=6.6, row_mm=5.4):
    for i, s in enumerate(items):
        r, cidx = divmod(i, cols)
        k.check(X(L_MM + cidx * colw_mm), Y(ymm + r * row_mm), s, size)


def stopka_qr(k, qs_mm=20.0, bottom_mm=10.0):
    qs = qs_mm * mm
    qx, qy = X(L_MM), Y(148 - bottom_mm)
    qr(k, qx, qy, qs)
    tx = qx + qs + 4.5 * mm
    k.text("OCEŃ NAS W GOOGLE", tx, qy + qs - 2.8 * mm, 7.0, "Bold", 0.1)
    k.text("Zeskanuj kod. To 30 sekund.", tx, qy + qs - 6.6 * mm, 6.2, "Regular")
    k.text("793 189 230", tx, qy + 4.2 * mm, 7.0, "SemiBold", 0.03)
    k.text("shieldnsilent.pl", tx, qy + 0.4 * mm, 6.2, "Regular")


# ---------- wariant A: najskromniejszy ----------
def a_przod(k):
    k.bg()
    cx = PW / 2
    h = k.logo(cx, Y(30), 28 * mm)
    y = Y(30) - h - 10 * mm
    k.text("SHIELD & SILENT", cx, y, 10.5, "Bold", 0.16, "c")
    k.text("STUDIO", cx, y - 5.2 * mm, 5.2, "Medium", 0.7, "c")
    rysunek(k, cx, Y(100), 60 * mm, 0.2)
    k.text("Dziękujemy za zaufanie.", cx, Y(136), 6.8, "Regular", 0.02, "c")


def a_tyl(k):
    k.bg()
    naglowek_tylu(k)
    k.text("ZROBILIŚMY", X(L_MM), Y(33), 5.6, "SemiBold", 0.32)
    checks(k, ("Detailing", "Powłoka ceramiczna", "Folia PPF", "Wygłuszenie"), 39, 2, 44)
    k.text("WYGŁUSZONE STREFY", X(L_MM), Y(56), 5.6, "SemiBold", 0.32)
    rysunek(k, PW / 2, Y(60), 78 * mm, 0.2,
            ((1, "drzwi"), (1, "drzwi_tyl"), (2, "nadkola"), (2, "nadkola_tyl"), (3, "podloga"), (4, "bagaznik")))
    checks(k, ("1  Drzwi", "2  Nadkola", "3  Podłoga", "4  Bagażnik"), 98, 4, 22, 6.4)
    k.text("Myj ręcznie albo bezdotykowo, szamponem pH neutralnym.", X(L_MM), Y(109), 6.2, "Regular")
    stopka_qr(k)


# ---------- wariant B: większy rysunek ----------
def b_przod(k):
    k.bg()
    cx = PW / 2
    h = k.logo(cx, Y(16), 19 * mm)
    y = Y(16) - h - 7.5 * mm
    k.text("SHIELD & SILENT", cx, y, 9.5, "Bold", 0.16, "c")
    k.text("STUDIO", cx, y - 4.6 * mm, 4.8, "Medium", 0.7, "c")
    rysunek(k, cx, Y(68), 91 * mm, 0.22)
    k.line(cx - 8 * mm, Y(122), cx + 8 * mm, Y(122), 0.45)
    k.text("Dziękujemy za zaufanie.", cx, Y(131), 7.2, "Regular", 0.02, "c")


def b_tyl(k):
    k.bg()
    naglowek_tylu(k)
    rysunek(k, PW / 2, Y(29), 91 * mm, 0.2,
            ((1, "maska"), (2, "drzwi"), (2, "drzwi_tyl"), (3, "nadkola"), (3, "nadkola_tyl"),
             (4, "podloga"), (5, "bagaznik"), (6, "dach")))
    checks(k, ("1  Podszybie", "2  Drzwi", "3  Nadkola", "4  Podłoga", "5  Bagażnik", "6  Dach"), 72, 3, 29, 6.4)
    k.text("ZROBILIŚMY TEŻ", X(L_MM), Y(88), 5.6, "SemiBold", 0.32)
    checks(k, ("Detailing", "Powłoka ceramiczna", "Folia PPF"), 94, 3, 29, 6.4)
    k.text("Myj ręcznie albo bezdotykowo, szamponem pH neutralnym.", X(L_MM), Y(105), 6.2, "Regular")
    k.text("Coś stuka po pierwszej trasie? Zadzwoń.", X(L_MM), Y(109.2), 6.2, "Regular")
    stopka_qr(k)


WARIANTY = {"A": (a_przod, a_tyl), "B": (b_przod, b_tyl)}


class BezTekstu(canvas.Canvas):
    """Canvas bez automatycznego bloku BT /F1 Tf (w pliku nie ma żadnego fontu, wszystko w krzywych)."""

    def _make_preamble(self):
        super()._make_preamble()
        self._preamble = self._preamble.split(" BT ")[0]


def zrob(path, wariant, preview):
    c = BezTekstu(path, pagesize=(PW, PH))
    c.setTitle(f"Shield & Silent - karta A6 White, wariant {wariant}")
    for fn in WARIANTY[wariant]:
        k = Karta(c, preview)
        if not preview:
            c.setTrimBox((BLEED, BLEED, PW - BLEED, PH - BLEED))
            c.setBleedBox((0, 0, PW, PH))
        fn(k)
        c.showPage()
    c.save()
    if not preview:
        bez_fontow(path)


def bez_fontow(path):
    """Usuwa z pliku każdy ślad fontu. Krok 1: odwołanie /Font z zasobów stron (spacje tej samej długości).
    Krok 2: przepisanie pliku przez pypdf, który zapisuje tylko obiekty osiągalne ze stron, więc znika też
    osierocony obiekt Helvetica, który reportlab tworzy przy starcie; ProcSet zostaje samo /PDF."""
    import re as _re
    b = open(path, "rb").read()
    b2 = _re.sub(rb"/Font \d+ 0 R", lambda m: b" " * len(m.group(0)), b)
    open(path, "wb").write(b2)
    from pypdf import PdfReader, PdfWriter
    from pypdf.generic import ArrayObject, NameObject
    r = PdfReader(path)
    w = PdfWriter()
    for p in r.pages:
        res = p["/Resources"]
        if "/Font" in res:
            del res["/Font"]
        res[NameObject("/ProcSet")] = ArrayObject([NameObject("/PDF")])
        w.add_page(p)
    w.add_metadata({"/Title": r.metadata.get("/Title", "") if r.metadata else ""})
    w.compress_identical_objects()
    with open(path, "wb") as f:
        w.write(f)


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    for w in WARIANTY:
        zrob(os.path.join(OUT, f"karta-wariant-{w}.pdf"), w, False)
        zrob(os.path.join(OUT, f"podglad-{w}.pdf"), w, True)
    print("OK")
