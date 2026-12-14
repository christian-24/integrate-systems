import subprocess, json, glob, os, shutil
W='/home/agent/praca-a6'; K=W+'/zywy/kl'
TM=("zscale=t=linear:npl=100:tin=arib-std-b67:pin=bt2020:min=bt2020nc,format=gbrpf32le,zscale=p=bt709,"
    "tonemap=hable:desat=0,zscale=t=bt709:m=bt709:r=tv,format=yuv420p,")
CH="scale=1080:1920:force_original_aspect_ratio=increase:flags=lanczos,crop=1080:1920,setsar=1,cas=0.3,curves=all='0/0 0.06/0.02 0.5/0.47 0.9/0.93 1/1',colorbalance=bs=0.04:bm=0.02:rh=0.02"
meta=json.load(open(W+'/zywy/shots.json'))
LIM={'5699':1.2,'5700':3.2,'5702':1.0,'5703':0.8,'5705':2.2,'5706':2.2,'5707':3.4}
for n in ['5699','5700','5702','5703','5705','5706','5707']:
    i=len(meta['shots']); d='%s/%02d'%(K,i)
    if os.path.exists(d): shutil.rmtree(d)
    os.makedirs(d); src='%s/cupra/%s.mov'%(W,n)
    S=float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout)
    subprocess.run(['ffmpeg','-v','error','-y','-t',str(LIM[n]),'-i',src,'-an','-vf',TM+CH,'-q:v','2',d+'/%04d.jpg'],check=True)
    cnt=len(glob.glob(d+'/*.jpg')); meta['shots'].append(dict(i=i,n='C'+n,fps=60,frames=cnt,S=S,beats=0,ramp='lin',bloom=0)); print(i,n,cnt,flush=True)
    json.dump(meta,open(W+'/zywy/shots.json','w'),indent=1)
