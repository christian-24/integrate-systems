#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło” (pudło-6, „Puch”): w prezencie miękka cisza.
Z otwartego pudełka wylewa się kremowa, pikowana pierzyna: pęcznieje nad otworem, jednym rogiem przelewa się przez
lewą krawędź i opada na ziemię, z przodu zwisa falistym brzegiem; nad nią unosi się kilka piórek. Wieko z kokardą
zepchnięte w prawo, zawieszka −10% · KOD ŚWIĘTA na froncie. Miękko i cicho jak pod kołdrą.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-6-9x16.html (1080×1920) i pudlo-6-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#F5C542", "#D9A928", "#FFFAF2"
# tony kremu pierzyny: jasny, podstawowy, cień, głęboki cień
P1, P2, P3, P4 = "#FFFEFB", "#FBF2E3", "#EFE1C8", "#D9C49F"
H = 640       # wysokość ilustracji (viewBox 1080×H)
GROUND = 620  # linia podłoża

# korpus (widok z przodu, lekko z góry): przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR
X0, X1, FR, BR, WC = 350, 730, 412, 312, 30
T = 9
TAG_X, TAG_Y, TAG_SK = 548, 474, 0.62
# wieko: prostokąt przed obrotem, środek obrotu = środek wieka, kąt
LCX, LCY, LW, LH, KAT = 852, 300, 360, 58, 24
SW = 3  # grubość tuszu konturu pierzyny


def puch(nazwa, d, szwy=(), kafle=(), cien=(0, 9)):
    """Jedna część pierzyny: cień pod spodem, wypełnienie w tonie szwu, jaśniejsze wypukłe kafle (elipsy), szwy ze
    ściegiem, kontur z tuszu."""
    sz = "".join(f'<path d="{s}"/>' for s in szwy)
    kafle = [k if len(k) == 5 else (*k, 0) for k in kafle]
    kf = "".join(f'<ellipse cx="{x}" cy="{y}" rx="{rx * 1.18:.1f}" ry="{ry * 1.16:.1f}" transform="rotate({a} {x} {y})"/>'
                 for x, y, rx, ry, a in kafle)
    sw = "".join(f'<ellipse cx="{x - rx * 0.34:.1f}" cy="{y - ry * 0.5:.1f}" rx="{rx * 0.3:.1f}" ry="{max(ry * 0.13, 3.5):.1f}" '
                 f'transform="rotate({a - 12} {x} {y})"/>' for x, y, rx, ry, a in kafle)
    return f'''<clipPath id="{nazwa}"><path d="{d}"/></clipPath>
    <path d="{d}" fill="{P4}" transform="translate({cien[0]} {cien[1]})"/>
    <path d="{d}" fill="{P3}"/>
    <g clip-path="url(#{nazwa})">
      <g fill="{P2}">{kf}</g>
      <g fill="{P1}">{sw}</g>
      <g fill="none" stroke="{P4}" stroke-width="2.2" stroke-dasharray="6 7" stroke-linecap="round">{sz}</g>
    </g>
    <path d="{d}" fill="none" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>'''


def pierzyna():
    """Niski kopiec nad otworem z falistym brzegiem zwisającym przez przednią krawędź; lewa część spływa szeroko
    po boku pudełka i rozkłada się rogiem na ziemi."""
    d = ("M724 424 C 756 396 764 350 744 316 C 764 280 752 236 712 224 C 700 186 656 170 616 180 "
         "C 590 156 540 152 512 172 C 480 156 432 164 420 196 C 380 196 350 224 352 262 "
         "C 300 280 250 340 222 420 C 200 480 180 540 150 590 C 136 612 140 628 168 628 "
         "C 200 636 230 622 262 630 C 294 638 324 628 352 628 C 368 560 366 480 372 432 "
         "C 390 450 430 452 440 436 C 470 452 530 452 556 436 C 584 452 644 452 672 436 "
         "C 690 450 716 446 724 424 Z")
    szwy = ["M330 262 Q 545 226 780 262", "M330 340 Q 545 316 780 340",
            "M470 150 Q 452 300 440 440", "M556 140 Q 560 300 556 440", "M650 160 Q 676 300 672 440",
            "M300 290 Q 256 450 236 640", "M190 470 Q 290 472 372 452", "M150 566 Q 270 560 372 544"]
    kafle = [(440, 216, 34, 34), (512, 204, 40, 36), (604, 208, 44, 36), (705, 250, 30, 26),
             (395, 300, 40, 32), (500, 292, 48, 34), (610, 292, 48, 34), (720, 300, 32, 32),
             (400, 386, 40, 40), (500, 382, 48, 42), (614, 384, 48, 42), (710, 384, 30, 40),
             (330, 390, 34, 54, 20), (256, 410, 18, 44, 20), (318, 506, 48, 36, 8), (226, 516, 24, 38, 18),
             (306, 598, 56, 26, 4), (196, 602, 34, 22, 10)]
    return puch("pk", d, szwy, kafle)


