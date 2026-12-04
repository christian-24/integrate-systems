#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło” (pudło-4): w prezencie nauszniki.
Z otwartego pudełka wyjmowane są puszyste zimowe nauszniki: czerwony pałąk wysoko nad pudłem, dwie złote futrzane muszle
przy krawędzi otworu; wieko z kokardą odsunięte w prawo, zawieszka −10% · KOD ŚWIĘTA na froncie. Wygłuszenie to nauszniki dla auta.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-4-9x16.html (1080×1920) i pudlo-4-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, RED3, GOLD, GOLD2, GOLD3, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#7E0B17", "#F5C542", "#D9A928", "#B8861A", "#FFFAF2"
H = 640       # wysokość ilustracji (viewBox 1080×H)
GROUND = 620  # linia podłoża

# korpus (widok z przodu, lekko z góry): przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR
X0, X1, FR, BR, WC = 350, 730, 412, 312, 30
T = 9
TAG_Y, TAG_SK = 440, 0.72
# wieko: prostokąt przed obrotem, środek obrotu = środek wieka, kąt
LCX, LCY, LW, LH, KAT = 880, 300, 320, 56, 32  # wieko odsunięte w prawo

# nauszniki: środki muszli, promień, wierzchołek pałąka
ML, MP, R = (350, 320), (650, 320), 96
APEX = 96
OBROT, OS = 16, (500, 320)  # nauszniki przechylone, jakby wyciągane z pudła


def futro(cx, cy, r, n=14, bump=0.13, faza=0.0):
    """Puszysty obrys: koło z n kłębkami różnej wielkości (łuki kwadratowe wypchnięte na zewnątrz)."""
    def rr(i):
        return r * (1 + 0.045 * math.sin(i * 2.7 + faza * 5))
    pts = []
    for i in range(n + 1):
        a = 2 * math.pi * i / n + faza
        pts.append((cx + rr(i % n) * math.cos(a), cy + rr(i % n) * math.sin(a)))
    d = f"M{pts[0][0]:.1f} {pts[0][1]:.1f}"
    for i in range(1, n + 1):
        am = 2 * math.pi * (i - 0.5) / n + faza
        k = r * (1 + bump * (1.6 + 0.9 * math.sin(i * 1.9 + faza * 3)))
        d += f" Q {cx + k * math.cos(am):.1f} {cy + k * math.sin(am):.1f} {pts[i][0]:.1f} {pts[i][1]:.1f}"
    return d + " Z"


def kepka(x, y, s, kat, kolor):
    """Mały kosmyk futra: dwa krótkie łuki w kształcie V."""
    a = math.radians(kat)
    ux, uy = math.cos(a), math.sin(a)
    px, py = -uy, ux
    p1 = (x - px * s, y - py * s)
    p2 = (x + px * s, y + py * s)
    tip = (x + ux * s * 1.1, y + uy * s * 1.1)
    return (f'<path d="M{p1[0]:.1f} {p1[1]:.1f} Q {x:.1f} {y:.1f} {tip[0]:.1f} {tip[1]:.1f} '
            f'Q {x:.1f} {y:.1f} {p2[0]:.1f} {p2[1]:.1f}" fill="none" stroke="{kolor}" stroke-width="4" stroke-linecap="round"/>')


def muszla(cx, cy, r, faza=0.0):
    """Futrzana muszla: cień (ciemne złoto) widoczny jako sierp z prawej u dołu, kosmyki, krótki jasny połysk."""
    cien = f'<path d="{futro(cx, cy, r, n=22, bump=0.08, faza=faza)}" fill="{GOLD2}"/>'
    baza = f'<path d="{futro(cx - r * 0.07, cy - r * 0.09, r * 0.9, n=22, bump=0.08, faza=faza + 0.1)}" fill="{GOLD}"/>'
    kosmyki = "".join(
        f'<path d="M{cx + r * f * math.cos(math.radians(t)):.1f} {cy + r * f * math.sin(math.radians(t)):.1f} '
        f'q {14 * math.cos(math.radians(t + 70)):.1f} {14 * math.sin(math.radians(t + 70)):.1f} {24 * math.cos(math.radians(t + 20)):.1f} {24 * math.sin(math.radians(t + 20)):.1f}" '
        f'fill="none" stroke="{GOLD2}" stroke-width="5" stroke-linecap="round"/>'
        for t, f in ((10, 0.55), (55, 0.6), (100, 0.52), (150, 0.62), (-30, 0.62)))
    blask = "".join(f'<path d="M{cx + dx} {cy + dy} q 6 -10 16 -12" fill="none" stroke="{CREAM}" stroke-width="5" stroke-linecap="round"/>'
                    for dx, dy in ((-r * 0.5, -r * 0.2), (-r * 0.32, -r * 0.46)))
    return f'<g>{cien}{baza}{kosmyki}{blask}<circle cx="{cx - r * 0.12:.1f}" cy="{cy - r * 0.52:.1f}" r="4" fill="{CREAM}"/></g>'


