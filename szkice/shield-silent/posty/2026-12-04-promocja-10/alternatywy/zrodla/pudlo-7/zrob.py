#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło” (pudło-7): z otwartego pudełka wyskakuje „−10%”.
Duże czerwone „−10%” z ciemniejszą głębią (lekkie 3D) unosi się w złotej poświacie nad otworem, pod nim „na wszystkie
wygłuszenia”, nad nim mała ikona głośnika cienką złotą linią (kosz + membrana). Wieko z kokardą odskoczyło w prawo,
na froncie pudła złota wstążka i mała etykieta KOD ŚWIĘTA.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-7-9x16.html (1080×1920) i pudlo-7-4x5.html (1080×1350) obok skryptu."""
import os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, RED3, GOLD, GOLD2, GOLD3, CREAM = ("#2A1A1A", "#D7192B", "#A80F1E", "#7E0A16",
                                                  "#F5C542", "#D9A928", "#B8861A", "#FFFAF2")
H = 640       # wysokość ilustracji (viewBox 1080×H)
GROUND = 620  # linia podłoża

# korpus (widok z przodu, lekko z góry): przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR
X0, X1, FR, BR, WC = 385, 695, 455, 395, 26
T = 9
# wieko: prostokąt przed obrotem, środek obrotu = środek wieka, kąt
LCX, LCY, LW, LH, KAT = 214, 188, 220, 40, -24
# „−10%”: linia bazowa, rozmiar, głębia
PY, PS, DEPTH = 304, 188, 8


def wnetrze():
    bx0, bx1 = X0 + WC, X1 - WC
    ix0, ix1 = bx0 + T, bx1 - T
    fx0, fx1 = X0 + T, X1 - T
    top = BR + T
    return f'''<path d="M{X0} {FR} L {bx0} {BR} L {bx1} {BR} L {X1} {FR} Z" fill="{RED2}"/>
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix1} {top} L {fx1} {FR - T} Z" fill="{RED3}"/>'''


def poswiata():
    """Złota poświata z otworu: trapez rozszerzający się w górę, gaśnie ku górze."""
    bx0, bx1 = X0 + WC + 10, X1 - WC - 10
    return f'''<defs><linearGradient id="swiatlo" x1="0" y1="1" x2="0" y2="0">
        <stop offset="0" stop-color="{GOLD}" stop-opacity="0.55"/>
        <stop offset="0.55" stop-color="{GOLD}" stop-opacity="0.16"/>
        <stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient></defs>
    <filter id="mi" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="10"/></filter>
    <path d="M{bx0} {BR + T} L 300 60 L 780 60 L {bx1} {BR + T} Z" fill="url(#swiatlo)" filter="url(#mi)"/>
    <ellipse cx="540" cy="{(BR + FR) / 2 + 2}" rx="{(X1 - X0) / 2 - WC - 6}" ry="16" fill="{GOLD}" opacity="0.6" filter="url(#mi)"/>'''


def gwiazdka(x, y, r, fill=GOLD):
    k = r * 0.18
    return (f'<path d="M{x} {y - r} Q {x + k} {y - k} {x + r} {y} Q {x + k} {y + k} {x} {y + r} '
            f'Q {x - k} {y + k} {x - r} {y} Q {x - k} {y - k} {x} {y - r} Z" fill="{fill}"/>')


def rabat():
    """„−10%”: warstwy głębi (ciemna czerwień) przesunięte w prawo w dół, na wierzchu czerwone lico."""
    txt = "−10%"
    atr = f'x="540" y="{PY}" text-anchor="middle" font-family="Inter" font-weight="600" font-size="{PS}" letter-spacing="-9"'
    glebia = "".join(f'<text {atr} fill="{RED3 if i > DEPTH * 0.6 else RED2}" transform="translate({i * 0.55:.2f} {i})">{txt}</text>'
                     for i in range(DEPTH, 0, -1))
    return f'''{glebia}
    <text {atr} fill="{RED}">{txt}</text>
    <text x="540" y="{PY + 60}" text-anchor="middle" font-family="Inter" font-weight="500" font-size="32" letter-spacing="0.5" fill="{INK}">na wszystkie wygłuszenia</text>'''


def glosnik(cx, cy, s=1.0, kolor=GOLD3, sw=2.6):
    """Głośnik w 3/4, cienka linia: magnes (walec), kosz (linie do kołnierza), kołnierz, zawieszenie, membrana, nakładka."""
    return f'''<g transform="translate({cx} {cy}) scale({s}) translate(-50 -48)" fill="none" stroke="{kolor}" stroke-width="{sw / s:.2f}" stroke-linecap="round" stroke-linejoin="round">
      <path d="M24 34 L 13 34 A 6 14 0 0 0 13 62 L 24 62"/>
      <ellipse cx="24" cy="48" rx="6" ry="14" fill="{CREAM}"/>
      <path d="M25 35 L 64 5 M25 61 L 64 91"/>
      <ellipse cx="66" cy="48" rx="26" ry="44" fill="{CREAM}"/>
      <ellipse cx="67" cy="48" rx="20" ry="35"/>
      <path d="M58 26 Q 48 48 58 70"/>
      <ellipse cx="63" cy="48" rx="6" ry="10"/>
    </g>'''


def wieko():
    x0, y0 = LCX - LW / 2, LCY - LH / 2
    return f'''<g transform="rotate({KAT} {LCX} {LCY}) translate({x0} {y0})">
      <rect x="0" y="0" width="{LW}" height="{LH}" rx="6" fill="{RED}"/>
      <rect x="0" y="{LH - 11}" width="{LW}" height="11" fill="{RED2}"/>
      <rect x="{LW / 2 - 24}" y="0" width="48" height="{LH}" fill="{GOLD}"/>
      <g transform="translate({LW / 2} 0) scale(0.8) translate(-540 -110)">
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
    """Przód pudła ze złotą wstążką i małą etykietą KOD ŚWIĘTA."""
    cy = (FR + GROUND) / 2 + 6
    return f'''<rect x="{X0}" y="{FR}" width="{X1 - X0}" height="{GROUND - FR}" fill="{RED}"/>
    <rect x="{X0}" y="{FR}" width="{X1 - X0}" height="10" fill="{RED2}" opacity="0.5"/>
    <rect x="516" y="{FR}" width="48" height="{GROUND - FR}" fill="{GOLD}"/>
    <rect x="516" y="{FR}" width="8" height="{GROUND - FR}" fill="{GOLD2}"/>
    <g transform="translate(540 {cy}) rotate(-3)">
      <rect x="-112" y="-32" width="224" height="64" rx="8" fill="{CREAM}"/>
      <text x="0" y="11" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="17" letter-spacing="3">KOD </tspan><tspan font-weight="600" font-size="28" letter-spacing="2.5">ŚWIĘTA</tspan></text>
    </g>'''


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 {H}">
    <defs><clipPath id="nadPrzodem"><rect x="0" y="0" width="1080" height="{FR - T}"/></clipPath></defs>
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    {wnetrze()}
    <g clip-path="url(#nadPrzodem)">{poswiata()}</g>
    {glosnik(540, 66, 1.05)}
    {gwiazdka(808, 150, 13)}{gwiazdka(380, 64, 8)}{gwiazdka(842, 300, 8)}{gwiazdka(720, 56, 7)}{gwiazdka(300, 330, 7)}
    {rabat()}
    {front()}
    {wieko()}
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


for nazwa, klasa in (("pudlo-7-9x16.html", "s916"), ("pudlo-7-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
