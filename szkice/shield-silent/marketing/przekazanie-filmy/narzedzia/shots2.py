#!/usr/bin/env python3
# Ponowne wycięcie klatek w lepszej jakości (recenzja obrazu 13.12): odszumienie przed skalą, cas po skali, krzywe.
import subprocess, os, json, glob, shutil
exec(open('/home/agent/praca-a6/zywy/shots.py').read().split("BPM = ")[0])
NEW = "hqdn3d=2:1.5:6:4,deband=1thr=0.015:2thr=0.015:3thr=0.015,scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,cas=0.45,curves=all='0/0 0.06/0.02 0.5/0.47 0.9/0.93 1/1',colorbalance=bs=0.04:bm=0.02:rh=0.02"
meta = json.load(open(W + '/zywy/shots.json'))
starts = {'4322':0.5,'4323':1.2,'4341':2.5,'4342':8.5,'4343':54.0,'4350':6.0,'4349':1.0,'4345':6.0,'4351':2.0,'4352':3.0,'4348':21.0,'4336':0.5,'4354':12.0,'4360':35.0,'4371':0.2,'4370':13.0,'4381':0.5,'4372':10.0,'4382':1.0,'4374':10.0,'4386':12.0,'4380':7.0,'4356':0.2,'4355':0.5}
USE = [2, 4, 5, 16, 18, 20, 21, 22, 23, 24, 25, 27]
for k in USE:
    s = meta['shots'][k]; n = s['n']; st = starts[n]; S = s['S']
    src = sorted(glob.glob('%s/IMG_%s.*' % (Z, n)))[0]
    pr = subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=color_transfer','-of','csv=p=0',src],capture_output=True,text=True).stdout
    d = '%s/%02d' % (K, k); shutil.rmtree(d); os.makedirs(d)
    vf = ''
    if n == '4354':
        x, y = pw(PLATE54, 1), pw(PLATE54, 2)
        vf = ("split[a][b];[b]crop=200:84:'max(0,min(iw-200,%s-100))':'%s-42',boxblur=18:3[bl];"
              "[a][bl]overlay='max(0,min(W-200,%s-100))':'%s-42'," % (x, y, x, y))
    vf += (TM if 'b67' in pr else '') + NEW
    subprocess.run(['ffmpeg','-v','error','-y','-ss','%.3f'%st,'-t','%.3f'%(S+0.05),'-i',src,'-an','-filter_complex',vf,'-q:v','1',d+'/%04d.jpg'],check=True)
    s['frames'] = len(glob.glob(d + '/*.jpg')); print(k, n, s['frames'], flush=True)
json.dump(meta, open(W + '/zywy/shots.json', 'w'), indent=1)
