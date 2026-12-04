#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło” (pudło-10): „Głośnik jak klejnot”.
Czerwone pudło otwarte jak etui na biżuterię: wieko odchylone do tyłu, w środku kremowa satyna, na niej złoty głośnik
w widoku 3/4 (cienka linia, delikatne wypełnienie, połysk). Nad nim czerwone „−10%”, na złotej opasce pudła
„na wszystkie wygłuszenia”, z kokardy na rogu zwisa mała etykieta KOD ŚWIĘTA.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-10-9x16.html (1080×1920) i pudlo-10-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, RED3, GOLD, GOLD2, GOLD3, CREAM = ("#2A1A1A", "#D7192B", "#A80F1E", "#7E0A16",
                                                  "#F5C542", "#D9A928", "#B8861A", "#FFFAF2")
GOLD0, GOLD4 = "#FBE6A6", "#8A6212"          # jasny połysk i najciemniejsza linia złota
SAT1, SAT2, SAT3 = "#F6ECDB", "#EADBC1", "#DCC6A3"  # satyna: światło, ton, fałda
H = 640
GROUND = 616

# pudło: przód X0..X1 od FR do GROUND; otwór do tylnej krawędzi BR, zwężenie WC, grubość ścianki T
X0, X1, FR, BR, WC, T = 280, 800, 470, 386, 30, 10
# wieko odchylone do tyłu: dolna krawędź = tylna krawędź otworu, górna na LT, lekko szersze
LT, LWI = 262, 8
# opaska na przodzie
BY0, BY1 = 514, 572
# głośnik: środek lica, skala, obrót
SX, SY, SS, SROT = 524, 360, 1.13, -9
# „−10%”
PY, PS = 196, 170
MX0, MW, MT, TX = 350, 84, 19, 598


def gwiazdka(x, y, r, fill=GOLD, op=1):
    k = r * 0.16
    return (f'<path d="M{x} {y - r} Q {x + k} {y - k} {x + r} {y} Q {x + k} {y + k} {x} {y + r} '
            f'Q {x - k} {y + k} {x - r} {y} Q {x - k} {y - k} {x} {y - r} Z" fill="{fill}" opacity="{op}"/>')


def defs():
    return f'''<defs>
      <linearGradient id="satLid" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="{SAT2}"/><stop offset="0.35" stop-color="{SAT1}"/>
        <stop offset="0.5" stop-color="#FFFDF8"/><stop offset="0.65" stop-color="{SAT1}"/><stop offset="1" stop-color="{SAT2}"/></linearGradient>
      <linearGradient id="satBox" x1="0" y1="0" x2="0" y2="1">
        <stop offset="0" stop-color="{SAT2}"/><stop offset="1" stop-color="{SAT1}"/></linearGradient>
      <linearGradient id="zloto" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="#FFF3CC"/><stop offset="0.5" stop-color="{GOLD0}"/><stop offset="1" stop-color="{GOLD}"/></linearGradient>
      <linearGradient id="zlotoC" x1="0" y1="0" x2="1" y2="1">
        <stop offset="0" stop-color="{GOLD}"/><stop offset="0.6" stop-color="{GOLD0}"/><stop offset="1" stop-color="#FFF6DA"/></linearGradient>
      <radialGradient id="cap" cx="0.38" cy="0.35" r="0.7">
        <stop offset="0" stop-color="#FFF6D8"/><stop offset="0.5" stop-color="{GOLD}"/><stop offset="1" stop-color="{GOLD2}"/></radialGradient>
      <radialGradient id="halo"><stop offset="0" stop-color="{GOLD}" stop-opacity="0.42"/><stop offset="0.55" stop-color="{GOLD}" stop-opacity="0.12"/><stop offset="1" stop-color="{GOLD}" stop-opacity="0"/></radialGradient>
      <linearGradient id="dolPrzodu" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{RED2}" stop-opacity="0"/><stop offset="1" stop-color="{RED2}" stop-opacity="0.55"/></linearGradient>
      <filter id="mi" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="8"/></filter>
      <filter id="mi2" x="-30%" y="-30%" width="160%" height="160%"><feGaussianBlur stdDeviation="3"/></filter>
    </defs>'''


