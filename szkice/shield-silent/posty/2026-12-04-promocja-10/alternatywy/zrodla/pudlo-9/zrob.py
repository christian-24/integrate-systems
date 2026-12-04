#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło” (pudło-9): z prezentu wysuwa się kartka-bon.
Kremowa karta ze złotą obwódką (jak kartka z życzeniami) stoi w otwartym pudełku i z niego wychodzi:
u góry cienka złota ikona głośnika, pod nią duże czerwone −10%, „na wszystkie wygłuszenia” i mały KOD ŚWIĘTA.
Pod ilustracją tylko adres (dolny wiersz z bazy przeniesiony na kartę).
Wieko z kokardą odrzucone w prawo, za kartą. Karta jest bohaterem, pudło ją podaje.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-9-9x16.html (1080×1920) i pudlo-9-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#F5C542", "#D9A928", "#FFFAF2"
GOLD3 = "#C4921C"   # złota linia na kremie (ikona, obwódka): ciemniejsze złoto, żeby była widoczna
KARTA = "#FFFDF8"   # karta: o ton jaśniejsza od tła
CIEN = "#EFE3CF"    # cień karty na tle
H = 640       # wysokość ilustracji (viewBox 1080×H)
GROUND = 620  # linia podłoża

# korpus (widok z przodu, lekko z góry): przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR
X0, X1, FR, BR, WC = 340, 740, 440, 366, 26
T = 9
# karta: szerokość, górna krawędź, dolna (schowana w pudle), przechył wokół środka dolnej krawędzi
CW, CTOP, CBOT, CKAT = 340, 48, 520, -3
# wieko: środek obrotu = środek wieka, wymiary, kąt
LCX, LCY, LW, LH, KAT = 846, 300, 340, 56, 26


def wnetrze():
    bx0, bx1 = X0 + WC, X1 - WC
    ix0, ix1 = bx0 + T, bx1 - T
    fx0, fx1 = X0 + T, X1 - T
    top = BR + T
    return f'''<path d="M{X0} {FR} L {bx0} {BR} L {bx1} {BR} L {X1} {FR} Z" fill="{RED2}"/>
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix1} {top} L {fx1} {FR - T} Z" fill="#6E0A16"/>'''


def gwiazdka(x, y, r, fill=GOLD):
    """Czteroramienna iskierka."""
    k = r * 0.28
    return (f'<path d="M{x} {y - r} Q {x + k} {y - k} {x + r} {y} Q {x + k} {y + k} {x} {y + r} '
            f'Q {x - k} {y + k} {x - r} {y} Q {x - k} {y - k} {x} {y - r} Z" fill="{fill}"/>')


def glosnik(cx, cy, s=1.0, kol=GOLD3, sw=3):
    """Głośnik cienką linią: korpus z zaokrąglonymi rogami i stożek o miękko wygiętej krawędzi. Bez fal."""
    return f'''<g transform="translate({cx} {cy}) scale({s})" fill="none" stroke="{kol}" stroke-width="{sw / s:.2f}"
         stroke-linejoin="round" stroke-linecap="round">
      <rect x="-34" y="-15" width="20" height="30" rx="5"/>
      <path d="M-14 -15 L 12 -38 Q 18 -42 18 -35 L 18 35 Q 18 42 12 38 L -14 15"/>
      <path d="M-4 -9 L 9 -20 M-4 9 L 9 20" stroke-width="{sw * 0.55 / s:.2f}" opacity="0.8"/>
    </g>'''


def ornament(cx, cy, pol, kol=GOLD3):
    """Cienkie linie po bokach ikony, zakończone małym rombem."""
    a, b = 56, 56 + pol
    def romb(x):
        return f'<path d="M{x} {cy - 4} L {x + 4} {cy} L {x} {cy + 4} L {x - 4} {cy} Z" stroke="none"/>'
    return f'''<g stroke="{kol}" stroke-width="1.3" stroke-linecap="round" fill="{kol}">
      <line x1="{cx - b}" y1="{cy}" x2="{cx - a}" y2="{cy}"/>{romb(cx - b - 8)}
      <line x1="{cx + a}" y1="{cy}" x2="{cx + b}" y2="{cy}"/>{romb(cx + b + 8)}
    </g>'''


def karta():
    x0, x1 = 540 - CW / 2, 540 + CW / 2
    y0, y1 = CTOP, CBOT
    ic = y0 + 82         # środek ikony
    proc = y0 + 228      # linia bazowa −10%
    na = proc + 44       # „na wszystkie / wygłuszenia” w dwóch wierszach
    na2 = na + 36
    kreska = na2 + 22
    kod = kreska + 30
    return f'''<g transform="rotate({CKAT} 540 {y1})">
      <rect x="{x0}" y="{y0}" width="{CW}" height="{y1 - y0}" rx="10" fill="{KARTA}" filter="url(#cien)"/>
      <rect x="{x0 + 12}" y="{y0 + 12}" width="{CW - 24}" height="{y1 - y0 - 24}" rx="5" fill="none" stroke="{GOLD2}" stroke-width="3"/>
      <rect x="{x0 + 19}" y="{y0 + 19}" width="{CW - 38}" height="{y1 - y0 - 38}" rx="3" fill="none" stroke="{GOLD2}" stroke-width="1" opacity="0.8"/>
      <rect x="{x0}" y="{FR - 34}" width="{CW}" height="{y1 - FR + 34}" fill="url(#wpudle)"/>
      <circle cx="540" cy="{ic}" r="44" fill="none" stroke="{GOLD3}" stroke-width="1.6"/>
      <circle cx="540" cy="{ic}" r="38" fill="none" stroke="{GOLD2}" stroke-width="0.8" opacity="0.8"/>
      {glosnik(546, ic, 0.80, sw=2.6)}
      {ornament(540, ic, 40)}
      <text x="540" y="{proc}" text-anchor="middle" font-family="Inter" font-weight="600" font-size="108" fill="{RED}" letter-spacing="-4">−10%</text>
      <text x="540" y="{na}" text-anchor="middle" font-family="Playfair Display" font-style="italic" font-size="33" fill="{INK}"><tspan x="540" y="{na}">na wszystkie</tspan><tspan x="540" y="{na2}">wygłuszenia</tspan></text>
      <line x1="{540 - 70}" y1="{kreska}" x2="{540 + 70}" y2="{kreska}" stroke="{GOLD2}" stroke-width="1.6"/>
      <text x="540" y="{kod}" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="17" letter-spacing="4">KOD </tspan><tspan font-weight="600" font-size="24" letter-spacing="3">ŚWIĘTA</tspan></text>
    </g>'''


