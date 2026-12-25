# one world, one camera, one unbroken shot. every value is a function of time t (seconds)
import bpy,bmesh,math,random,os,sys,time,numpy as np
from mathutils import Vector,Matrix
A=sys.argv[sys.argv.index('--')+1:]; MODE,PCT,OUT=A[0],int(A[1]),A[2]; FPS=30; DUR=42.0
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; random.seed(4); RG=np.random.default_rng(4)
def ss(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return x*x*(3-2*x)
def eo(a,b,x): x=min(1,max(0,(x-a)/(b-a))); return 1-(1-x)**3
def key(t,K):
    if t<=K[0][0]: return np.array(K[0][1],float)
    for (a,u),(b,v) in zip(K,K[1:]):
        if t<=b: f=ss(a,b,t); return np.array(u,float)*(1-f)+np.array(v,float)*f
    return np.array(K[-1][1],float)
def spline(T,Y):
    T=np.array(T,float);Y=np.array(Y,float);n=len(T);h=np.diff(T);M=np.zeros((n,n));R=np.zeros((n,Y.shape[1]));M[0,0]=2*h[0];M[0,1]=h[0];R[0]=6*(Y[1]-Y[0])/h[0];M[-1,-1]=2*h[-1];M[-1,-2]=h[-1];R[-1]=-6*(Y[-1]-Y[-2])/h[-1]
    for i in range(1,n-1): M[i,i-1]=h[i-1];M[i,i]=2*(h[i-1]+h[i]);M[i,i+1]=h[i];R[i]=6*((Y[i+1]-Y[i])/h[i]-(Y[i]-Y[i-1])/h[i-1])
    m=np.linalg.solve(M,R)
    def f(t):
        i=int(np.clip(np.searchsorted(T,t)-1,0,n-2));a=T[i+1]-t;b=t-T[i];H=h[i]
        return m[i]*a**3/(6*H)+m[i+1]*b**3/(6*H)+(Y[i]/H-m[i]*H/6)*a+(Y[i+1]/H-m[i+1]*H/6)*b
    return f
# ---------- node helpers
class NT:
    def __init__(s,t): s.t=t
    def n(s,k,**p):
        x=s.t.nodes.new(k)
        for a,b in p.items(): setattr(x,a,b)
        return x
    def link(s,a,b): s.t.links.new(a,b)
    def put(s,sock,v):
        if isinstance(v,bpy.types.NodeSocket): s.link(v,sock)
        else: sock.default_value=v
    def m(s,op,a,b=0.,c=0.,clamp=False):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=clamp); s.put(x.inputs[0],a); s.put(x.inputs[1],b); s.put(x.inputs[2],c); return x.outputs[0]
    def sm(s,a,b,x):
        q=s.n('ShaderNodeMapRange',interpolation_type='SMOOTHSTEP'); s.put(q.inputs['Value'],x); s.put(q.inputs['From Min'],a); s.put(q.inputs['From Max'],b); return q.outputs[0]
    def xyz(s,a,b,c): x=s.n('ShaderNodeCombineXYZ'); [s.put(x.inputs[i],v) for i,v in enumerate((a,b,c))]; return x.outputs[0]
    def noise(s,v,sc=1.,det=2.): x=s.n('ShaderNodeTexNoise'); s.put(x.inputs['Vector'],v); x.inputs['Scale'].default_value=sc; x.inputs['Detail'].default_value=det; return x.outputs[0]
    def val(s,name,v=0.): x=s.n('ShaderNodeValue'); x.name=name; x.outputs[0].default_value=v; return x.outputs[0]
    def mix(s,f,a,b):
        x=s.n('ShaderNodeMix',data_type='RGBA'); s.put(x.inputs[0],f); c=[i for i in x.inputs if i.type=='RGBA']; s.put(c[0],a); s.put(c[1],b); return next(o for o in x.outputs if o.type=='RGBA')
# fog shared by every solid thing: far away melts into the horizon colour
FG=bpy.data.node_groups.new('Fog','ShaderNodeTree'); FG.interface.new_socket('S',in_out='INPUT',socket_type='NodeSocketShader'); FG.interface.new_socket('S',in_out='OUTPUT',socket_type='NodeSocketShader')
f=NT(FG); gi=f.n('NodeGroupInput'); go=f.n('NodeGroupOutput'); cd=f.n('ShaderNodeCameraData'); dens=f.val('dens',.01); hz=f.n('ShaderNodeRGB'); hz.name='hz'
fac=f.m('SUBTRACT',1.,f.m('EXPONENT',f.m('MULTIPLY',f.m('POWER',f.m('MULTIPLY',cd.outputs['View Distance'],dens),1.6),-1.)),clamp=True)
em=f.n('ShaderNodeEmission'); f.link(hz.outputs[0],em.inputs[0]); mx=f.n('ShaderNodeMixShader'); f.link(fac,mx.inputs[0]); f.link(gi.outputs[0],mx.inputs[1]); f.link(em.outputs[0],mx.inputs[2]); f.link(mx.outputs[0],go.inputs[0])
def mat(name,col,rough=.9,noise=0,sc=6,bump=0,spec=.2,metal=0,extra=None):
    M=bpy.data.materials.new(name); M.use_nodes=True; T=NT(M.node_tree); [M.node_tree.nodes.remove(x) for x in list(M.node_tree.nodes)]
    b=T.n('ShaderNodeBsdfPrincipled'); b.inputs['Base Color'].default_value=(*col,1); b.inputs['Roughness'].default_value=rough; b.inputs['Specular IOR Level'].default_value=spec; b.inputs['Metallic'].default_value=metal
    co=T.n('ShaderNodeTexCoord').outputs['Object']
    if noise:
        v=T.m('MULTIPLY_ADD',T.noise(co,sc,6),2*noise,1-noise); h=T.n('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=(*col,1); T.link(v,h.inputs['Value']); T.link(h.outputs[0],b.inputs['Base Color'])
    if bump: B=T.n('ShaderNodeBump'); B.inputs['Strength'].default_value=bump; B.inputs['Distance'].default_value=.05; T.link(T.noise(co,sc*1.7,5),B.inputs['Height']); T.link(B.outputs[0],b.inputs['Normal'])
    out=b.outputs[0]
    if extra: out=extra(T,b,co)
    g=T.n('ShaderNodeGroup'); g.node_tree=FG; T.link(out,g.inputs[0]); o=T.n('ShaderNodeOutputMaterial'); T.link(g.outputs[0],o.inputs[0]); return M
BR=mat('brick',(.50,.24,.10),.9,.28,5); BR2=mat('brick2',(.60,.33,.15),.9,.22,6); HO=mat('house',(.74,.50,.28),.92,.22,3); PL=mat('palace',(.90,.78,.56),.75,.08,3); GN=mat('dome',(.015,.20,.17),.3,spec=.5); ASH=mat('ash',(.035,.03,.028),1.,.3,9); DK=mat('dark',(.03,.018,.012)); BLK=mat('cloak',(.030,.028,.030),.62,spec=.45); SK=mat('skin',(.10,.06,.04),.8); GRN=mat('palm',(.035,.075,.03),.8); TRK=mat('trunk',(.12,.075,.04)); WK=mat('people',(.09,.05,.035))
GR=mat('ground',(.56,.345,.165),1.,.16,.9,bump=.35,spec=0)
WA=mat('water',(.015,.06,.075),.10,bump=.12,sc=2.2,spec=.6)
def mk(n,bm,m,smooth=False):
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); S.collection.objects.link(o); me.materials.append(m)
    if smooth: me.shade_smooth()
    return o
