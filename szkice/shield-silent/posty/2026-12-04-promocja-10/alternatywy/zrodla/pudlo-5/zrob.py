#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło” (pudło-5): w prezencie „Nie przeszkadzać”.
Z otwartego pudełka wysuwa się hotelowa zawieszka na klamkę w tuszu ze złotym napisem NIE PRZESZKADZAĆ, małym księżycem
i „ćśś…”; wieko z kokardą odsunięte w prawo, kremowa zawieszka −10% · KOD ŚWIĘTA na froncie.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-5-9x16.html (1080×1920) i pudlo-5-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#F5C542", "#D9A928", "#FFFAF2"
INK2, INK3 = "#3E2A2A", "#1A0F0F"  # tusz: jaśniejszy brzeg zawieszki, cień
H = 640       # wysokość ilustracji (viewBox 1080×H)
GROUND = 620  # linia podłoża

# korpus (widok z przodu, lekko z góry): przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR
X0, X1, FR, BR, WC = 350, 730, 412, 312, 30
T = 9
TAG_Y, TAG_SK = 440, 0.72
# wieko: prostokąt przed obrotem, środek obrotu = środek wieka, kąt
LCX, LCY, LW, LH, KAT = 862, 300, 330, 56, 20
# zawieszka hotelowa: szerokość, wysokość, lewy górny róg, kąt (obrót wokół środka dolnej krawędzi)
HW, HH, HX, HY, HKAT = 280, 520, 400, 40, -5
RT = 100  # promień górnych narożników zawieszki


def ksiezyc(cx, cy, r, mid):
    return f'''<mask id="{mid}"><rect x="{cx - 2 * r}" y="{cy - 2 * r}" width="{4 * r}" height="{4 * r}" fill="#fff"/>
      <circle cx="{cx + r * 0.45}" cy="{cy - r * 0.28}" r="{r * 0.84}" fill="#000"/></mask>
    <circle cx="{cx}" cy="{cy}" r="{r}" fill="{GOLD}" mask="url(#{mid})"/>'''


def gwiazdka(x, y, r, fill=GOLD):
    k = r * 0.18
    return (f'<path d="M{x} {y - r} Q {x + k} {y - k} {x + r} {y} Q {x + k} {y + k} {x} {y + r} '
            f'Q {x - k} {y + k} {x - r} {y} Q {x - k} {y - k} {x} {y - r} Z" fill="{fill}"/>')


def ksztalt(x0, y0, x1, y1, rt, rb):
    """Prostokąt z dużym promieniem u góry (rt) i małym u dołu (rb): sylwetka zawieszki na klamkę."""
    return (f"M{x0} {y0 + rt} A {rt} {rt} 0 0 1 {x0 + rt} {y0} L {x1 - rt} {y0} A {rt} {rt} 0 0 1 {x1} {y0 + rt} "
            f"L {x1} {y1 - rb} A {rb} {rb} 0 0 1 {x1 - rb} {y1} L {x0 + rb} {y1} A {rb} {rb} 0 0 1 {x0} {y1 - rb} Z")


def hotelowa():
    """Zawieszka na klamkę: tusz, otwór na klamkę z nacięciem, złota ramka, księżyc, ćśś, NIE PRZESZKADZAĆ."""
    w, h = HW, HH
    hx, hy, hr = w / 2, 62, 28  # otwór
    # nacięcie: od otworu skośnie do prawej krawędzi
    a = math.radians(-42)
    sx0, sy0 = hx + hr * math.cos(a), hy + hr * math.sin(a)
    sx1, sy1 = w + 4, sy0 + (w + 4 - sx0) * math.tan(a)
    nx, ny = -math.sin(a) * 2.5, math.cos(a) * 2.5
    szczelina = (f"M{sx0 - nx:.1f} {sy0 - ny:.1f} L {sx1 - nx:.1f} {sy1 - ny:.1f} "
                 f"L {sx1 + nx:.1f} {sy1 + ny:.1f} L {sx0 + nx:.1f} {sy0 + ny:.1f} Z")
    tx, ty = HX + w / 2, HY + h  # środek obrotu
    return f'''<defs><mask id="otwor" maskUnits="userSpaceOnUse" x="-20" y="-20" width="{w + 40}" height="{h + 40}">
        <rect x="-20" y="-20" width="{w + 40}" height="{h + 40}" fill="#fff"/>
        <circle cx="{hx}" cy="{hy}" r="{hr}" fill="#000"/><path d="{szczelina}" fill="#000"/></mask></defs>
    <g clip-path="url(#nadPrzodem)"><g transform="rotate({HKAT} {tx} {ty}) translate({HX} {HY})">
      <g mask="url(#otwor)">
        <path d="{ksztalt(6, 3, w + 6, h + 3, RT, 20)}" fill="{GOLD2}"/>
        <path d="{ksztalt(0, 0, w, h, RT, 20)}" fill="{INK}"/>
        <path d="{ksztalt(14, 14, w - 14, h - 14, RT - 14, 8)}" fill="none" stroke="{GOLD2}" stroke-width="2"/>
      </g>
      {ksiezyc(w / 2, 126, 26, "sierpH")}
      {gwiazdka(w / 2 - 56, 112, 8)}{gwiazdka(w / 2 + 50, 140, 6)}{gwiazdka(w / 2 + 64, 104, 5)}
      <text x="{w / 2}" y="214" text-anchor="middle" font-family="Inter" font-weight="600" font-size="64" fill="{GOLD}" letter-spacing="6">NIE</text>
      <text x="{w / 2}" y="254" text-anchor="middle" font-family="Inter" font-weight="600" font-size="27" fill="{GOLD}" letter-spacing="1.5">PRZESZKADZAĆ</text>
      <line x1="{w * 0.3}" y1="280" x2="{w * 0.7}" y2="280" stroke="{GOLD2}" stroke-width="2"/>
      <text x="{w / 2}" y="320" text-anchor="middle" font-family="Inter" font-weight="500" font-size="28" fill="{CREAM}" letter-spacing="2">ćśś…</text>
    </g>
    <rect x="{X0 + T}" y="{FR - T - 12}" width="{X1 - X0 - 2 * T}" height="12" fill="{INK3}" fill-opacity="0.35"/></g>
    {gwiazdka(352, 118, 10)}{gwiazdka(330, 168, 6)}{gwiazdka(708, 70, 8)}'''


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
    {hotelowa()}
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


for nazwa, klasa in (("pudlo-5-9x16.html", "s916"), ("pudlo-5-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
