"""Karta A6 v3: czarny Kreativekarton, złoty toner (Gold, obie strony) + biały toner (White, tylko tył: QR i drobny tekst).

python karta2.py <folder_wyniku>
Wynik: karta-A6-zloto.pdf (do druku), podglad-zloto-przod.pdf, podglad-zloto-tyl.pdf
"""
import os
import re
import sys

import qrcode
from fontTools.pens.basePen import BasePen
from fontTools.ttLib import TTFont
from PIL import Image, ImageFilter
from reportlab.lib.colors import CMYKColorSep, Color
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.pdfgen.canvas import FILL_NON_ZERO

D = os.path.dirname(os.path.abspath(__file__))
OUT = sys.argv[1] if len(sys.argv) > 1 else D
BLEED = 3 * mm
W, H = 105 * mm, 148 * mm
PW, PH = W + 2 * BLEED, H + 2 * BLEED
REVIEW = "https://g.page/r/CYDUKff9IAXnEBM/review"
FONTS = {k: TTFont(os.path.join(D, "fonts", f"Inter-{k}.ttf")) for k in ("Black", "Bold", "SemiBold", "Medium", "Regular")}


class RLPen(BasePen):
    def __init__(self, gs, path, x, y, s):
        super().__init__(gs)
        self.p, self.x, self.y, self.s, self.cur = path, x, y, s, (0, 0)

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


class BezTekstu(canvas.Canvas):
    def _make_preamble(self):
        super()._make_preamble()
        self._preamble = self._preamble.split(" BT ")[0]


def maska(img, prog, skala=3, pogrub=0):
    """Obraz -> lista wierszy z odcinkami tuszu (wektor dla tonera)."""
    big = img.resize((img.width * skala, img.height * skala), Image.LANCZOS)
    if pogrub:
        big = big.filter(ImageFilter.MaxFilter(pogrub))
    px = big.load()
    w, h = big.size
    rows = []
    for r in range(h):
        c, seg = 0, []
        while c < w:
            if px[c, r] > prog:
                s = c
                while c < w and px[c, r] > prog:
                    c += 1
                seg.append((s, c))
            else:
                c += 1
        rows.append(seg)
    return rows, w, h


class Karta:
    def __init__(self, c, preview):
        self.c = c
        if preview:
            self.GOLD = Color(0.80, 0.66, 0.40)
            self.WHITE = Color(0.965, 0.957, 0.937)
        else:
            # zamienniki CMYK tylko do wyświetlenia; drukarnia używa separacji Gold i White
            self.GOLD = CMYKColorSep(0.15, 0.30, 0.70, 0.10, spotName="Gold", density=1)
            self.WHITE = CMYKColorSep(0, 0, 0, 0.35, spotName="White", density=1)
        self.preview = preview

    def text_width(self, s, font, size, track=0):
        f = FONTS[font]
        cmap, hmtx, upm = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm
        return sum(hmtx[cmap[ord(ch)]][0] for ch in s) * size / upm + track * size * max(len(s) - 1, 0)

    def text(self, s, x, y, size, font, col, track=0.0, align="l"):
        f = FONTS[font]
        cmap, hmtx, upm, gs = f.getBestCmap(), f["hmtx"], f["head"].unitsPerEm, f.getGlyphSet()
        sc = size / upm
        w = self.text_width(s, font, size, track)
        x -= w / 2 if align == "c" else (w if align == "r" else 0)
        p = self.c.beginPath()
        for ch in s:
            g = cmap[ord(ch)]
            gs[g].draw(RLPen(gs, p, x, y, sc))
            x += hmtx[g][0] * sc + track * size
        self.c.setFillColor(col)
        self.c.drawPath(p, stroke=0, fill=1, fillMode=FILL_NON_ZERO)
        return w

    def line(self, x1, y1, x2, y2, col, w=0.4):
        self.c.setStrokeColor(col)
        self.c.setLineWidth(w)
        self.c.setLineCap(1)
        self.c.line(x1, y1, x2, y2)

    def obraz(self, rows, bw, bh, x0, top, width, col):
        h = width * bh / bw
        y0 = top - h
        sx, sy = width / bw, h / bh
        p = self.c.beginPath()
        for r, seg in enumerate(rows):
            for s, e in seg:
                p.rect(x0 + s * sx, y0 + (bh - r - 1) * sy - 0.02, (e - s) * sx, sy + 0.04)
        self.c.setFillColor(col)
        self.c.drawPath(p, stroke=0, fill=1, fillMode=FILL_NON_ZERO)
        return h

    def tlo(self):
        if self.preview:
            self.c.setFillColor(Color(0.03, 0.035, 0.035))
            self.c.rect(0, 0, PW, PH, stroke=0, fill=1)

    def ramka(self, col):
        m = BLEED + 5.5 * mm
        self.c.setStrokeColor(col)
        self.c.setLineWidth(0.35)
        self.c.rect(m, m, PW - 2 * m, PH - 2 * m, stroke=1, fill=0)


def logo_maska():
    im = Image.open(os.path.join(D, "logo-zlote.png")).convert("RGBA")
    im = im.crop(im.getchannel("A").getbbox())
    return maska(im.getchannel("A"), 120, 3)