def raw(n,V,F,m,attrs=None,uv=None):
    me=bpy.data.meshes.new(n); V=np.asarray(V,np.float32); F=np.asarray(F,np.int32); k=F.shape[1]; me.vertices.add(len(V)); me.vertices.foreach_set('co',V.ravel()); me.loops.add(F.size); me.loops.foreach_set('vertex_index',F.ravel()); me.polygons.add(len(F)); me.polygons.foreach_set('loop_start',np.arange(0,F.size,k,dtype=np.int32)); me.polygons.foreach_set('loop_total',np.full(len(F),k,np.int32))
    if uv is not None: l=me.uv_layers.new(name='uv'); l.data.foreach_set('uv',np.asarray(uv,np.float32).ravel())
    for a,x in (attrs or {}).items(): at=me.attributes.new(a,'FLOAT','POINT'); at.data.foreach_set('value',np.asarray(x,np.float32))
    me.update(); me.validate(); o=bpy.data.objects.new(n,me); S.collection.objects.link(o); me.materials.append(m); return o
# ---------- shapes
def box(bm,x,y,z,sx,sy,sz,a=0):
    c,s=math.cos(a),math.sin(a); V=[bm.verts.new((x+dx*sx/2*c-dy*sy/2*s,y+dx*sx/2*s+dy*sy/2*c,z+dz*sz)) for dz in(0,1) for dx,dy in((-1,-1),(1,-1),(1,1),(-1,1))]
    for q in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): bm.faces.new([V[i] for i in q])
def cyl(bm,x,y,r,h,n=12,z=0):
    L=[bm.verts.new((x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z+k)) for k in(0,h) for i in range(n)]
    for i in range(n): bm.faces.new((L[i],L[(i+1)%n],L[n+(i+1)%n],L[n+i]))
    bm.faces.new(L[n:])
def dome(bm,x,y,z,r,sy=1.,n=32,m=12,pt=.2):
    R=[[bm.verts.new((x+r*math.cos(t)*math.cos(p),y+r*math.cos(t)*math.sin(p),z+r*sy*math.sin(t)*(1+pt*math.sin(t)**6))) for p in [2*math.pi*i/n for i in range(n)]] for t in [math.pi/2*j/m*.985 for j in range(m+1)]]
    for j in range(m):
        for i in range(n): bm.faces.new((R[j][i],R[j][(i+1)%n],R[j+1][(i+1)%n],R[j+1][i])).smooth=True
    bm.faces.new(R[m])
G=[math.radians(a) for a in (45,-45,-135,135)]
def ring(bm,r,th,h,gap,seg=60,z=0):
    for q in range(4):
        a0=G[0]+q*math.pi/2+gap/r; a1=G[0]+(q+1)*math.pi/2-gap/r; P=[]
        for i in range(seg+1):
            a=a0+(a1-a0)*i/seg; c,s=math.cos(a),math.sin(a); P.append([bm.verts.new((c*x,s*x,z+k)) for x,k in((r-th/2,0),(r+th/2,0),(r+th/2,h),(r-th/2,h))])
        for i in range(seg):
            for j in range(4): bm.faces.new((P[i][j],P[i+1][j],P[i+1][(j+1)%4],P[i][(j+1)%4]))
        bm.faces.new(P[0]); bm.faces.new(P[-1][::-1])
river=lambda y: 16.2+2.6*math.sin(y*.075+.6)+1.1*math.sin(y*.19)
bm=bmesh.new(); box(bm,0,0,-.3,900,900,.3); mk('ground',bm,GR)
bm=bmesh.new(); P=[]
for i in range(300): y=-60+i*.9; w=1.5+.3*math.sin(y*.13); P.append([bm.verts.new((river(y)+k*w,y,.012)) for k in(-1,1)])
NEAR=195
for a,b in zip(P[:NEAR],P[1:NEAR]): bm.faces.new((a[0],a[1],b[1],b[0]))
for a,b in zip(P[NEAR-1:],P[NEAR:]): bm.faces.new((a[0],a[1],b[1],b[0])).material_index=1
RV=mk('river',bm,WA); RV.data.materials.append(GR); RFAR=RV.data.materials
# palms on the banks
bm=bmesh.new(); bl=bmesh.new()
for i in range(120):
    y=RG.uniform(-32,60); x=river(y)+RG.choice([-1,1])*RG.uniform(2.0,4.4)
    if math.hypot(x,y)<12.3: continue
    h=RG.uniform(.75,1.25); lx,ly=RG.uniform(-.1,.1,2); L=[[bm.verts.new((x+lx*k**2+.035*(1-.4*k)*math.cos(p),y+ly*k**2+.035*(1-.4*k)*math.sin(p),h*k)) for p in(0,2.1,4.2)] for k in(0,.5,1)]
    for a,b in zip(L,L[1:]):
        for j in range(3): bm.faces.new((a[j],a[(j+1)%3],b[(j+1)%3],b[j]))
    for j in range(11):
        p=2*math.pi*j/11+RG.uniform(-.2,.2); q=RG.uniform(.36,.5); up=RG.uniform(.05,.22); c,s=math.cos(p),math.sin(p); X,Y=x+lx,y+ly; V=[]
        for k,wd in((0,.02),(.4,.055),(.75,.045),(1,.004)): V.append([bl.verts.new((X+c*q*k-s*wd*d,Y+s*q*k+c*wd*d,h+up*math.sin(k*2.2)*1.0-.26*k*k)) for d in(-1,1)])
        for a,b in zip(V,V[1:]): bl.faces.new((a[0],a[1],b[1],b[0]))
