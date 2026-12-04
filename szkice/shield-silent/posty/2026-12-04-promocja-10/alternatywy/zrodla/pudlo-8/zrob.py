#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło” (pudło-8): z prezentu wychodzi „−10%”, w którym zero jest głośnikiem.
Zero to głośnik widziany z przodu (kosz z czterema śrubkami, zawieszenie, membrana z karbami, kopułka), rysowany cienką
linią wewnątrz pełnego pierścienia o grubości cyfry, więc liczba czyta się jako 10%. Wieko z kokardą podbite w górę.
Na froncie pudełka „na wszystkie wygłuszenia” i mała kremowa etykieta „KOD ŚWIĘTA”; pod ilustracją tylko adres.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-8-9x16.html (1080×1920) i pudlo-8-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, RED3, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#6E0A16", "#F5C542", "#D9A928", "#FFFAF2"
BLADY = "#FBE1DC"   # blady róż membrany (czerwień rozbielona kremem)
BLASK = "#FCE7A8"   # jasne złoto: światło z wnętrza pudełka
H = 650             # wysokość ilustracji (viewBox 1080×H)
GROUND = 638        # linia podłoża

# korpus: przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR, zbieżność ścian WC, grubość ścianki T
X0, X1, FR, BR, WC, T = 312, 768, 420, 358, 36, 9
# liczba: rozmiar kroju i linia bazowa
FS = 184
BL = 338  # liczba unosi się tuż nad otworem
EM = FS / 1000
CAP = 727 * EM                     # wysokość cyfr Inter
ADV_M1, ADV_PC = 1100 * EM, 1005 * EM  # szerokość „−1” i „%” (zmierzone w przeglądarce dla Inter SemiBold)
SB = 52 * EM                       # odstęp boczny zera
RY = CAP / 2 + 6 * EM              # zero: pół wysokości z przestrzałem
RX = RY * 0.88                     # głośnik prawie okrągły, ledwie owalny jak zero
SWX, SWY = 110 * EM, 96 * EM       # grubość pierścienia: boki jak kreska cyfry, góra i dół cieńsze (jak w zerze Inter)
LW1 = 2.2                          # cienka linia rysunku głośnika
# wieko podbite przez liczbę: środek, wymiary, kąt
LCX, LCY, LW, LH, KAT = 556, 132, 440, 58, -5


def el(cx, cy, rx, ry, **atr):
    a = " ".join(f'{n.replace("_", "-")}="{v}"' for n, v in atr.items())
    return f'<ellipse cx="{cx:.1f}" cy="{cy:.1f}" rx="{rx:.1f}" ry="{ry:.1f}" {a}/>'


def luk(cx, cy, rx, ry, a0, a1, **atr):
    """Łuk elipsy od kąta a0 do a1 (stopnie, zgodnie z ruchem wskazówek, 0 = prawo)."""
    p0 = (cx + rx * math.cos(math.radians(a0)), cy + ry * math.sin(math.radians(a0)))
    p1 = (cx + rx * math.cos(math.radians(a1)), cy + ry * math.sin(math.radians(a1)))
    a = " ".join(f'{n.replace("_", "-")}="{v}"' for n, v in atr.items())
    return (f'<path d="M{p0[0]:.1f} {p0[1]:.1f} A {rx:.1f} {ry:.1f} 0 {int(a1 - a0 > 180)} 1 {p1[0]:.1f} {p1[1]:.1f}" '
            f'fill="none" stroke-linecap="round" {a}/>')


def glosnik(cx, cy):
    """Zero-głośnik: kosz (pierścień grubości cyfry, cztery śrubki), w środku cienką linią zawieszenie, membrana, kopułka."""
    ax, ay = RX - SWX, RY - SWY        # wewnętrzna krawędź kosza
    def r(k, **atr):                   # elipsa współśrodkowa, k = część wnętrza kosza
        return el(cx, cy, ax * k, ay * k, **atr)
    def l(k, a0, a1, **atr):
        return luk(cx, cy, ax * k, ay * k, a0, a1, **atr)
    s = [el(cx, cy, RX, RY, fill=RED), r(1, fill=CREAM)]
    # kosz: kremowa linia włosowa przy wewnętrznej krawędzi (kołnierz kosza)
    s.append(el(cx, cy, ax + SWX * 0.28, ay + SWY * 0.28, fill="none", stroke=CREAM, stroke_width=1.5, stroke_opacity=0.9))
    # zawieszenie (rolka gumy): blady pas w cienkich liniach, odblask grzbietu tylko z lewej u góry
    s.append(r(0.88, fill=BLADY, stroke=RED2, stroke_width=LW1))
    s.append(l(0.775, 200, 290, stroke=CREAM, stroke_width=3))
    # membrana: kremowa, jeden delikatny karb
    s.append(r(0.67, fill=CREAM, stroke=RED2, stroke_width=LW1))
    s.append(r(0.50, fill="none", stroke=RED, stroke_width=1.2, stroke_opacity=0.45))
    # kopułka: pełna czerwień, kremowy odblask
    s.append(r(0.30, fill=RED))
    s.append(l(0.19, 205, 275, stroke=CREAM, stroke_width=3))
    for a in (45, 135, 225, 315):
        t = math.radians(a)
        s.append(f'<circle cx="{cx + (RX - SWX * 0.36) * math.cos(t):.1f}" cy="{cy + (RY - SWY * 0.36) * math.sin(t):.1f}" r="3.6" fill="{CREAM}"/>')
    return "\n      ".join(s)


