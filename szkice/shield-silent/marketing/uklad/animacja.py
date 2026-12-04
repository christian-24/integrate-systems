#!/usr/bin/env python3
"""Animowane pętle Shield & Silent z rysunku marki: HTML + SVG (ruch w JS: draw(t)), klatki z Playwright, MP4 z ffmpeg.
Użycie (Python z Playwright, na serwerze /home/agent/narzedzia/pw/bin/python):
  animacja.py <fale|warstwy> <folder posta>
Nowa animacja: wpis w ANIM (rysunek bazowy z marketing/wzory/animacje/, tekst, warstwy SVG we współrzędnych
rysunku 1536×1024 i funkcja draw(t) w JS); opis w marketing/wyglad-grafik.md, „Animacje”.
Wynik: film.mp4 (1080×1920, Reels i Story) i film-4x5.mp4 (1080×1350), 30 kl./s, cicha ścieżka dźwięku,
źródła w <folder>/zrodla/ (animacja.html, rysunek, plansza-logo.mp4).
Na końcu filmu plansza z logo z Dysku (Marketing/shield_silent_end_card.mp4): z media/logo/, a gdy jej tam nie ma,
z <folder>/zrodla/plansza-logo.mp4; przenikanie z ostatnią klatką animacji."""
import os
import shutil
import subprocess
import sys

from playwright.sync_api import sync_playwright

UKLAD = os.path.dirname(os.path.abspath(__file__))
RYS = os.path.join(os.path.dirname(UKLAD), "wzory", "animacje") + os.sep   # rysunki bazowe bez złota
FPS = 30
# Plansza z logo (1080×1920, 5 s; logo do 1 s, kontakt do 2,5 s): od KONIEC_OD s planszy przez KONIEC_S s.
KONIEC_OD, KONIEC_S, PRZENIKANIE = 1.0, 2.5, 0.4

LOGO = ('<svg viewBox="285 222 510 593" width="47" height="54"><defs><filter id="g" color-interpolation-filters="sRGB">'
        '<feColorMatrix type="matrix" values="0 0 0 0 0.11  0 0 0 0 0.11  0 0 0 0 0.11  1.2 2.3 0.5 0 -0.45"/></filter>'
        '</defs><image href="%s" x="0" y="0" width="1080" height="1080" filter="url(#g)"/></svg>')