mk('trunks',bm,TRK); mk('leaves',bl,GRN)
# ---------- ash lines and fire: the plan of the city
ROUND=[]  # x,y,ignite time
V0=5.05
def ring_line(r,n,f):
    for i in range(n): a=2*math.pi*(i+.5)/n; ROUND.append((r*math.sin(a),-r*math.cos(a),f(a)))
wrap=lambda a:abs((a+math.pi)%(2*math.pi)-math.pi)
ring_line(10.15,400,lambda a:1.1+wrap(a)/math.pi*6.9)
gt=lambda g:1.1+wrap(g+math.pi/2)/math.pi*6.9
for g in G:
    for sd in(-1,1):
        for k in range(20): r=10-3.0*(k+.5)/20; ROUND.append((r*math.cos(g)-sd*.42*math.sin(g),r*math.sin(g)+sd*.42*math.cos(g),gt(g)+(10-r)*.33))
ring_line(6.9,270,lambda a:min(gt(g)+1.0+abs((a-math.pi/2-g+math.pi)%(2*math.pi)-math.pi)*1.55 for g in G))
for k in range(18):
    q=-1.35+2.7*(k+.5)/18; [ROUND.append((x,y,8.6+.05*k)) for x,y in((q,-1.35),(1.35,q),(-q,1.35),(-1.35,-q))]
ROUND=np.array(ROUND); nF=len(ROUND); seed=RG.random(nF); jx=RG.uniform(-.05,.05,(nF,2))
w=RG.uniform(.34,.50,nF); h=RG.uniform(.62,1.02,nF); cx,cy=ROUND[:,0]+jx[:,0],ROUND[:,1]+jx[:,1]
V=np.stack([np.stack([cx+a*w,cy+0*w,b*h],1) for a,b in((-1,0),(1,0),(1,1),(-1,1))],1).reshape(-1,3); F=np.arange(nF*4).reshape(-1,4); uv=np.tile([[-1,0],[1,0],[1,1],[-1,1]],(nF,1))
FM=bpy.data.materials.new('fire'); FM.use_nodes=True; [FM.node_tree.nodes.remove(x) for x in list(FM.node_tree.nodes)]; FM.surface_render_method='BLENDED'; T=NT(FM.node_tree)
u=T.n('ShaderNodeUVMap',uv_map='uv'); sx=T.n('ShaderNodeSeparateXYZ'); T.link(u.outputs[0],sx.inputs[0]); U_,V_=sx.outputs[0],sx.outputs[1]
def at(T,n): x=T.n('ShaderNodeAttribute'); x.attribute_name=n; return x.outputs['Fac']
sd,ph=at(T,'seed'),at(T,'ph'); tm=T.val('time'); off=T.val('off',99.)
s1=T.m('MULTIPLY',sd,37.); n1=T.noise(T.xyz(T.m('ADD',T.m('MULTIPLY',U_,1.1),s1),T.m('SUBTRACT',T.m('MULTIPLY',V_,1.5),T.m('MULTIPLY',tm,1.7)),s1),1.6,3.); n2=T.noise(T.xyz(T.m('SUBTRACT',s1,T.m('MULTIPLY',U_,2.2)),T.m('SUBTRACT',T.m('MULTIPLY',V_,2.6),T.m('MULTIPLY',tm,2.6)),s1),2.1,3.)
on=T.sm(0.,.55,T.m('SUBTRACT',tm,ph)); dy=T.sm(0.,1.6,T.m('SUBTRACT',T.m('SUBTRACT',tm,off),T.m('MULTIPLY',sd,1.6))); lv=T.m('MULTIPLY',on,T.m('SUBTRACT',1.,dy))
hh=T.m('DIVIDE',V_,T.m('ADD',T.m('MULTIPLY',lv,T.m('ADD',.45,T.m('MULTIPLY',n2,.95))),.001))
xx=T.m('ABSOLUTE',T.m('ADD',U_,T.m('MULTIPLY',T.m('SUBTRACT',n1,.5),T.m('MULTIPLY',V_,2.2)))); wd=T.m('MULTIPLY',T.m('POWER',T.m('SUBTRACT',1.,hh,clamp=True),.75),.62)
body=T.sm(0.,1.,T.m('DIVIDE',T.m('SUBTRACT',wd,xx),T.m('ADD',T.m('MULTIPLY',wd,.8),.02))); body=T.m('MULTIPLY',body,T.sm(0.,.06,V_)); body=T.m('MULTIPLY',body,T.sm(0.,.08,lv))
heat=T.m('MULTIPLY',body,T.m('SUBTRACT',1.15,hh,clamp=True)); col=T.mix(T.sm(.05,.55,heat),(1.,.11,.005,1),(1.,.40,.03,1)); col=T.mix(T.sm(.5,.95,heat),col,(1.,.74,.20,1))
e=T.n('ShaderNodeEmission'); T.link(col,e.inputs[0]); T.link(T.m('MULTIPLY',T.m('ADD',T.m('MULTIPLY',heat,3.4),.8),body),e.inputs[1]); tr=T.n('ShaderNodeBsdfTransparent'); ad=T.n('ShaderNodeAddShader'); T.link(e.outputs[0],ad.inputs[0]); T.link(tr.outputs[0],ad.inputs[1]); o=T.n('ShaderNodeOutputMaterial'); T.link(ad.outputs[0],o.inputs[0])
FIRE=raw('fire',V,F,FM,{'seed':np.repeat(seed,4),'ph':np.repeat(ROUND[:,2],4)},uv); FIRE.visible_shadow=False
bm=bmesh.new()
def strip(r0,r1,seg=200):
    L=[[bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),.014)) for i in range(seg)] for r in(r0,r1)]
    for i in range(seg): bm.faces.new((L[0][i],L[1][i],L[1][(i+1)%seg],L[0][(i+1)%seg]))
strip(10.0,10.3); strip(6.78,7.02)
for g in G:
    for sd_ in(-1,1): box(bm,8.45*math.cos(g)-sd_*.42*math.sin(g),8.45*math.sin(g)+sd_*.42*math.cos(g),0,3.2,.16,.016,g)
