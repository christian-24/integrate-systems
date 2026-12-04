#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło: Sowa” (pudło-1): jedno źródło, dwa formaty.
Spod uniesionego wieczka wychyla się płaska sowa (sowy latają bezgłośnie): duże, spokojne oczy, skrzydło przy dziobie
jak „ćśś”, drugie skrzydło trzyma krawędź pudełka. Wieczko z kokardą leży na głowie sowy. Zawieszka −10% · KOD ŚWIĘTA
na froncie pudełka.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-1-9x16.html (1080×1920) i pudlo-1-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#F5C542", "#D9A928", "#FFFAF2"
# dodatkowy kolor: brąz sowy (3 tony) + kremowe pióra twarzy i brzucha
BR1, BR2, BR3 = "#9A6440", "#7A4A2C", "#5A341F"
FACE, FACE2, BELLY = "#F8E9CF", "#EBD3AC", "#F3DFBE"
INSIDE = "#6E0812"
GROUND = 560  # linia podłoża w układzie ilustracji (viewBox 1080×600)

# korpus (widok z przodu, lekko z góry): przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR
X0, X1, FR, BR, WC = 330, 750, 372, 268, 30
T = 9  # grubość ścianki pudełka widoczna na krawędziach
TAG_Y, TAG_SK = 398, 0.66  # otwór zawieszki i skala zawieszki z oryginału

# sowa: oś x=540
CX = 540
HEAD = 132  # czubek głowy
EY, ER = 214, 50  # środek oczu (y) i promień tarczy oka
EDX = 64  # odległość oka od osi

# wieczko na głowie sowy: prostokąt przed obrotem, kąt i punkt obrotu
LX0, LX1, LY0, LY1, KAT = 330, 750, 76, 132, 6


def wnetrze():
    bx0, bx1 = X0 + WC, X1 - WC
    ix0, ix1 = bx0 + T, bx1 - T
    fx0, fx1 = X0 + T, X1 - T
    top = BR + T
    return f'''<path d="M{X0} {FR} L {bx0} {BR} L {bx1} {BR} L {X1} {FR} Z" fill="{RED2}"/>
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix1} {top} L {fx1} {FR - T} Z" fill="{INSIDE}"/>'''


def oko(cx, cy, strona):
    """Oko: duża złota tęczówka i źrenica, powieka łagodnie opuszczona (łuk wypukły w dół): spokojna, zadowolona mina."""
    lid = cy - 26  # wysokość krawędzi powieki na brzegach
    return f'''<clipPath id="oko{strona}"><circle cx="{cx}" cy="{cy}" r="{ER - 6}"/></clipPath>
      <circle cx="{cx}" cy="{cy}" r="{ER}" fill="{FACE2}"/>
      <circle cx="{cx}" cy="{cy}" r="{ER - 6}" fill="{GOLD}"/>
      <circle cx="{cx}" cy="{cy + 4}" r="{ER - 18}" fill="{INK}"/>
      <circle cx="{cx - 11}" cy="{cy - 4}" r="9" fill="{CREAM}"/>
      <circle cx="{cx + 11}" cy="{cy + 15}" r="4" fill="{CREAM}"/>
      <g clip-path="url(#oko{strona})"><path d="M{cx - ER} {cy - ER} L {cx + ER} {cy - ER} L {cx + ER} {lid} Q {cx} {lid + 10} {cx - ER} {lid} Z" fill="{FACE2}"/></g>
      <path d="M{cx - ER + 12} {lid + 3} Q {cx} {lid + 11} {cx + ER - 12} {lid + 3}" stroke="{BR2}" stroke-width="3" fill="none" stroke-linecap="round"/>'''


def cialo():
    l, r = CX - 142, CX + 142
    return f"M{l + 6} {FR + 20} C {l - 8} {FR - 60} {l - 10} {HEAD + 120} {l} {HEAD + 70} C {l + 10} {HEAD + 20} {CX - 70} {HEAD} {CX} {HEAD} C {CX + 70} {HEAD} {r - 10} {HEAD + 20} {r} {HEAD + 70} C {r + 10} {HEAD + 120} {r + 8} {FR - 60} {r - 6} {FR + 20} Z"


