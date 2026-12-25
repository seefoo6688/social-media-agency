# the score follows the story: 14 bars of 3 s, every turn of the picture falls on a bar line
import sys, os, time
T0=time.time()
from scipy.signal import resample_poly
import numpy as np, soundfile as sf, scipy.fft as SF
from concurrent.futures import ThreadPoolExecutor
R=48000; D=42.0; N=int(R*D); B=.75; rng=np.random.default_rng(11)
SAN=np.zeros((N,2)); STR=np.zeros((N,2)); PER=np.zeros((N,2)); AMB=np.zeros((N,2)); HIT=np.zeros((N,2))
def ld(n):
    x,r=sf.read('s/'+n+'.wav',always_2d=True); x=x if x.shape[1]==2 else np.repeat(x[:,:1],2,1)
    if r!=R: k=int(len(x)*R/r); x=np.stack([np.interp(np.linspace(0,len(x)-1,k),np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    return x
def put(bus,x,t,db=0,pan=0.):
    x=x*10**(db/20); x=np.stack([x[:,0]*np.sqrt((1-pan)/2)*1.414,x[:,1]*np.sqrt((1+pan)/2)*1.414],1); i=int(t*R); a=max(0,-i); b=min(len(x),N-i)
    if b>a: bus[i+a:i+b]+=x[a:b]
def fade(x,a,r):
    n=len(x); e=np.ones(n); a,r=int(a*R),int(r*R)
    if a: e[:a]=np.sin(np.linspace(0,np.pi/2,a))**2
    if r: e[n-r:]*=np.cos(np.linspace(0,np.pi/2,r))**2
    return x*e[:,None]
def filt(x,lo=None,hi=None):
    m=SF.next_fast_len(len(x)+4800,True); X=SF.rfft(x.astype(np.float32),m,axis=0,workers=4); f=SF.rfftfreq(m,1/R).astype(np.float32)
    if hi: X/=(1+(f/hi)**4)[:,None]**.5*(1+(f/hi)**2)[:,None]**.5
    if lo: g=(f/lo)**2/(1+(f/lo)**2); X*=(g*g)[:,None]
    return SF.irfft(X,m,axis=0,workers=4)[:len(x)]
def curve(P):
    t=np.arange(N)/R; return np.interp(t,[p[0] for p in P],[10**(p[1]/20) if p[1]>-90 else 0 for p in P])[:,None]
def loop(n,off=0.):
    x=ld(n); L=len(x); xf=int(.4*R); out=np.zeros((N+L,2)); i=0; w=np.sin(np.linspace(0,np.pi/2,xf))[:,None]
    y=x.copy(); y[:xf]*=w; y[-xf:]*=w[::-1]; s=int(off*R)%L; y0=np.roll(x,-s,0)
    return np.tile(y0,(int(np.ceil(N/L))+1,1))[:N]
NM={'C':0,'Cs':1,'D':2,'Eb':3,'E':4,'F':5,'Fs':6,'G':7,'A':9,'Bb':10,'B':11}
def hz(k): return 440*2**((NM[k[:-1]]+12*(int(k[-1])+1)-69)/12)
# ---------- strings: several players per note, each with their own bow, vibrato and place
R2=R//2; BN=None
def bow(k,dur,att=.9,rel=1.4,bright=1.,players=7,vib=1.,shape=None,seed=0):  # slow things at 200 Hz, sound at 24 kHz, then up to 48
    global BN
    if BN is None: z=np.random.default_rng(5).normal(size=12*R2); Z=np.fft.rfft(z); f=np.fft.rfftfreq(len(z),1/R2); Z*=(f/1500)**2/(1+(f/1500)**2)/(1+(f/5200)**4); BN=np.fft.irfft(Z).astype(np.float32)
    rng=np.random.default_rng(seed); n=int((dur+rel)*R2); C=200; tc=np.arange(int((dur+rel)*C)+2)/C; ix=np.arange(n,dtype=np.float32)*(C/R2); i0=ix.astype(np.int32); fx=ix-i0; up=lambda v:v[i0]*(1-fx)+v[i0+1]*fx
    f0=hz(k); out=np.zeros((n,2),np.float32); H=np.arange(1,int(min(26,7800/f0))+1); f=f0*H; g=1/H**1.05/(1+(f/(2300*bright))**2)**.75*(1+.55*np.exp(-((f-290)/90)**2)+.5*np.exp(-((f-480)/130)**2)+.35*np.exp(-((f-1150)/330)**2)); kn=np.arange(0,dur+rel+.5,.35)
    for p in range(players):
        ph=rng.uniform(0,6.28); fr=f0*(1+rng.normal(0,.0024)+np.interp(tc,kn,rng.normal(0,.0011,len(kn)))+.0032*vib*rng.uniform(.6,1.2)*np.sin(2*np.pi*rng.uniform(4.9,5.9)*tc+ph)*np.clip((tc-.35)/.9,0,1))
        cy=np.concatenate([[0],np.cumsum((fr[1:]+fr[:-1])/2/C)])+ph; u=(cy[i0]*(1-fx.astype(np.float64))+cy[i0+1]*fx)%1*4096
        sp=np.zeros(2049,complex); sp[H]=g*np.exp(1j*rng.uniform(0,6.28,len(H)))*2048; tb=np.fft.irfft(sp,4096); tb=np.append(tb,tb[0]).astype(np.float32); q=u.astype(np.int32); w=(u-q).astype(np.float32); x=tb[q]*(1-w)+tb[q+1]*w
        o=int(rng.integers(0,len(BN)-n)) if n<len(BN) else 0; x+=np.resize(BN[o:],n)*.055*bright*(1+.4*np.sin(u*(2*np.pi/4096)).astype(np.float32))
        pan=(p/(players-1)-.5)*1.1; out[:,0]+=x*np.sqrt((1-pan)/2); out[:,1]+=x*np.sqrt((1+pan)/2)
    e=np.clip(tc/att,0,1); e=e*e*(3-2*e); rr=np.clip((dur+rel-tc)/rel,0,1); e*=np.where(tc>dur,rr*rr*(3-2*rr),1)
    if shape is not None: e*=np.interp(tc,np.linspace(0,dur,len(shape)),shape)
    out*=up(e.astype(np.float32))[:,None]*np.float32(.12/players**.5); return resample_poly(out,2,1,axis=0)
JOBS=[]
def chord(bar,bars,keys,db,att=1.,rel=1.6,shape=None,bright=1.):
    for i,k in enumerate(keys): JOBS.append(((k,bars*3-.05,att,rel,bright,6 if hz(k)<140 else 7,1.,shape,len(JOBS)+7),bar*3,db-(1.5 if hz(k)<90 else 0),(-.35,-.12,.12,.3,.0)[i%5]))
chord(0,2,['D2','A2'],-15,2.6,2.,[.5,.8,1])
chord(2,1,['Bb1','F2','D3','Bb3','F4'],-9,1.4,1.2,[.35,.6,1.25],1.1)
chord(3,1,['D2','A2','F3','A3','D4'],-6.5,.35,2.2,[1.2,.9,.6],1.25)
chord(4,1,['Bb1','F2','D3','F3','Bb3'],-10,1.,1.6,[.7,.6,.7])
chord(5,1,['G1','D2','Bb2','G3','D4'],-9,.7,1.,[.7,.8,1.])
chord(6,1,['A1','E2','A2','Cs4','E4'],-7.5,.6,.8,[.8,1.,1.35],1.2)
chord(7,1,['F1','C2','A2','F3','C4'],-5.,.3,1.4,[1.2,.95,.85],1.25)
chord(8,1,['Bb1','F2','D3','F3','D4'],-7.5,.6,1.8,[.9,.9,.7],1.)
chord(9,2,['D1','D2'],-14,2.,2.2,[.7,1,.8],.5)
chord(11,1,['Bb1','F2','D3','F3'],-11,1.4,1.2,[.5,.8,1.])
chord(12,1,['G1','D2','Bb2','D3','G3'],-9,.8,.9,[.8,.95,1.25])
chord(13,1,['D2','A2','D3','Fs3','A3'],-5.8,.3,.1,[1.15,1.,.6],1.15); chord(13,1,['D4','Fs4'],-11,.9,.1,[.5,1.,.7],1.1)
for j_ in JOBS: put(STR,bow(*j_[0]),*j_[1:])
print('strings',round(time.time()-T0,1),'s',flush=True)
# the one melody of the film: a man looks at the empty ground and sees a city
n={k:ld('n_'+k) for k in('D3','A3','D4','E4','F4','Fs4','G4','A4','Bb4','C5','D5','E5','F5')}
def hit(k,b,db=0.,ln=3.2):
    j=rng.uniform(-.007,.007); x=n[k][:int(ln*R)]; put(SAN,fade(x,0,min(1.6,ln*.6)),max(0,b*B+j),db+rng.uniform(-.7,.7),(-.22 if hz(k)<300 else .16))
def roll(k,b,bl,a,z):  # the santur's own long note: two light mallets
    m=int(bl*B/.0935)
    for i in range(m): x=n[k][:int(.75*R)]; put(SAN,fade(x,0,.5),b*B+i*.0935+rng.uniform(-.006,.006),a+(z-a)*i/max(1,m-1)+rng.uniform(-1.5,1.5)-(1.3 if i%2 else 0),.16 if i%2 else -.05)
TH=[(0,'D4',0),(1,'A4',0),(2.5,'G4',-3),(3,'F4',-2),(3.5,'G4',-3),(4,'E4',-1),(6,'D4',-3),(6.5,'E4',-4),(7,'F4',-2)]
hit('D3',1.45,-3); [hit(k,b+1.5,g-1) for b,k,g in TH]
for b,k,g in ((8.5,'Bb4',-1),(9.5,'A4',-3),(10,'G4',-3),(10.5,'A4',-2),(11,'Bb4',-1),(11.5,'C5',-1)): hit(k,b,g)
hit('D3',12,0); hit('D4',12,-1); hit('A4',12.03,-1); hit('D5',12.06,1); roll('D5',12.5,1.6,-13,-19); hit('C5',14.5,-4); hit('A4',15,-3)
hit('A3',16,-3); hit('F4',16,-3); hit('G4',17,-4); hit('F4',17.5,-5); hit('D4',18,-4)
for i,k in enumerate(('D4','G4','Bb4','G4','D5','Bb4','G4','Bb4')): hit(k,20+i*.5,-5+i*.25,1.6)
for i,k in enumerate(('E4','A4','E5','A4','E4','A4','E5','A4')): hit(k,24+i*.5,-3.5+i*.35,1.6)
hit('A3',28,0); hit('C5',28,1); hit('F5',28.03,1.5); hit('E5',29,-1); hit('F5',29.5,-3); hit('E5',30,-1); hit('C5',30.5,-1); hit('D5',31,-1)
hit('D4',32,-2); hit('D5',32,0); hit('C5',33,-3); hit('Bb4',33.5,-3); hit('A4',34,-1); hit('G4',35,-5); hit('F4',35.5,-6)
hit('D4',38.5,-9); hit('A3',41,-12)
for b,k,g in ((43,'A4',-7),(44,'D4',-3),(45,'A4',-2),(46.5,'G4',-4),(47,'F4',-3),(47.5,'G4',-4),(48,'E4',-2),(48,'A3',-5),(49.5,'D4',-3),(50,'E4',-3),(50.5,'F4',-2),(51,'G4',-1)): hit(k,b,g)
hit('D3',52,1); hit('D4',52,0); hit('Fs4',52.04,0); hit('A4',52.08,1); hit('D5',52.12,0); hit('A4',54,-8,2.); hit('D5',54.5,-10,2.)
# hands on skin and wood: the building
fr,db_,tm,sk,nl=ld('frame'),ld('darb'),ld('tom'),ld('shake'),ld('nail')
for b,g in ((0.,-13),(4,-15),(8,-11),(10,-10),(11,-8.5)): put(PER,fr,b*B,g)
for bar in(5,6):
    for q,x,g,p in((0,fr,-3,0),(1.5,db_,-13,.25),(2,fr,-7,0),(3,db_,-11,.25),(3.5,db_,-13,-.2)): put(PER,x,(bar*4+q)*B,g+(bar-5)*2.5-2,p)
    for q in range(8): put(PER,sk,(bar*4+q*.5)*B,-27-(q%2)*3+(bar-5)*2,.35)
for bar in(7,):
    for q,x,g,p in((0,fr,0,0),(1,db_,-12,.25),(2,fr,-6,0),(2.5,db_,-13,-.2),(3.5,db_,-14,.25)): put(PER,x,(bar*4+q)*B,g,p)
put(PER,fr,24.,-6); put(PER,db_,24.75,-15,.25); put(PER,fr,25.5,-11)
put(PER,fr,33.,-14); put(PER,fr,36.,-9); put(PER,fr,37.5,-10)
for t,g in((9.,-1),(21.,-1),(39.,-1)): put(HIT,tm,t,g); put(HIT,fr,t,g-1)
# hammers near and far, only while the walls grow
strike=[]; e=np.sqrt(np.convolve((nl**2).mean(1),np.ones(480)/480,'same')); i=0
while i<len(e)-R//8:
    if e[i]>.35*e.max(): j=i+int(np.argmax(e[i:i+R//12])); strike.append(nl[max(0,j-300):j+int(.28*R)]); i=j+R//5
    else: i+=200
for k in range(52):
    t=rng.uniform(15.6,20.9); far=rng.uniform(0,1); x=fade(strike[k%len(strike)],0,.15); q=rng.uniform(.8,1.15); m=int(len(x)/q); x=np.stack([np.interp(np.linspace(0,len(x)-1,m),np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    put(AMB,filt(x,200,5200-3600*far),t,-15-11*far+4*np.clip((t-16)/3,0,1)-(5 if t>20.3 else 0),rng.uniform(-.85,.85))
# ---------- the world: night, fire, dawn, work, wind, city
put(HIT,ld('whoof'),1.1-.26,-5,.08); put(HIT,filt(ld('whoof'),None,2600),8.6-.26,-9)
A=lambda n_,P,off=0.,lo=60,hi=None: filt(loop(n_,off),lo,hi)*curve(P)
AMB+=A('wind',[(0,4),(6,1),(14,-3),(18,-99),(42,-99)]); AMB+=A('crick',[(0,-9),(3,-10),(9,-18),(13.5,-14),(15,-99),(33,-99),(36,-14),(42,-9)],3)
AMB+=A('camp',[(0,-99),(1.,-99),(1.6,2),(8.9,7),(12,5),(14,3),(15.8,-99),(42,-99)]); AMB+=A('large',[(0,-99),(1.2,-99),(5,2),(8.9,8),(12.5,5),(15,-6),(16,-99),(42,-99)],2)
AMB+=A('birds',[(0,-99),(13,-99),(15,-4),(18,-8),(25,-8),(26.6,-99),(42,-99)],5,400)
AMB+=A('gale',[(0,-99),(24.8,-99),(26.6,4),(28,12),(29.6,12),(31.6,3),(34,-6),(38,-12),(42,-10)],7,70); AMB+=A('wind',[(0,-99),(25,-99),(28,9),(30,8),(33,-2),(42,-2)],5)
AMB+=A('city',[(0,-99),(31.5,-99),(34.5,0),(38,4),(42,3)],4)
# ---------- one hall for everyone
L_=int(2.6*R); ir=rng.normal(size=(L_,2)); t=np.arange(L_)/R; lo_=filt(ir,120,1800)*np.exp(-t*2.6)[:,None]; hi_=filt(ir,1800,7000)*np.exp(-t*4.6)[:,None]; ir=lo_+.75*hi_; ir[:int(.018*R)]*=np.linspace(0,1,int(.018*R))[:,None]; ir/=np.sqrt((ir**2).sum(0))
def rev(x,db): m=SF.next_fast_len(N+L_,True); return SF.irfft(SF.rfft(x,m,axis=0,workers=4)*SF.rfft(ir,m,axis=0,workers=4),m,axis=0,workers=4)[:N]*10**(db/20)
def rms(x):
    c=np.cumsum((x**2).mean(1)); e=np.sqrt(np.maximum(0,(c[9600::480]-c[:-9600:480])/9600)); e=np.sort(e)[::-1]; return np.sqrt((e[:int(len(e)*.35)]**2).mean())
SAN=SAN*.115/rms(SAN); STR=filt(STR,38)*.105/rms(STR); PER=PER*.075/rms(PER); AMB=AMB*.052/rms(AMB); HIT=HIT*.10/rms(HIT)
mix=SAN+rev(SAN,-9)+STR+rev(STR,-8)+PER+rev(PER,-11)+HIT+rev(HIT,-10)+AMB+rev(AMB,-20)
mix=filt(mix,32); a=np.abs(mix); th=.5; mix=np.sign(mix)*np.where(a<th,a,th+(1-th)*np.tanh((a-th)/(1-th))); mix=fade(mix,.02,.5)
sf.write('raw.wav',mix*.8,R,subtype='FLOAT')
for k,x in (('san',SAN),('str',STR),('per',PER),('amb',AMB),('hit',HIT)): print(k,' '.join('%5.1f'%(20*np.log10(np.sqrt((x[int(i*3*R):int((i+1)*3*R)]**2).mean())+1e-6)) for i in range(14)))
print('mix',' '.join('%5.1f'%(20*np.log10(np.sqrt((mix[int(i*3*R):int((i+1)*3*R)]**2).mean())+1e-6)) for i in range(14)),'peak',a.max().round(2))