for x,y,a,b in((0,-1.35,2.8,.16),(0,1.35,2.8,.16),(1.35,0,.16,2.8),(-1.35,0,.16,2.8)): box(bm,x,y,0,a,b,.016)
ASHO=mk('ash',bm,ASH)
FL=[]  # the light the fire throws
for r,n in((10.15,26),(6.9,10)):
    for i in range(n):
        a=2*math.pi*(i+.5)/n; x,y=r*math.sin(a),-r*math.cos(a); k=np.argmin((ROUND[:,0]-x)**2+(ROUND[:,1]-y)**2); l=bpy.data.lights.new('f','POINT'); l.color=(1,.36,.085); l.shadow_soft_size=.5; l.use_shadow=False; o=bpy.data.objects.new('f',l); o.location=(x,y,.75); S.collection.objects.link(o); FL.append((l,ROUND[k,2],150 if r>9 else 110,random.random()*9))
LK_=bpy.data.collections.new('people_only'); RIM=[]
for x_,e_ in((-2.6,1.),(2.6,.8),(.3,.5)):
    l=bpy.data.lights.new('rim','POINT'); l.shadow_soft_size=.35; l.use_shadow=False; ro=bpy.data.objects.new('rim',l); ro.location=(x_,-26.0 if x_!=.3 else -25.6,1.7 if x_!=.3 else 2.5); S.collection.objects.link(ro); ro.light_linking.receiver_collection=LK_; RIM.append((l,e_))
# embers
nE=240; EM=bpy.data.materials.new('ember'); EM.use_nodes=True; [EM.node_tree.nodes.remove(x) for x in list(EM.node_tree.nodes)]; T=NT(EM.node_tree); e=T.n('ShaderNodeEmission'); e.inputs[0].default_value=(1,.38,.06,1); e.inputs[1].default_value=9; o=T.n('ShaderNodeOutputMaterial'); T.link(e.outputs[0],o.inputs[0])
EMB=raw('emb',np.zeros((nE*4,3)),np.arange(nE*4).reshape(-1,4),EM); EMB.visible_shadow=False; ek=RG.integers(0,nF,nE); es=RG.random((nE,5))
# ---------- the city that was built
B=[]
def rise(o,a,b): B.append((o,a,b)); return o
bm=bmesh.new(); ring(bm,10.15,.3,.75,.62)
for q in range(4):
    for i in range(1,28): a=G[0]+q*math.pi/2+(math.pi/2)*i/28; cyl(bm,10.28*math.cos(a),10.28*math.sin(a),.2,.92,10)
rise(mk('w1',bm,BR2),16.4,18.2)
bm=bmesh.new(); ring(bm,8.85,.55,1.45,.62)
for q in range(4):
    for i in range(1,14): a=G[0]+q*math.pi/2+(math.pi/2)*i/14; cyl(bm,9.08*math.cos(a),9.08*math.sin(a),.27,1.62,12)
    for i in range(90): a=G[0]+q*math.pi/2+.075+(math.pi/2-.15)*(i+.5)/90; box(bm,9.02*math.cos(a),9.02*math.sin(a),1.45,.1,.085,.13,a)
rise(mk('w2',bm,BR),17.0,19.4)
bm=bmesh.new(); ring(bm,6.9,.22,.7,.5); rise(mk('w3',bm,BR2),17.6,19.4)
for sct in range(16):
    bm=bmesh.new(); a0=sct*math.pi/8
    for r in (7.32,7.72,8.12,8.42):
        k=int(math.pi/8*r/.40)
        for i in range(k):
            a=a0+math.pi/8*(i+.5)/k
            if min(abs((a-g+math.pi)%(2*math.pi)-math.pi) for g in G)*r<.75 or random.random()<.05: continue
            hh_=random.uniform(.22,.58); box(bm,r*math.cos(a),r*math.sin(a),0,random.uniform(.24,.32),random.uniform(.24,.33),hh_,a)
            if random.random()<.3: box(bm,r*math.cos(a),r*math.sin(a),hh_,.12,.13,.13,a)
    rise(mk('h%d'%sct,bm,HO),18.0+sct*.09,19.6+sct*.09)
for qi,g in enumerate(G):
    bm=bmesh.new(); c,s=math.cos(g),math.sin(g)
    for side in(-1,1): box(bm,8.45*c-s*side*.42,8.45*s+c*side*.42,0,3.4,.16,.62,g)
    box(bm,10.15*c,10.15*s,0,.62,1.35,1.25,g); box(bm,8.85*c,8.85*s,0,1.0,1.7,1.95,g)
    for side in(-1,1): cyl(bm,9.4*c-s*side*.8,9.4*s+c*side*.8,.26,2.15,14); cyl(bm,10.5*c-s*side*.62,10.5*s+c*side*.62,.2,1.45,12)
    rise(mk('gate%d'%qi,bm,BR2),18.2+qi*.2,20.2+qi*.2)
    bm=bmesh.new(); dome(bm,8.85*c,8.85*s,1.95,.52,1.,24,8); rise(mk('gd%d'%qi,bm,GN),18.6+qi*.2,20.6+qi*.2)
    bm=bmesh.new(); box(bm,10.47*c,10.47*s,.012,.06,.5,.8,g); box(bm,9.36*c,9.36*s,.02,.06,.62,1.15,g); rise(mk('door%d'%qi,bm,DK),18.2+qi*.2,20.2+qi*.2)
bm=bmesh.new(); box(bm,0,0,0,2.7,2.7,.95); box(bm,0,0,.95,1.75,1.75,.6)
for x in(-1,1):
    for y in(-1,1): cyl(bm,1.35*x,1.35*y,.24,1.2,14)
for i in range(4): a=i*math.pi/2; box(bm,1.36*math.cos(a),1.36*math.sin(a),0,.5,.95,1.3,a)
for sx_,sy_,x,y in((1.9,.18,2.45,-.86),(1.9,.18,2.45,.86),(.18,1.9,3.35,0)): box(bm,x,y,0,sx_,sy_,.55)
rise(mk('pal',bm,PL),19.0,21.0); bm=bmesh.new(); dome(bm,0,0,1.55,.86,1.12,48,16,.22); rise(mk('pd',bm,GN),19.6,21.8)
# the hundred thousand: small figures walking in from every side
nW=900; wa=RG.uniform(0,2*math.pi,nW); wr=RG.uniform(11.5,25,nW); wt=RG.uniform(15.0,20.5,nW); ws=RG.uniform(1.1,1.9,nW); wj=RG.uniform(-1,1,(nW,2)); near=np.array([min(G,key=lambda g:wrap(a-g)) for a in wa])
PEO=raw('people',np.zeros((nW*5,3)),np.concatenate([np.arange(nW)[:,None]*5+np.array([[0,1,4],[1,2,4],[2,3,4],[3,0,4]])[k] for k in range(4)]),WK)
# ---------- people we look past
def lathe(prof,n=72,fold=.0,k=11):
    V=[];F=[]
    for z,rx,ry in prof:
        for i in range(n): p=2*math.pi*i/n; q=1+fold*max(0,1-z/1.15)**.8*(math.sin(k*p+2*math.sin(3*p))+.4*math.sin(23*p)); V.append((rx*q*math.cos(p),ry*q*math.sin(p),z))
    m=len(prof)
    for j in range(m-1):
        for i in range(n): F.append((j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i))
    return np.array(V),np.array(F)
