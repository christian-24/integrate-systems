#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło” (pudło-11, „Głośnik w tle”).
Za otwartym pudłem duży, bardzo cienki złoty kontur głośnika widzianego z przodu (kołnierz kosza ze śrubkami,
zawieszenie, membrana, kopułka) jak aureola, częściowo zasłonięty pudłem. Z otworu w środek aureoli wznosi się
czerwone „−10%”, pod nim „na wszystkie wygłuszenia”. Wieko z kokardą odłożone obok pudła, na froncie mała etykieta
KOD ŚWIĘTA.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-11-9x16.html (1080×1920) i pudlo-11-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, RED3, GOLD, GOLD2, GOLD3, CREAM = ("#2A1A1A", "#D7192B", "#A80F1E", "#7E0A16",
                                                  "#F5C542", "#D9A928", "#B8861A", "#FFFAF2")
H = 640       # wysokość ilustracji (viewBox 1080×H)
GROUND = 620  # linia podłoża

# korpus (widok z przodu, lekko z góry): przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR
X0, X1, FR, BR, WC = 365, 715, 470, 412, 28
T = 9
# głośnik-aureola: środek, promień kołnierza
SX, SY, R = 540, 280, 264
LINIA = GOLD2
# wieko odłożone: środek, wymiary, kąt
LCX, LCY, LW, LH, KAT = 832, 592, 220, 40, 14
# „−10%”: linia bazowa, rozmiar
PY, PS = 332, 150


def wnetrze():
    bx0, bx1 = X0 + WC, X1 - WC
    ix0, ix1 = bx0 + T, bx1 - T
    fx0, fx1 = X0 + T, X1 - T
    top = BR + T
    return f'''<path d="M{X0} {FR} L {bx0} {BR} L {bx1} {BR} L {X1} {FR} Z" fill="{RED2}"/>
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix1} {top} L {fx1} {FR - T} Z" fill="{RED3}"/>'''


def glosnik():
    """Głośnik z przodu, cienka złota linia: kołnierz kosza (2 okręgi) ze śrubkami, zawieszenie (2 okręgi + cień),
    membrana (2 delikatne okręgi), kopułka z blikiem. Pod spodem bardzo jasne złote wypełnienie."""
    sruby = ""
    rs = R - 9
    for i in range(8):
        a = math.radians(22.5 + i * 45)
        x, y = SX + rs * math.cos(a), SY + rs * math.sin(a)
        sruby += (f'<circle cx="{x:.1f}" cy="{y:.1f}" r="4.2"/>'
                  f'<path d="M{x - 2.4:.1f} {y + 2.4:.1f} L {x + 2.4:.1f} {y - 2.4:.1f}" stroke-width="1.3"/>')
    return f'''<defs><radialGradient id="tlo" cx="0.5" cy="0.5" r="0.5">
        <stop offset="0" stop-color="{GOLD}" stop-opacity="0.16"/>
        <stop offset="0.7" stop-color="{GOLD}" stop-opacity="0.07"/>
        <stop offset="1" stop-color="{GOLD}" stop-opacity="0.02"/></radialGradient></defs>
    <circle cx="{SX}" cy="{SY}" r="{R}" fill="url(#tlo)"/>
    <path d="M{SX - R + 30} {SY} a {R - 30} {R - 30} 0 1 0 {2 * (R - 30)} 0 a {R - 30} {R - 30} 0 1 0 {-2 * (R - 30)} 0 Z
             M{SX - R + 58} {SY} a {R - 58} {R - 58} 0 1 1 {2 * (R - 58)} 0 a {R - 58} {R - 58} 0 1 1 {-2 * (R - 58)} 0 Z"
          fill="{GOLD}" fill-opacity="0.16" fill-rule="evenodd"/>
    <g fill="none" stroke="{LINIA}" stroke-width="1.8" stroke-linecap="round">
      <circle cx="{SX}" cy="{SY}" r="{R}"/>
      <circle cx="{SX}" cy="{SY}" r="{R - 18}"/>
      {sruby}
      <circle cx="{SX}" cy="{SY}" r="{R - 30}"/>
      <path d="M{SX - (R - 42) * 0.77:.1f} {SY - (R - 42) * 0.64:.1f} A {R - 42} {R - 42} 0 0 1 {SX + (R - 42) * 0.77:.1f} {SY - (R - 42) * 0.64:.1f}" stroke="{CREAM}" stroke-width="4" opacity="0.9"/>
      <circle cx="{SX}" cy="{SY}" r="{R - 58}"/>
      <circle cx="{SX}" cy="{SY}" r="{R - 120}" stroke-width="1.1" opacity="0.45"/>
      <circle cx="{SX}" cy="{SY}" r="76" fill="{GOLD}" fill-opacity="0.14"/>
      <path d="M{SX - 52} {SY - 38} A 64 64 0 0 1 {SX - 8} {SY - 63}" stroke-width="1.4" opacity="0.8"/>
    </g>'''