def wieko():
    """Wieko odchylone do tyłu: czerwona rama, wewnątrz satyna z połyskiem; kokarda nie tutaj (na rogu opaski)."""
    bx0, bx1 = X0 + WC, X1 - WC
    tx0, tx1 = bx0 - LWI, bx1 + LWI
    r = 14
    return f'''<path d="M{bx0} {BR} L {tx0} {LT} L {tx1} {LT} L {bx1} {BR} Z" fill="{RED}"/>
    <path d="M{bx0 + r - 3} {BR} L {tx0 + r - 2} {LT + r - 3} L {tx1 - r + 2} {LT + r - 3} L {bx1 - r + 3} {BR} Z" fill="{GOLD}"/>
    <path d="M{bx0 + r} {BR} L {tx0 + r + 1} {LT + r} L {tx1 - r - 1} {LT + r} L {bx1 - r} {BR} Z" fill="url(#satLid)"/>
    <path d="M{tx0 + r + 1} {LT + r} L {tx1 - r - 1} {LT + r} L {tx1 - r - 2} {LT + r + 7} L {tx0 + r + 2} {LT + r + 7} Z" fill="{SAT3}" opacity="0.6"/>
    <path d="M{tx0} {LT} L {tx1} {LT} L {tx1} {LT + 5} L {tx0} {LT + 5} Z" fill="{RED2}" opacity="0.5"/>
    {faldy_wieka(tx0 + r + 1, tx1 - r - 1, LT + r, BR)}'''


def faldy_wieka(a, b, y0, y1):
    """Plisowana satyna wewnątrz wieka: miękkie fałdy zbiegające się do środka dolnej krawędzi."""
    cx = (a + b) / 2
    out = []
    for i, f in enumerate((0.06, 0.2, 0.34, 0.66, 0.8, 0.94)):
        x = a + (b - a) * f
        bx = cx + (x - cx) * 0.28
        cxp = x + (bx - x) * 0.35
        out.append(f'<path d="M{x:.0f} {y0 + 2} Q {cxp:.0f} {(y0 + y1) / 2:.0f} {bx:.0f} {y1 - 2}" fill="none" stroke="{SAT3}" stroke-width="2.2" stroke-linecap="round" opacity="0.75"/>')
        out.append(f'<path d="M{x + 7:.0f} {y0 + 2} Q {cxp + 6:.0f} {(y0 + y1) / 2:.0f} {bx + 4:.0f} {y1 - 2}" fill="none" stroke="#FFFFFF" stroke-width="2.6" stroke-linecap="round" opacity="0.8"/>')
    return "".join(out)


def otwor():
    """Krawędź otworu (czerwona ścianka) i satynowa poduszka w środku."""
    bx0, bx1 = X0 + WC, X1 - WC
    ix0, ix1 = bx0 + T * 0.7, bx1 - T * 0.7
    fx0, fx1 = X0 + T, X1 - T
    return f'''<path d="M{X0} {FR} L {bx0} {BR} L {bx1} {BR} L {X1} {FR} Z" fill="{RED2}"/>
    <path d="M{fx0} {FR - 2} L {ix0} {BR + T - 2} L {ix1} {BR + T - 2} L {fx1} {FR - 2} Z" fill="url(#satBox)"/>'''


