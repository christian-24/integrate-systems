#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło” (pudło-3): w prezencie cicha noc.
Z otwartego pudełka unosi się kawałek nocnego nieba (granat) z sierpem księżyca, gwiazdkami i opadającym śniegiem;
wieko z kokardą i czapą śniegu zepchnięte w prawo, przed chmurą, zawieszka −10% · KOD ŚWIĘTA na froncie.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-3-9x16.html (1080×1920) i pudlo-3-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#F5C542", "#D9A928", "#FFFAF2"
NOC, NOC2, NOC3 = "#1B2552", "#25336B", "#131B3E"  # granat nocy: podstawowy, jaśniejszy brzeg, cień przy pudełku
SNIEG2 = "#DCDDE8"  # cień śniegu
H = 640       # wysokość ilustracji (viewBox 1080×H)
GROUND = 620  # linia podłoża

# korpus (widok z przodu, lekko z góry): przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR
X0, X1, FR, BR, WC = 350, 730, 412, 312, 30
T = 9
TAG_Y, TAG_SK = 440, 0.72
# wieko: prostokąt przed obrotem, środek obrotu = środek wieka, kąt
LCX, LCY, LW, LH, KAT = 830, 236, 380, 60, 22
DY = 30  # niebo niżej: odstęp od hasła


KOLA = [(362, 236, 56), (432, 156, 80), (546, 102, 86), (656, 144, 72), (718, 232, 52)]  # kłęby: od lewej do prawej


def chmura():
    """Kawałek nieba: z pudełka w górę i lekko w lewo, u góry kłęby (koła); jaśniejszy brzeg + cień przy krawędzi."""
    body = (f"M436 {FR} C 420 340 340 310 340 250 L 362 236 L 432 156 L 546 102 L 656 144 L 718 232 "
            f"L 742 250 C 742 300 664 330 650 {FR} Z")
    def ksztalt(dy=0, fill=NOC):
        c = "".join(f'<circle cx="{x}" cy="{y}" r="{r}"/>' for x, y, r in KOLA)
        return f'<g fill="{fill}" transform="translate({dy * 0.6:.1f} {dy})">{c}<path d="{body}"/></g>'
    return f'''<g clip-path="url(#nadPrzodem)">
      <g transform="translate(0 {DY})">{ksztalt(-8, NOC2)}
      {ksztalt(0, NOC)}</g>
      <rect x="420" y="{FR - T - 14}" width="240" height="14" fill="{NOC3}"/>
    </g>'''


def ksiezyc(cx, cy, r):
    return f'''<mask id="sierp"><rect x="0" y="0" width="1080" height="{H}" fill="#fff"/>
      <circle cx="{cx + r * 0.42}" cy="{cy - r * 0.26}" r="{r * 0.86}" fill="#000"/></mask>
    <circle cx="{cx}" cy="{cy}" r="{r * 1.7}" fill="{NOC2}" fill-opacity="0.7"/>
    <circle cx="{cx}" cy="{cy}" r="{r}" fill="{GOLD}" mask="url(#sierp)"/>'''


def gwiazdka(x, y, r, fill=GOLD):
    k = r * 0.18
    return (f'<path d="M{x} {y - r} Q {x + k} {y - k} {x + r} {y} Q {x + k} {y + k} {x} {y + r} '
            f'Q {x - k} {y + k} {x - r} {y} Q {x - k} {y - k} {x} {y - r} Z" fill="{fill}"/>')


def platek(x, y, r, kat=0, kolor=CREAM, sw=2.6):
    out = []
    for i in range(3):
        a = math.radians(kat + i * 60)
        dx, dy = r * math.cos(a), r * math.sin(a)
        out.append(f'<line x1="{x - dx:.1f}" y1="{y - dy:.1f}" x2="{x + dx:.1f}" y2="{y + dy:.1f}"/>')
    for i in range(6):  # małe rozgałęzienia na końcach
        a = math.radians(kat + i * 60)
        px, py = x + r * 0.6 * math.cos(a), y + r * 0.6 * math.sin(a)
        for s in (-1, 1):
            b = a + s * math.radians(45)
            out.append(f'<line x1="{px:.1f}" y1="{py:.1f}" x2="{px + r * 0.32 * math.cos(b):.1f}" y2="{py + r * 0.32 * math.sin(b):.1f}"/>')
    return f'<g stroke="{kolor}" stroke-width="{sw}" stroke-linecap="round">{"".join(out)}</g>'


