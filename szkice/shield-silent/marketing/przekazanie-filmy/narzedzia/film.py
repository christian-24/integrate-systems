#!/usr/bin/env python3
# Montaż: Audi A6, przygotowanie do ceramiki. Użycie: python3 film.py v1|v2|v3
import subprocess, os, sys, math
W = '/home/agent/praca-a6'; Z = W + '/zrodla'
FONTS = '/home/panel/IntegrateSystems/szkice/shield-silent/marketing/uklad/fonts/'
SEMI = FONTS + 'Inter-SemiBold.ttf'; ITAL = FONTS + 'Playfair-Italic.ttf'
KARTA = '/home/agent/praca-sq7/seg/karta.mp4'
TM = ("zscale=t=linear:npl=100:tin=arib-std-b67:pin=bt2020:min=bt2020nc,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")
FPS = 30; T = 0.28  # długość przejścia
GRADE = "eq=contrast=1.06:saturation=1.1,unsharp=5:5:0.6"

# tablica w IMG_4354 (współrzędne źródła 720x1280, czas od 12 s)
PLATE54 = [(0, 166, 762), (1, 110, 780), (2, 98, 752), (3, 76, 754), (4, 28, 776), (5, 6, 820), (6, -80, 840)]

def pw(pts, i):  # odcinkowo liniowe wyrażenie od t
    e = str(pts[-1][i])
    for (t0, *a), (t1, *b) in reversed(list(zip(pts, pts[1:]))):
        v0, v1 = a[i - 1], b[i - 1]
        e = "if(lt(t,%g),%g+(%g)*(t-%g)/%g,%s)" % (t1, v0, v1 - v0, t0, t1 - t0, e)
    return e