def satyna_przod():
    """Fałdy satyny wokół głośnika i warga satyny przed nim (głośnik leży „w gnieździe”)."""
    fx0, fx1 = X0 + T, X1 - T
    return f'''<path d="M{fx0} {FR - 2} C {fx0 + 60} {FR - 34} {SX - 150} {FR - 30} {SX - 70} {FR - 16}
        C {SX - 20} {FR - 8} {SX + 40} {FR - 10} {SX + 110} {FR - 26} C {SX + 170} {FR - 40} {fx1 - 50} {FR - 30} {fx1} {FR - 2} Z" fill="{SAT1}"/>
    <path d="M{fx0 + 30} {FR - 12} C {fx0 + 80} {FR - 34} {SX - 140} {FR - 30} {SX - 80} {FR - 20}" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity="0.9"/>
    <path d="M{SX + 120} {FR - 30} C {SX + 170} {FR - 42} {fx1 - 70} {FR - 32} {fx1 - 30} {FR - 12}" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity="0.9"/>
    <path d="M{SX - 60} {FR - 12} C {SX - 10} {FR - 4} {SX + 50} {FR - 6} {SX + 100} {FR - 18}" fill="none" stroke="{SAT3}" stroke-width="2" stroke-linecap="round"/>
    <path d="M{fx0 + 14} {FR - 20} C {fx0 + 40} {BR + 40} {fx0 + 70} {BR + 30} {fx0 + 120} {BR + 26}" fill="none" stroke="{SAT3}" stroke-width="2" stroke-linecap="round" opacity="0.8"/>
    <path d="M{fx1 - 14} {FR - 20} C {fx1 - 40} {BR + 40} {fx1 - 70} {BR + 30} {fx1 - 120} {BR + 26}" fill="none" stroke="{SAT3}" stroke-width="2" stroke-linecap="round" opacity="0.8"/>'''


