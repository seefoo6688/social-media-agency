import sys,json,base64,io
import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage as N
S=sys.argv[1]
im=Image.open(S+'/sheet.png').convert('RGB'); H0=1000; im=im.resize((round(im.width*H0/im.height),H0),Image.LANCZOS); a=np.asarray(im).astype(float)
print('sheet',im.size)
m=a.min(2)<215; m=N.binary_fill_holes(m) if 0 else m
lab,n=N.label(N.binary_dilation(m,iterations=2)); big=sorted(range(1,n+1),key=lambda i:-(lab==i).sum())[:3]
boxes=sorted([N.find_objects((lab==i).astype(int))[0] for i in big],key=lambda b:b[1].start); print([(b[1].start,b[1].stop,b[0].start,b[0].stop) for b in boxes])
side,front,back=boxes
def mask(b): return m[b[0],b[1]]
# radius of the body per row, from the front view, where nothing sticks out sideways
f=mask(front); rows=[(np.flatnonzero(r)[[0,-1]] if r.any() else (0,0)) for r in f]; r=np.array([(b-a_)/2 for a_,b in rows]); y0,y1=front[0].start,front[0].stop
r=N.gaussian_filter1d(r,1.0)
# axis in the side view: middle of the finial (top 12%), where only the lid exists
s=mask(side); top=[np.flatnonzero(x).mean() for x in s[5:int(.12*len(s))] if x.any()]; ax=float(np.median(top)); print('axis',ax,'rows',len(r),len(s),'rmax',r.max())
h=min(len(r),len(s)); yy=np.arange(h); X=np.arange(s.shape[1])[None,:]
body=np.abs(X-ax)<=np.maximum(r[:h,None]-5,0)          # parts start a little inside the body
part=N.binary_opening(s[:h]&~(np.abs(X-ax)<=r[:h,None]+3),iterations=2); l2,k=N.label(part); keep=np.zeros_like(part)
for i in range(1,k+1):
    if (l2==i).sum()>400: keep|=l2==i
grow=N.binary_dilation(keep,iterations=26)&s[:h]        # roots reach into the body
sm=N.gaussian_filter(grow.astype(float),1.6); solid=sm>.5
d=N.distance_transform_edt(solid); 
def lobe(sel,depth):
    dd=d*sel; mx=N.maximum_filter(dd,size=61); mx=N.gaussian_filter(np.where(sel,np.maximum(mx,1),1),4); t=np.clip(dd/np.maximum(mx,1),0,1); return N.gaussian_filter(depth*np.sqrt(np.clip(1-(1-t)**2,0,1)),1.0)*sel
left=solid&(X<ax); right=solid&(X>=ax)
fw=36; z=lobe(left,fw)+lobe(right,30)
edge=solid&~N.binary_erosion(solid,iterations=3); z=N.gaussian_filter(z,2.2)*solid; z[edge]=0   # both halves meet on the outline
# mesh of one half, mirrored
idx=-np.ones(solid.shape,int); st=2; g=np.zeros_like(solid); g[::st,::st]=solid[::st,::st]; ys,xs=np.nonzero(g); idx[ys,xs]=np.arange(len(ys)); P=[];U=[];F=[]
for y,x in zip(ys,xs): P+= [x-ax,h-y,z[y,x]]; U+=[x/s.shape[1],1-y/s.shape[0]]
nn=len(ys)
for y,x in zip(ys,xs):
    if y+st<h and x+st<solid.shape[1]:
        A,B,C,D=idx[y,x],idx[y,x+st],idx[y+st,x],idx[y+st,x+st]
        if min(A,B,C)>=0: F+=[A,C,B]
        if min(B,C,D)>=0: F+=[B,C,D]
P2=[v if i%3!=2 else -v for i,v in enumerate(P)]; F2=[]
for i in range(0,len(F),3): F2+=[F[i]+nn,F[i+2]+nn,F[i+1]+nn]
# body skin: the clean middle of the side view, unrolled and mirrored, so the pattern has no seam
W=1024; sk=np.zeros((h,W,3)); sa=a[side[0],side[1]]; th=np.abs(((np.arange(W)/W*4)%2)-1)*2-1  # -1..1, mirrored
for y in range(h):
    x=ax+np.maximum(r[y]-4,1)*np.sin(th*np.radians(46)); x=np.clip(x,0,s.shape[1]-1); x0=x.astype(int); fr=(x-x0)[:,None]; sk[y]=sa[y,x0]*(1-fr)+sa[y,np.minimum(x0+1,s.shape[1]-1)]*fr
low=N.gaussian_filter(sk,(0,60,0),mode='wrap'); mean=low.mean(1,keepdims=True); sk=np.clip(sk-low+mean,0,255)   # take out the light painted into the picture
def url(arr):
    b=io.BytesIO(); Image.fromarray(arr.astype('uint8')).save(b,'PNG'); return 'data:image/png;base64,'+base64.b64encode(b.getvalue()).decode()
sp=sa.copy(); inside=N.binary_erosion(s,iterations=3); ind=N.distance_transform_edt(~inside,return_distances=False,return_indices=True); sp=sa[tuple(ind)]   # colour bleeds outwards, no white rim
json.dump({'h':h,'r':[round(float(v),2) for v in r[:h]],'P':[round(float(v),2) for v in P+P2],'U':[round(float(v),4) for v in U+U],'F':[int(v) for v in F+F2],'skin':url(sk),'side':url(sp)},open(S+'/d.json','w'))
print('vertices',nn*2,'triangles',len(F)*2//3)
