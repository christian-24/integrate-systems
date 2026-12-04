#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Prezent” z onomatopejami hałasu (dzwiek-6): jedno źródło, dwa formaty.
Użycie: python3 zrob.py [prefiks_media]  ->  prezent-9x16.html (1080×1920) i prezent-4x5.html (1080×1350) obok skryptu."""
import os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#F5C542", "#D9A928", "#FFFAF2"
GROUND = 560  # linia podłoża w układzie ilustracji (viewBox 1080×600)


# Hałas z zewnątrz: komiksowe napisy z auta po obu stronach pudełka. Najdalej duże i pełne,
# bliżej pudełka coraz mniejsze i bledsze, przy samym pudełku tylko „…”.
# (tekst, środek x, linia bazowa y, rozmiar, krycie, obrót)
HALAS = [
    ("BRUM",   200,  82, 72, 1.00, -9),
    ("SZSZSZ", 208, 222, 44, 0.50,  5),
    ("STUK",   240, 330, 28, 0.28, -4),
    ("BRZĘK",  880, 100, 60, 1.00,  8),
    ("DUDUDU", 866, 236, 40, 0.50, -5),
    ("WRRR",   840, 338, 26, 0.28,  4),
]
# krótkie kreski akcentu przy najgłośniejszych napisach, od strony zewnętrznej (x1, y1, x2, y2)
KRESKI = [(60, 24, 80, 42), (46, 64, 70, 66), (78, 4, 88, 26),
          (1020, 46, 1002, 60), (1030, 92, 1008, 92), (998, 12, 990, 34)]
CISZA = [(282, 410), (798, 410)]  # „…” przy bokach pudełka, na wysokości wstążki


def halas():
    out = []
    for t, x, y, fs, op, rot in HALAS:
        txt = (f'text-anchor="middle" font-family="Inter" font-weight="600" font-size="{fs}" '
               f'letter-spacing="{-fs * 0.02:.1f}"')
        g = [f'<g transform="rotate({rot} {x} {y})">']
        if op == 1.0:  # najgłośniejsze: komiksowy przesunięty cień w czerwieni
            g.append(f'<text x="{x + 4}" y="{y + 4}" {txt} fill="{RED}">{t}</text>')
        g.append(f'<text x="{x}" y="{y}" {txt} fill="{INK}" fill-opacity="{op}">{t}</text>')
        g.append('</g>')
        out.append("".join(g))
    for x1, y1, x2, y2 in KRESKI:
        out.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{INK}" stroke-width="5" stroke-linecap="round"/>')
    for x, y in CISZA:
        out.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Inter" font-weight="600" font-size="44" '
                   f'fill="{INK}" fill-opacity="0.4">…</text>')
    return "\n    ".join(out)


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 600">
    <!-- hałas z zewnątrz: napisy cichną w stronę pudełka -->
    {halas()}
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
