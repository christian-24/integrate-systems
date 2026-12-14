import sys,subprocess,struct,math
f,start=sys.argv[1],sys.argv[2]
raw=subprocess.run(['ffmpeg','-v','error','-ss',start,'-t','30','-i',f,'-ac','1','-ar','11025','-f','s16le','-'],capture_output=True).stdout
n=len(raw)//2;x=struct.unpack('<%dh'%n,raw[:n*2])
hop=110;env=[]
for i in range(0,n-hop,hop):
    e=sum(abs(v) for v in x[i:i+hop])/hop;env.append(e)
d=[max(0,env[i]-env[i-1]) for i in range(1,len(env))]
m=sum(d)/len(d);d=[v-m for v in d]
best=None
for bpm10 in range(700,1800,5):
    bpm=bpm10/10;lag=60/bpm*100.227
    L=int(round(lag));s=sum(d[i]*d[i+L] for i in range(len(d)-L))
    if best is None or s>best[0]: best=(s,bpm)
# phase: strongest onset offset
L=60/best[1]*100.227
ph=max(range(int(L)),key=lambda o: sum(d[int(o+k*L)] for k in range(int((len(d)-o)/L))))
print(best[1], round(ph/100.227,3))
