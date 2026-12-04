#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Prezent”, interpretacja dźwięku 1: „Głośnik w prezencie”.
Przed pudełkiem stoi płaski głośnik samochodowy przewiązany wstążką jak prezent; membrana spokojna.
Użycie: python3 zrob.py [prefiks_media]  ->  dzwiek-1-9x16.html (1080×1920) i dzwiek-1-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#F5C542", "#D9A928", "#FFFAF2"
INK2, INK3 = "#3A2727", "#4D3636"  # jaśniejsze odcienie tuszu: resor i membrana
GROUND = 560  # linia podłoża w układzie ilustracji (viewBox 1080×600)

# pudełko (za głośnikiem, po prawej)
BX0, BX1, BTOP, LID = 548, 888, 206, 130
BCX = (BX0 + BX1) // 2
RIB = 396  # środek poziomej wstążki pudełka

# głośnik (z przodu, po lewej, stoi na podłożu)
SCX, SR = 412, 165
SCY = GROUND - SR


def kokarda(cx, cy, s):
    """Kokarda z oryginału (środek 540,104) przeniesiona do (cx, cy) w skali s."""
    return f'''<g transform="translate({cx} {cy}) scale({s}) translate(-540 -104)">
      <path d="M524 110 L 474 172 L 491 168 L 495 186 L 542 122 Z" fill="{GOLD2}"/>
      <path d="M556 110 L 606 172 L 589 168 L 585 186 L 538 122 Z" fill="{GOLD2}"/>
      <path d="M540 104 C 480 30 392 34 400 88 C 406 124 486 124 540 104 Z" fill="{GOLD}"/>
      <path d="M540 104 C 600 30 688 34 680 88 C 674 124 594 124 540 104 Z" fill="{GOLD}"/>
      <path d="M540 104 C 500 72 452 66 432 84 C 470 96 506 104 540 104 Z" fill="{GOLD2}"/>
      <path d="M540 104 C 580 72 628 66 648 84 C 610 96 574 104 540 104 Z" fill="{GOLD2}"/>
      <rect x="518" y="84" width="44" height="40" rx="10" fill="{GOLD}"/>
    </g>'''


def pudelko():
    w = 48
    return f'''<rect x="{BX0}" y="{BTOP}" width="{BX1 - BX0}" height="{GROUND - BTOP}" fill="{RED}"/>
    <rect x="{BX0}" y="{BTOP}" width="{BX1 - BX0}" height="14" fill="{RED2}"/>
    <rect x="{BX0 - 18}" y="{LID}" width="{BX1 - BX0 + 36}" height="{BTOP - LID + 2}" rx="6" fill="{RED}"/>
    <rect x="{BCX - w // 2}" y="{LID}" width="{w}" height="{GROUND - LID}" fill="{GOLD}"/>
    <rect x="{BX0}" y="{RIB - w // 2}" width="{BX1 - BX0}" height="{w}" fill="{GOLD}"/>
    {kokarda(BCX, LID - 4, 0.82)}'''


def zawieszka():
    # zawieszka z oryginału, mniejsza, wisi na kokardzie pudełka
    s, hx, hy = 0.84, BCX, 246
    return f'''<path d="M{BCX + 1} {LID + 6} L {BCX + 1} {hy}" stroke="{RED2}" stroke-width="3" stroke-linecap="round"/>
    <g transform="translate({hx} {hy}) scale({s}) translate(-540 -252)"><g transform="rotate(-4 540 236)">
      <path d="M396 262 L 430 224 L 650 224 L 684 262 L 684 474 Q 684 486 672 486 L 408 486 Q 396 486 396 474 Z" fill="{CREAM}"/>
      <circle cx="540" cy="252" r="10" fill="{RED}"/>
      <text x="540" y="384" text-anchor="middle" font-family="Inter" font-weight="600" font-size="98" fill="{RED}" letter-spacing="-4">−10%</text>
      <line x1="450" y1="414" x2="630" y2="414" stroke="{RED}" stroke-width="2"/>
      <text x="540" y="458" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="22" letter-spacing="4">KOD </tspan><tspan font-weight="600" font-size="34" letter-spacing="3">ŚWIĘTA</tspan></text>
    </g></g>
    <path d="M{BCX + 1} {LID + 6} L {BCX + 1} {hy}" stroke="{RED2}" stroke-width="3" stroke-linecap="round"/>'''