def palak():
    (xl, yl), (xp, yp) = ML, MP
    top = yl - R + 6
    # wierzchołek krzywej Béziera: y = 0.25*top + 0.75*c  ->  c = (APEX - 0.25*top)/0.75
    c = (APEX - 0.25 * top) / 0.75
    d = f"M{xl} {top} C {xl - 30} {c:.1f} {xp + 30} {c:.1f} {xp} {top}"
    return f'''<path d="{d}" fill="none" stroke="{INK}" stroke-width="26" stroke-linecap="round"/>
    <path d="{d}" fill="none" stroke="#45302F" stroke-width="9" stroke-linecap="round" transform="translate(-2 -5)"/>
    <path d="{d}" fill="none" stroke="{CREAM}" stroke-opacity="0.35" stroke-width="5" stroke-linecap="round" stroke-dasharray="1 900" transform="translate(0 -9)"/>
    <rect x="{xl - 13}" y="{top - 10}" width="26" height="36" rx="8" fill="{INK}"/>
    <rect x="{xp - 13}" y="{top - 10}" width="26" height="36" rx="8" fill="{INK}"/>'''


def suwak(cx, cy):
    """Łącznik pałąka z muszlą: krótka tuszowa obejma na wierzchu futra."""
    y = cy - R - 14
    return (f'<rect x="{cx - 12}" y="{y}" width="24" height="34" rx="9" fill="{INK}"/>'
            f'<rect x="{cx - 5}" y="{y + 6}" width="4" height="20" rx="2" fill="#45302F"/>')


def iskra(x, y, r, fill=GOLD):
    k = r * 0.18
    return (f'<path d="M{x} {y - r} Q {x + k} {y - k} {x + r} {y} Q {x + k} {y + k} {x} {y + r} '
            f'Q {x - k} {y + k} {x - r} {y} Q {x - k} {y - k} {x} {y - r} Z" fill="{fill}"/>')


def nauszniki():
    return f'''<g transform="rotate({OBROT} {OS[0]} {OS[1]})">
      {palak()}
      {muszla(*ML, R, 0.1)}
      {muszla(*MP, R, 0.3)}
      {suwak(*ML)}{suwak(*MP)}
    </g>
    {iskra(226, 176, 15)}{iskra(190, 250, 8, GOLD2)}{iskra(300, 120, 9)}{iskra(780, 150, 12)}{iskra(250, 370, 7, GOLD2)}{iskra(742, 268, 7)}'''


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


def zawieszka(cx=540, cy=TAG_Y, sk=TAG_SK):
    return f'''<g transform="translate({cx} {cy}) scale({sk}) rotate(-4) translate(-540 -252)">
      <path d="M396 262 L 430 224 L 650 224 L 684 262 L 684 474 Q 684 486 672 486 L 408 486 Q 396 486 396 474 Z" fill="{CREAM}"/>
      <circle cx="540" cy="252" r="10" fill="{RED}"/>
      <text x="540" y="384" text-anchor="middle" font-family="Inter" font-weight="600" font-size="98" fill="{RED}" letter-spacing="-4">−10%</text>
      <line x1="450" y1="414" x2="630" y2="414" stroke="{RED}" stroke-width="2"/>
      <text x="540" y="458" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="22" letter-spacing="4">KOD </tspan><tspan font-weight="600" font-size="34" letter-spacing="3">ŚWIĘTA</tspan></text>
    </g>'''


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 {H}">
    <defs><clipPath id="nadPrzodem"><rect x="0" y="0" width="1080" height="{FR - T}"/></clipPath></defs>
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    {wnetrze()}
    {nauszniki()}
    <rect x="{X0}" y="{FR}" width="{X1 - X0}" height="{GROUND - FR}" fill="{RED}"/>
    {zawieszka()}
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


for nazwa, klasa in (("pudlo-4-9x16.html", "s916"), ("pudlo-4-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
