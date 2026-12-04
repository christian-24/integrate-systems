#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Prezent wyłożony wygłuszeniem” (dźwięk-5): jedno źródło, dwa formaty.
Wieko lekko uniesione, w środku pudełka wyściółka z pianki akustycznej (piramidki), zawieszka −10% · KOD ŚWIĘTA na froncie.
Użycie: python3 zrob.py [prefiks_media]  ->  dzwiek-5-9x16.html (1080×1920) i dzwiek-5-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#F5C542", "#D9A928", "#FFFAF2"
PIANKA = ("#F5C542", "#E6B738", "#D2A22A", "#B8891C")  # pianka w złocie: ścianki piramidek od światła (góra) do cienia (dół)
GROUND = 560  # linia podłoża w układzie ilustracji (viewBox 1080×600)

# korpus (widok z przodu, lekko z góry): przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR
X0, X1, FR, BR, WC = 320, 760, 322, 192, 36  # WC: zbieżność ścian bocznych w perspektywie
T = 9  # grubość ścianki pudełka widoczna na krawędziach
G = 14  # grubość wyściółki widoczna przy przedniej krawędzi
KOL, RZ = 7, 3  # piramidki na tylnej ścianie: kolumny × rzędy (całe, bez uciętych)
# wieko: prostokąt przed obrotem i kąt przechyłu wokół prawego dolnego rogu
LX0, LX1, LY0, LY1, KAT = 300, 780, 96, 168, -4
TAG_Y, TAG_SK = 348, 0.84  # otwór zawieszki i skala zawieszki z oryginału


def po_obrocie(x, y):
    """Punkt wieka po przechyleniu (rotate KAT wokół LX1, LY1)."""
    a = math.radians(KAT)
    dx, dy = x - LX1, y - LY1
    return LX1 + dx * math.cos(a) - dy * math.sin(a), LY1 + dx * math.sin(a) + dy * math.cos(a)


def pianka_pattern():
    a, b, c, d = PIANKA
    x0, y0 = X0 + WC + T, BR + T
    w = (X1 - X0 - 2 * WC - 2 * T) / KOL
    h = (FR - T - G - y0) / RZ  # rzędy kończą się na pasku wyściółki, ząbki zachodzą na dolny rząd
    return f'''<pattern id="pianka" width="{w:.2f}" height="{h:.2f}" patternUnits="userSpaceOnUse" x="{x0}" y="{y0}">
      <path d="M0 0 L {w:.2f} 0 L {w/2:.2f} {h/2:.2f} Z" fill="{a}"/>
      <path d="M0 0 L {w/2:.2f} {h/2:.2f} L 0 {h:.2f} Z" fill="{b}"/>
      <path d="M{w:.2f} 0 L {w:.2f} {h:.2f} L {w/2:.2f} {h/2:.2f} Z" fill="{c}"/>
      <path d="M0 {h:.2f} L {w:.2f} {h:.2f} L {w/2:.2f} {h/2:.2f} Z" fill="{d}"/>
    </pattern>'''


def profil(xa, xb, y, n=9, g=G, zab=16):
    """Przekrój pianki przy krawędzi: pasek grubości g, nad nim ząbki piramidek (jasna i ciemna ścianka)."""
    w = (xb - xa) / n
    out = [f'<rect x="{xa}" y="{y - g}" width="{xb - xa}" height="{g}" fill="{PIANKA[2]}"/>']
    for i in range(n):
        l, m, r = xa + w * i, xa + w * (i + 0.5), xa + w * (i + 1)
        out.append(f'<path d="M{l:.1f} {y - g} L {m:.1f} {y - g - zab} L {m:.1f} {y - g} Z" fill="{PIANKA[0]}"/>')
        out.append(f'<path d="M{m:.1f} {y - g - zab} L {r:.1f} {y - g} L {m:.1f} {y - g} Z" fill="{PIANKA[1]}"/>')
    return "\n    ".join(out)


