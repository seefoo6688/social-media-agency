import sys,numpy as np; from PIL import Image; from scipy.ndimage import gaussian_filter as gf,zoom
def paper(h,w,seed=3):
    r=np.random.default_rng(seed); a=gf(r.normal(size=(h,w)),1.1); a/=a.std(); b=gf(r.normal(size=(h//8+2,w//8+2)),6); b=zoom(b/b.std(),8,order=1)[:h,:w]; f=gf(r.normal(size=(h,w)),(.6,5)); f/=f.std(); return a*.012+b*.018+f*.010
hx=lambda s:np.array([int(s[i:i+2],16) for i in(0,2,4)],float)/255
def press(p,night):
    im=np.asarray(Image.open(p+'.png').convert('RGB'),float)/255; e=np.asarray(Image.open(p+'_e.png').convert('RGB').resize((im.shape[1]*2,im.shape[0]*2)),float)/255; H,W=im.shape[:2]
    g=np.zeros(e.shape[:2])
    for ch,k in((0,1.),(1,1.),(2,5.)): c=e[...,ch]; d=np.maximum(np.abs(c-np.roll(c,1,0)),np.abs(c-np.roll(c,1,1))); g=np.maximum(g,d*k/(1 if ch<2 else (c+.02)))
    ed=np.clip((g-.10)/.12,0,1)*np.clip((e[...,2]+1e-4)/.062,.22,1); ed=np.maximum(ed,np.maximum(np.roll(ed,1,0),np.roll(ed,1,1))); ed=ed.reshape(H,2,W,2).mean((1,3)); r=np.random.default_rng(1); br=gf(r.normal(size=(H,W)),7); ed*=np.clip(.86+.3*br/br.std(),.35,1)
    ink=hx('F3C76B') if night else hx('2B1910'); im=im*(1-ed[...,None]*(.80 if night else .92))+ink*ed[...,None]*(.80 if night else .92)
    if night: lum=np.clip(im-.62,0,1)*np.array([1,.75,.45]); im=1-(1-im)*(1-np.clip(gf(lum,(26,26,0))*.85+gf(lum,(7,7,0))*.35,0,1))
    P=paper(H,W); im=im+P[...,None]*(1. if not night else .55); yy,xx=np.mgrid[0:H,0:W]; v=((xx/W-.5)**2*1.1+(yy/H-.5)**2)*(.30 if not night else .55); im=im*(1-v[...,None]*(1-np.array([.0,.12,.3])*.6)) ; Image.fromarray((np.clip(im,0,1)*255).astype(np.uint8)).save(p+'_f.png')
for a in sys.argv[1:]: press(a,a.endswith('_1'))