pz=[0,.06,.2,.4,.6,.78,.92,1.02,1.09,1.14,1.18,1.21,1.25]; prx=[.40,.385,.35,.315,.29,.28,.285,.29,.275,.235,.17,.10,.07]; pry=[.36,.345,.30,.26,.23,.21,.20,.19,.175,.15,.12,.085,.07]
CV,CF=lathe(list(zip(pz,prx,pry)),fold=.10); MAN=raw('man',CV,CF,BLK); MAN.data.shade_smooth()
def ell(bm,c,r,rot=None):
    m=Matrix.Translation(c)@(rot or Matrix.Identity(4))@Matrix.Diagonal((*r,1)); bmesh.ops.create_uvsphere(bm,u_segments=28,v_segments=18,radius=1,matrix=m)
bm=bmesh.new(); ell(bm,(0,0,1.345),(.088,.10,.118)); HEAD=mk('mhead',bm,SK,True)
tz=[1.350,1.362,1.390,1.428,1.468,1.503,1.532,1.552,1.560]; trr=[.112,.140,.163,.171,.163,.141,.106,.060,.012]
TV,TF=lathe(list(zip(tz,trr,[x*1.06 for x in trr])),n=80); tp=np.arctan2(TV[:,1],TV[:,0]); TV[:,:2]*=(1+.075*np.abs(np.sin(TV[:,2]*58+tp*1.0)))[:,None]; TV[:,2]+=.012*np.sin(tp*1.+.6)
TWR=raw('twrap',TV,TF,mat('turban',(.20,.165,.12),.85)); TWR.data.shade_smooth()
bm=bmesh.new(); ell(bm,(.05,-.128,1.27),(.034,.016,.15)); TUR=mk('ttail',bm,TWR.data.materials[0],True)
MANS=[MAN,HEAD,TUR,TWR]
for o in MANS: o.location=(0,-27.6,0)
def meta(name,parts,m):
    d=bpy.data.metaballs.new(name); d.resolution=.028; d.render_resolution=.02; d.threshold=.35; o=bpy.data.objects.new(name,d); S.collection.objects.link(o)
    for a,b,r0,r1 in parts:
        a,b=Vector(a),Vector(b); n=max(2,int((b-a).length/(.3*min(r0,r1)))+1)
        for i in range(n): f_=i/(n-1); e=d.elements.new(); e.co=a.lerp(b,f_); e.radius=(r0*(1-f_)+r1*f_)*1.38
    d.materials.append(m); return o
CL1=mat('coat',(.035,.038,.05),.7,spec=.4); CL2=mat('kid',(.12,.045,.035),.7,spec=.4)
def person(n,s,x,hand,m,kid=False):
    P=[((-.085,0,.04),(-.08,0,.44),.060,.080),((.085,0,.04),(.08,0,.44),.060,.080),((-.085,.05,.03),(-.085,-.03,.03),.05,.05),((.085,.05,.03),(.085,-.03,.03),.05,.05),((-.075,0,.50),(-.11,0,.98),.105,.115),((.075,0,.50),(.11,0,.98),.105,.115),((0,0,.55),(0,0,1.0),.12,.12),((-.17,0,1.03),(.17,0,1.03),.075,.075),((0,0,1.05),(0,0,1.18),.055,.05)]
    for sd_ in(-1,1):
        if sd_==hand: P+=[((sd_*.2,0,1.0),(sd_*.27,.0,.74),.062,.050),((sd_*.27,0,.74),(sd_*.34,.0,.55 if not kid else 1.02),.048,.038)]
        else: P+=[((sd_*.2,0,1.0),(sd_*.245,0,.74),.062,.050),((sd_*.245,0,.74),(sd_*.235,.03,.50),.048,.040)]
    b=meta(n,P,m); h=meta(n+'hd',[((0,.0,1.30),(0,.0,1.37),.105 if not kid else .13,.105 if not kid else .135)],SK); 
    for o in(b,h): o.scale=(s,s,s); o.location=(x,-27.9,0)
    return [b,h]
PAIR=person('dad',1.06,-.22,1,CL1)+person('kid_',.62,.36,-1,CL2,True)
for o in MANS+PAIR: LK_.objects.link(o)
# ---------- the city of today
MSQ=[(-7.5,-6,1.),(6.8,3,1.25),(-19,9,1.3),(9.5,-13.5,.8),(25,8,1.3),(-3,24,1.6),(-34,28,1.7),(33,34,1.8),(4,52,2.2),(-24,58,2.3)]
BX=[]; 
for gy in np.arange(-21,118,1.55):
    for gx in np.arange(-66,66,1.45):
        x=gx+.45*math.sin(gy*.21)+RG.uniform(-.12,.12); y=gy+.5*math.sin(gx*.17)+RG.uniform(-.12,.12)
        if any(abs(x-a)<1.75*k and abs(y-b)<1.6*k for a,b,k in MSQ): continue
        if abs(x-river(y))<2.5 or RG.random()<.10 or (abs(x)<2.2 and y<-17.5): continue
        d=math.hypot(x,y+27); hb=float(np.clip(RG.lognormal(-.75,.5),.22,1.1)*(1+min(d,70)*.010)); hb=hb*RG.uniform(1.6,2.6) if RG.random()<.035 and d>22 else hb
        BX.append((x,y,RG.uniform(.7,1.15),RG.uniform(.7,1.2),hb,d))
BX=np.array(BX); nB=len(BX); V=[];UV=[]; 
co=np.array([(-1,-1),(1,-1),(1,1),(-1,1)])/2
VB=np.zeros((nB,8,3)); 
for j in range(4):
    for k in(0,1): VB[:,j+4*k,0]=BX[:,0]+co[j,0]*BX[:,2]; VB[:,j+4*k,1]=BX[:,1]+co[j,1]*BX[:,3]; VB[:,j+4*k,2]=k*BX[:,4]