# (plik, start s, beaty, zwolnienie: 2 = 2x wolniej, 0.5 = 2x szybciej)
V = {
 'v1': dict(mp3='m281.mp3', bpm=105.0, drop=24.22, anim='spada', shots=[
   ('IMG_4322.mp4', 1.0, 3, 1), ('IMG_4323.mp4', 1.4, 2, 1), ('IMG_4341.mp4', 3.0, 2, 1.5), ('IMG_4342.mp4', 9.0, 2, 1),
   ('IMG_4343.mp4', 54.0, 2, 2), ('IMG_4350.mp4', 6.0, 2, 1), ('IMG_4345.mp4', 6.0, 2, 1), ('IMG_4351.mp4', 2.0, 2, 1),
   ('IMG_4352.mp4', 3.0, 2, 1), ('IMG_4354.mp4', 12.0, 5, 0.5), ('IMG_4360.mp4', 36.0, 2, 1), ('IMG_4371.mov', 0.3, 3, 1.5),
   ('IMG_4370.mp4', 13.0, 2, 1), ('IMG_4381.mov', 1.0, 2, 1), ('IMG_4372.mp4', 10.0, 2, 1), ('IMG_4382.mov', 1.0, 2, 1),
   ('IMG_4374.mp4', 10.0, 2, 2), ('IMG_4376.mp4', 20.0, 2, 1), ('IMG_4386.mp4', 12.0, 3, 1), ('IMG_4387.mp4', 12.0, 2, 1),
   ('IMG_4380.mp4', 8.0, 3, 1)],
   tr=['zoomin', 'smoothup', 'SPIN', 'slideleft', 'zoomin', 'smoothleft', 'hblur', 'zoomin', 'circleopen', 'SPIN',
       'smoothup', 'zoomin', 'slideup', 'hblur', 'zoomin', 'smoothleft', 'SPIN', 'zoomin', 'smoothup', 'circleopen'],
   words=[(2, 'MYCIE'), (7, 'DEKONTAMINACJA'), (14, 'KOREKTA')], final=20),
 'v2': dict(mp3='thunder.mp3', bpm=129.5, drop=14.75, anim='rosnie', shots=[
   ('IMG_4371.mov', 0.2, 4, 1.5), ('IMG_4370.mp4', 13.0, 2, 1), ('IMG_4381.mov', 1.0, 2, 1), ('IMG_4372.mp4', 10.0, 2, 1),
   ('IMG_4373.mp4', 1.0, 2, 1.5), ('IMG_4382.mov', 1.0, 2, 1), ('IMG_4375.mp4', 2.0, 2, 1), ('IMG_4374.mp4', 20.0, 2, 2),
   ('IMG_4386.mp4', 12.0, 3, 1), ('IMG_4388.mp4', 1.0, 2, 1), ('IMG_4389.mp4', 3.0, 4, 1)],
   tr=['zoomin', 'slideup', 'SPIN', 'zoomin', 'hblur', 'smoothleft', 'zoomin', 'SPIN', 'zoomin', 'circleopen'],
   words=[(0, 'RYSY?'), (3, 'KOREKTA')], final=10),
 'v3': dict(mp3='m400.mp3', bpm=96.5, drop=13.20, anim='pisze', shots=[
   ('IMG_4337.mp4', 0.5, 3, 1.5), ('IMG_4336.mp4', 0.5, 2, 1), ('IMG_4330.mp4', 1.5, 2, 1.5), ('IMG_4353.mp4', 20.0, 3, 1),
   ('IMG_4348.mp4', 22.0, 2, 1), ('IMG_4355.mp4', 1.0, 3, 1), ('IMG_4356.mov', 0.3, 2, 1.5), ('IMG_4358.mp4', 0.5, 2, 1),
   ('IMG_4368.mp4', 3.0, 3, 1), ('IMG_4384.mp4', 3.0, 2, 1), ('IMG_4377.mp4', 5.0, 3, 1.5), ('IMG_4382.mov', 3.5, 2, 1),
   ('IMG_4389.mp4', 3.0, 2, 1), ('IMG_4388.mp4', 1.0, 4, 1)],
   tr=['SPIN', 'zoomin', 'smoothup', 'SPIN', 'zoomin', 'smoothleft', 'zoomin', 'SPIN', 'slideup', 'zoomin',
       'smoothup', 'SPIN', 'zoomin'],
   words=[(0, 'MYCIE'), (8, 'KOREKTA')], final=13),
}

SPIN = ("st(1,1-P);st(2,if(lt(ld(1),0.5),ld(1)*2,(ld(1)-1)*2)*0.6);st(3,1+0.9*sin(PI*ld(1)));"
        "st(4,W/2+((X-W/2)*cos(ld(2))-(Y-H/2)*sin(ld(2)))/ld(3));st(5,H/2+((X-W/2)*sin(ld(2))+(Y-H/2)*cos(ld(2)))/ld(3));"
        "if(lt(ld(1),0.5),if(eq(PLANE,0),a0(ld(4),ld(5)),if(eq(PLANE,1),a1(ld(4),ld(5)),a2(ld(4),ld(5)))),"
        "if(eq(PLANE,0),b0(ld(4),ld(5)),if(eq(PLANE,1),b1(ld(4),ld(5)),b2(ld(4),ld(5)))))")

def seg(name, i, f, st, n, slow):
    out = '%s/seg/%s/%02d.mp4' % (W, name, i)
    if os.path.exists(out) and os.path.getsize(out) > 1000: return out
    os.makedirs(os.path.dirname(out), exist_ok=True)
    need = n / FPS / slow
    import glob
    src = sorted(glob.glob(Z + '/' + f.split('.')[0] + '.*'))[0]; f0 = f; f = os.path.basename(src)
    tr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer',
                         '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip()
    pre = TM if 'b67' in tr else ''
    vf = ''
    if f.startswith('IMG_4354'):  # rozmycie tablicy przed skalowaniem (czas źródła od 0 po -ss)
        x, y = pw(PLATE54, 1), pw(PLATE54, 2)
        vf = ("split[a][b];[b]crop=200:84:'max(0,min(iw-200,%s-100))':'%s-42',boxblur=18:3[bl];"
              "[a][bl]overlay='max(0,min(W-200,%s-100))':'%s-42'," % (x, y, x, y))
    vf += pre + ("scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,"
                 "setpts=%g*PTS,fps=%d,%s" % (slow, FPS, GRADE))
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % st, '-t', '%.3f' % (need + 0.3), '-i', Z + '/' + f, '-an',
                    '-filter_complex', vf, '-frames:v', str(n), '-c:v', 'libx264', '-preset', 'fast', '-crf', '16',
                    '-pix_fmt', 'yuv420p', out], check=True)
    return out