def suv_maska():
    im = Image.open(os.path.join(D, "suv-1.png")).convert("L")
    ink = Image.eval(im, lambda v: 255 - v)
    ink = ink.crop(ink.point(lambda v: 255 if v > 60 else 0).getbbox())
    return maska(ink, 95, 2, pogrub=3)


LOGO = SUV = None


def przod(k):
    k.tlo()
    k.ramka(k.GOLD)
    cx = PW / 2
    rows, bw, bh = LOGO
    lw = 62 * mm
    k.obraz(rows, bw, bh, cx - lw / 2, PH - BLEED - 22 * mm, lw, k.GOLD)
    rows, bw, bh = SUV
    sw = 80 * mm
    k.obraz(rows, bw, bh, cx - sw / 2, BLEED + 50 * mm, sw, k.GOLD)
    k.text("Dziękujemy za zaufanie.", cx, BLEED + 17 * mm, 8.0, "Medium", k.GOLD, 0.02, "c")


def qr(k, x, y, size):
    q = qrcode.QRCode(error_correction=qrcode.constants.ERROR_CORRECT_M, border=0)
    q.add_data(REVIEW)
    q.make(fit=True)
    m = q.get_matrix()
    n = len(m)
    quiet = 2
    tot = n + 2 * quiet
    cell = size / tot
    p = k.c.beginPath()
    dark = lambda r, c: 0 <= r - quiet < n and 0 <= c - quiet < n and m[r - quiet][c - quiet]
    for r in range(tot):
        c = 0
        while c < tot:
            if not dark(r, c):
                s = c
                while c < tot and not dark(r, c):
                    c += 1
                p.rect(x + s * cell, y + size - (r + 1) * cell - 0.06, (c - s) * cell, cell + 0.12)
            else:
                c += 1
    k.c.setFillColor(k.WHITE)
    k.c.drawPath(p, stroke=0, fill=1, fillMode=FILL_NON_ZERO)


def tyl(k):
    k.tlo()
    k.ramka(k.GOLD)
    L = BLEED + 11 * mm
    R = PW - BLEED - 11 * mm
    cx = PW / 2
    y = PH - BLEED - 17 * mm
    k.text("TWOJE AUTO", cx, y, 9.5, "SemiBold", k.GOLD, 0.32, "c")
    y -= 9 * mm
    k.text("Auto", L, y, 6.6, "Regular", k.WHITE)
    k.line(L + 7 * mm, y - 0.7 * mm, L + 50 * mm, y - 0.7 * mm, k.GOLD, 0.35)
    k.text("Data", L + 54 * mm, y, 6.6, "Regular", k.WHITE)
    k.line(L + 61 * mm, y - 0.7 * mm, R, y - 0.7 * mm, k.GOLD, 0.35)

    rows, bw, bh = SUV
    sw = R - L
    y -= 6 * mm
    h = k.obraz(rows, bw, bh, L, y, sw, k.GOLD)
    y -= h + 4.2 * mm
    k.text("Na rysunku zaznaczyliśmy miejsca, w których pracowaliśmy.", cx, y, 6.0, "Regular", k.WHITE, 0, "c")

    y -= 10 * mm
    k.text("WYKONANE PRACE", L, y, 6.6, "SemiBold", k.GOLD, 0.28)
    for i in range(4):
        y -= 6.6 * mm
        k.line(L, y, R, y, k.GOLD, 0.35)

    qs = 20 * mm
    qx, qy = L, BLEED + 11 * mm
    qr(k, qx, qy, qs)
    tx = qx + qs + 5 * mm
    k.text("OCEŃ NAS W GOOGLE", tx, qy + qs - 3.2 * mm, 7.4, "SemiBold", k.GOLD, 0.12)
    k.text("Zeskanuj kod. To 30 sekund.", tx, qy + qs - 7.6 * mm, 6.4, "Regular", k.WHITE)
    k.text("793 189 230", tx, qy + 5.2 * mm, 7.6, "SemiBold", k.GOLD, 0.04)
    k.text("shieldnsilent.pl", tx, qy + 1.2 * mm, 6.6, "Regular", k.WHITE)


def zrob(path, preview, strony=("przod", "tyl")):
    c = BezTekstu(path, pagesize=(PW, PH))
    c.setTitle("Shield & Silent - karta A6 Gold + White")
    for s in strony:
        k = Karta(c, preview)
        if not preview:
            c.setTrimBox((BLEED, BLEED, PW - BLEED, PH - BLEED))
            c.setBleedBox((0, 0, PW, PH))
        (przod if s == "przod" else tyl)(k)
        c.showPage()
    c.save()
    if not preview:
        b = open(path, "rb").read()
        open(path, "wb").write(re.sub(rb"/Font \d+ 0 R", lambda m: b" " * len(m.group(0)), b))


if __name__ == "__main__":
    LOGO = logo_maska()
    SUV = suv_maska()
    zrob(os.path.join(OUT, "karta-A6-zloto.pdf"), False)
    zrob(os.path.join(OUT, "podglad-zloto-przod.pdf"), True, ("przod",))
    zrob(os.path.join(OUT, "podglad-zloto-tyl.pdf"), True, ("tyl",))
    print("OK")
