#!/usr/bin/env python3
# Wersja „żywa”: wycięcie klatek ujęć do kompozycji w przeglądarce. Użycie: python3 shots.py
import subprocess, os, json, glob
W = '/home/agent/praca-a6'; Z = W + '/zrodla'; K = W + '/zywy/kl'
TM = ("zscale=t=linear:npl=100:tin=arib-std-b67:pin=bt2020:min=bt2020nc,format=gbrpf32le,zscale=p=bt709,"
      "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")
GRADE = "eq=contrast=1.08:saturation=1.12,unsharp=5:5:0.5"
PLATE54 = [(0, 166, 762), (1, 110, 780), (2, 98, 752), (3, 76, 754), (4, 28, 776), (5, 6, 820), (6, -80, 840)]

def pw(pts, i, t0=0):
    e = str(pts[-1][i])
    for (a0, *a), (a1, *b) in reversed(list(zip(pts, pts[1:]))):
        e = "if(lt(t+%g,%g),%g+(%g)*(t+%g-%g)/%g,%s)" % (t0, a1, a[i-1], b[i-1]-a[i-1], t0, a0, a1-a0, e)
    return e

BPM = 129.5
# plik, start, sekundy źródła, beaty, rampa, poświata
SHOTS = [
 ('4322', 0.5, 4.0, 2, 'velo', 0), ('4323', 1.2, 2.5, 2, 'lin', 0), ('4341', 2.5, 4.0, 2, 'fastslow', 0),
 ('4342', 8.5, 4.0, 2, 'velo', 0), ('4343', 54.0, 0.6, 2, 'lin', 0), ('4350', 6.0, 1.2, 1, 'lin', 0),
 ('4349', 1.0, 1.0, 1, 'lin', 0), ('4345', 6.0, 2.5, 2, 'velo', 0), ('4351', 2.0, 2.0, 2, 'fastslow', 0),
 ('4352', 3.0, 1.5, 2, 'lin', 0), ('4348', 21.0, 2.0, 2, 'lin', 0), ('4336', 0.5, 2.0, 2, 'velo', 0),
 ('4344', 2.0, 0.4, 0.5, 'lin', 0), ('4337', 1.0, 0.4, 0.5, 'lin', 0), ('4330', 2.5, 0.4, 0.5, 'lin', 0),
 ('4329', 20.0, 0.4, 0.5, 'lin', 0),
 ('4354', 12.0, 6.0, 6, 'fastslow', 1), ('4360', 35.0, 2.0, 2, 'lin', 0), ('4371', 0.2, 1.6, 3, 'lin', 1),
 ('4370', 13.0, 1.0, 1, 'lin', 1), ('4381', 0.5, 1.5, 2, 'lin', 1), ('4372', 10.0, 2.0, 2, 'velo', 0),
 ('4382', 1.0, 1.5, 2, 'lin', 0), ('4374', 10.0, 1.0, 2, 'lin', 0), ('4386', 12.0, 3.0, 3, 'lin', 1),
 ('4380', 7.0, 3.0, 4, 'fastslow', 1),
]

def main():
    meta = []
    for i, (n, st, S, b, ramp, bloom) in enumerate(SHOTS):
        src = sorted(glob.glob('%s/IMG_%s.*' % (Z, n)))[0]
        pr = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=color_transfer,r_frame_rate',
                             '-of', 'csv=p=0', src], capture_output=True, text=True).stdout.strip()
        fps = round(eval(pr.split(',')[0] if '/' in pr.split(',')[0] else pr.split(',')[1]))
        d = '%s/%02d' % (K, i); os.makedirs(d, exist_ok=True)
        if not os.path.exists(d + '/0001.jpg'):
            vf = ''
            if n == '4354':
                x, y = pw(PLATE54, 1, st - 12), pw(PLATE54, 2, st - 12)
                vf = ("split[a][b];[b]crop=200:84:'max(0,min(iw-200,%s-100))':'%s-42',boxblur=18:3[bl];"
                      "[a][bl]overlay='max(0,min(W-200,%s-100))':'%s-42'," % (x, y, x, y))
            vf += (TM if 'b67' in pr else '') + "scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1," + GRADE
            subprocess.run(['ffmpeg', '-v', 'error', '-y', '-ss', '%.3f' % st, '-t', '%.3f' % (S + 0.05), '-i', src, '-an',
                            '-filter_complex', vf, '-q:v', '3', d + '/%04d.jpg'], check=True)
        cnt = len(glob.glob(d + '/*.jpg'))
        meta.append(dict(i=i, n=n, fps=fps, frames=cnt, S=S, beats=b, ramp=ramp, bloom=bloom))
        print(i, n, fps, cnt, flush=True)
    json.dump(dict(bpm=BPM, shots=meta), open(W + '/zywy/shots.json', 'w'), indent=1)

if __name__ == '__main__':
    main()