ANIM = {
    "fale": {
        "img": "auto-z-boku.png", "seconds": 8,
        "copy": ("Wygłuszanie", "Hałas wchodzi przez", "nadkola i drzwi.", "Mata tłumi go tam, gdzie wchodzi."),
        "svg": """
<defs>
 <pattern id="h" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
  <line x1="0" y1="0" x2="0" y2="14" stroke="#9A7B4F" stroke-width="2.2"/></pattern>
 <clipPath id="wipe"><rect id="wr" x="250" y="380" width="0" height="420"/></clipPath>
</defs>
<g id="mat" clip-path="url(#wipe)">
 <path d="M 262 665 A 138 138 0 0 1 538 665 L 514 665 A 114 114 0 0 0 286 665 Z" fill="rgba(154,123,79,.22)"/>
 <path d="M 262 665 A 138 138 0 0 1 538 665 L 514 665 A 114 114 0 0 0 286 665 Z" fill="url(#h)" stroke="#9A7B4F" stroke-width="3"/>
 <path d="M 548 482 L 850 468 L 848 668 L 556 676 Z" fill="rgba(154,123,79,.10)"/>
 <path d="M 548 482 L 850 468 L 848 668 L 556 676 Z" fill="url(#h)" stroke="#9A7B4F" stroke-width="2"/>
</g>
<g id="waves"></g>
<g font-family="Inter" font-weight="600" font-size="34" letter-spacing="7" fill="#9A7B4F">
 <text id="l1" x="330" y="500">NADKOLE</text><text id="l2" x="640" y="440">DRZWI</text>
 <text id="l3" x="560" y="740" opacity="0">MATA</text></g>
""",
        "js": """
const W=document.getElementById('waves'),NS='http://www.w3.org/2000/svg';
const arcs=[];for(const k of ['n','d'])for(let i=0;i<4;i++){const p=document.createElementNS(NS,k=='n'?'path':'circle');
 p.setAttribute('fill','none');p.setAttribute('stroke','#9A7B4F');p.setAttribute('stroke-linecap','round');W.appendChild(p);arcs.push([k,i,p])}
function arc(x,y,r,a0,a1){const f=a=>[x+r*Math.cos(a*Math.PI/180),y+r*Math.sin(a*Math.PI/180)],p=f(a0),q=f(a1);
 return 'M '+p[0].toFixed(1)+' '+p[1].toFixed(1)+' A '+r+' '+r+' 0 0 1 '+q[0].toFixed(1)+' '+q[1].toFixed(1)}
const cl=(v,a,b)=>Math.max(a,Math.min(b,v)),ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
function draw(t){
 const m=ease((t-2.6)/1.6);document.getElementById('wr').setAttribute('width',(m*700).toFixed(1));  // mata wjeżdża
 const out=ease((t-7.2)/0.8);document.getElementById('mat').setAttribute('opacity',(1-out).toFixed(3));
 const s=1-0.9*ease((t-3.2)/2.4)+0.9*out;                  // fale słabną po położeniu maty, wracają przed pętlą
 arcs.forEach(([k,i,p])=>{const ph=((t*0.75+i/4)%1),a=Math.sin(Math.PI*ph);
  if(k=='n'){const r=40+200*ph;                            // od opony w górę do nadkola
   p.setAttribute('d',arc(400,775,r.toFixed(1),-150,-30));p.setAttribute('opacity',(a*(r>150?s:1)).toFixed(3))}
  else{const r=190-150*ph;                                  // z zewnątrz do środka drzwi
   p.setAttribute('cx',700);p.setAttribute('cy',575);p.setAttribute('r',r.toFixed(1));p.setAttribute('opacity',(a*s).toFixed(3))}
  p.setAttribute('stroke-width','6')});
 const lab=1-ease((t-2.4)/0.6)+ease((t-7.4)/0.6);
 document.getElementById('l1').setAttribute('opacity',cl(lab,0,1).toFixed(3));
 document.getElementById('l2').setAttribute('opacity',cl(lab,0,1).toFixed(3));
 document.getElementById('l3').setAttribute('opacity',(ease((t-3.6)/0.6)*(1-out)).toFixed(3));
}
""",
    },
    "warstwy": {
        "img": "drzwi-bez-boczka.png", "seconds": 10,
        "copy": ("Wygłuszanie drzwi", "Warstwa", "po warstwie.", "Blacha, mata, pianka i boczek."),
        "svg": """
<defs>
 <pattern id="h" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
  <line x1="0" y1="0" x2="0" y2="14" stroke="#9A7B4F" stroke-width="2.2"/></pattern>
 <pattern id="d" width="16" height="16" patternUnits="userSpaceOnUse">
  <circle cx="4" cy="4" r="2.2" fill="#9A7B4F" opacity=".55"/><circle cx="12" cy="12" r="2.2" fill="#9A7B4F" opacity=".55"/></pattern>
 <clipPath id="c1"><rect id="r1" x="420" y="420" width="0" height="480"/></clipPath>
 <clipPath id="c2"><rect id="r2" x="420" y="420" width="0" height="480"/></clipPath>
</defs>
<g id="mata" clip-path="url(#c1)">
 <path d="M 448 462 L 1040 446 L 1092 470 L 1092 862 L 440 872 Z" fill="rgba(154,123,79,.14)"/>
 <path d="M 448 462 L 1040 446 L 1092 470 L 1092 862 L 440 872 Z" fill="url(#h)" stroke="#9A7B4F" stroke-width="2.5"/>
 <circle cx="518" cy="748" r="58" fill="#F5F3EF" stroke="#9A7B4F" stroke-width="2"/>
</g>
<g id="pianka" clip-path="url(#c2)">
 <path d="M 600 480 L 1000 472 L 1000 840 L 600 846 Z" fill="rgba(245,243,239,.82)"/>
 <path d="M 600 480 L 1000 472 L 1000 840 L 600 846 Z" fill="url(#d)" stroke="#9A7B4F" stroke-width="2" stroke-dasharray="8 6"/>
</g>
<g id="boczek">
 <path d="M 396 438 Q 396 420 414 420 L 1118 404 Q 1140 404 1140 426 L 1128 880 Q 1126 908 1100 908 L 418 912 Q 392 912 392 888 Z"
  fill="#EEEBE5" stroke="#2A2A2A" stroke-width="3"/>
 <path d="M 430 470 L 1100 456" stroke="#6D6A64" stroke-width="2" fill="none"/>
 <path d="M 640 610 Q 820 560 1080 590 L 1080 640 Q 820 615 650 660 Z" fill="#E2DED6" stroke="#2A2A2A" stroke-width="2.5"/>
 <rect x="880" y="508" width="120" height="34" rx="12" fill="none" stroke="#2A2A2A" stroke-width="2.5"/>
 <circle cx="518" cy="748" r="74" fill="none" stroke="#2A2A2A" stroke-width="2.5"/>
 <g id="grill"></g>
</g>
<g font-family="Inter" font-weight="600" font-size="30" letter-spacing="7" fill="#9A7B4F">
 <text id="lab" x="768" y="985" text-anchor="middle"></text></g>
""",
        "js": """
const NS='http://www.w3.org/2000/svg',G=document.getElementById('grill');
for(let r=14;r<70;r+=14){for(let a=0;a<360;a+=360/Math.round(r/2.2)){const c=document.createElementNS(NS,'circle');
 c.setAttribute('cx',518+r*Math.cos(a*Math.PI/180));c.setAttribute('cy',748+r*Math.sin(a*Math.PI/180));c.setAttribute('r',2.4);
 c.setAttribute('fill','#6D6A64');G.appendChild(c)}}
const ease=x=>x<0?0:x>1?1:x*x*(3-2*x);
function draw(t){
 const back=ease((t-8.8)/1.0);                                    // na końcu wszystko wraca do blachy (pętla)
 document.getElementById('r1').setAttribute('width',(ease((t-1.3)/1.4)*700).toFixed(1));
 document.getElementById('r2').setAttribute('width',(ease((t-3.4)/1.4)*700).toFixed(1));
 document.getElementById('mata').setAttribute('opacity',(1-back).toFixed(3));
 document.getElementById('pianka').setAttribute('opacity',(1-back).toFixed(3));
 const b=ease((t-5.5)/1.3)*(1-back),B=document.getElementById('boczek');
 B.setAttribute('opacity',b.toFixed(3));B.setAttribute('transform','translate('+((1-b)*260).toFixed(1)+' 0)');
 const L=t<1.3?'1 · BLACHA':t<3.4?'2 · MATA':t<5.5?'3 · PIANKA':t<8.8?'4 · BOCZEK':'';
 const lab=document.getElementById('lab');lab.textContent=L;
 const edges=[0,1.3,3.4,5.5,8.8],k=edges.filter(e=>t>=e).pop(),inn=ease((t-k)/0.35),outE=edges.find(e=>e>t);
 lab.setAttribute('opacity',(inn*(outE?ease((outE-t)/0.3):1)).toFixed(3));
}
""",
    },
}

