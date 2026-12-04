#!/usr/bin/env python3
"""Shield & Silent, promocja -10%, „Otwarte pudło” N=2: „Śpiący kot”. Jedno źródło, dwa formaty.
Z otwartego prezentu wystaje zwinięty w kłębek rudy kot (odcienie złota): śpi z głową na krawędzi pudła,
łapki zwisają przez krawędź i trzymają sznurek zawieszki, ogon zwisa po prawej, nad głową „z z z”.
Przekaz: tak cicho, że kot śpi w prezencie.
Użycie: python3 zrob.py [prefiks_media]  ->  pudlo-2-9x16.html (1080×1920) i pudlo-2-4x5.html (1080×1350) obok skryptu."""
import math, os, sys

MEDIA = sys.argv[1] if len(sys.argv) > 1 else "../../../../../media/"
TU = os.path.dirname(os.path.abspath(__file__))

INK, RED, RED2, RED3, GOLD, GOLD2, CREAM = "#2A1A1A", "#D7192B", "#A80F1E", "#6E0A15", "#F5C542", "#D9A928", "#FFFAF2"
# kot rudy w złocie: sierść, cień, pręgi, jasny pyszczek
KOT, KOT2, KOT3, KOTJ = "#F5C542", "#E2AE2C", "#C2871A", "#FFF0CC"
GROUND = 590  # linia podłoża w układzie ilustracji (viewBox 1080×630)

# korpus (widok z przodu, lekko z góry): przód X0..X1, krawędź przednia FR, tylna krawędź otworu BR
X0, X1, FR, BR, WC = 320, 760, 352, 222, 36
T = 9  # grubość ścianki pudełka widoczna na krawędziach
# wieko: prostokąt przed obrotem i kąt przechyłu wokół prawego dolnego rogu
LX0, LX1, LY0, LY1, KAT = 300, 780, 124, 196, 5
TAG_X, TAG_Y, TAG_SK = 556, 394, 0.76  # otwór zawieszki i skala zawieszki z oryginału


def po_obrocie(x, y):
    """Punkt wieka po przechyleniu (rotate KAT wokół LX1, LY1)."""
    a = math.radians(KAT)
    dx, dy = x - LX1, y - LY1
    return LX1 + dx * math.cos(a) - dy * math.sin(a), LY1 + dx * math.sin(a) + dy * math.cos(a)


def wnetrze():
    """Otwór pudełka: krawędzie ścianek i ciemne wnętrze (bez wyściółki)."""
    bx0, bx1 = X0 + WC, X1 - WC
    ix0, ix1 = bx0 + T, bx1 - T
    fx0, fx1 = X0 + T, X1 - T
    top = BR + T
    return f'''<path d="M{X0} {FR} L {bx0} {BR} L {bx1} {BR} L {X1} {FR} Z" fill="{RED2}"/>
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix1} {top} L {fx1} {FR - T} Z" fill="{RED3}"/>
    <path d="M{fx0} {FR - T} L {ix0} {top} L {ix0} {FR - T} Z" fill="#000" fill-opacity="0.18"/>
    <path d="M{fx1} {FR - T} L {ix1} {top} L {ix1} {FR - T} Z" fill="#000" fill-opacity="0.18"/>'''


def tulow():
    """Zwinięty tułów w pudełku (dół zasłania przednia ścianka)."""
    return f'''<g>
      <path d="M402 360 C 404 262 500 214 596 214 C 690 214 744 262 744 360 Z" fill="{KOT}"/>
      <!-- cień po prawej i przy dnie -->
      <path d="M744 360 C 744 290 716 246 668 226 C 702 262 712 304 706 360 Z" fill="{KOT2}"/>
      <!-- tylna łapa (udo) -->
      <path d="M640 360 C 636 314 664 292 696 294 C 726 296 738 326 736 360 Z" fill="{KOT2}"/>
      <path d="M650 360 C 648 322 672 304 696 306 C 718 308 728 332 726 360 Z" fill="{KOT}"/>
      <!-- pręgi na grzbiecie -->
      <g stroke="{KOT3}" stroke-width="11" stroke-linecap="round" fill="none">
        <path d="M548 222 C 556 236 560 252 558 268"/>
        <path d="M598 216 C 606 232 610 250 606 268"/>
        <path d="M648 224 C 654 240 656 256 650 272"/>
        <path d="M694 246 C 696 258 694 270 688 280"/>
      </g>
    </g>'''