def glosnik():
    cx, cy, R = SCX, SCY, SR
    rs, rc, rk = R - 30, R - 52, 44  # resor, membrana, kopułka
    w = 40
    otw = "".join(
        f'<circle cx="{cx + (R - 15) * math.cos(math.radians(a)):.1f}" cy="{cy + (R - 15) * math.sin(math.radians(a)):.1f}" r="6" fill="{CREAM}" fill-opacity="0.22"/>'
        for a in (45, 135, 225, 315))
    pierscienie = "".join(
        f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="{INK3}" stroke-width="2"/>' for r in (rc - 22, rc - 44))
    # cień wstążki tam, gdzie chowa się pod resor
    cien = f'<circle cx="{cx}" cy="{cy}" r="{rs + 7}" fill="none" stroke="{GOLD2}" stroke-width="14"/>'
    return f'''<defs><clipPath id="kosz"><circle cx="{cx}" cy="{cy}" r="{R}"/></clipPath>
      <clipPath id="wst"><rect x="{cx - w // 2}" y="{cy - R}" width="{w}" height="{2 * R}"/><rect x="{cx - R}" y="{cy - w // 2}" width="{2 * R}" height="{w}"/></clipPath></defs>
    <circle cx="{cx}" cy="{cy}" r="{R}" fill="{INK}"/>
    {otw}
    <!-- wstążka przewiązana przez kosz, chowa się pod resorem -->
    <g clip-path="url(#kosz)">
      <rect x="{cx - w // 2}" y="{cy - R}" width="{w}" height="{2 * R}" fill="{GOLD}"/>
      <rect x="{cx - R}" y="{cy - w // 2}" width="{2 * R}" height="{w}" fill="{GOLD}"/>
      <g clip-path="url(#wst)">{cien}</g>
    </g>
    <!-- resor (gumowy pierścień) z odblaskiem -->
    <circle cx="{cx}" cy="{cy}" r="{rs}" fill="{INK3}"/>
    <path d="M{cx - (rs - 11) * math.cos(math.radians(30)):.1f} {cy - (rs - 11) * math.sin(math.radians(30)):.1f} A {rs - 11} {rs - 11} 0 0 1 {cx - (rs - 11) * math.cos(math.radians(80)):.1f} {cy - (rs - 11) * math.sin(math.radians(80)):.1f}" stroke="{CREAM}" stroke-opacity="0.28" stroke-width="6" fill="none" stroke-linecap="round"/>
    <!-- membrana: spokojna, równe pierścienie -->
    <circle cx="{cx}" cy="{cy}" r="{rc}" fill="{INK2}"/>
    {pierscienie}
    <circle cx="{cx}" cy="{cy}" r="{rk}" fill="{INK}"/>
    <path d="M{cx - 26} {cy - 14} A 30 30 0 0 1 {cx + 6} {cy - 30}" stroke="{CREAM}" stroke-opacity="0.35" stroke-width="5" fill="none" stroke-linecap="round"/>
    {kokarda(cx, cy - R + 4, 0.62)}'''


def cisza(x, y):
    """Mały znak ciszy obok głośnika: dwa łuki dźwięku (środek w x, y, otwarte w stronę głośnika), przekreślone."""
    luki = "".join(
        f'<path d="M{x - r * 0.5:.1f} {y - r * 0.866:.1f} A {r} {r} 0 0 0 {x - r * 0.5:.1f} {y + r * 0.866:.1f}"/>' for r in (24, 48))
    return f'''<g stroke="{INK}" stroke-width="7" fill="none" stroke-linecap="round">{luki}
      <path d="M{x - 64} {y - 44} L {x - 4} {y + 44}" stroke="{RED}"/>
    </g>'''


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 600">
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    {pudelko()}
    {zawieszka()}
    {glosnik()}
    {cisza(SCX - SR - 22, SCY)}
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


for nazwa, klasa in (("dzwiek-1-9x16.html", "s916"), ("dzwiek-1-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
