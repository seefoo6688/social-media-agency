import numpy as np,soundfile as sf
R=48000;D=22.0;N=int(R*D);B=D/32
L=np.zeros((N,2));M=np.zeros((N,2));P=np.zeros((N,2))
def ld(p):
    x,r=sf.read(p,always_2d=True); x=x if x.shape[1]==2 else np.repeat(x[:,:1],2,1)
    if r!=R: n=int(len(x)*R/r); x=np.stack([np.interp(np.linspace(0,len(x)-1,n),np.arange(len(x)),x[:,c]) for c in(0,1)],1)
    return x
def put(bus,x,t,db=0,pan=0,wrap=True,peak=None):
    x=x*10**(db/20); x=np.stack([x[:,0]*np.sqrt((1-pan)/2)*1.414,x[:,1]*np.sqrt((1+pan)/2)*1.414],1)
    if peak is not None: t-=peak
    i=int(t*R); idx=(np.arange(len(x))+i)
    if wrap: np.add.at(bus,idx%N,x)
    else: k=(idx>=0)&(idx<N); np.add.at(bus,idx[k],x[k])
def env(x,a,r):
    n=len(x); e=np.ones(n); a=int(a*R); r=int(r*R); e[:a]=np.linspace(0,1,a)**1.5 if a else 1; e[n-r:]=np.minimum(e[n-r:],np.linspace(1,0,r)**1.5) if r else 1; return x*e[:,None]
S=lambda n:ld('snd/'+n+'.wav'); T=lambda n:ld('snd2/'+n+'.wav'); O=lambda n:ld('snd/'+n+'.wav')
def lp(x,fc):
    X=np.fft.rfft(x,axis=0); f=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(X/(1+(f/fc)**4)[:,None],len(x),axis=0)
# music: hijaz on D, 32 beats, loops
pad=S('pad'); 
for t,g in((0,-13),(7.3,-10),(14.6,-10)): put(M,env(pad[:int(9*R)],1.6,2.0),t,g)
n={k:S('s_'+k) for k in('D4','Eb4','Fs4','G4','A4','Bb4','C5','D5','A3','D3')}
mel=[(0,'D3',0),(0,'D4',-2),(2,'Eb4',-4),(3,'Fs4',-3),(4,'Eb4',-3),(4.75,'D4',-5),
(8,'D3',0),(8,'D4',-1),(8.5,'Fs4',-5),(9,'G4',-3),(9.5,'A4',-1),(10.5,'Bb4',-3),(11,'A4',-3),(11.5,'G4',-4),(12,'A4',-1),(13,'G4',-4),(13.5,'Fs4',-3),(14,'Eb4',-3),(14.5,'Fs4',-4),(15,'D4',-2),
(16,'A3',0),(16,'A4',-1),(16.5,'Bb4',-3),(17,'C5',-2),(17.5,'D5',0),(18.5,'C5',-3),(19,'Bb4',-3),(19.5,'A4',-3),(20,'G4',-2),(20.5,'A4',-4),(21,'Bb4',-3),(21.5,'A4',-3),(22,'G4',-3),(22.5,'Fs4',-2),(23,'Eb4',-3),
(23.3,'D3',0),(23.3,'D4',-1),(26,'Fs4',-5),(27,'Eb4',-4),(28,'D4',-3),(30,'A3',-4),(31,'Eb4',-6)]
for b,k,g in mel: put(M,env(n[k][:int(2.6*R)],0,1.4),b*B,g-8.5,(-.18 if int(b*2)%2 else .18))
dum,tek,tek2,shk,drm=O('dum'),O('tek'),O('tek2'),O('shake'),T('drum')
for bar in range(2,6):
    if bar==5: pat=[(0,dum,-7),(1,tek,-13),(2,dum,-9),(2.5,tek,-13)]
    else: pat=[(0,dum,-7),(.5,tek,-14),(1.5,tek,-12),(2,dum,-9),(3,tek,-12),(3.5,tek2,-16)]
    for b,x,g in pat: put(M,x,(bar*4+b)*B,g)
    for k in range(8 if bar<5 else 6): put(M,shk,(bar*4+k/2)*B,-25-(k%2)*3,.3)