def niebo():
    s = [ksiezyc(470, 176, 50)]
    s += [gwiazdka(x, y, r) for x, y, r in ((604, 112, 15), (382, 262, 10), (690, 236, 10), (578, 214, 7), (640, 300, 6))]
    s += [f'<circle cx="{x}" cy="{y}" r="2.6" fill="{CREAM}"/>' for x, y in ((390, 214), (540, 80), (668, 168), (470, 300), (620, 170), (712, 280), (540, 250), (420, 316))]
    s += [platek(x, y, r, k) for x, y, r, k in ((560, 290, 12, 10), (452, 340, 9, 25), (636, 344, 10, 0), (540, 360, 7, 15), (366, 292, 8, 30), (726, 262, 7, 0))]
    return f'<g clip-path="url(#nadPrzodem)"><g transform="translate(0 {DY})">{"".join(s)}</g></g>'


def snieg_poza():
    """Płatki, które wypadły z nieba: na czerwieni kremowe, na kremie w jasnym granacie."""
    s = [platek(x, y, r, k) for x, y, r, k in ((690, 470, 10, 5), (395, 560, 8, 20))]
    s += [platek(x, y, r, k, "#9AA3C6", 3) for x, y, r, k in ((262, 330, 12, 0), (300, 470, 10, 20), (868, 386, 11, 15), (810, 530, 9, 30))]
    return "".join(s)


def wnetrze():
    bx0, bx1 = X0 + WC, X1 - WC
    ix0, ix1 = bx0 + T, bx1 - T
    fx0, fx1 = X0 + T, X1 - T
    top = BR + T
    return f'''<path d="M{X0} {FR} L {bx0} {BR} L {bx1} {BR} L {X1} {FR} Z" fill="{RED2}"/>
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix1} {top} L {fx1} {FR - T} Z" fill="#6E0A16"/>'''


def czapa(xa, xb, n=4):
    """Śnieg na górnej krawędzi wieka: zaokrąglony wierzch, falisty dół (cień + biel)."""
    w = (xb - xa) / n
    d = f"M{xa} 6 Q {xa} -9 {xa + 16} -9 L {xb - 16} -9 Q {xb} -9 {xb} 6"
    for i in range(n, 0, -1):
        l = xa + w * (i - 1)
        d += f" Q {l + w / 2:.1f} {13 + (i % 2) * 3} {l:.1f} 6"
    d += " Z"
    return f'<path d="{d}" fill="{SNIEG2}" transform="translate(0 3)"/><path d="{d}" fill="{CREAM}"/>'


def wieko():
    x0, y0 = LCX - LW / 2, LCY - LH / 2
    return f'''<g transform="rotate({KAT} {LCX} {LCY}) translate({x0} {y0})">
      <rect x="0" y="0" width="{LW}" height="{LH}" rx="6" fill="{RED}"/>
      <rect x="0" y="{LH - 12}" width="{LW}" height="12" fill="{RED2}"/>
      <rect x="{LW / 2 - 28}" y="0" width="56" height="{LH}" fill="{GOLD}"/>
      {czapa(4, LW / 2 - 30, 3)}
      {czapa(LW / 2 + 30, LW - 4, 3)}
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
    {chmura()}
    {niebo()}
    <rect x="{X0}" y="{FR}" width="{X1 - X0}" height="{GROUND - FR}" fill="{RED}"/>
    {zawieszka()}
    {wieko()}
    {snieg_poza()}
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


for nazwa, klasa in (("pudlo-3-9x16.html", "s916"), ("pudlo-3-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
