#!/usr/bin/env python3
"""Skład wariantu grafiki posta w układzie marki Shield & Silent (marketing/wyglad-grafik.md): pasek z logo u góry,
obraz, tekst na papierze; story z jasną kartą. Bez Pillow i numpy: HTML + dashboard/html-do-pdf.py (Playwright).

Użycie (z dowolnego miejsca):
  python3 marketing/uklad/sklad.py <folder posta> <n> <obraz> --rodzaj zdjecie|rysunek \
      --nadtytul "ZIMOWA PORADA" --t1 "Gdzie zostaje" --t2 "sól po zimie?" --zdanie "Sprawdź progi i nadkola." \
      [--y 40] [--y-story 50] [--render "<python z Playwright> <ścieżka>/dashboard/html-do-pdf.py"]

Tworzy <folder posta>/zrodla/wariant-<n>.html i wariant-<n>-story.html (obraz kopiuje do zrodla/), a z --render
także wariant-<n>.png (1080×1350) i wariant-<n>-story.png (1080×1920) w folderze posta.
--y / --y-story: położenie kadru zdjęcia w pionie w % (0 góra, 100 dół; domyślnie 50).
"""
import argparse
import html
import os
import shlex
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
CARDS = os.path.dirname(os.path.dirname(HERE))
LOGO = os.path.join(CARDS, "media", "2026-11-18-wizytowka-logo.jpg")

LOGO_SVG = ('<svg viewBox="285 222 510 593" width="47" height="54"><defs><filter id="g" '
            'color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 0.11  0 0 0 0 0.11  '
            '0 0 0 0 0.11  1.2 2.3 0.5 0 -0.45"/></filter></defs><image href="%s" x="0" y="0" width="1080" '
            'height="1080" filter="url(#g)"/></svg>')
BRAND = '<div><div class="n">SHIELD &amp; SILENT</div><div class="s">STUDIO</div></div>'


def page(css, body):
    return ('<!doctype html>\n<html lang="pl"><head><meta charset="utf-8"><link rel="stylesheet" href="%s"></head>\n'
            '<body>\n%s\n</body></html>\n' % (css, body))


def copy_block(a):
    return ('<div class="eyebrow">%s</div>\n    <div class="t1">%s</div>\n    <div class="t2">%s</div>\n'
            '    <div class="helper">%s</div>' % tuple(html.escape(x) for x in (a.nadtytul, a.t1, a.t2, a.zdanie)))


def main(argv):
    p = argparse.ArgumentParser(description="Skład wariantu grafiki posta w układzie marki")
    p.add_argument("folder")
    p.add_argument("n", type=int)
    p.add_argument("obraz")
    p.add_argument("--rodzaj", choices=("zdjecie", "rysunek"), required=True)
    p.add_argument("--nadtytul", required=True)
    p.add_argument("--t1", required=True)
    p.add_argument("--t2", default="")
    p.add_argument("--zdanie", default="")
    p.add_argument("--y", type=float, default=50)
    p.add_argument("--y-story", type=float, default=50)
    p.add_argument("--render", default="")
    a = p.parse_args(argv)
    folder = os.path.abspath(a.folder)
    src = os.path.join(folder, "zrodla")
    os.makedirs(src, exist_ok=True)
    name = "wariant-%d-obraz%s" % (a.n, os.path.splitext(a.obraz)[1].lower() or ".png")
    if os.path.abspath(a.obraz) != os.path.join(src, name):
        shutil.copyfile(a.obraz, os.path.join(src, name))
    css = os.path.relpath(os.path.join(HERE, "marka.css"), src)
    logo = LOGO_SVG % html.escape(os.path.relpath(LOGO, src))
    cls = "photo rysunek" if a.rodzaj == "rysunek" else "photo"
    post = ('<div class="c post">\n  <div class="bar logo">%s%s</div>\n'
            '  <div class="%s" style="background-image:url(\'%s\'); background-position: 50%% %s%%;"></div>\n'
            '  <div class="copy">\n    %s\n  </div>\n</div>' % (logo, BRAND, cls, name, a.y, copy_block(a)))
    story = ('<div class="c story">\n  <div class="%s" style="background-image:url(\'%s\'); background-position: 50%% %s%%;">'
             '</div>\n  <div class="card">\n    <div class="logo">%s%s</div>\n    %s\n  </div>\n</div>'
             % (cls, name, a.y_story, logo, BRAND, copy_block(a)))
    out = []
    for suffix, body in (("", post), ("-story", story)):
        path = os.path.join(src, "wariant-%d%s.html" % (a.n, suffix))
        with open(path, "w", encoding="utf-8") as f:
            f.write(page(css, body))
        out.append(path)
        if a.render:
            png = os.path.join(folder, "wariant-%d%s.png" % (a.n, suffix))
            cmd = shlex.split(a.render) + [path, png, "--szerokosc", "1080", "--skala", "1"]
            r = subprocess.run(cmd, capture_output=True, text=True, cwd=folder)   # wynik w folderze bieżącym
            if r.returncode:
                sys.stderr.write(r.stdout + r.stderr)
                return r.returncode
            out.append(png)
    print("\n".join(out))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