def ogon():
    """Ogon przewieszony przez prawą krawędź, zwisa po froncie, koniuszek podwinięty."""
    d = "M712 330 C 742 322 762 342 758 372 C 754 408 736 428 742 472"
    return f'''<g fill="none" stroke-linecap="round">
      <path d="{d}" stroke="{KOT}" stroke-width="27"/>
      <path d="{d}" stroke="{KOT3}" stroke-width="27" stroke-dasharray="0 34 9 22" stroke-linecap="butt"/>
      <path d="M739 446 C 738 456 740 464 742 472" stroke="{KOT3}" stroke-width="27"/>
    </g>'''


def glowa():
    """Głowa oparta brodą o przednią krawędź, oczy zamknięte."""
    return f'''<g transform="rotate(-7 452 318)">
      <!-- uszy -->
      <path d="M390 300 C 382 268 384 238 392 222 C 410 232 432 250 446 266 Z" fill="{KOT}"/>
      <path d="M400 282 C 396 262 397 246 400 236 C 412 244 424 254 432 264 Z" fill="{RED}" fill-opacity="0.45"/>
      <path d="M514 300 C 522 268 520 238 512 222 C 494 232 472 250 458 266 Z" fill="{KOT}"/>
      <path d="M504 282 C 508 262 507 246 504 236 C 492 244 480 254 472 264 Z" fill="{RED}" fill-opacity="0.45"/>
      <!-- głowa -->
      <ellipse cx="452" cy="318" rx="80" ry="60" fill="{KOT}"/>
      <path d="M372 322 C 378 352 410 378 452 378 C 494 378 526 352 532 322 C 518 346 488 362 452 362 C 416 362 386 346 372 322 Z" fill="{KOT2}"/>
      <!-- pręgi na czole -->
      <g stroke="{KOT3}" stroke-width="7" stroke-linecap="round">
        <path d="M440 266 L 443 284"/><path d="M452 262 L 452 282"/><path d="M464 266 L 461 284"/>
      </g>
      <!-- pyszczek -->
      <ellipse cx="438" cy="344" rx="20" ry="15" fill="{KOTJ}"/>
      <ellipse cx="466" cy="344" rx="20" ry="15" fill="{KOTJ}"/>
      <!-- zamknięte oczy -->
      <g stroke="{INK}" stroke-width="5" stroke-linecap="round" fill="none">
        <path d="M404 316 Q 418 328 432 316"/>
        <path d="M472 316 Q 486 328 500 316"/>
      </g>
      <!-- rumieńce -->
      <circle cx="402" cy="338" r="10" fill="{RED}" fill-opacity="0.28"/>
      <circle cx="502" cy="338" r="10" fill="{RED}" fill-opacity="0.28"/>
      <!-- nos i pyszczek -->
      <path d="M445 330 Q 452 326 459 330 L 452 338 Z" fill="{RED2}"/>
      <path d="M452 338 Q 450 346 442 346 M452 338 Q 454 346 462 346" stroke="{INK}" stroke-width="3" stroke-linecap="round" fill="none"/>
      <!-- wąsy -->
      <g stroke="{INK}" stroke-width="2" stroke-linecap="round" opacity="0.55">
        <path d="M414 344 L 370 338"/><path d="M414 351 L 372 356"/>
        <path d="M490 344 L 534 338"/><path d="M490 351 L 532 356"/>
      </g>
    </g>'''