ADV = dict(A=.71, B=.66, C=.72, D=.73, E=.60, F=.57, G=.75, H=.75, I=.29, J=.53, K=.67, L=.55, M=.89, N=.76, O=.77, P=.64,
           R=.66, S=.64, T=.63, U=.74, W=.99, Y=.67, Z=.63, Ę=.60, Ą=.71, Ł=.56, Ś=.64)
ADV['?'] = .52; ADV[' '] = .30
TRACK = 0.10

def letters(word, t0, t1, anim, y, fs, font=SEMI):
    adv = [(ADV.get(ch, .65) + TRACK) * fs for ch in word]
    tot = sum(adv) - TRACK * fs; x0 = '(w-%g)/2' % tot
    out = []; acc = 0
    for i, ch in enumerate(word):
        a0 = acc; acc += adv[i]
        if ch == ' ': continue
        x = "%s+%g+(%g-tw)/2" % (x0, a0, adv[i] - TRACK * fs)
        fade = "clip((%g-t)/0.18,0,1)" % t1
        if anim == 'spada':     # pierwsza litera się pojawia, reszta spada z góry ze sprężystym lądowaniem
            if i == 0:
                p = "clip((t-%g)/0.18,0,1)" % t0; yy = str(y)
            else:
                p = "clip((t-%g)/0.32,0,1)" % (t0 + 0.16 + (i - 1) * 0.05)
                yy = "%g-(1-(1+2.70158*pow(%s-1,3)+1.70158*pow(%s-1,2)))*520" % (y, p, p)
            a = "min(1,%s*3)*%s" % (p, fade)
        elif anim == 'rosnie':  # litery wyskakują od dołu po kolei
            p = "clip((t-%g)/0.28,0,1)" % (t0 + i * 0.045)
            yy = "%g+(1-(1+2.70158*pow(%s-1,3)+1.70158*pow(%s-1,2)))*260" % (y, p, p)
            a = "min(1,%s*2.5)*%s" % (p, fade)
        else:                   # 'pisze': litery pojawiają się jedna po drugiej
            p = "clip((t-%g)/0.06,0,1)" % (t0 + i * 0.075)
            yy = "%g+(1-%s)*14" % (y, p)
            a = "%s*%s" % (p, fade)
        out.append("drawtext=fontfile=%s:text='%s':fontsize=%d:fontcolor=white:shadowcolor=black@0.55:shadowx=0:shadowy=4:"
                   "x='%s':y='%s':alpha='%s':enable='between(t,%g,%g)'" % (font, ch, fs, x, yy, a, t0, t1))
    return out