def poduszka(cx=524, cy=128, kat=-11):
    """Poduszka na szczycie pierzyny: wypukłe boki, ostre rogi, lamówka ze ściegiem, zagniecenia przy rogach."""
    d = ("M-118 -50 C -60 -76 60 -76 118 -50 C 110 -16 110 16 118 50 C 60 76 -60 76 -118 50 "
         "C -110 16 -110 -16 -118 -50 Z")
    d2 = ("M-98 -38 C -50 -58 50 -58 98 -38 C 92 -12 92 12 98 38 C 50 58 -50 58 -98 38 "
          "C -92 12 -92 -12 -98 -38 Z")
    zag = "".join(f'<path d="M{sx * 118} {sy * 50} q {-sx * 12} {-sy * 4} {-sx * 22} {-sy * 14}"/>'
                  for sx in (-1, 1) for sy in (-1, 1))
    return f'''<g transform="translate({cx} {cy}) rotate({kat})">
      <clipPath id="pod"><path d="{d}"/></clipPath>
      <path d="{d}" fill="{P4}" transform="translate(2 9)"/>
      <path d="{d}" fill="{P3}"/>
      <g clip-path="url(#pod)">
        <ellipse cx="-8" cy="-8" rx="112" ry="52" fill="{P2}"/>
        <ellipse cx="-50" cy="-30" rx="34" ry="7" transform="rotate(-6 -50 -30)" fill="{P1}"/>
      </g>
      <path d="{d2}" fill="none" stroke="{P4}" stroke-width="2.2" stroke-dasharray="6 7" stroke-linecap="round"/>
      <g fill="none" stroke="{INK}" stroke-width="2" stroke-linecap="round">{zag}</g>
      <path d="{d}" fill="none" stroke="{INK}" stroke-width="{SW}" stroke-linejoin="round"/>
    </g>'''


def pioro(x, y, dl, kat, odwr=False):
    """Piórko: niesymetryczna chorągiewka z dwoma rozszczepieniami, wygięta dutka wystająca u dołu, puszek u nasady."""
    s = -1 if odwr else 1
    P = lambda a, b: f"{a * dl:.1f} {b * dl:.1f}"
    chor = (f"M{P(0.02, -0.08)} C {P(0.2, -0.14)} {P(0.27, -0.26)} {P(0.26, -0.36)} L {P(0.13, -0.39)} L {P(0.26, -0.45)} "
            f"C {P(0.27, -0.64)} {P(0.24, -0.82)} {P(0.12, -0.94)} "
            f"C {P(-0.04, -0.88)} {P(-0.15, -0.76)} {P(-0.16, -0.64)} L {P(-0.05, -0.6)} L {P(-0.17, -0.53)} "
            f"C {P(-0.19, -0.36)} {P(-0.13, -0.18)} {P(-0.02, -0.08)} Z")
    puszek = "".join(f'<path d="M{P(0, -0.07)} q {P(a, -0.03)} {P(a * 1.6, 0.04)}"/>' for a in (-0.1, 0.1, -0.06, 0.07))
    return (f'<g transform="translate({x} {y}) rotate({kat}) scale({s} 1)">'
            f'<path d="{chor}" fill="{P1}" stroke="{INK}" stroke-width="2.1" stroke-linejoin="round"/>'
            f'<path d="M{P(0.05, -0.2)} C {P(0.14, -0.4)} {P(0.16, -0.7)} {P(0.12, -0.86)}" fill="none" stroke="{P3}" '
            f'stroke-width="{dl * 0.08:.1f}" stroke-linecap="round"/>'
            f'<g fill="none" stroke="{INK}" stroke-width="1.8" stroke-linecap="round">{puszek}</g>'
            f'<path d="M{P(-0.03, 0.16)} C {P(0, -0.2)} {P(0.06, -0.6)} {P(0.11, -0.9)}" fill="none" stroke="{INK}" '
            f'stroke-width="2.4" stroke-linecap="round"/></g>')


def piorka():
    return "".join(pioro(*p) for p in ((196, 250, 96, -34, False), (850, 180, 90, 30, True),
                                       (120, 440, 70, 18, True), (930, 420, 60, -24, False), (838, 612, 74, -78, False),
                                       (330, 70, 66, -60, False), (742, 70, 70, 62, True)))


def wnetrze():
    bx0, bx1 = X0 + WC, X1 - WC
    ix0, ix1 = bx0 + T, bx1 - T
    fx0, fx1 = X0 + T, X1 - T
    top = BR + T
    return f'''<path d="M{X0} {FR} L {bx0} {BR} L {bx1} {BR} L {X1} {FR} Z" fill="{RED2}"/>
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix1} {top} L {fx1} {FR - T} Z" fill="#6E0A16"/>'''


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


def zawieszka(cx=TAG_X, cy=TAG_Y, sk=TAG_SK):
    return f'''<g transform="translate({cx} {cy}) scale({sk}) rotate(-4) translate(-540 -252)">
      <path d="M396 262 L 430 224 L 650 224 L 684 262 L 684 474 Q 684 486 672 486 L 408 486 Q 396 486 396 474 Z" fill="{CREAM}"/>
      <circle cx="540" cy="252" r="10" fill="{RED}"/>
      <text x="540" y="384" text-anchor="middle" font-family="Inter" font-weight="600" font-size="98" fill="{RED}" letter-spacing="-4">−10%</text>
      <line x1="450" y1="414" x2="630" y2="414" stroke="{RED}" stroke-width="2"/>
      <text x="540" y="458" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="22" letter-spacing="4">KOD </tspan><tspan font-weight="600" font-size="34" letter-spacing="3">ŚWIĘTA</tspan></text>
    </g>'''


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 {H}">
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    {wieko()}
    {wnetrze()}
    <rect x="{X0}" y="{FR}" width="{X1 - X0}" height="{GROUND - FR}" fill="{RED}"/>
    {zawieszka()}
    {pierzyna()}
    {poduszka()}
    {piorka()}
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
  <div class="what">na wszystkie wygłuszenia</div>
  <div class="url">shieldnsilent.pl/promocja</div>
</div></div>
</body></html>
'''


for nazwa, klasa in (("pudlo-6-9x16.html", "s916"), ("pudlo-6-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