def glosnik():
    """Głośnik w 3/4: lico zwrócone w lewo-przód, z tyłu kosz i magnes. Cienka złota linia + delikatne wypełnienie."""
    RX, RY, D = 66, 104, 12          # lico (elipsa) i grubość kołnierza
    sw = 1.7
    ln = f'stroke="{GOLD4}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"'
    # tył: magnes (walec) i płyta
    mx0, mx1, mry, mrx = 104, 136, 40, 14
    magnes = f'''<path d="M{mx0} {-mry} L {mx1} {-mry} A {mrx} {mry} 0 0 1 {mx1} {mry} L {mx0} {mry} Z" fill="{GOLD}" {ln}/>
      <ellipse cx="{mx1}" cy="0" rx="{mrx}" ry="{mry}" fill="{GOLD}" {ln}/>
      <path d="M{mx0 + 12} {-mry} L {mx0 + 12} {mry}" stroke="{GOLD3}" stroke-width="1.4" opacity="0.7"/>
      <path d="M{mx1 - 4} {-mry + 10} A {mrx - 4} {mry - 10} 0 0 1 {mx1 - 4} {mry - 10}" fill="none" stroke="{GOLD0}" stroke-width="2" opacity="0.8"/>'''
    # kosz: stożek od kołnierza do magnesu z okienkami
    kosz = f'''<path d="M{D} {-RY * 0.93} L {mx0} {-mry + 2} L {mx0} {mry - 2} L {D} {RY * 0.93} Z" fill="{GOLD0}" {ln}/>
      <path d="M{D + 18} {-RY * 0.7} L {mx0 - 14} {-mry + 10} L {mx0 - 14} {-8} L {D + 18} {-RY * 0.18} Z" fill="{GOLD}" stroke="{GOLD3}" stroke-width="1.3" stroke-linejoin="round"/>
      <path d="M{D + 18} {RY * 0.18} L {mx0 - 14} {8} L {mx0 - 14} {mry - 10} L {D + 18} {RY * 0.7} Z" fill="{GOLD}" stroke="{GOLD3}" stroke-width="1.3" stroke-linejoin="round"/>
      <path d="M{D + 6} {-RY * 0.9} L {mx0 - 4} {-mry + 4}" stroke="{GOLD0}" stroke-width="2.4" opacity="0.9" stroke-linecap="round"/>'''
    # kołnierz (grubość)
    kolnierz = f'''<path d="M0 {-RY} L {D} {-RY} A {RX} {RY} 0 0 1 {D} {RY} L 0 {RY} Z" fill="{GOLD}" {ln}/>'''
    # lico
    sruby = "".join(
        f'<ellipse cx="{RX * 0.88 * math.cos(a):.1f}" cy="{RY * 0.9 * math.sin(a):.1f}" rx="2.6" ry="3.6" fill="{GOLD3}"/>'
        for a in (math.radians(d) for d in (45, 135, 225, 315)))
    lico = f'''<ellipse cx="0" cy="0" rx="{RX}" ry="{RY}" fill="url(#zloto)" {ln}/>
      {sruby}
      <ellipse cx="0" cy="0" rx="{RX * 0.78:.1f}" ry="{RY * 0.8:.1f}" fill="#FFF6DA" {ln}/>
      <ellipse cx="1" cy="0" rx="{RX * 0.71:.1f}" ry="{RY * 0.73:.1f}" fill="none" stroke="{GOLD2}" stroke-width="1" opacity="0.8"/>
      <ellipse cx="2" cy="0" rx="{RX * 0.64:.1f}" ry="{RY * 0.66:.1f}" fill="url(#zlotoC)" {ln}/>
      <path d="M{-RX * 0.5:.1f} {-RY * 0.36:.1f} A {RX * 0.64:.1f} {RY * 0.66:.1f} 0 0 0 {-RX * 0.5:.1f} {RY * 0.36:.1f}" fill="none" stroke="{GOLD3}" stroke-width="5" opacity="0.35" stroke-linecap="round"/>
      <ellipse cx="5" cy="0" rx="{RX * 0.42:.1f}" ry="{RY * 0.44:.1f}" fill="none" stroke="{GOLD2}" stroke-width="1" opacity="0.8"/>
      <ellipse cx="7" cy="0" rx="{RX * 0.25:.1f}" ry="{RY * 0.26:.1f}" fill="url(#cap)" {ln}/>
      <ellipse cx="3" cy="-9" rx="4" ry="6" fill="#FFFFFF" opacity="0.85"/>
      {gwiazdka(-RX * 0.62, -RY * 0.62, 11, "#FFFFFF", 0.95)}
      <path d="M{-RX * 0.86:.1f} {-RY * 0.42:.1f} A {RX} {RY} 0 0 1 {-RX * 0.2:.1f} {-RY * 0.97:.1f}" fill="none" stroke="#FFFFFF" stroke-width="3" stroke-linecap="round" opacity="0.85"/>'''
    return f'''<g transform="translate({SX} {SY}) rotate({SROT}) scale({SS})">
      {magnes}{kosz}{kolnierz}{lico}
    </g>'''


def cien_glosnika():
    return f'<circle cx="{SX + 20}" cy="{SY - 10}" r="150" fill="url(#halo)"/>' + f'<ellipse cx="{SX + 40}" cy="{FR - 30}" rx="150" ry="26" fill="{SAT3}" opacity="0.8" filter="url(#mi)"/>'


def kokarda(x, y, s, kat):
    return f'''<g transform="translate({x} {y}) rotate({kat}) scale({s}) translate(-540 -110)">
        <path d="M524 110 L 474 172 L 491 168 L 495 186 L 542 122 Z" fill="{GOLD2}"/>
        <path d="M556 110 L 606 172 L 589 168 L 585 186 L 538 122 Z" fill="{GOLD2}"/>
        <path d="M540 104 C 480 30 392 34 400 88 C 406 124 486 124 540 104 Z" fill="{GOLD}"/>
        <path d="M540 104 C 600 30 688 34 680 88 C 674 124 594 124 540 104 Z" fill="{GOLD}"/>
        <path d="M540 104 C 500 72 452 66 432 84 C 470 96 506 104 540 104 Z" fill="{GOLD2}"/>
        <path d="M540 104 C 580 72 628 66 648 84 C 610 96 574 104 540 104 Z" fill="{GOLD2}"/>
        <rect x="518" y="84" width="44" height="40" rx="10" fill="{GOLD}"/>
      </g>'''


