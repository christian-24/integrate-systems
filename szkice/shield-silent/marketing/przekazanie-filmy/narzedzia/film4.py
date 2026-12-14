import subprocess,os,sys,json
W='/home/agent/praca-sq7';M='/home/panel/IntegrateSystems/szkice/shield-silent/media/drive'
FONT='/home/panel/IntegrateSystems/szkice/shield-silent/marketing/uklad/fonts/Inter-SemiBold.ttf'
TM=("zscale=t=linear:npl=100:tin=arib-std-b67:pin=bt2020:min=bt2020nc,format=gbrpf32le,zscale=p=bt709,"
    "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p")
FPS=30
# plik, ułamek startu, beaty, zwolnienie, zoom (kadr od góry przy zoom>1 – tablice na dole)
V={
 'cupra':dict(mp3='m400.mp3',bpm=96.5,drop=13.20,t1='Zimowy brud kontra piana.',t2='Po.',seq=[
  ('Cupra /Przed/IMG_5694.MOV',.2,2,1,1.3),('Cupra /Przed/IMG_5692.MOV',.3,1,1,1),('Cupra /Przed/IMG_5688.MOV',.4,1,1,1),
  ('Cupra /Przed/IMG_5689.MOV',.4,1,1,1),('Cupra /Przed/IMG_5687.MOV',.5,1,1,1),('Cupra /Przed/IMG_5690.MOV',.4,1,1,1)],
  po=[('Cupra /Po/IMG_5705.MOV',.2,2,2,1),('Cupra /Po/IMG_5706.MOV',.2,2,2,1),('Cupra /Po/IMG_5697.MOV',.15,2,2,1),
  ('Cupra /Po/IMG_5700.MOV',.2,2,2,1),('Cupra /Po/IMG_5702.MOV',.15,2,2,1)]),
 'skoda':dict(mp3='m281.mp3',bpm=105.0,drop=24.22,t1='Tak przyjechała.',t2='Pod heksami.',seq=[
  ('Skoda/Przed/IMG_5733.MOV',.3,1,1,1),('Skoda/Przed/IMG_5736.MOV',.3,1,1,1),('Skoda/Przed/IMG_5723.MOV',.2,1,1,1),
  ('Skoda/Przed/IMG_5728.MOV',.2,1,1,1),('Skoda/Przed/IMG_5727.MOV',.2,1,1,1),('Skoda/Przed/IMG_5732.MOV',.3,1,1,1)],
  po=[('Skoda/Po/IMG_5753.MOV',.3,2,2,1),('Skoda/Po/IMG_5762.MOV',.2,2,2,1),('Skoda/Po/IMG_5752.MOV',.2,2,2,1),
  ('Skoda/Po/IMG_5750.MOV',.3,2,2,1),('Skoda/Po/IMG_5764.MOV',.1,2,2,1)]),
 'polo':dict(mp3='m262.mp3',bpm=93.5,drop=None,start=12.0,t1='Czarny lakier pod heksami.',t2=None,seq=[],
  po=[('Polo/IMG_2047.MOV',.3,3,1,1.25),('Polo/IMG_2048.MOV',.3,3,1,1),('Polo/IMG_2050.MOV',.2,3,1,1),
  ('Polo/IMG_2049.MOV',.3,3,1,1),('Polo/IMG_2051.MOV',.3,3,1,1)]),
 'f30':dict(mp3='thunder.mp3',bpm=129.5,drop=14.75,t1='BMW przyjechało na przegląd.',t2='Mycie ząbków.',seq=[
  ('F30/Przed/IMG_5815.MOV',.2,2,1,1),('F30/Przed/IMG_5829.MOV',.3,2,1,1),('F30/Przed/IMG_5830.MOV',.25,2,1,1)],
  po=[('F30/Mycie ząbków /IMG_5831.MOV',.2,4,1,1.3),('F30/Mycie ząbków /IMG_5832.MOV',.3,4,1,1.3),('F30/Mycie ząbków /IMG_5833.MOV',.3,4,1,1.3)]),
}
name=sys.argv[1];c=V[name];BEAT=60/c['bpm']
os.makedirs('%s/f4/%s'%(W,name),exist_ok=True)
info={l.split('|')[0]:float(l.split('|')[1] or 0) for l in open(W+'/dlug2.txt').read().splitlines()}
segs=[];beats=0
for i,(f,fr,b,slow,z) in enumerate(c['seq']+c['po']):
    a=round(beats*BEAT*FPS);beats+=b;e=round(beats*BEAT*FPS);n=e-a
    out='%s/f4/%s/%02d.mp4'%(W,name,i);segs.append(out)
    if os.path.exists(out) and os.path.getsize(out)>1000: continue
    dur=info.get(f,5);need=n/FPS/slow;st=max(0,min(dur*fr,dur-need-0.1))
    W2,H2=int(1080*z)//2*2,int(1920*z)//2*2
    vf=TM+",scale=%d:%d:force_original_aspect_ratio=increase,crop=1080:1920:(in_w-1080)/2:%s,setpts=%d*PTS,fps=%d"%(W2,H2,'0' if z>1 else '(in_h-1920)/2',slow,FPS)
    subprocess.run(['ffmpeg','-v','error','-y','-ss','%.2f'%st,'-t','%.3f'%(need+0.15),'-i',M+'/'+f,'-an','-vf',vf,'-frames:v',str(n),
                    '-c:v','libx264','-preset','medium','-crf','18','-pix_fmt','yuv420p',out],check=True)
    print(name,i,f,n,flush=True)