PAGE = """<!doctype html><html lang="pl"><head><meta charset="utf-8"><link rel="stylesheet" href="%(css)s">
<style>
 body{margin:0} .c{width:1080px;height:%(h)dpx;position:relative;overflow:hidden;background:var(--paper)}
 .grid{position:absolute;inset:0;background-image:linear-gradient(rgba(28,28,28,.035) 1px,transparent 1px),
  linear-gradient(90deg,rgba(28,28,28,.035) 1px,transparent 1px);background-size:36px 36px}
 .bar{position:absolute;left:76px;top:%(bar)dpx}
 .stage{position:absolute;left:%(sl)dpx;top:%(top)dpx;width:%(sw)dpx;height:%(sh)dpx}
 .stage img,.stage svg{position:absolute;left:0;top:0;width:100%%;height:100%%}
 .copy{position:absolute;left:80px;right:80px;top:%(copy)dpx}
 .t1,.t2{font-size:%(fs)dpx} .eyebrow{margin-bottom:22px} .helper{margin-top:22px}
</style></head><body>
<div class="c"><div class="grid"></div>
 <div class="bar logo">%(logo)s<div><div class="n">SHIELD &amp; SILENT</div><div class="s">STUDIO</div></div></div>
 <div class="stage"><img src="%(img)s" alt="">
  <svg viewBox="0 0 1536 1024" preserveAspectRatio="xMidYMid meet">%(svg)s</svg></div>
 <div class="copy"><div class="eyebrow">%(e)s</div><div class="t1">%(t1)s</div><div class="t2">%(t2)s</div>
  <div class="helper">%(hp)s</div></div>
</div>
<script>%(js)s</script></body></html>"""

FORMATS = {   # nazwa pliku: (wysokość, pasek logo, góra rysunku, góra tekstu, wielkość tytułu)
    "film.mp4": (1920, 270, 340, 1240, 84, 1300),  # story: górne 250 i dolne 340 px bez napisów
    "film-4x5.mp4": (1350, 34, 110, 930, 80, 1180),
}


