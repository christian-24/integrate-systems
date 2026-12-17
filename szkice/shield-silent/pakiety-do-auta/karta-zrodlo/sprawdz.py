"""Kontrola PDF do druku i render podglądów PNG.
Uruchom: /home/agent/narzedzia/pdf/bin/python -I sprawdz.py <folder z PDF> [A B]
- PDF do druku: /Separation /White, brak /Font, brak rg/k/g (i RG/K/G) w treści stron, brak obrazów, MediaBox i TrimBox.
- Podglądy: karta-podglad-<W>-przod.png / -tyl.png (ok. 1000 px), dekodowanie QR z podglądu tyłu (OpenCV).
"""
import os
import re
import sys

import cv2
import numpy as np
import pypdfium2 as pdfium

DIR = sys.argv[1]
WAR = sys.argv[2:] or ["A", "B"]
REVIEW = "https://g.page/r/CYDUKff9IAXnEBM/review"
MM = 72 / 25.4


def tresci_stron(path):
    from pypdf import PdfReader
    for p in PdfReader(path).pages:
        yield p, p.get_contents().get_data()


def kontrola(path):
    b = open(path, "rb").read()
    wynik = {}
    wynik["Separation White"] = bool(re.search(rb"/Separation\s*/White", b))
    wynik["brak /Font w pliku"] = b"/Font" not in b
    wynik["brak obrazów w pliku"] = b"/Image" not in b and b"/XObject" not in b
    ops = set()
    sep_other = re.findall(rb"/Separation\s*/(\w+)", b)
    wynik["tylko kolor White"] = set(sep_other) == {b"White"}
    from pypdf import PdfReader
    zasoby = [str(p.get("/Resources", {}).get_object().keys()) for p in PdfReader(path).pages]
    wynik["zasoby stron"] = zasoby
    wynik["brak /Font w zasobach"] = all("/Font" not in z for z in zasoby)
    wynik["brak /XObject w zasobach"] = all("/XObject" not in z for z in zasoby)
    for _, s in tresci_stron(path):
        if True:
            for op in (b"rg", b"RG", b"k", b"K", b"g", b"G"):
                if re.search(rb"(?<![A-Za-z/])" + op + rb"(?![A-Za-z])", s):
                    ops.add(op.decode())
    wynik["brak rg/k/g w treści"] = not ops
    mb = re.findall(rb"/MediaBox\s*\[\s*([\d.\s]+)\]", b)
    tb = re.findall(rb"/TrimBox\s*\[\s*([\d.\s]+)\]", b)
    wynik["stron"] = len(mb)
    wynik["MediaBox mm"] = sorted({tuple(round(float(v) / MM, 1) for v in x.split()) for x in mb})
    wynik["TrimBox mm"] = sorted({tuple(round(float(v) / MM, 1) for v in x.split()) for x in tb})
    wynik["overprint"] = bool(re.search(rb"/OP\s+true|/op\s+true", b))
    if ops:
        wynik["znalezione operatory"] = sorted(ops)
    return wynik


def render(pdf, out_prefix, szer=1000):
    doc = pdfium.PdfDocument(pdf)
    pliki = []
    for i, nazwa in enumerate(("przod", "tyl")):
        page = doc[i]
        scale = szer / page.get_width()
        img = page.render(scale=scale).to_pil()
        f = f"{out_prefix}-{nazwa}.png"
        img.save(f)
        pliki.append(f)
    return pliki


def qr_dekoduj(png, odwroc=False):
    im = cv2.imread(png)
    if odwroc:
        # render pliku do druku: biały papier, biel jako szary; odwrócenie daje ciemne moduły na jasnym
        im = 255 - cv2.cvtColor(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        im = cv2.threshold(im, 60, 255, cv2.THRESH_BINARY)[1]
    det = cv2.QRCodeDetector()
    for sc in (1.0, 1.5, 2.0):
        im2 = cv2.resize(im, None, fx=sc, fy=sc, interpolation=cv2.INTER_NEAREST)
        val, _, _ = det.detectAndDecode(im2)
        if val:
            return val
    return ""


if __name__ == "__main__":
    for w in WAR:
        pdf = os.path.join(DIR, f"karta-wariant-{w}.pdf")
        print(f"== {w}: {pdf}")
        for kk, v in kontrola(pdf).items():
            print(f"   {kk}: {v}")
        pl = render(os.path.join(DIR, f"podglad-{w}.pdf"), os.path.join(DIR, f"karta-podglad-{w}"))
        val = qr_dekoduj(pl[1])
        print(f"   QR z podglądu: {val!r} -> {'OK' if val == REVIEW else 'BŁĄD'}")
        # QR także z renderu pliku do druku (biel jako jasny kolor)
        pr = render(pdf, f"/tmp/druk-{w}")
        val2 = qr_dekoduj(pr[1], odwroc=True)
        print(f"   QR z PDF do druku: {val2!r} -> {'OK' if val2 == REVIEW else 'BŁĄD'}")