FQ=np.array([(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7),(4,5,6,7)]); FB=(np.arange(nB)[:,None,None]*8+FQ).reshape(-1,4)
uvb=np.zeros((nB,5,4,2)); cell=.066
for f_,ax in((0,2),(1,3),(2,2),(3,3)):
    wn=np.maximum(3,np.round(BX[:,ax]/cell)); hn=np.maximum(2,np.round(BX[:,4]/cell)); o_=np.arange(nB)*41.+f_*13
    uvb[:,f_,0]=np.stack([o_,o_*0],1); uvb[:,f_,1]=np.stack([o_+wn,o_*0],1); uvb[:,f_,2]=np.stack([o_+wn,hn],1); uvb[:,f_,3]=np.stack([o_,hn],1)
uvb[:,4]=-5
wave=lambda d:32.0+np.minimum(d,75)*.068
def win(T,b,co_):
    u=T.n('ShaderNodeUVMap',uv_map='uv'); fl=T.n('ShaderNodeVectorMath',operation='FLOOR'); T.link(u.outputs[0],fl.inputs[0]); fr=T.n('ShaderNodeVectorMath',operation='FRACTION'); T.link(u.outputs[0],fr.inputs[0]); wn=T.n('ShaderNodeTexWhiteNoise',noise_dimensions='2D'); T.link(fl.outputs[0],wn.inputs['Vector']); q=T.n('ShaderNodeSeparateXYZ'); T.link(fr.outputs[0],q.inputs[0]); r=T.n('ShaderNodeSeparateXYZ'); T.link(u.outputs[0],r.inputs[0])
    a=T.m('MULTIPLY',T.m('LESS_THAN',T.m('ABSOLUTE',T.m('SUBTRACT',q.outputs[0],.5)),.27),T.m('LESS_THAN',T.m('ABSOLUTE',T.m('SUBTRACT',q.outputs[1],.5)),.3)); a=T.m('MULTIPLY',a,T.m('GREATER_THAN',wn.outputs[0],at(T,'den'))); a=T.m('MULTIPLY',a,T.m('GREATER_THAN',r.outputs[1],-.5))
    cdw=T.n('ShaderNodeCameraData'); fd=T.sm(14.,40.,cdw.outputs['View Distance']); a=T.m('ADD',T.m('MULTIPLY',a,T.m('SUBTRACT',1.,fd)),T.m('MULTIPLY',T.m('MULTIPLY',fd,.055),T.m('GREATER_THAN',r.outputs[1],-.5)))
    tm=T.val('time'); a=T.m('MULTIPLY',a,T.sm(0.,1.1,T.m('SUBTRACT',T.m('SUBTRACT',tm,at(T,'ph')),T.m('MULTIPLY',wn.outputs[0],1.4)))); c=T.mix(T.m('FRACT',T.m('MULTIPLY',wn.outputs[0],17.)),(1.,.52,.20,1),(1.,.80,.52,1)); T.link(c,b.inputs['Emission Color']); zq=T.n('ShaderNodeSeparateXYZ'); T.link(co_,zq.inputs[0]); gl=T.m('MULTIPLY',T.m('EXPONENT',T.m('MULTIPLY',zq.outputs[2],-6.5)),T.m('MULTIPLY',T.sm(0.,1.6,T.m('SUBTRACT',tm,at(T,'ph'))),.42)); gl=T.m('MULTIPLY',gl,T.m('GREATER_THAN',r.outputs[1],-.5)); T.link(T.mix(T.m('GREATER_THAN',a,.02),(1.,.33,.07,1),c),b.inputs['Emission Color']); T.link(T.m('ADD',T.m('MULTIPLY',a,1.9),gl),b.inputs['Emission Strength']); return b.outputs[0]
MB=mat('modern',(.30,.25,.20),.85,.2,2,extra=win); MOD=raw('modern',VB.reshape(-1,3),FB,MB,{'ph':np.repeat(wave(BX[:,5]),8),'den':np.repeat(.66+.33*RG.random(nB)**.8,8)},uvb.reshape(-1,2))
LP=[]
for gy in np.arange(-20.2,118,1.55):
    for gx in np.arange(-66,66,.72):
        x=gx+.45*math.sin(gy*.21)-.72; y=gy+.5*math.sin(gx*.17)-.02
        if abs(x-river(y))<1.9 or RG.random()<.42 or (abs(x)<1.6 and y<-19): continue
        LP.append((x+RG.uniform(-.06,.06),y,RG.uniform(.2,.3)))
for y in np.arange(-24,118,.7): LP+= [(river(y)-1.85,y,.26),(river(y)+1.85,y,.26)]
LP=np.array(LP); nL=len(LP); ld=np.hypot(LP[:,0],LP[:,1]+27); lr=.017+ld*.00080; oc=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]); of=np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])
LM=bpy.data.materials.new('lamp'); LM.use_nodes=True; [LM.node_tree.nodes.remove(x) for x in list(LM.node_tree.nodes)]; T=NT(LM.node_tree); tm=T.val('time'); e=T.n('ShaderNodeEmission'); T.link(T.mix(at(T,'seed'),(1.,.42,.10,1),(1.,.74,.42,1)),e.inputs[0]); lit=T.sm(0.,.7,T.m('SUBTRACT',tm,at(T,'ph'))); T.link(T.m('MULTIPLY',lit,7.),e.inputs[1]); g=T.n('ShaderNodeGroup'); g.node_tree=FG; T.link(e.outputs[0],g.inputs[0]); tr=T.n('ShaderNodeBsdfTransparent'); mx_=T.n('ShaderNodeMixShader'); T.link(T.m('GREATER_THAN',lit,.02),mx_.inputs[0]); T.link(tr.outputs[0],mx_.inputs[1]); T.link(g.outputs[0],mx_.inputs[2]); o=T.n('ShaderNodeOutputMaterial'); T.link(mx_.outputs[0],o.inputs[0])
LAMP=raw('lamps',(LP[:,None]+oc[None]*lr[:,None,None]).reshape(-1,3),(np.arange(nL)[:,None,None]*6+of).reshape(-1,3),LM,{'ph':np.repeat(wave(ld)+RG.uniform(-.3,.3,nL),6),'seed':np.repeat(RG.random(nL)**2,6)}); LAMP.visible_shadow=False
# mosques: the skyline that says where we are
MQ=[]; bm=bmesh.new(); bd=bmesh.new(); bt=bmesh.new()
for x,y,k in((-7.5,-6,1.),(6.8,3,1.25),(-19,9,1.3),(9.5,-13.5,.8),(25,8,1.3),(-3,24,1.6),(-34,28,1.7),(33,34,1.8),(4,52,2.2),(-24,58,2.3)):
    box(bm,x,y,0,1.7*k,1.7*k,.75*k); cyl(bm,x,y,.62*k,1.05*k,24); dome(bd,x,y,1.05*k,.66*k,1.1,32,12,.25)
    for sx_ in(-1,1): cyl(bm,x+sx_*1.05*k,y-.7*k,.10*k,2.5*k,14); cyl(bm,x+sx_*1.05*k,y-.7*k,.155*k,.10*k,14,1.95*k); dome(bd,x+sx_*1.05*k,y-.7*k,2.5*k,.115*k,1.5,16,6,.3); cyl(bt,x+sx_*1.05*k,y-.7*k,.125*k,.07*k,14,2.05*k); cyl(bt,x+sx_*1.05*k,y-.7*k,.108*k,.05*k,14,2.42*k)
    cyl(bt,x,y,.665*k,.05*k,32,1.02*k); MQ.append((x,y))
