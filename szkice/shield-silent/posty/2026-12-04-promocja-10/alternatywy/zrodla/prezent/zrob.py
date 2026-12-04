#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Prezent”: jedno źródło, dwa formaty.
Użycie: python3 zrob.py [prefiks_media]  ->  prezent-9x16.html (1080×1920) i prezent-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#F5C542", "#D9A928", "#FFFAF2"
GROUND = 560  # linia podłoża w układzie ilustracji (viewBox 1080×600)


RIB = 400  # środek poziomej wstążki


def fala(x0, kier, okres=56, cykle=3, amp=48, prosta=22, y=RIB):
    """Fala dźwięku od krawędzi (x0) w stronę pudełka (kier = +1 w prawo, -1 w lewo):
    pełne cykle gasnące do zera, potem prosty odcinek, który dochodzi do zwężenia wstążki."""
    dl = okres * cykle
    n = 300
    pkt = []
    for i in range(n + 1):
        t = i / n
        a = amp * (1 - t) ** 1.25
        yy = y - a * math.sin(2 * math.pi * cykle * t)
        pkt.append(f"{x0 + kier * dl * t:.1f} {yy:.1f}")
    pkt.append(f"{x0 + kier * (dl + prosta):.1f} {y:.1f}")
    return "M" + " L ".join(pkt), x0 + kier * (dl + prosta)


def fale_dzwieku():
    out = []
    for x0, kier, krawedz in ((80, 1, 320), (1000, -1, 760)):
        d, xk = fala(x0, kier)
        out.append(f'<path d="{d}" stroke="{GOLD}" stroke-width="12" fill="none" stroke-linecap="round" stroke-linejoin="round"/>')
        # wstążka zwęża się z 56 px do grubości fali
        m = (krawedz - xk) * 0.55  # łagodne, wklęsłe zwężenie zamiast ostrego klina
        out.append(f'<path d="M{xk:.1f} {RIB - 6} C {xk + m:.1f} {RIB - 6} {krawedz - m:.1f} {RIB - 28} {krawedz} {RIB - 28} '
                   f'L {krawedz} {RIB + 28} C {krawedz - m:.1f} {RIB + 28} {xk + m:.1f} {RIB + 6} {xk:.1f} {RIB + 6} Z" fill="{GOLD}"/>')
    return "\n    ".join(out)


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 600">
    <!-- hałas z zewnątrz: fala gaśnie i przechodzi w prostą wstążkę na pudełku -->
    {fale_dzwieku()}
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


for nazwa, klasa in (("prezent-9x16.html", "s916"), ("prezent-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