def wnetrze():
    """Otwór pudełka: krawędzie ścianek, tylna ściana z pianką, boczne ściany w cieniu."""
    bx0, bx1 = X0 + WC, X1 - WC
    ix0, ix1 = bx0 + T, bx1 - T  # wewnętrzna tylna krawędź
    fx0, fx1 = X0 + T, X1 - T    # wewnętrzna przednia krawędź
    top = BR + T
    otwor = f"M{fx0} {FR - T} L {ix0} {top} L {ix1} {top} L {fx1} {FR - T} Z"
    return f'''<!-- krawędzie ścianek (góra korpusu w perspektywie) -->
    <path d="M{X0} {FR} L {bx0} {BR} L {bx1} {BR} L {X1} {FR} Z" fill="{RED2}"/>
    <!-- tylna ściana wyłożona pianką -->
    <path d="{otwor}" fill="url(#pianka)"/>
    <!-- boczne ściany: ta sama pianka w cieniu -->
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix0} {FR - T} Z" fill="#5C0710" fill-opacity="0.38"/>
    <path d="M{fx1} {FR - T} L {ix1} {top} L {ix1} {FR - T} Z" fill="#5C0710" fill-opacity="0.38"/>
    <!-- grubość wyściółki na przedniej ściance: profil piramidek w przekroju -->
    {profil(fx0, fx1, FR - T)}'''


def wieko():
    """Wieko uniesione i lekko przechylone, z wstążką i kokardą."""
    lx0, lx1, ly0, ly1 = LX0, LX1, LY0, LY1
    dy = ly0 - 110  # kokarda z oryginału była nad wiekiem y=110
    return f'''<g transform="rotate({KAT} {lx1} {ly1})">
      <rect x="{lx0}" y="{ly0}" width="{lx1 - lx0}" height="{ly1 - ly0}" rx="6" fill="{RED}"/>
      <rect x="{lx0}" y="{ly1 - 12}" width="{lx1 - lx0}" height="12" fill="{RED2}"/>
      <rect x="512" y="{ly0}" width="56" height="{ly1 - ly0}" fill="{GOLD}"/>
      <g transform="translate(0 {dy})">
        <path d="M524 110 L 474 172 L 491 168 L 495 186 L 542 122 Z" fill="{GOLD2}"/>
        <path d="M556 110 L 606 172 L 589 168 L 585 186 L 538 122 Z" fill="{GOLD2}"/>
        <path d="M540 104 C 480 30 392 34 400 88 C 406 124 486 124 540 104 Z" fill="{GOLD}"/>
        <path d="M540 104 C 600 30 688 34 680 88 C 674 124 594 124 540 104 Z" fill="{GOLD}"/>
        <path d="M540 104 C 500 72 452 66 432 84 C 470 96 506 104 540 104 Z" fill="{GOLD2}"/>
        <path d="M540 104 C 580 72 628 66 648 84 C 610 96 574 104 540 104 Z" fill="{GOLD2}"/>
        <rect x="518" y="84" width="44" height="40" rx="10" fill="{GOLD}"/>
      </g>
    </g>'''


def zawieszka(cx=540, cy=TAG_Y, sk=TAG_SK):
    """Zawieszka z oryginału (otwór w 540,252), przeskalowana i zawieszona na sznurku od wieka."""
    return f'''<g transform="translate({cx} {cy}) scale({sk}) rotate(-4) translate(-540 -252)">
      <path d="M396 262 L 430 224 L 650 224 L 684 262 L 684 474 Q 684 486 672 486 L 408 486 Q 396 486 396 474 Z" fill="{CREAM}"/>
      <circle cx="540" cy="252" r="10" fill="{RED}"/>
      <text x="540" y="384" text-anchor="middle" font-family="Inter" font-weight="600" font-size="98" fill="{RED}" letter-spacing="-4">−10%</text>
      <line x1="450" y1="414" x2="630" y2="414" stroke="{RED}" stroke-width="2"/>
      <text x="540" y="458" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="22" letter-spacing="4">KOD </tspan><tspan font-weight="600" font-size="34" letter-spacing="3">ŚWIĘTA</tspan></text>
    </g>'''


def ilustracja():
    sx, sy = po_obrocie(540, LY0 + 14)  # spód supła kokardy
    return f'''<svg class="gift" viewBox="0 0 1080 600">
    <defs>{pianka_pattern()}</defs>
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    <!-- korpus: otwór z wyściółką, przednia ściana -->
    {wnetrze()}
    <rect x="{X0}" y="{FR}" width="{X1 - X0}" height="{GROUND - FR}" fill="{RED}"/>
    <!-- zawieszka, sznurek od supła kokardy do otworu (pod wiekiem) -->
    {zawieszka()}
    <path d="M{sx:.1f} {sy:.1f} L 540 {TAG_Y}" stroke="{RED2}" stroke-width="3" stroke-linecap="round"/>
    <!-- wieko uniesione nad otworem -->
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
  <div class="what">na wszystkie wygłuszenia</div>
  <div class="url">shieldnsilent.pl/promocja</div>
</div></div>
</body></html>
'''


for nazwa, klasa in (("dzwiek-5-9x16.html", "s916"), ("dzwiek-5-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
