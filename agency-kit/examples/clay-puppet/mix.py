"""python mix.py <folder>   real recordings (snd/) placed on the moments the simulation wrote (cues.json)"""
import sys,json,glob,subprocess,wave,numpy as np
S=sys.argv[1];R=48000;D=10;cues=json.load(open(S+'/cues.json'))['cues'];at={}
for c in cues: at.setdefault(c[0],[]).append(c[1:])
def rd(k):
    f=glob.glob(f'{S}/snd/{k}*')[0];return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',f,'-ac','1','-ar',str(R),'-f','f32le','-'],capture_output=True).stdout,np.float32).copy()
mix=np.zeros((R*D,2))
def put(k,t,db,a=0,b=None,peak=True,pan=0,fi=.004,fo=.05,rate=1):
    """k sounds so that second a of the file falls on second t of the film; db = its peak"""
    x=rd(k)[int(a*R):None if b is None else int(b*R)]
    if rate!=1: x=np.interp(np.arange(0,len(x)-1,rate),np.arange(len(x)),x)
    x=x[:max(0,int((D-t)*R))]; n,m=int(fi*R),int(fo*R); x[:n]*=np.linspace(0,1,n); x[-m:]*=np.linspace(1,0,m)
    x=x*10**(db/20)/(np.abs(x).max()+1e-9); i=int(t*R); mix[i:i+len(x),0]+=x*np.cos((pan+1)*np.pi/4)*1.414; mix[i:i+len(x),1]+=x*np.sin((pan+1)*np.pi/4)*1.414
tug,out=at['tug'][0][0],at['out'][0][0]
put('cafe',0,-27,10,20,fi=.3,fo=.7)
put('1-oud',.15,-13,0,3.7,fo=.9)                                   # calm, gone before the bite
for i,(t,) in enumerate(at['nibble']): put('water-drip',t,-15+i%2*2,rate=[1,.9,1.08][i],pan=-.1); put('tiny',t-.02,-21,.24,.8)
put('52-man',2.92,-19,.8,1.5,pan=.35)                               # hm?
put('fish-jumping-splash-1',tug-.03,-9,.3,1.5,fo=.3); put('s03',tug+.12,-12,6.05,6.25,pan=.3)
put('cloth',4.2,-22,.7,2.0,pan=.3,fo=.2); put('tiny',4.55,-17,.24,.9); put('tiny',4.95,-16,.24,.9,rate=.88)
put('s03',5.3,-10,1.52,2.1,pan=.3); put('fish-splashing',5.42,-5,.33,1.8,fo=.5); put('fish-jumping-splash-2',out-.05,-11,.97,2.6,fo=.7)
put('laugh-old-man-6',5.86,-9,.1,2.8,pan=.3)
put('fishflapping',6.15,-19,pan=-.05); put('fishflapping',7.5,-22,.3,1.2)
put('3-oud',6.72,-9,0,3.25,fo=1.0)                                  # the words arrive
last=6.2
for t,r in at.get('drop',[]):
    if t>last+.38: put('water-drip',t,-25+r,rate=1.25-.07*r,pan=-.1); last=t
g=np.abs(mix).max(1); w=int(.004*R)
def limit(x,c):
    p=np.abs(x).max(1); need=np.minimum(1,c/np.maximum(p,1e-9)); from_=np.minimum.accumulate
    from scipy.ndimage import minimum_filter1d,uniform_filter1d
    return x*uniform_filter1d(minimum_filter1d(need,2*w+1),w)[:,None]
mix=limit(mix*10**(float(sys.argv[2] if len(sys.argv)>2 else 5)/20),.72)
with wave.open(S+'/mix.wav','wb') as f: f.setnchannels(2);f.setsampwidth(2);f.setframerate(R);f.writeframes((np.clip(mix,-1,1)*32767).astype('<i2').tobytes())
subprocess.run(['ffmpeg','-v','error','-y','-i',S+'/puppet.mp4','-i',S+'/mix.wav','-map','0:v','-map','1:a','-c:v','copy','-c:a','aac','-b:a','192k','-movflags','+faststart',S+'/final2.mp4'],check=True)
print(subprocess.run(['ffmpeg','-hide_banner','-i',S+'/final2.mp4','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr[-420:])