def plansza_logo(src):
    """Plansza z logo do <folder>/zrodla/plansza-logo.mp4 (z media/logo/, gdy tam jest)."""
    cel = os.path.join(src, "plansza-logo.mp4")
    wzor = os.path.join(os.path.dirname(os.path.dirname(UKLAD)), "media", "logo", "shield_silent_end_card.mp4")
    if os.path.exists(wzor) and (not os.path.exists(cel) or os.path.getsize(cel) != os.path.getsize(wzor)):
        tmp = os.path.join(src, ".plansza-logo.mp4.tmp")
        shutil.copyfile(wzor, tmp)
        os.chmod(tmp, 0o664)
        os.replace(tmp, cel)
    if not os.path.exists(cel):
        raise SystemExit("Brak planszy z logo: %s ani %s" % (wzor, cel))
    return cel


def koniec_filtr(h, seconds):
    """Animacja (wejście 0) przechodzi w planszę z logo (wejście 1); przy 4:5 wycinek wokół logo i kontaktu."""
    y = max(0, min(1920 - h, 850 - h // 2))   # treść planszy leży w pasie ok. 250–1450 px
    return ("[1:v]trim=start=%.3f:duration=%.3f,setpts=PTS-STARTPTS,crop=1080:%d:0:%d,fps=%d,format=yuv420p,"
            "setsar=1,settb=1/%d[e];[0:v]format=yuv420p,setsar=1,settb=1/%d[a];"
            "[a][e]xfade=transition=fade:duration=%.3f:offset=%.3f[v]") % (
        KONIEC_OD - PRZENIKANIE, KONIEC_S + PRZENIKANIE, h, y, FPS, FPS, FPS, PRZENIKANIE, seconds - PRZENIKANIE)


def main(kind, folder):
    a = ANIM[kind]
    src = os.path.join(folder, "zrodla")
    os.makedirs(src, exist_ok=True)
    koniec = plansza_logo(src)
    shutil.copyfile(os.path.join(RYS, a["img"]), os.path.join(src, "rysunek.png"))
    css = os.path.relpath(os.path.join(UKLAD, "marka.css"), src)
    logo = LOGO % os.path.relpath(os.path.join(os.path.dirname(os.path.dirname(UKLAD)), "media",
                                               "2026-11-18-wizytowka-logo.jpg"), src)
    e, t1, t2, hp = a["copy"]
    with sync_playwright() as p:
        browser = p.chromium.launch()
        for out, (h, bar, top, copy, fs, sw) in FORMATS.items():
            html_path = os.path.join(src, "animacja%s.html" % ("" if out == "film.mp4" else "-4x5"))
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(PAGE % dict(css=css, h=h, sl=(1080 - sw) // 2, sw=sw, sh=sw * 2 // 3, bar=bar, top=top, copy=copy, fs=fs, logo=logo, img="rysunek.png",
                                    svg=a["svg"], js=a["js"], e=e, t1=t1, t2=t2, hp=hp))
            page = browser.new_page(viewport={"width": 1080, "height": h})
            page.goto("file://" + html_path)
            page.wait_for_load_state("networkidle")
            page.evaluate("document.fonts.ready")
            tmp = os.path.join(folder, "." + out + ".tmp.mp4")
            ff = subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "image2pipe", "-framerate", str(FPS), "-i", "-",
                                   "-i", koniec, "-f", "lavfi", "-i", "anullsrc=r=44100:cl=stereo",
                                   "-filter_complex", koniec_filtr(h, a["seconds"]), "-map", "[v]", "-map", "2:a",
                                   "-shortest",
                                   "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18", "-preset", "medium",
                                   "-c:a", "aac", "-b:a", "64k", "-movflags", "+faststart", tmp],
                                  stdin=subprocess.PIPE)
            for i in range(a["seconds"] * FPS):
                page.evaluate("draw(%f)" % (i / FPS))
                ff.stdin.write(page.screenshot(type="png"))
            ff.stdin.close()
            if ff.wait():
                raise SystemExit("ffmpeg: błąd")
            os.chmod(tmp, 0o660)
            os.replace(tmp, os.path.join(folder, out))
            page.close()
        browser.close()
    print("OK", folder)


if __name__ == "__main__":
    main(sys.argv[1], os.path.abspath(sys.argv[2]))