# effects
fire=T('fire'); f=env(np.concatenate([fire,fire])[:int(5.2*R)],1.0,.7); put(L,f,20.7,8); put(L,env(T('ignite'),0,.6),.12,-8,peak=.32); put(L,env(T('ignite'),0,.5),1.62,-14,peak=.32)
put(L,S('rumble')[:0] if 0 else env(S('rumble')[:int(3.4*R)],.6,1.2),3.5,2); put(L,env(T('gravel')[:int(2.6*R)],.4,.8),3.9,-20)
br,th,ht=T('brick'),lp(S('stone'),2600),T('hit')
for t,g in((4.27,-4),(4.73,-3),(5.07,-5)): put(L,ht,t,g,peak=.13); put(L,th,t,g-6)
rng=np.random.default_rng(3)
for t in np.sort(rng.uniform(5.15,6.25,16)): put(L,lp(br,4200),t,-21-rng.uniform(0,5),rng.uniform(-.7,.7))
for t,p in((5.53,.6),(5.70,.3),(5.87,-.5),(6.03,-.2)): put(L,th,t,-9,p)
put(L,ht,6.73,0,peak=.13); put(L,drm,6.73,-9,peak=.07)
tk=S('tick')
for t,p in((7.3,-.2),(7.65,.6),(8.0,-.1),(8.35,-.6)): put(L,tk,t+.02,-7,p)
wh=S('whoosh'); put(L,env(wh,.2,1),11.12,-13,peak=1.84); put(L,env(S('paper')[:int(1.3*R)],.05,.5),11.15,-19); put(L,env(wh,.2,1),16.3,-14,peak=1.84)
dr=S('draw')
for (t,p) in((12.35,0),(12.8,.3),(13.3,-.5),(13.8,.6)): put(L,env(dr[int(.4*R):int(1.05*R)],.05,.15),t+.02,-19,p); put(L,tk,t+.57,-9,p)
put(L,env(S('rumble')[:int(3*R)],.3,1.6),16.3,-2); put(L,env(T('gravel')[:int(2.6*R)],.3,1.2),16.5,-19); put(L,env(S('wind')[:int(4.6*R)],1.2,1.5),16.6,4)
put(L,ht,16.26,0,peak=.13); put(L,drm,16.26,-6,peak=.07); put(L,env(T('ignite'),0,.5),20.98,-6,peak=.32); put(L,ht,20.98,-7,peak=.13)
# short shared room, then level
ir=rng.normal(size=(int(1.5*R),2))*np.exp(-np.arange(int(1.5*R))/R*4.6)[:,None]; ir=lp(ir,4500); ir/=np.sqrt((ir**2).sum(0))
def rev(x,db): 
    m=N; return np.fft.irfft(np.fft.rfft(x,axis=0)*np.fft.rfft(np.pad(ir,((0,m-len(ir)),(0,0))),axis=0),m,axis=0)*10**(db/20)
def hp(x):
    X=np.fft.rfft(x,axis=0); fq=np.fft.rfftfreq(N,1/R); X*=((fq/34)**4/(1+(fq/34)**4))[:,None]; return np.fft.irfft(X,N,axis=0)
def lim(x,th):  # soft knee: peaks fold, body stays
    a=np.abs(x); return np.sign(x)*np.where(a<th,a,th+(1-th)*np.tanh((a-th)/(1-th))) if th<1 else x
def rms(x,top=.35):
    e=np.sqrt(np.convolve((x**2).mean(1),np.ones(9600)/9600,'same')); e=np.sort(e)[::-1]; return np.sqrt((e[:int(len(e)*top)]**2).mean())
m_=hp(M+rev(M,-11)); m_*=.135/rms(m_); l_=hp(L+rev(L,-15)); l_*=.105/rms(l_)
# music steps back under the big hits, then returns
g=np.convolve((l_**2).mean(1)**.5,np.ones(4800)/4800,'same'); g=1-.35*np.clip(g/.12,0,1); mix=lim(m_,.45)*g[:,None]+lim(l_,.45); mix=lim(mix*1.15,.5)
sf.write('raw.wav',mix*.8,R,subtype='FLOAT'); print('peak',np.abs(mix).max().round(2))