def main(name):
    c = V[name]; B = 60 / c['bpm']; shots = c['shots']
    cuts = [0]
    for s in shots: cuts.append(cuts[-1] + s[2] * B)
    segs = []
    for i, (f, st, b, slow) in enumerate(shots):
        n = round((b * B + (T if i < len(shots) - 1 else 0)) * FPS)
        segs.append(seg(name, i, f, st, n, slow)); print(name, i, f, flush=True)
    # sklejanie przejściami
    g = []; last = '[0:v]'
    for k in range(1, len(segs)):
        off = round(cuts[k] * FPS) / FPS
        tr = c['tr'][(k - 1) % len(c['tr'])]
        if tr == 'zoomin': tr = ('slideleft', 'smoothup', 'slideup')[k % 3]  # przybliżenie dawało białe/szare klatki
        kind = "transition=custom:expr='%s'" % SPIN if tr == 'SPIN' else "transition=%s" % tr
        g.append("%s[%d:v]xfade=%s:duration=%g:offset=%g[x%d]" % (last, k, kind, T, off, k))
        last = '[x%d]' % k
    END = cuts[-1]
    # słowa
    txt = []
    wi = [w[0] for w in c['words']] + [c['final']]
    for j, (si, w) in enumerate(c['words']):
        nxt = c['words'][j + 1][0] if j + 1 < len(c['words']) else c['final']
        t0 = cuts[si] + 0.05; t1 = cuts[min(si + 2, nxt)] - 0.05
        fs = int(min(150, 960 / (sum(ADV.get(ch, .65) + TRACK for ch in w) - TRACK)))
        txt += letters(w, t0, t1, c['anim'], 820, fs)
    t0 = cuts[c['final']] + 0.05
    txt += letters('GOTOWE', t0, END, c['anim'], 760, 150)
    t2 = t0 + 0.5
    txt.append("drawtext=fontfile=%s:text='na ceramikę':fontsize=100:fontcolor=white:borderw=2:bordercolor=black@0.5:shadowcolor=black@0.7:shadowx=0:shadowy=5:box=1:boxcolor=black@0.38:boxborderw=22:"
               "x=(w-tw)/2:y='975+(1-clip((t-%g)/0.35,0,1))*30':alpha='clip((t-%g)/0.35,0,1)':enable='gte(t,%g)'" % (ITAL, t2, t2, t2))
    g.append("%s%s,format=yuv420p[v]" % (last, ','.join(txt)))
    gf = '%s/seg/%s/graf.txt' % (W, name); open(gf, 'w').write(';\n'.join(g))
    obraz = '%s/seg/%s/obraz.mp4' % (W, name)
    cmd = ['ffmpeg', '-v', 'error', '-y']
    for s in segs: cmd += ['-i', s]
    subprocess.run(cmd + ['-/filter_complex', gf, '-map', '[v]', '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', obraz], check=True)
    lst = '%s/seg/%s/lista.txt' % (W, name)
    open(lst, 'w').write("file '%s'\nfile '%s'\n" % (obraz, KARTA))
    pelny = '%s/seg/%s/pelny.mp4' % (W, name)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'concat', '-safe', '0', '-i', lst, '-an', '-c:v', 'libx264', '-preset', 'medium',
                    '-crf', '18', '-r', '30', '-pix_fmt', 'yuv420p', pelny], check=True)
    TOT = END + T + 3
    os.makedirs(W + '/wynik', exist_ok=True)
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pelny, '-f', 'lavfi', '-t', '%.3f' % TOT, '-i', 'anullsrc=r=44100:cl=stereo',
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '128k', '-movflags', '+faststart',
                    '-t', '%.3f' % TOT, '%s/wynik/%s-bez-muzyki.mp4' % (W, name)], check=True)
    off = max(0, c['drop'] - cuts[c['words'][0][0]] if name != 'v1' else c['drop'] - cuts[2])
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-i', pelny, '-ss', '%.3f' % off, '-i', '/home/agent/praca-sq7/' + c['mp3'],
                    '-af', 'afade=t=in:d=0.3,afade=t=out:st=%.3f:d=1.5,loudnorm=I=-14:TP=-1.5' % (TOT - 1.5),
                    '-map', '0:v', '-map', '1:a', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart',
                    '-t', '%.3f' % TOT, '%s/wynik/%s-z-muzyka.mp4' % (W, name)], check=True)
    print('GOTOWE', name, round(TOT, 2), flush=True)

if __name__ == '__main__':
    for n in sys.argv[1:]: main(n)