def wieko():
    x0, y0 = LCX - LW / 2, LCY - LH / 2
    return f'''<g transform="rotate({KAT} {LCX} {LCY}) translate({x0} {y0})">
      <rect x="0" y="0" width="{LW}" height="{LH}" rx="6" fill="{RED}"/>
      <rect x="0" y="{LH - 12}" width="{LW}" height="12" fill="{RED2}"/>
      <rect x="{LW / 2 - 28}" y="0" width="56" height="{LH}" fill="{GOLD}"/>
      <g transform="translate({LW / 2 - 540} -110)">
        <path d="M524 110 L 474 172 L 491 168 L 495 186 L 542 122 Z" fill="{GOLD2}"/>
        <path d="M556 110 L 606 172 L 589 168 L 585 186 L 538 122 Z" fill="{GOLD2}"/>
        <path d="M540 104 C 480 30 392 34 400 88 C 406 124 486 124 540 104 Z" fill="{GOLD}"/>
        <path d="M540 104 C 600 30 688 34 680 88 C 674 124 594 124 540 104 Z" fill="{GOLD}"/>
        <path d="M540 104 C 500 72 452 66 432 84 C 470 96 506 104 540 104 Z" fill="{GOLD2}"/>
        <path d="M540 104 C 580 72 628 66 648 84 C 610 96 574 104 540 104 Z" fill="{GOLD2}"/>
        <rect x="518" y="84" width="44" height="40" rx="10" fill="{GOLD}"/>
      </g>
    </g>'''


def iskry():
    return "\n    ".join([gwiazdka(322, 150, 16), gwiazdka(290, 236, 9), gwiazdka(760, 110, 11, GOLD2),
                         gwiazdka(352, 330, 7, GOLD2)])


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 {H}">
    <defs><filter id="cien" x="-20%" y="-20%" width="140%" height="140%"><feDropShadow dx="0" dy="6" stdDeviation="9" flood-color="#8A5A1A" flood-opacity="0.22"/></filter>
      <radialGradient id="blask" cx="0.5" cy="0.62" r="0.5"><stop offset="0" stop-color="{GOLD}" stop-opacity="0.22"/><stop offset="0.55" stop-color="{GOLD}" stop-opacity="0.07"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
      <linearGradient id="wpudle" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#6E0A16" stop-opacity="0"/><stop offset="1" stop-color="#6E0A16" stop-opacity="0.16"/></linearGradient></defs>
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    <ellipse cx="540" cy="250" rx="330" ry="250" fill="url(#blask)"/>
    {wieko()}
    {wnetrze()}
    {karta()}
    <rect x="{X0}" y="{FR}" width="{X1 - X0}" height="{GROUND - FR}" fill="{RED}"/>
    <rect x="{X0}" y="{FR}" width="{X1 - X0}" height="8" fill="{RED2}" opacity="0.55"/>
    <rect x="512" y="{FR}" width="56" height="{GROUND - FR}" fill="{GOLD}"/>
    <rect x="512" y="{FR}" width="56" height="8" fill="{GOLD2}"/>
    {iskry()}
  </svg>'''


def strona(klasa):
    return f'''<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><link rel="stylesheet" href="prezent.css"></head>
<body>
<div class="c {klasa}"><div class="k">
  <div class="logo"><svg viewBox="285 222 510 593"><defs><filter id="d" color-interpolation-filters="sRGB"><feColorMatrix type="matrix" values="0 0 0 0 0.11  0 0 0 0 0.11  0 0 0 0 0.11  1.2 2.3 0.5 0 -0.45"/></filter></defs><image href="{MEDIA}2026-11-18-wizytowka-logo.jpg" x="0" y="0" width="1080" height="1080" filter="url(#d)"/></svg><div><div class="n">SHIELD &amp; SILENT</div><div class="s">STUDIO</div></div></div>
  <div class="eyebrow">Ciche i spokojne święta? Wygłusz auto.</div>
  <div class="hook">Chcesz mieć<br><em>święty spokój</em><br>na święta?</div>
  {ilustracja()}
  <div class="url">shieldnsilent.pl/promocja</div>
</div></div>
</body></html>
'''


for nazwa, klasa in (("pudlo-9-9x16.html", "s916"), ("pudlo-9-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