def liczba():
    w = ADV_M1 + 2 * (SB + RX) + ADV_PC
    x = 540 - w / 2
    cx = x + ADV_M1 + SB + RX
    cy = BL - CAP / 2
    tekst = 'font-family="Inter" font-weight="600" font-size="{}" fill="{}"'.format(FS, RED)
    return f'''<g>
      <text x="{x:.1f}" y="{BL}" {tekst}>−1</text>
      {glosnik(cx, cy)}
      <text x="{cx + RX + SB:.1f}" y="{BL}" {tekst}>%</text>
    </g>'''


def gwiazdka(x, y, r, fill=GOLD):
    k = r * 0.18
    return (f'<path d="M{x} {y - r} Q {x + k} {y - k} {x + r} {y} Q {x + k} {y + k} {x} {y + r} '
            f'Q {x - k} {y + k} {x - r} {y} Q {x - k} {y - k} {x} {y - r} Z" fill="{fill}"/>')


def wnetrze():
    bx0, bx1 = X0 + WC, X1 - WC
    ix0, ix1, fx0, fx1, top = bx0 + T, bx1 - T, X0 + T, X1 - T, BR + T
    return f'''<path d="M{X0} {FR} L {bx0} {BR} L {bx1} {BR} L {X1} {FR} Z" fill="{RED2}"/>
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix1} {top} L {fx1} {FR - T} Z" fill="{BLASK}"/>
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix0} {FR - T} Z" fill="{GOLD2}" fill-opacity="0.45"/>
    <path d="M{fx1} {FR - T} L {ix1} {top} L {ix1} {FR - T} Z" fill="{GOLD2}" fill-opacity="0.45"/>'''


def blask():
    """Światło z otwartego pudełka: jasny, rozszerzający się w górę snop za liczbą."""
    return f'''<defs><linearGradient id="snop" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="{BLASK}" stop-opacity="0.85"/><stop offset="1" stop-color="{BLASK}" stop-opacity="0"/></linearGradient></defs>
    <path d="M{X0 + WC + T} {BR + T} L {X1 - WC - T} {BR + T} L 900 150 L 180 150 Z" fill="url(#snop)"/>'''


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


def front():
    """Przód pudełka: dopisek w dwóch wierszach, pod nim etykieta z kodem."""
    ew, eh, ey = 228, 40, GROUND - 72
    return f'''<rect x="{X0}" y="{FR}" width="{X1 - X0}" height="{GROUND - FR}" fill="{RED}"/>
    <text text-anchor="middle" font-family="Inter" font-weight="600" font-size="42" fill="{CREAM}">
      <tspan x="540" y="{FR + 64}">na wszystkie</tspan><tspan x="540" y="{FR + 114}">wygłuszenia</tspan></text>
    <rect x="{540 - ew / 2}" y="{ey}" width="{ew}" height="{eh}" rx="{eh / 2}" fill="{CREAM}"/>
    <text x="540" y="{ey + 28}" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="17" letter-spacing="3">KOD </tspan><tspan font-weight="600" font-size="24" letter-spacing="2.5">ŚWIĘTA</tspan></text>'''


def ilustracja():
    g = [gwiazdka(x, y, r) for x, y, r in ((218, 214, 15), (868, 250, 12), (250, 300, 8), (836, 168, 8))]
    return f'''<svg class="gift" viewBox="0 0 1080 {H}">
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    {blask()}
    {wnetrze()}
    {liczba()}
    {front()}
    {wieko()}
    {"".join(g)}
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


for nazwa, klasa in (("pudlo-8-9x16.html", "s916"), ("pudlo-8-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