def glowm(col,k0,h0):
    def f(T,b,co_): tm=T.val('time'); q=T.n('ShaderNodeSeparateXYZ'); T.link(co_,q.inputs[0]); b.inputs['Emission Color'].default_value=(*col,1); T.link(T.m('MULTIPLY',T.sm(33.4,36.6,tm),T.m('MULTIPLY',T.m('EXPONENT',T.m('MULTIPLY',q.outputs[2],-h0)),k0)),b.inputs['Emission Strength']); return b.outputs[0]
    return f
MM=mat('mosque',(.62,.50,.34),.8,extra=glowm((1.,.50,.18),.55,.55)); MD=mat('mdome',(.02,.20,.22),.3,spec=.5,extra=glowm((.05,.42,.44),.30,.12)); MT=mat('mlight',(.1,.3,.15),.5,extra=glowm((.10,1.,.42),5.,0.))
MOSQ=[mk('mq',bm,MM),mk('mqd',bd,MD),mk('mqt',bt,MT)]
# ---------- sky and sun
W=bpy.data.worlds.new('w'); S.world=W; W.use_nodes=True; [W.node_tree.nodes.remove(x) for x in list(W.node_tree.nodes)]; T=NT(W.node_tree); tc=T.n('ShaderNodeTexCoord'); q=T.n('ShaderNodeSeparateXYZ'); T.link(tc.outputs['Generated'],q.inputs[0]); up=T.m('MAXIMUM',q.outputs[2],0.)
zc=T.n('ShaderNodeRGB'); zc.name='zen'; hc=T.n('ShaderNodeRGB'); hc.name='hor'; sky=T.mix(T.m('POWER',up,.55),hc.outputs[0],zc.outputs[0]); vo=T.n('ShaderNodeTexVoronoi'); T.link(tc.outputs['Generated'],vo.inputs['Vector']); vo.inputs['Scale'].default_value=95; sr=T.n('ShaderNodeSeparateColor'); T.link(vo.outputs['Color'],sr.inputs[0])
st=T.m('MULTIPLY',T.sm(.11,.0,vo.outputs['Distance']),T.m('MULTIPLY',T.m('POWER',sr.outputs[0],5.),1.6)); st=T.m('MULTIPLY',T.m('MULTIPLY',st,T.sm(.03,.28,up)),T.val('stars',1.)); av=T.n('ShaderNodeVectorMath',operation='ADD'); T.link(sky,av.inputs[0]); T.link(T.xyz(st,st,T.m('MULTIPLY',st,1.15)),av.inputs[1]); bg=T.n('ShaderNodeBackground'); T.link(av.outputs[0],bg.inputs[0]); wo=T.n('ShaderNodeOutputWorld'); T.link(bg.outputs[0],wo.inputs[0])
sun=bpy.data.lights.new('sun','SUN'); so=bpy.data.objects.new('sun',sun); S.collection.objects.link(so); sun.angle=math.radians(1.3)
HORC=[(0,(.020,.034,.095)),(12.5,(.024,.036,.098)),(15,(.52,.19,.10)),(17,(1.0,.46,.19)),(20,(.86,.62,.38)),(25,(.86,.62,.37)),(28,(.62,.34,.13)),(30.2,(.56,.27,.11)),(32.4,(.42,.12,.07)),(35,(.095,.050,.070)),(38,(.075,.045,.060)),(42,(.075,.045,.060))]
ZENC=[(0,(.0035,.006,.022)),(12.5,(.004,.007,.025)),(15,(.05,.07,.16)),(17,(.14,.24,.50)),(20,(.06,.27,.78)),(25,(.07,.27,.76)),(28,(.50,.28,.11)),(30.2,(.30,.18,.13)),(32.4,(.05,.04,.10)),(35,(.008,.010,.032)),(42,(.005,.008,.026))]
SUNK=[(0,(.22,-35,40,.42,.58,1)),(12.5,(.22,-35,40,.42,.58,1)),(14.2,(.02,86,4,1,.5,.25)),(17,(5.2,80,11,1,.55,.27)),(20.5,(7.2,64,26,1,.76,.50)),(25,(7.4,40,34,1,.80,.56)),(28,(1.2,0,34,1,.7,.42)),(30.4,(1.1,-62,14,1,.52,.26)),(32.4,(.35,-80,3,1,.36,.16)),(33.6,(.0,-84,1,.5,.5,1)),(36,(.05,-20,45,.5,.6,1)),(42,(.05,-20,45,.5,.6,1))]
DEN=[(0,.0085),(12.5,.0085),(17,.0080),(21,.0048),(25,.0055),(27.2,.045),(28.3,.115),(29.3,.115),(31.4,.022),(34,.0085),(42,.0085)]
cam_=bpy.data.cameras.new('c'); cam_.sensor_fit='HORIZONTAL'; cam_.lens=42; cam_.clip_end=600; cam=bpy.data.objects.new('c',cam_); S.collection.objects.link(cam); S.camera=cam
CP=spline([0,5,10,15,20.5,25.5,30.5,36,42],[(.62,-31.55,1.30,.05,-8,2.7),(.58,-31.8,2.0,.05,-8,2.4),(.1,-33.0,11.0,0,-2,1.6),(-2.2,-31.5,20.5,0,2.2,0),(-8.4,-28.2,16.5,.2,2.6,.4),(-13,-24.2,10.8,.4,2.4,1.2),(-11.2,-27.4,8.2,.6,2,2.4),(-4.6,-31.8,5.2,.4,0,3.6),(.42,-32.7,1.75,.1,-8,3.3)])
def hide(o,v):
    if o.hide_render!=v: o.hide_render=v
