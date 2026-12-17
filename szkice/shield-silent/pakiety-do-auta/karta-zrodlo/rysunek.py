"""Przygotowanie rysunku do karty: rysunek techniczny auta z boku (marketing/wzory/animacje/auto-z-boku.png)
-> szkielet kreski 1 px (rysunek-auto-szkielet.png, biel = kreska). Grubość kreski i zamianę na wektor robi karta.py.

Kreski wyciągnięte filtrem black-hat (cienkie ciemne linie, bez cieniowania), zszkieletowane; koła narysowane
od nowa jako okręgi (opona, felga, piasta), bo cieniowanie felg w oryginale daje szum.
Uruchom: /home/agent/narzedzia/pdf/bin/python -I rysunek.py <ścieżka do auto-z-boku.png>
"""
import os
import sys

import cv2
import numpy as np
from skimage.morphology import remove_small_objects, skeletonize

D = os.path.dirname(os.path.abspath(__file__))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(D, "rysunek-auto-z-boku.png")
S = 2                                  # skala względem oryginału 1536x1024
OX, OY, X1, Y1 = 130, 270, 1400, 790   # wycinek z autem (współrzędne oryginału)
KOLA = ((400, 668, 112), (1190, 665, 111))  # środek x, y, promień opony

im = cv2.imread(SRC, cv2.IMREAD_GRAYSCALE)
im = cv2.resize(im, None, fx=S, fy=S, interpolation=cv2.INTER_CUBIC)[OY * S:Y1 * S, OX * S:X1 * S]
bh = cv2.morphologyEx(im, cv2.MORPH_BLACKHAT, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (9 * S, 9 * S)))
m = bh > 40
for cx, cy, r in KOLA:
    cv2.circle(m.view(np.uint8), ((cx - OX) * S, (cy - OY) * S), (r + 6) * S, 0, -1)
m = remove_small_objects(m, max_size=40 * S * S)
sk = skeletonize(m)
sk = remove_small_objects(sk, max_size=18 * S, connectivity=2)
out = sk.astype(np.uint8) * 255
# linia ziemi z oryginału (słaba, podwójna) usunięta, rysujemy własną
gy = (KOLA[0][1] + KOLA[0][2] - OY) * S
out[gy - 14 * S:, :] = 0
for cx, cy, r in KOLA:
    c = ((cx - OX) * S, (cy - OY) * S)
    for f in (1.0, 0.74, 0.15):
        cv2.circle(out, c, int(r * f * S), 255, 1)
cv2.line(out, (0, gy), (out.shape[1] - 1, gy), 255, 1)
cv2.imwrite(os.path.join(D, "rysunek-auto-szkielet.png"), out)
print("OK", out.shape)