D=round(sum(s[2] for s in c['seq'])*BEAT*FPS)/FPS
END=round(beats*BEAT*FPS)/FPS;TOT=END+3
karta=W+'/seg/karta.mp4'
open('%s/f4/%s/lista.txt'%(W,name),'w').write(''.join("file '%s'\n"%s for s in segs+[karta]))
obraz='%s/f4/%s/obraz.mp4'%(W,name)
subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','%s/f4/%s/lista.txt'%(W,name),'-c','copy',obraz],check=True)
def txt(t,a,b):
    t=t.replace("'","’").replace(':','\\:')
    return ("drawtext=fontfile=%s:text='%s':fontsize=64:fontcolor=white:shadowcolor=black@0.6:shadowx=0:shadowy=3:"
            "box=1:boxcolor=black@0.35:boxborderw=24:x=(w-text_w)/2:y=h*0.12:enable='between(t,%.3f,%.3f)'")%(FONT,t,a,b)
fl=[txt(c['t1'],0.15,(D-0.05) if c['seq'] else 3.5)]
if c['t2']: fl.append(txt(c['t2'],D,D+2.2))
vf=','.join(fl)
os.makedirs(W+'/wynik4',exist_ok=True)
subprocess.run(['ffmpeg','-v','error','-y','-i',obraz,'-f','lavfi','-t','%.3f'%TOT,'-i','anullsrc=r=44100:cl=stereo','-vf',vf,
                '-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','128k',
                '-movflags','+faststart','-t','%.3f'%TOT,'%s/wynik4/%s-bez-muzyki.mp4'%(W,name)],check=True)
off=(c['drop']-D) if c['drop'] else c['start']
subprocess.run(['ffmpeg','-v','error','-y','-i',obraz,'-ss','%.3f'%off,'-i',W+'/'+c['mp3'],'-vf',vf,
                '-af','afade=t=in:d=0.3,afade=t=out:st=%.3f:d=1.2,loudnorm=I=-14:TP=-1.5'%(TOT-1.2),
                '-map','0:v','-map','1:a','-c:v','libx264','-preset','slow','-crf','19','-pix_fmt','yuv420p','-c:a','aac','-b:a','192k',
                '-movflags','+faststart','-t','%.3f'%TOT,'%s/wynik4/%s-z-muzyka.mp4'%(W,name)],check=True)
print('GOTOWE',name,'D',D,'TOT',round(TOT,2),flush=True)
