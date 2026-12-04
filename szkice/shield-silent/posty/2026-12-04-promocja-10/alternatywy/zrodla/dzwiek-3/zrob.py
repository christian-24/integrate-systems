#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Prezent”, motyw dźwięku 3 („Pudełko pochłania hałas”): jedno źródło, dwa formaty.
Użycie: python3 zrob.py [prefiks_media]  ->  dzwiek-3-9x16.html (1080×1920) i dzwiek-3-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#F5C542", "#D9A928", "#FFFAF2"
GROUND = 560  # linia podłoża w układzie ilustracji (viewBox 1080×600)


# Motyw dźwięku „Pudełko pochłania hałas”: łuki fal nadchodzą z boków DO pudełka (wypukłe w jego stronę),
# coraz cieńsze i bledsze, i gasną przed nim. Wokół pudełka zostaje pas ciszy.
LUKI = dict(
    kolor=GOLD2,      # kolor łuków
    n=5,             # liczba łuków z każdej strony
    zrodlo=-300,     # x środka okręgów (źródło hałasu poza kadrem); prawa strona symetrycznie
    cy=335,          # y środka okręgów (wysokość środka pudełka)
    x_od=100,         # wierzchołek pierwszego (zewnętrznego) łuku
    x_do=240,        # wierzchołek ostatniego łuku, przed pudełkiem (wieko od x=300)
    h_od=130, h_do=180,     # połowa wysokości łuku: zewnętrzny, wewnętrzny
    w_od=9, w_do=2,        # grubość
    o_od=0.95, o_do=0.15,    # krycie
    gasniecie=1.6,           # krzywa wygaszania grubości i krycia
)


def luk(cx, cy, r, h, kier):
    """Łuk okręgu o środku (cx, cy) i promieniu r, wypukły w stronę kier (+1 w prawo, -1 w lewo), od y=cy-h do y=cy+h."""
    dx = (r * r - h * h) ** 0.5
    x = cx + kier * dx
    sweep = 1 if kier > 0 else 0
    return f"M{x:.1f} {cy - h:.1f} A {r:.1f} {r:.1f} 0 0 {sweep} {x:.1f} {cy + h:.1f}"


def luki_halasu(p=LUKI):
    out = []
    for kier in (1, -1):
        for i in range(p["n"]):
            t = i / (p["n"] - 1)
            szczyt = p["x_od"] + (p["x_do"] - p["x_od"]) * t
            r = szczyt - p["zrodlo"]
            h = p["h_od"] + (p["h_do"] - p["h_od"]) * t
            g = t ** p["gasniecie"]  # >1: łuki trzymają się dłużej i gasną dopiero przy pudełku
            w = p["w_od"] + (p["w_do"] - p["w_od"]) * g
            o = p["o_od"] + (p["o_do"] - p["o_od"]) * g
            cx = p["zrodlo"] if kier > 0 else 1080 - p["zrodlo"]
            out.append(f'<path d="{luk(cx, p["cy"], r, h, kier)}" stroke="{p["kolor"]}" stroke-opacity="{o:.2f}" '
                       f'stroke-width="{w:.1f}" fill="none" stroke-linecap="round"/>')
    return "\n    ".join(out)


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 600">
    <!-- hałas z zewnątrz: łuki fal nadchodzą z boków i gasną przed pudełkiem -->
    {luki_halasu()}
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    <!-- pudełko: korpus, cień pod wiekiem, wieko -->
    <rect x="320" y="190" width="440" height="370" fill="{RED}"/>
    <rect x="320" y="190" width="440" height="16" fill="{RED2}"/>
    <rect x="300" y="110" width="480" height="84" rx="6" fill="{RED}"/>
    <!-- wstążka: pion, poziom na korpusie -->
    <rect x="512" y="110" width="56" height="450" fill="{GOLD}"/>
    <rect x="320" y="372" width="440" height="56" fill="{GOLD}"/>
    <!-- kokarda: końce wstążki, pętle, supeł -->
    <path d="M524 110 L 474 172 L 491 168 L 495 186 L 542 122 Z" fill="{GOLD2}"/>
    <path d="M556 110 L 606 172 L 589 168 L 585 186 L 538 122 Z" fill="{GOLD2}"/>
    <path d="M540 104 C 480 30 392 34 400 88 C 406 124 486 124 540 104 Z" fill="{GOLD}"/>
    <path d="M540 104 C 600 30 688 34 680 88 C 674 124 594 124 540 104 Z" fill="{GOLD}"/>
    <path d="M540 104 C 500 72 452 66 432 84 C 470 96 506 104 540 104 Z" fill="{GOLD2}"/>
    <path d="M540 104 C 580 72 628 66 648 84 C 610 96 574 104 540 104 Z" fill="{GOLD2}"/>
    <rect x="518" y="84" width="44" height="40" rx="10" fill="{GOLD}"/>
    <!-- zawieszka -->
    <g transform="rotate(-4 540 236)">
      <path d="M396 262 L 430 224 L 650 224 L 684 262 L 684 474 Q 684 486 672 486 L 408 486 Q 396 486 396 474 Z" fill="{CREAM}"/>
      <circle cx="540" cy="252" r="10" fill="{RED}"/>
      <text x="540" y="384" text-anchor="middle" font-family="Inter" font-weight="600" font-size="98" fill="{RED}" letter-spacing="-4">−10%</text>
      <line x1="450" y1="414" x2="630" y2="414" stroke="{RED}" stroke-width="2"/>
      <text x="540" y="458" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="22" letter-spacing="4">KOD </tspan><tspan font-weight="600" font-size="34" letter-spacing="3">ŚWIĘTA</tspan></text>
    </g>
    <path d="M541 118 L 541 252" stroke="{RED2}" stroke-width="3" stroke-linecap="round"/>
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


for nazwa, klasa in (("dzwiek-3-9x16.html", "s916"), ("dzwiek-3-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
