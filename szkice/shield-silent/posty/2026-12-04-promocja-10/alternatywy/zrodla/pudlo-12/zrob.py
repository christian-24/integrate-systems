#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło” (pudło-12, „Bombka-głośnik”).
Z otwartego pudełka wyjmowana jest na złotej nitce czerwona bombka, której przód to elegancki głośnik: cienkie złote
pierścienie kosza, zawieszenie, membrana i złota kopułka; na górze złota zawieszka bombki z oczkiem. Obok bombki
czerwone „−10%” i raz „na wszystkie wygłuszenia”; kod ŚWIĘTA jako mała etykieta na froncie pudła.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-12-9x16.html (1080×1920) i pudlo-12-4x5.html (1080×1350) obok skryptu."""
import math
import os
import sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, RED3, GOLD, GOLD2, GOLD3, CREAM = ("#2A1A1A", "#D7192B", "#A80F1E", "#7E0A16",
                                                  "#F5C542", "#D9A928", "#B8861A", "#FFFAF2")
H = 640       # wysokość ilustracji (viewBox 1080×H)
GROUND = 620  # linia podłoża

# pudło (widok z przodu, lekko z góry): przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR
X0, X1, FR, BR, WC = 300, 580, 470, 422, 22
T = 8
# bombka: środek, promień
BX, BY, R = 440, 262, 126
# wieko oparte o pudło: środek, wymiary, kąt
LCX, LCY, LW, LH, KAT = 203, 578, 200, 36, -14
# „−10%”: środek kolumny, linia bazowa, rozmiar
TX, TY, TS = 792, 304, 140


def wnetrze():
    bx0, bx1 = X0 + WC, X1 - WC
    ix0, ix1 = bx0 + T, bx1 - T
    fx0, fx1 = X0 + T, X1 - T
    top = BR + T
    return f'''<path d="M{X0} {FR} L {bx0} {BR} L {bx1} {BR} L {X1} {FR} Z" fill="{RED2}"/>
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix1} {top} L {fx1} {FR - T} Z" fill="{RED3}"/>
    <ellipse cx="{(X0 + X1) / 2}" cy="{(BR + FR) / 2 + 4}" rx="{(X1 - X0) / 2 - WC - 18}" ry="9" fill="{GOLD}" opacity="0.9" filter="url(#mi2)"/>'''


def poswiata():
    """Delikatna złota poświata wokół bombki, gaśnie na zewnątrz."""
    return f'''<circle cx="{BX}" cy="{BY + 10}" r="{R + 70}" fill="url(#blask)"/>'''


def gwiazdka(x, y, r, fill=GOLD):
    k = r * 0.18
    return (f'<path d="M{x} {y - r} Q {x + k} {y - k} {x + r} {y} Q {x + k} {y + k} {x} {y + r} '
            f'Q {x - k} {y + k} {x - r} {y} Q {x - k} {y - k} {x} {y - r} Z" fill="{fill}"/>')


def nitka():
    """Złota nitka od oczka zawieszki w górę, wygasa przy górnej krawędzi ilustracji."""
    top = BY - R - 44
    return f'''<line x1="{BX}" y1="22" x2="{BX}" y2="{top + 4}" stroke="url(#nic)" stroke-width="2.4" stroke-linecap="round"/>'''


def zawieszka():
    """Złota czapeczka bombki z karbowaniem i oczko z drutu."""
    w, h = 46, 26
    y1 = BY - R + 10          # dół czapeczki wchodzi w kulę
    y0 = y1 - h
    x0 = BX - w / 2
    karby = "".join(f'<line x1="{x0 + 7 + i * 8}" y1="{y0 + 5}" x2="{x0 + 7 + i * 8}" y2="{y1 - 3}" stroke="{GOLD2}" stroke-width="2"/>'
                    for i in range(5))
    return f'''<path d="M{BX - 12} {y0 + 2} C {BX - 12} {y0 - 26} {BX + 12} {y0 - 26} {BX + 12} {y0 + 2}" fill="none" stroke="{GOLD2}" stroke-width="3.2" stroke-linecap="round"/>
    <rect x="{x0}" y="{y0}" width="{w}" height="{h}" rx="5" fill="{GOLD}"/>
    {karby}
    <rect x="{x0}" y="{y0}" width="{w}" height="5" rx="2.5" fill="{GOLD2}"/>
    <rect x="{x0 + w - 10}" y="{y0 + 5}" width="10" height="{h - 5}" fill="{GOLD2}" opacity="0.55"/>'''


def bombka():
    """Kula: czerwień w trzech tonach (cień z prawej u dołu, refleks z lewej u góry). Przód: głośnik."""
    r = R
    # śruby kosza na okręgu 0.86 r
    sruby = "".join(
        f'<circle cx="{BX + 0.865 * r * math.cos(math.radians(a)):.1f}" cy="{BY + 0.865 * r * math.sin(math.radians(a)):.1f}" r="3.2" fill="{GOLD}"/>'
        for a in (-135, -45, 45, 135))
    return f'''<g>
      <clipPath id="kula"><circle cx="{BX}" cy="{BY}" r="{r}"/></clipPath>
      <circle cx="{BX}" cy="{BY}" r="{r}" fill="{RED2}"/>
      <g clip-path="url(#kula)"><circle cx="{BX - 0.10 * r}" cy="{BY - 0.10 * r}" r="{r * 0.98}" fill="{RED}"/></g>
      <!-- głośnik -->
      <circle cx="{BX}" cy="{BY}" r="{0.80 * r}" fill="none" stroke="{GOLD}" stroke-width="2.6"/>
      {sruby}
      <circle cx="{BX}" cy="{BY}" r="{0.70 * r}" fill="{RED2}"/>
      <path d="M{BX - 0.62 * r} {BY - 0.18 * r} A {0.65 * r} {0.65 * r} 0 0 1 {BX + 0.18 * r} {BY - 0.62 * r}" fill="none" stroke="{RED}" stroke-width="5" stroke-linecap="round" opacity="0.8"/>
      <circle cx="{BX}" cy="{BY}" r="{0.58 * r}" fill="{RED}" stroke="{GOLD}" stroke-width="2.2"/>
      <circle cx="{BX}" cy="{BY}" r="{0.38 * r}" fill="none" stroke="{RED2}" stroke-width="1.6" opacity="0.6"/>
            <circle cx="{BX + 2}" cy="{BY + 3}" r="{0.19 * r}" fill="{RED3}" opacity="0.35"/>
      <circle cx="{BX}" cy="{BY}" r="{0.17 * r}" fill="{GOLD}"/>
      <path d="M{BX + 0.17 * r} {BY} A {0.17 * r} {0.17 * r} 0 0 1 {BX - 0.17 * r} {BY} Q {BX} {BY + 0.07 * r} {BX + 0.17 * r} {BY} Z" fill="{GOLD2}"/>
      <path d="M{BX - 0.10 * r} {BY - 0.06 * r} A {0.11 * r} {0.11 * r} 0 0 1 {BX + 0.02 * r} {BY - 0.12 * r}" fill="none" stroke="{CREAM}" stroke-width="3" stroke-linecap="round" opacity="0.8"/>
      <!-- refleks kuli -->
      <path d="M{BX - 0.88 * r} {BY - 0.10 * r} A {0.90 * r} {0.90 * r} 0 0 1 {BX - 0.30 * r} {BY - 0.84 * r}" fill="none" stroke="{CREAM}" stroke-width="7" stroke-linecap="round" opacity="0.45"/>
    </g>'''


def rabat():
    return f'''<text x="{TX}" y="{TY}" text-anchor="middle" font-family="Inter" font-weight="600" font-size="{TS}" letter-spacing="-7" fill="{RED}">−10%</text>
    <text x="{TX}" y="{TY + 58}" text-anchor="middle" font-family="Inter" font-weight="500" font-size="31" letter-spacing="0.3" fill="{INK}">na wszystkie</text>
    <text x="{TX}" y="{TY + 98}" text-anchor="middle" font-family="Inter" font-weight="500" font-size="31" letter-spacing="0.3" fill="{INK}">wygłuszenia</text>'''


def wieko():
    x0, y0 = LCX - LW / 2, LCY - LH / 2
    return f'''<g transform="rotate({KAT} {LCX} {LCY}) translate({x0} {y0})">
      <rect x="0" y="0" width="{LW}" height="{LH}" rx="6" fill="{RED}"/>
      <rect x="0" y="{LH - 10}" width="{LW}" height="10" fill="{RED2}"/>
      <rect x="{LW / 2 - 22}" y="0" width="44" height="{LH}" fill="{GOLD}"/>
      <g transform="translate({LW / 2} 0) scale(0.72) translate(-540 -110)">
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
    cx = (X0 + X1) / 2
    cy = (FR + GROUND) / 2 + 6
    return f'''<rect x="{X0}" y="{FR}" width="{X1 - X0}" height="{GROUND - FR}" fill="{RED}"/>
    <rect x="{X0}" y="{FR}" width="{X1 - X0}" height="10" fill="{RED2}" opacity="0.5"/>
    <rect x="{cx - 22}" y="{FR}" width="44" height="{GROUND - FR}" fill="{GOLD}"/>
    <rect x="{cx - 22}" y="{FR}" width="7" height="{GROUND - FR}" fill="{GOLD2}"/>
    <g transform="translate({cx} {cy}) rotate(-3)">
      <rect x="-96" y="-27" width="192" height="54" rx="7" fill="{CREAM}"/>
      <text x="0" y="9" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="15" letter-spacing="2.5">KOD </tspan><tspan font-weight="600" font-size="24" letter-spacing="2">ŚWIĘTA</tspan></text>
    </g>'''


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 {H}">
    <defs>
      <filter id="mi" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="9"/></filter>
      <filter id="mi2" x="-30%" y="-80%" width="160%" height="260%"><feGaussianBlur stdDeviation="6"/></filter>
      <radialGradient id="blask"><stop offset="0.55" stop-color="{GOLD}" stop-opacity="0.22"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
      <linearGradient id="nic" gradientUnits="userSpaceOnUse" x1="0" y1="0" x2="0" y2="{BY - R - 40}"><stop offset="0.1" stop-color="{GOLD2}" stop-opacity="0"/><stop offset="0.6" stop-color="{GOLD2}" stop-opacity="1"/></linearGradient>
    </defs>
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    {wnetrze()}
    {poswiata()}
    {nitka()}
    {zawieszka()}
    {bombka()}
    {gwiazdka(300, 150, 11)}{gwiazdka(596, 120, 8)}{gwiazdka(610, 380, 7)}{gwiazdka(262, 330, 7)}{gwiazdka(958, 160, 9)}{gwiazdka(918, 486, 6)}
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


for nazwa, klasa in (("pudlo-12-9x16.html", "s916"), ("pudlo-12-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