def poswiata():
    """Delikatna złota poświata z otworu."""
    bx0, bx1 = X0 + WC + 10, X1 - WC - 10
    return f'''<defs><radialGradient id="zar" cx="0.5" cy="0.5" r="0.5">
        <stop offset="0" stop-color="{GOLD}" stop-opacity="0.5"/>
        <stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
      <linearGradient id="swiatlo" x1="0" y1="1" x2="0" y2="0">
        <stop offset="0" stop-color="{GOLD}" stop-opacity="0.45"/>
        <stop offset="0.5" stop-color="{GOLD}" stop-opacity="0.1"/>
        <stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></linearGradient>
      <filter id="mi" x="-20%" y="-20%" width="140%" height="140%"><feGaussianBlur stdDeviation="10"/></filter></defs>
    <ellipse cx="540" cy="{BR + 10}" rx="190" ry="120" fill="url(#zar)"/>
    <ellipse cx="540" cy="{(BR + FR) / 2 + 2}" rx="{(X1 - X0) / 2 - WC - 6}" ry="16" fill="{GOLD}" opacity="0.6" filter="url(#mi)"/>'''


def gwiazdka(x, y, r, fill=GOLD):
    k = r * 0.18
    return (f'<path d="M{x} {y - r} Q {x + k} {y - k} {x + r} {y} Q {x + k} {y + k} {x} {y + r} '
            f'Q {x - k} {y + k} {x - r} {y} Q {x - k} {y - k} {x} {y - r} Z" fill="{fill}"/>')


def rabat():
    """„−10%”: czerwone lico z kremową obwódką (odcina linie głośnika), cień w ciemnej czerwieni."""
    txt = "−10%"
    atr = f'x="{SX}" y="{PY}" text-anchor="middle" font-family="Inter" font-weight="600" font-size="{PS}" letter-spacing="-8"'
    return f'''<text {atr} fill="none" stroke="{CREAM}" stroke-width="18" stroke-linejoin="round">{txt}</text>
    <text {atr} fill="{RED2}" transform="translate(3 5)">{txt}</text>
    <text {atr} fill="{RED}">{txt}</text>
    <text x="{SX}" y="{PY + 46}" text-anchor="middle" font-family="Inter" font-weight="500" font-size="27" letter-spacing="0.4" fill="{INK}" stroke="{CREAM}" stroke-width="10" stroke-linejoin="round" paint-order="stroke">na wszystkie wygłuszenia</text>'''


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
      <rect x="-100" y="-28" width="200" height="56" rx="8" fill="{CREAM}"/>
      <text x="0" y="9" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="15" letter-spacing="3">KOD </tspan><tspan font-weight="600" font-size="24" letter-spacing="2.5">ŚWIĘTA</tspan></text>
    </g>'''


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 {H}">
    <defs><clipPath id="nadPrzodem"><rect x="0" y="0" width="1080" height="{FR - T}"/></clipPath></defs>
    {glosnik()}
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    {wnetrze()}
    <g clip-path="url(#nadPrzodem)">{poswiata()}</g>
    {gwiazdka(842, 118, 12)}{gwiazdka(236, 210, 8)}{gwiazdka(870, 330, 7)}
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


for nazwa, klasa in (("pudlo-11-9x16.html", "s916"), ("pudlo-11-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