def lapki():
    """Przednie łapki przewieszone przez krawędź (prawa trzyma sznurek zawieszki)."""
    out = []
    for cx, cy in ((546, 366), (590, 370)):
        out.append(f'''<path d="M{cx - 22} {FR - 18} L {cx - 22} {cy} A 22 18 0 0 0 {cx + 22} {cy} L {cx + 22} {FR - 18} Z" fill="{KOT}"/>
      <path d="M{cx + 22} {FR - 6} L {cx + 22} {cy} A 22 18 0 0 1 {cx + 4} {cy + 17} A 22 18 0 0 0 {cx + 14} {cy} L {cx + 14} {FR - 6} Z" fill="{KOT2}"/>
      <path d="M{cx - 7} {cy + 8} L {cx - 7} {cy + 17} M{cx + 7} {cy + 8} L {cx + 7} {cy + 17}" stroke="{KOT3}" stroke-width="4" stroke-linecap="round"/>''')
    return "\n      ".join(out)


def zzz():
    """Trzy „z” rosnące ukośnie w lewo w górę od głowy."""
    out = []
    for x, y, s, a in ((364, 220, 38, -8), (300, 196, 54, -12), (222, 158, 74, -16)):
        out.append(f'<text x="{x}" y="{y}" text-anchor="middle" font-family="Inter" font-weight="600" '
                   f'font-size="{s}" fill="{INK}" transform="rotate({a} {x} {y})">z</text>')
    return "\n    ".join(out)


def wieko():
    """Wieko uniesione i lekko przechylone, z wstążką i kokardą."""
    lx0, lx1, ly0, ly1 = LX0, LX1, LY0, LY1
    dy = ly0 - 110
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


def zawieszka(cx=TAG_X, cy=TAG_Y, sk=TAG_SK):
    """Zawieszka z oryginału (otwór w 540,252), przeskalowana."""
    return f'''<g transform="translate({cx} {cy}) scale({sk}) rotate(-4) translate(-540 -252)">
      <path d="M396 262 L 430 224 L 650 224 L 684 262 L 684 474 Q 684 486 672 486 L 408 486 Q 396 486 396 474 Z" fill="{CREAM}"/>
      <circle cx="540" cy="252" r="10" fill="{RED}"/>
      <text x="540" y="384" text-anchor="middle" font-family="Inter" font-weight="600" font-size="98" fill="{RED}" letter-spacing="-4">−10%</text>
      <line x1="450" y1="414" x2="630" y2="414" stroke="{RED}" stroke-width="2"/>
      <text x="540" y="458" text-anchor="middle" font-family="Inter" fill="{INK}"><tspan font-weight="500" font-size="22" letter-spacing="4">KOD </tspan><tspan font-weight="600" font-size="34" letter-spacing="3">ŚWIĘTA</tspan></text>
    </g>'''


def ilustracja():
    return f'''<svg class="gift" viewBox="0 0 1080 630">
    <line x1="80" y1="{GROUND}" x2="1000" y2="{GROUND}" stroke="{INK}" stroke-width="2"/>
    {wnetrze()}
    <!-- kot w pudełku -->
    {tulow()}
    <rect x="{X0}" y="{FR}" width="{X1 - X0}" height="{GROUND - FR}" fill="{RED}"/>
    <!-- cień pod brodą i łapkami na przedniej ściance -->
    <path d="M384 {FR} C 400 386 500 392 580 {FR} Z" fill="{RED2}" fill-opacity="0.55"/>
    <path d="M700 {FR} C 712 372 760 372 760 {FR} Z" fill="{RED2}" fill-opacity="0.55"/>
    {zawieszka()}
    <path d="M584 386 C 580 396 566 398 {TAG_X} {TAG_Y}" stroke="{RED2}" stroke-width="3" stroke-linecap="round"/>
    {ogon()}
    {lapki()}
    {glowa()}
    {wieko()}
    {zzz()}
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


for nazwa, klasa in (("pudlo-2-9x16.html", "s916"), ("pudlo-2-4x5.html", "s45")):
    with open(os.path.join(TU, nazwa), "w", encoding="utf-8") as f:
        f.write(strona(klasa))