def update(t):
    p=CP(t); pos,tg=Vector(p[:3]),Vector(p[3:]); cam.location=pos; cam.rotation_euler=(tg-pos).to_track_quat('-Z','Y').to_euler()
    h_,z_=key(t,HORC),key(t,ZENC); W.node_tree.nodes['hor'].outputs[0].default_value=(*h_,1); W.node_tree.nodes['zen'].outputs[0].default_value=(*z_,1); FG.nodes['hz'].outputs[0].default_value=(*h_,1); FG.nodes['dens'].outputs[0].default_value=float(key(t,[(a,(b,)) for a,b in DEN])[0]); W.node_tree.nodes['stars'].outputs[0].default_value=1.1*(1-ss(12.5,15,t))+.6*ss(34,37,t)
    k=key(t,SUNK); sun.energy=float(k[0]); sun.color=k[3:]; az,el=math.radians(k[1]),math.radians(k[2]); d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el)*.55,math.sin(el))); so.rotation_euler=d.to_track_quat('Z','Y').to_euler()
    for M in(FM,MB,LM,MM,MD,MT): M.node_tree.nodes['time'].outputs[0].default_value=t
    FM.node_tree.nodes['off'].outputs[0].default_value=13.6; hide(FIRE,t>17.4)
    tot=0
    for l,ph_,e_,r_ in FL:
        on=ss(ph_,ph_+.9,t)*(1-ss(13.7,16.2,t)); l.energy=e_*on*(.88+.12*math.sin(t*11+r_*7)*math.sin(t*6.3+r_)); hide_=on<=0; tot+=on/len(FL)
    for l,e_ in RIM: l.energy=e_*((14+520*tot)*(1-.86*ss(4.6,7.2,t)) if t<16 else 190*ss(35,39,t)); l.color=(1,.40,.12) if t<16 else (1,.62,.32)
    # embers
    if t<17:
        life=.9+1.5*es[:,0]; ag=((t/life+es[:,1])%1); b=ROUND[ek]; al=(t-ag*life>b[:,2])&(t<14.6+es[:,2]); r=.028*(1-ag)*al; X=b[:,0]+(es[:,3]-.5)*1.4*ag+.12*np.sin(t*3+es[:,4]*9); Y=b[:,1]+(es[:,4]-.5)*1.*ag; Z=.4+ag*(1.2+1.9*es[:,2]); q=np.stack([np.stack([X+a*r,Y,Z+c*r],1) for a,c in((-1,0),(0,-1),(1,0),(0,1))],1); EMB.data.vertices.foreach_set('co',q.astype(np.float32).ravel()); EMB.data.update()
    hide(EMB,t>=17)
    old=28.75
    sink=1-.55*ss(26.3,28.7,t)
    for i,(o,a,b) in enumerate(B): hide(o,t<a or t>old); o.scale=(1,1,max(.001,eo(a,b,t)**1.0*(sink if t>26 else 1)*(1-.22*((i*7)%5)/5*ss(26.3,28.5,t))))
    hide(ASHO,t>old)
    RFAR[1]=GR if t>old else WA
    # workers
    hide(PEO,t<15 or t>old)
    if 15<=t<=old:
        g=ss(0,1,0); u_=np.clip((t-wt)*ws/14.,0,1); ox,oy=wr*np.cos(wa),wr*np.sin(wa); gx,gy=11.2*np.cos(near)+wj[:,0]*.5,11.2*np.sin(near)+wj[:,1]*.5; ix,iy=(7.6)*np.cos(near)+wj[:,0]*.2,7.6*np.sin(near)+wj[:,1]*.2
        a=np.clip(u_/.7,0,1); c=np.clip((u_-.7)/.3,0,1); X=ox+(gx-ox)*a+(ix-gx)*c; Y=oy+(gy-oy)*a+(iy-gy)*c; v=(t>wt-1.0)&(u_<1); H=.17*v*np.clip((t-wt+1)/.8,0,1); R=.036*v; bob=.012*np.abs(np.sin(t*7+wa*40)); q=np.stack([np.stack([X+a_*R,Y+b_*R,bob+0*X+.01],1) for a_,b_ in((-1,-1),(1,-1),(1,1),(-1,1))]+[np.stack([X,Y,bob+H],1)],1); PEO.data.vertices.foreach_set('co',q.astype(np.float32).ravel()); PEO.data.update()
    # the man, his cloak in the wind
    for o in MANS: hide(o,t>15)
    if t<=15:
        z=CV[:,2]; lo=np.clip(1-z/1.15,0,1); q=CV.copy(); q[:,0]+=lo**1.5*(.075*math.sin(t*1.15)+.045*np.sin(t*2.3+CV[:,1]*7)+.10); q[:,1]+=lo**1.6*(.05*np.sin(t*1.7+CV[:,0]*6)); MAN.data.vertices.foreach_set('co',q.astype(np.float32).ravel()); MAN.data.update()
    for o in PAIR: hide(o,t<31)
    for o in [MOD,LAMP]+MOSQ: hide(o,t<=old)
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=PCT; S.render.fps=FPS
try: S.render.engine='BLENDER_EEVEE'
except TypeError: S.render.engine='BLENDER_EEVEE_NEXT'
E=S.eevee; E.taa_render_samples=int(os.environ.get('SPP','16'))
for k,v in(('use_raytracing',True),('use_shadows',True)):
    if hasattr(E,k): setattr(E,k,v)
S.view_settings.view_transform='AgX'; LK=[i.identifier for i in S.view_settings.bl_rna.properties['look'].enum_items]; S.view_settings.look=next((l for l in('AgX - Medium High Contrast','AgX - Punchy') if l in LK),'None')
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=95; os.makedirs(OUT,exist_ok=True); OUT=os.path.abspath(OUT)
if MODE.startswith('t'): L=[round(float(x)*FPS) for x in MODE[1:].split(',')]
else: a,b,c=[int(x) for x in MODE.split(':')]; L=list(range(a,b,c))
print('FILM objects',len(S.objects),'flames',nF,'buildings',nB,'lamps',nL); t0=time.time()
for f_ in L:
    fn=os.path.join(OUT,f'{f_:04d}.jpg')
    if not MODE.startswith('t') and os.path.exists(fn): continue
    update(f_/FPS); S.render.filepath=fn; bpy.ops.render.render(write_still=True)
print('FILM done',len(L),round(time.time()-t0,1),'s')