def sowa():
    l, r = CX - 142, CX + 142
    body = cialo()
    tl = f"M{l + 6} {HEAD + 64} L {l - 6} {HEAD - 26} L {l + 66} {HEAD + 14} Z"
    tr = f"M{r - 6} {HEAD + 64} L {r + 6} {HEAD - 26} L {r - 66} {HEAD + 14} Z"
    chev = []
    for (x, y) in ((CX - 40, 318), (CX, 318), (CX + 40, 318), (CX - 20, 344), (CX + 20, 344)):
        chev.append(f'<path d="M{x - 10} {y} Q {x} {y + 10} {x + 10} {y}" stroke="{BR1}" stroke-width="4" fill="none" stroke-linecap="round"/>')
    # skrzydło prawe (patrząc na obrazek) uniesione do dzioba: końcowe pióro pionowo przy dziobie jak palec przy ustach
    fw = 12  # pół szerokości pióra-palca
    wing = f'''<path d="M{r - 4} {FR - 90} C {r + 22} {FR - 40} {r - 20} {FR + 2} {r - 64} {FR - 10}
        C {CX + 60} {FR - 14} {CX + 10} {FR - 22} {CX - fw} {EY + 104}
        L {CX - fw} {EY + 48} C {CX - fw} {EY + 32} {CX + fw} {EY + 32} {CX + fw} {EY + 48}
        L {CX + fw} {EY + 92} C {CX + 40} {FR - 80} {r - 40} {FR - 96} {r - 4} {FR - 90} Z" fill="{BR2}"/>
      <path d="M{CX + fw + 6} {EY + 112} C {CX + 50} {FR - 66} {r - 50} {FR - 70} {r - 14} {FR - 70}" stroke="{BR3}" stroke-width="4" fill="none" stroke-linecap="round"/>
      <path d="M{CX + 24} {FR - 30} C {CX + 56} {FR - 40} {r - 54} {FR - 44} {r - 20} {FR - 44}" stroke="{BR3}" stroke-width="4" fill="none" stroke-linecap="round"/>'''
    return f'''<g>
      <path d="{tl}" fill="{BR2}"/><path d="{tr}" fill="{BR2}"/>
      <path d="{body}" fill="{BR1}"/>
      <ellipse cx="{CX}" cy="{FR - 20}" rx="104" ry="80" fill="{BELLY}"/>
      {"".join(chev)}
      <circle cx="{CX - EDX}" cy="{EY}" r="{ER + 22}" fill="{FACE}"/>
      <circle cx="{CX + EDX}" cy="{EY}" r="{ER + 22}" fill="{FACE}"/>
      {oko(CX - EDX, EY, "l")}
      {oko(CX + EDX, EY, "p")}
      <circle cx="{CX - EDX - 30}" cy="{EY + 58}" r="13" fill="{RED}" fill-opacity="0.22"/>
      <circle cx="{CX + EDX + 30}" cy="{EY + 58}" r="13" fill="{RED}" fill-opacity="0.22"/>
      <path d="M{CX} {EY + 28} L {CX - 22} {EY + 44} L {CX} {EY + 76} Z" fill="{GOLD}"/>
      <path d="M{CX} {EY + 28} L {CX + 22} {EY + 44} L {CX} {EY + 76} Z" fill="{GOLD2}"/>
      {wing}
    </g>'''


def skrzydlo_na_krawedzi():
    """Lewe skrzydło przewieszone przez przednią krawędź (sowa trzyma się pudełka)."""
    x = CX - 150
    pi = "".join(f'<path d="M{x + 26 * i} {FR - 4} q 13 34 26 0 Z" fill="{BR2}"/>' for i in range(4))
    return f'<path d="M{x - 6} {FR - 40} Q {x + 50} {FR - 60} {x + 106} {FR - 4} L {x} {FR - 4} Z" fill="{BR2}"/>{pi}'


def wieko():
    lx0, lx1, ly0, ly1 = LX0, LX1, LY0, LY1
    pc = ((lx0 + lx1) / 2, ly1)
    return f'''<clipPath id="glowa"><path d="{cialo()}"/></clipPath>
    <g clip-path="url(#glowa)"><g transform="rotate({KAT} {pc[0]} {pc[1]})"><rect x="{lx0}" y="{ly1}" width="{lx1 - lx0}" height="14" fill="{BR3}" fill-opacity="0.4"/></g></g>
    <g transform="rotate({KAT} {pc[0]} {pc[1]})">
      <rect x="{lx0}" y="{ly0}" width="{lx1 - lx0}" height="{ly1 - ly0}" rx="6" fill="{RED}"/>
      <rect x="{lx0}" y="{ly1 - 12}" width="{lx1 - lx0}" height="12" fill="{RED2}"/>
      <rect x="512" y="{ly0}" width="56" height="{ly1 - ly0}" fill="{GOLD}"/>
      <g transform="translate(540 {ly0}) scale(0.62) translate(-540 -110)">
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
    return f'''<svg class="gift" viewBox="0 0 1080 600" overflow="visible">
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    {wnetrze()}
    {sowa()}
    <rect x="{X0}" y="{FR}" width="{X1 - X0}" height="{GROUND - FR}" fill="{RED}"/>
    {skrzydlo_na_krawedzi()}
    {zawieszka()}
    <path d="M540 {FR} L 540 {TAG_Y}" stroke="{RED2}" stroke-width="3" stroke-linecap="round"/>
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


for nazwa, klasa in (("pudlo-1-9x16.html", "s916"), ("pudlo-1-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
