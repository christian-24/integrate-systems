#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Prezent”, motyw dźwięku nr 2: „Tryb wyciszenia”.
Supeł kokardy to okrągły medalion ze znakiem wyciszenia (głośnik z przekreśleniem, jak na telefonie).
Użycie: python3 zrob.py [prefiks_media]  ->  dzwiek-2-9x16.html (1080×1920) i dzwiek-2-4x5.html (1080×1350) obok skryptu."""
import os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#F5C542", "#D9A928", "#FFFAF2"
GROUND = 560  # linia podłoża w układzie ilustracji (viewBox 1080×600)

MX, MY, MR = 540, 96, 56  # środek i promień medalionu w supełku kokardy


def wyciszenie(kolor=RED, tlo=CREAM, s=1.0):
    """Znak „wyciszone”: głośnik i znak × obok (jak przycisk wyciszenia); rysowany w układzie (0,0), skala s."""
    return f'''<g transform="translate({MX + 3} {MY}) scale({s})">
      <path d="M-29 -10 L -18 -10 L 1 -26 L 1 26 L -18 10 L -29 10 Q -32 10 -32 7 L -32 -7 Q -32 -10 -29 -10 Z" fill="{kolor}" stroke="{kolor}" stroke-width="2" stroke-linejoin="round"/>
      <path d="M13 -10 L 31 10 M 31 -10 L 13 10" stroke="{kolor}" stroke-width="6" fill="none" stroke-linecap="round"/>
    </g>'''


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 600">
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    <!-- pudełko: korpus, cień pod wiekiem, wieko -->
    <rect x="320" y="190" width="440" height="370" fill="{RED}"/>
    <rect x="320" y="190" width="440" height="16" fill="{RED2}"/>
    <rect x="300" y="110" width="480" height="84" rx="6" fill="{RED}"/>
    <!-- wstążka: pion, poziom na korpusie -->
    <rect x="512" y="110" width="56" height="450" fill="{GOLD}"/>
    <rect x="320" y="372" width="440" height="56" fill="{GOLD}"/>
    <!-- kokarda: końce wstążki, pętle -->
    <path d="M524 110 L 474 172 L 491 168 L 495 186 L 542 122 Z" fill="{GOLD2}"/>
    <path d="M556 110 L 606 172 L 589 168 L 585 186 L 538 122 Z" fill="{GOLD2}"/>
    <g transform="translate(540 104) scale(1.25) translate(-540 -104)">
      <path d="M540 104 C 480 30 392 34 400 88 C 406 124 486 124 540 104 Z" fill="{GOLD}"/>
      <path d="M540 104 C 600 30 688 34 680 88 C 674 124 594 124 540 104 Z" fill="{GOLD}"/>
      <path d="M540 104 C 500 72 452 66 432 84 C 470 96 506 104 540 104 Z" fill="{GOLD2}"/>
      <path d="M540 104 C 580 72 628 66 648 84 C 610 96 574 104 540 104 Z" fill="{GOLD2}"/>
    </g>
    <!-- supeł: medalion ze znakiem wyciszenia -->
    <circle cx="{MX}" cy="{MY}" r="{MR + 7}" fill="{GOLD}" stroke="{GOLD2}" stroke-width="2.5"/>
    <circle cx="{MX}" cy="{MY}" r="{MR}" fill="{CREAM}"/>
    {wyciszenie(s=1.25)}
    <!-- zawieszka -->
    <g transform="rotate(-4 540 236)">
      <path d="M396 262 L 430 224 L 650 224 L 684 262 L 684 474 Q 684 486 672 486 L 408 486 Q 396 486 396 474 Z" fill="{CREAM}"/>
      <circle cx="540" cy="252" r="10" fill="{RED}"/>
      <text x="540" y="384" text-anchor="middle" font-family="Inter" font-weight="600" font-size="98" fill="{RED}" letter-spacing="-4">−10%</text>
      <line x1="450" y1="414" x2="630" y2="414" stroke="{RED}" stroke-width="2"/>
      <text x="540" y="458" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="22" letter-spacing="4">KOD </tspan><tspan font-weight="600" font-size="34" letter-spacing="3">ŚWIĘTA</tspan></text>
    </g>
    <path d="M541 {MY + MR + 8} L 541 252" stroke="{RED2}" stroke-width="3" stroke-linecap="round"/>
  </svg>'''


def strona(klasa):
    return f'''<!doctype html>
<html lang="pl"><head><meta charset="utf-8"><link rel="stylesheet" href="dzwiek-2.css"></head>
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


for nazwa, klasa in (("dzwiek-2-9x16.html", "s916"), ("dzwiek-2-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
