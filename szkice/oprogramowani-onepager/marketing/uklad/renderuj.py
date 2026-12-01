#!/usr/bin/env python3
"""Skład i render grafik posta Oprogramowani: zrodla/*.html → PNG w folderze posta.

Użycie (z folderu karty, obok KARTA.md):
  python3 marketing/uklad/renderuj.py posty/<dzień>-<nazwa> [nazwa ...]

1. Skład: każdy plik zrodla/<nazwa>.tresc.html (sama treść płótna: .gora, .srodek, .dol) daje
   zrodla/<nazwa>.html (post 1080×1350) i zrodla/<nazwa>-story.html (story 1080×1920). Pierwszy wiersz
   fragmentu może mieć klasy płótna: <!-- plotno: jasne2 --> (jasne2, ciemne, bez-plam).
2. Render: zrodla/grafika.html → grafika.png, grafika-story.html → grafika-story.png, tak samo wariant-N;
   plik z „-story” w nazwie dostaje 1080×1920. Podane nazwy zawężają skład i render do tych grafik.
Render robi dashboard/html-do-pdf.py panelu (Playwright, Chromium, bez sieci), skala 1, jeden ekran.
Python z Playwright: zmienna PANEL_RENDER_PYTHON albo /home/agent/narzedzia/pw/bin/python.
Opis układu i wzory: marketing/wyglad-grafik.md.
"""
import glob
import os
import re
import subprocess
import sys

TU = os.path.dirname(os.path.abspath(__file__))
PANEL = os.path.abspath(os.path.join(TU, "..", "..", "..", ".."))   # szkice/<projekt>/marketing/uklad → panel
RENDER = os.path.join(PANEL, "dashboard", "html-do-pdf.py")
PY = os.environ.get("PANEL_RENDER_PYTHON") or "/home/agent/narzedzia/pw/bin/python"
KLASY = re.compile(r"^\s*<!--\s*plotno:\s*([a-z0-9 -]*)-->")

STRONA = """<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><link rel="stylesheet" href="{css}"></head>
<body>
<div class="plotno {rodzaj} {klasy}">
{tresc}
</div>
</body></html>
"""


def zapisz(sciezka, tekst):
    tmp = sciezka + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(tekst)
    os.chmod(tmp, 0o660)
    os.replace(tmp, sciezka)


def sklad(zrodla, nazwy):
    css = os.path.relpath(os.path.join(TU, "marka.css"), zrodla)
    for frag in sorted(glob.glob(os.path.join(zrodla, "*.tresc.html"))):
        nazwa = os.path.basename(frag)[:-len(".tresc.html")]
        if nazwy and nazwa not in nazwy:
            continue
        tresc = open(frag, encoding="utf-8").read()
        m = KLASY.match(tresc)
        klasy = m.group(1).strip() if m else ""
        for rodzaj, plik in (("post", nazwa), ("story", nazwa + "-story")):
            zapisz(os.path.join(zrodla, plik + ".html"),
                   STRONA.format(css=css, rodzaj=rodzaj, klasy=klasy, tresc=tresc.strip()))


def main(argv):
    if not argv:
        print(__doc__.strip())
        return 2
    post = os.path.abspath(argv[0])
    nazwy = set(argv[1:])
    zrodla = os.path.join(post, "zrodla")
    sklad(zrodla, nazwy)
    kod = 0
    for html in sorted(glob.glob(os.path.join(zrodla, "*.html"))):
        nazwa = os.path.basename(html)[:-len(".html")]
        if nazwa.endswith(".tresc") or not (nazwa.startswith("grafika") or nazwa.startswith("wariant")):
            continue
        if nazwy and nazwa not in nazwy and nazwa[:-len("-story")] not in nazwy:
            continue
        rozmiar = "1080x1920px" if nazwa.endswith("-story") else "1080x1350px"
        wynik = os.path.join(post, nazwa + ".png")
        tmp = os.path.join(post, "." + nazwa + ".tmp.png")      # zapis atomowy: render obok, potem zamiana
        r = subprocess.run([PY, RENDER, html, tmp, "--strona", rozmiar, "--skala", "1", "--ekran"],
                           cwd=post, capture_output=True, text=True)
        kod = kod or r.returncode
        if r.returncode == 0 and os.path.isfile(tmp):
            os.chmod(tmp, 0o660)
            os.replace(tmp, wynik)
            print(wynik)
        else:
            print((r.stdout + r.stderr).strip())
    return kod


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