def front():
    """Przód pudła: czerwień, złota opaska z napisem, kokarda na lewym rogu, zawieszka KOD ŚWIĘTA."""
    ty = (BY0 + BY1) / 2
    kx, ky = X0 + 4, ty
    tagx, tagy = X0 - 104, ky + 40
    return f'''<rect x="{X0}" y="{FR}" width="{X1 - X0}" height="{GROUND - FR}" fill="{RED}"/>
    <rect x="{X0}" y="{FR}" width="{X1 - X0}" height="9" fill="{RED2}" opacity="0.55"/>
    <rect x="{X0}" y="{FR - 1}" width="{X1 - X0}" height="3" fill="{GOLD}"/>
    <rect x="{X0}" y="{GROUND - 30}" width="{X1 - X0}" height="30" fill="url(#dolPrzodu)"/>
    <rect x="{X0}" y="{BY0}" width="{X1 - X0}" height="{BY1 - BY0}" fill="{GOLD}"/>
    <rect x="{X0}" y="{BY0}" width="{X1 - X0}" height="6" fill="{GOLD0}" opacity="0.8"/>
    <rect x="{X0}" y="{BY1 - 7}" width="{X1 - X0}" height="7" fill="{GOLD2}"/>
    <text x="{(X0 + X1) / 2 + 36}" y="{ty + 12}" text-anchor="middle" font-family="Playfair Display" font-style="italic" font-weight="400" font-size="35" fill="{RED3}">na wszystkie wygłuszenia</text>
    <path d="M{kx - 2} {ky + 4} C {kx - 10} {ky + 20} {tagx + 86} {tagy - 22} {tagx + 74} {tagy - 8}" fill="none" stroke="{GOLD3}" stroke-width="2"/>
    <g transform="translate({tagx} {tagy}) rotate(5)">
      <path d="M-86 -24 L 70 -24 L 92 0 L 70 24 L -86 24 Q -92 24 -92 18 L -92 -18 Q -92 -24 -86 -24 Z" fill="{CREAM}" stroke="{GOLD3}" stroke-width="1.6"/>
      <circle cx="74" cy="0" r="4.5" fill="none" stroke="{GOLD3}" stroke-width="1.6"/>
      <text x="-10" y="9" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="14" letter-spacing="2.5">KOD </tspan><tspan font-weight="600" font-size="24" letter-spacing="2">ŚWIĘTA</tspan></text>
    </g>
    {kokarda(kx, ky, 0.5, -12)}'''


def rabat():
    return f'''<rect x="{MX0}" y="{PY - PS * 0.30:.0f}" width="{MW}" height="{MT}" fill="{RED}"/>
    <text x="{TX}" y="{PY}" text-anchor="middle" font-family="Playfair Display" font-weight="600" font-size="{PS}" letter-spacing="-2" fill="{RED}">10%</text>'''


def blyski():
    return (gwiazdka(SX - 92, SY - 98, 13, GOLD) + gwiazdka(SX + 170, SY - 70, 9, GOLD) +
            gwiazdka(SX - 132, SY + 10, 7, GOLD2) + gwiazdka(SX + 60, SY - 128, 7, GOLD) +
            gwiazdka(822, 140, 10, GOLD) + gwiazdka(256, 92, 8, GOLD))


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 {H}">
    {defs()}
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    {rabat()}
    {wieko()}
    {otwor()}
    {cien_glosnika()}
    {glosnik()}
    {satyna_przod()}
    {front()}
    {blyski()}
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
  <div class="url">shieldnsilent.pl/promocja</div>
</div></div>
</body></html>
'''


for nazwa, klasa in (("pudlo-10-9x16.html", "s916"), ("pudlo-10-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
