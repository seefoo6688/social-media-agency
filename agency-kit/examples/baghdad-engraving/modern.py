# Baghdad tonight, seen from the roof of a house: water tanks, palms, the river and its bridges, the split turquoise dome
RM=np.random.default_rng(9); OLD=[MOD,LAMP]+MOSQ
def boxes(n,A,m):  # x,y,z,sx,sy,sz,angle
    A=np.asarray(A,float); c,s=np.cos(A[:,6]),np.sin(A[:,6]); V=np.zeros((len(A),8,3))
    for i,(dx,dy) in enumerate(((-.5,-.5),(.5,-.5),(.5,.5),(-.5,.5))):
        for k in(0,1): V[:,i+4*k]=np.stack([A[:,0]+dx*A[:,3]*c-dy*A[:,4]*s,A[:,1]+dx*A[:,3]*s+dy*A[:,4]*c,A[:,2]+k*A[:,5]],1)
    Q=np.array([(3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]); return raw(n,V.reshape(-1,3),(np.arange(len(A))[:,None,None]*8+Q).reshape(-1,4),m)
def quads(n,V,m): V=np.asarray(V,float).reshape(-1,3); return raw(n,V,np.arange(len(V)).reshape(-1,4),m)
def glowmat(n,h,k):
    M=bpy.data.materials.new(n); M.use_nodes=True; [M.node_tree.nodes.remove(x) for x in list(M.node_tree.nodes)]; T=NT(M.node_tree); e=T.n('ShaderNodeEmission'); e.inputs[0].default_value=lin(h); e.inputs[1].default_value=k; o=T.n('ShaderNodeOutputMaterial'); T.link(e.outputs[0],o.inputs[0]); return M
WINM,LMPM,NEON=glowmat('win','FFCB66',1.),glowmat('lmp','FFE9B0',1.15),glowmat('neon','66E0C4',.95); MB2=mat('mod',(.5,.5,.5))
TH=math.radians(13); cT,sT=math.cos(TH),math.sin(TH); rot=lambda u,v:(u*cT-v*sT,u*sT+v*cT)
ICON=[(-8.1,-2.6,2.6),(8.6,6,2.0),(-15,14,2.6),(4.5,22,2.6),(22,1,2.2),(-2.2,-12.4,1.6)]
HB,CL,WN,LM_,TK=[],[],[],[],[]
def windows(x,y,z,w,d,h,a,fl):
    c,s=math.cos(a),math.sin(a); 
    for (nx,ny,L_,off) in((0,-1,w,d/2),(1,0,d,w/2),(-1,0,d,w/2)):
        N_=(nx*c-ny*s,nx*s+ny*c); 
        if N_[1]>.35: continue
        t=(-N_[1],N_[0]); k=max(1,int(L_/.24)); ccx,ccy=x+N_[0]*(off+.006),y+N_[1]*(off+.006)
        for f_ in range(fl):
            for i in range(k):
                if RM.random()>.55: continue
                u=(i+.5)/k*L_-L_/2; z0=z+(f_+.38)*h/fl; hh_=h/fl*.40; ww=.055; WN.append([(ccx+t[0]*(u+p*ww),ccy+t[1]*(u+p*ww),z0+q_*hh_) for p,q_ in((-1,0),(1,0),(1,1),(-1,1))])
bu,bv=2.9,2.1; st=.42
for iu in range(-24,26):
    for iv in range(-9,48):
        au,av=iu*(bu+st)+(iu//4)*.55,iv*(bv+st)+(iv//5)*.55-8; X0,Y0=rot(au,av)
        if Y0<-21.5 or Y0>105 or abs(X0)>14+(Y0+30)*.62: continue
        far=Y0>38
        for k in range(3):  # lamps along each street
            x,y=rot(au+bu/2+st/2,av-bv/2+k*bv/2); 
            if abs(x-river(y))>1.9 and RM.random()<.8: LM_.append((x,y,.42,.6))
        if any(math.hypot(X0-a,Y0-b)<k_ for a,b,k_ in ICON): continue
        for cu in range(2 if far else 3):
            for cv in range(2):
                w,d=bu/(2 if far else 3)*.97,bv/2*.96; x,y=rot(au-bu/2+(cu+.5)*bu/(2 if far else 3),av-bv/2+(cv+.5)*bv/2)
                if abs(x-river(y))<2.35: continue
                r=RM.random(); fl=2 if r<.55 else 3 if r<.86 else 4; fl=int(RM.integers(6,10)) if r>.985 and Y0>4 else fl; h=fl*.24+.04; ww,dd=w*RM.uniform(.84,1),d*RM.uniform(.84,1); HB.append((x,y,0,ww,dd,h,TH)); windows(x,y,0,ww,dd,h,TH,fl)
                if not far:  # what every Baghdad roof carries
                    c,s=cT,sT; at_=lambda u,v:(x+u*c-v*s,y+u*s+v*c)
                    for (u,v,a,b) in((0,-dd/2+.015,ww,.03),(0,dd/2-.015,ww,.03),(-ww/2+.015,0,.03,dd),(ww/2-.015,0,.03,dd)): CL.append((*at_(u,v),h,a,b,.075,TH))
                    u,v=RM.uniform(-.5,.5)*ww*.5,RM.uniform(-.5,.5)*dd*.4; CL.append((*at_(u,v),h,.26,.24,.20,TH))
                    if RM.random()<.75: TK.append((*at_(-u*.9+.1,-v),h+.03,RM.uniform(.055,.075),.13))
boxes('mb',HB,MB2); boxes('mclut',CL,MB2)
bm=bmesh.new(); [cyl(bm,x,y,r,h,10,z) for x,y,z,r,h in TK]; mk('tanks',bm,MB2)
quads('wins',WN,WINM)
# river, bridges with their lights
bm=bmesh.new(); 
for y in(-9,5,17,33,56):
    x=river(y); box(bm,x,y,.30,4.6,.42,.07,.05); [box(bm,x+k,y,0,.12,.36,.3) for k in(-1.3,-.45,.45,1.3)]; LM_+= [(x-2.2+i*.4,y-.2,.52,.55) for i in range(12)]
mk('bridge',bm,MB2); LM_+= [(river(y)+sd*1.75,y,.26,.6) for y in np.arange(-20,100,.62) for sd in(-1,1)]
# the martyrs' monument: one dome, split, each half slipped past the other
def half(bm,x,y,r,sg,sl,n=22,m=20):
    P=lambda j:(math.cos(math.pi/2*j/m)**.72,1.72*(math.sin(math.pi/2*j/m)*(1+.16*(j/m)**5))); R_=[]
    for rr in(1,.93):
        R_.append([[bm.verts.new((x+sg*(sl[0]+.0)+rr*r*P(j)[0]*math.cos(a)*1.,y+sg*sl[1]+rr*r*P(j)[0]*math.sin(a),(P(j)[1]*r*rr)+.12)) for a in[math.radians(-90 if sg>0 else 90)+math.pi*i/n for i in range(n+1)]] for j in range(m+1)])
    for k,(Q) in enumerate(R_):
        for j in range(m):
            for i in range(n): f=(Q[j][i],Q[j][i+1],Q[j+1][i+1],Q[j+1][i]); bm.faces.new(f if k==0 else f[::-1]).smooth=True
    for j in range(m):
        for i in(0,n): bm.faces.new((R_[0][j][i],R_[1][j][i],R_[1][j+1][i],R_[0][j+1][i]))
bm=bmesh.new(); half(bm,-8.1,-2.6,1.35,1,(.16,-.52)); half(bm,-8.1,-2.6,1.35,-1,(.16,-.52)); mk('shahid',bm,GN)
bm=bmesh.new(); cyl(bm,-8.1,-2.6,2.35,.12,48); mk('shbase',bm,PL)
for i in range(30): a=2*math.pi*i/30; LM_.append((-8.1+2.3*math.cos(a),-2.6+2.3*math.sin(a),.22,.55))
# mosques with proper shoulders, drums, balconies
bm=bmesh.new(); bd=bmesh.new(); bo2=bmesh.new(); ngl=[]
def mosque(x,y,k,a):
    c,s=math.cos(a),math.sin(a); at_=lambda u,v:(x+(u*c-v*s)*k,y+(u*s+v*c)*k)
    box(bm,x,y,0,2.2*k,1.9*k,.62*k,a); box(bm,x,y,.62*k,1.25*k,1.25*k,.20*k,a); cyl(bm,x,y,.50*k,.34*k,28,.82*k); dome(bd,x,y,1.16*k,.56*k,1.18,36,14,.26)
    px,py=at_(0,-.99); box(bm,px,py,0,.72*k,.16*k,.92*k,a); qx,qy=at_(0,-1.08); arch(bo2,qx,qy,.02,.42*k,.74*k,a-math.pi/2)
    for u in(-.85,-.62,.62,.85): qx,qy=at_(u,-.957); arch(bo2,qx,qy,.12*k,.14*k,.36*k,a-math.pi/2,5)
    for i in range(12): p=2*math.pi*i/12; arch(bo2,x+.505*k*math.cos(p),y+.505*k*math.sin(p),.9*k,.09*k,.2*k,p,4)
    for sx_ in(-1,1):
        mx_,my_=at_(sx_*1.02,-.82); cyl(bm,mx_,my_,.115*k,1.5*k,16); cyl(bm,mx_,my_,.17*k,.06*k,16,1.5*k); cyl(bm,mx_,my_,.09*k,.62*k,16,1.5*k); cyl(bm,mx_,my_,.135*k,.05*k,16,2.12*k); cyl(bm,mx_,my_,.06*k,.22*k,12,2.17*k); dome(bd,mx_,my_,2.39*k,.085*k,1.7,14,7,.3)
        ngl.append((mx_,my_,1.60*k,.177*k,.035*k)); ngl.append((mx_,my_,2.17*k,.14*k,.03*k))
for x,y,k,a in((8.6,6,1.15,-.25),(-15,14,1.5,.2),(4.5,22,1.6,0.05),(22,1,1.25,-.35),(-2.2,-12.4,.78,.1)): mosque(x,y,k,a)
mk('msq',bm,PL); mk('msqd',bd,GN); mk('msqo',bo2,WINM); bm=bmesh.new(); [cyl(bm,x,y,r,h,16,z) for x,y,z,r,h in ngl]; mk('msqn',bm,NEON)
# lamps: small bright points that stay the same size on screen
def lamps(L,k=1.):
    L=np.array(L); e=np.array([.5,-29.,3.]); d=np.linalg.norm(L[:,:3]-e,axis=1); r=(.0095+d*.00072)*L[:,3]*1.25; o_=np.array([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]); return raw('lm2',(L[:,None,:3]+o_[None]*r[:,None,None]).reshape(-1,3),(np.arange(len(L))[:,None,None]*6+np.array([(0,2,4),(2,1,4),(1,3,4),(3,0,4),(2,0,5),(1,2,5),(3,1,5),(0,3,5)])).reshape(-1,3),LMPM)
lamps(LM_)
MODN=[o for o in S.objects if o.name in('mb','mclut','tanks','wins','bridge','shahid','shbase','msq','msqd','msqo','msqn','lm2')]
# the roof they stand on
RZ=1.25; bm=bmesh.new(); box(bm,0,-29.2,0,7.2,5.4,RZ); box(bm,0,-26.62,RZ,7.2,.16,.36); [box(bm,x,-26.62,RZ,.22,.22,.46) for x in(-3.5,-1.75,0,1.75,3.5)]
for x in(-3.52,3.52): box(bm,x,-29.2,RZ,.16,5.4,.36)
RF=mat('roofm',(.5,.5,.5)); mk('roof',bm,RF); bm=bmesh.new(); [box(bm,1.72+dx,-27.35+dy,RZ,.05,.05,.42) for dx in(-.26,.26) for dy in(-.2,.2)]; box(bm,1.72,-27.35,RZ+.42,.66,.52,.05); 
V_=[[bm.verts.new((1.72-.30+.60*k,-27.35+.24*math.cos(p),RZ+.72+.24*math.sin(p))) for p in[2*math.pi*i/20 for i in range(20)]] for k in(0,1)]
for i in range(20): bm.faces.new((V_[0][i],V_[0][(i+1)%20],V_[1][(i+1)%20],V_[1][i]))
bm.faces.new(V_[0][::-1]); bm.faces.new(V_[1]); mk('tank1',bm,RF)
MODN+=[o for o in S.objects if o.name in('roof','tank1')]
for o in PAIR: o.location.z=-50
# father and child from behind: long robes that fall in folds, a scarf on the father, the child pointing at the lights
ROB,SCF,HAR=mat('robe',(.6,.6,.6)),mat('scarf',(.6,.3,.2)),mat('hair',(.05,.04,.04)); FAM=[]
def cloth(n,prof,m,x,y,z,sc,fold,k,seed):
    V,F=lathe(prof,n=120,fold=fold,k=k); o=raw(n,V*sc,F,m); o.data.shade_smooth(); o.location=(x,y,z); FAM.append(o); return o
rz=[0,.03,.25,.5,.72,.90,1.02,1.10,1.16,1.20,1.23,1.27]
def body(n,x,y,sc,seed): return cloth(n,list(zip(rz,[.215,.222,.200,.180,.170,.178,.196,.205,.190,.140,.075,.058],[.165,.170,.150,.132,.124,.126,.130,.128,.112,.090,.062,.055])),ROB,x,y,RZ,sc,.10,7+seed,seed)
def limb(n,P,m,sc,x,y,res=.020):
    d=bpy.data.metaballs.new(n); d.resolution=res; d.render_resolution=res; d.threshold=.35; o=bpy.data.objects.new(n,d); S.collection.objects.link(o)
    for a,b,r0,r1 in P:
        a,b=Vector(a),Vector(b); k=max(2,int((b-a).length/(.3*min(r0,r1)))+1)
        for i in range(k): f_=i/(k-1); e=d.elements.new(); e.co=a.lerp(b,f_); e.radius=(r0*(1-f_)+r1*f_)*1.38
    d.materials.append(m); o.scale=(sc,)*3; o.location=(x,y,RZ); FAM.append(o); return o
FX,FY,KX=-.10,-27.45,.335; FS,KS=1.12,.70
body('fbody',FX,FY,FS,0); body('kbody',KX,FY+.02,KS,2)
hz_=(1.045-.0)*KS  # where the two hands meet
limb('farm',[((.165,0,1.09),(.235,.0,.86),.060,.052),((.235,0,.86),(.262,.02,.68),.050,.040)],ROB,FS,FX,FY); limb('farm2',[((-.165,0,1.09),(-.225,.0,.86),.060,.052),((-.225,0,.86),(-.215,.05,.66),.050,.040)],ROB,FS,FX,FY)
limb('karm',[((-.165,0,1.08),(-.20,.0,1.02),.056,.050),((-.20,0,1.02),(-.215,.01,1.10),.046,.040)],ROB,KS,KX,FY+.02); limb('karm2',[((.16,0,1.09),(.27,.16,1.16),.056,.046),((.27,.16,1.16),(.36,.40,1.27),.044,.030)],ROB,KS,KX,FY+.02)
limb('kh',[((0,0,1.36),(0,-.01,1.44),.118,.128)],HAR,KS,KX,FY+.02,.016); limb('kneck',[((0,0,1.22),(0,0,1.30),.048,.045)],SK,KS,KX,FY+.02,.016)
sz=[1.075,1.10,1.16,1.24,1.32,1.38,1.44,1.485,1.51,1.522]; cloth('scarf',list(zip(sz,[.150,.152,.140,.118,.108,.112,.106,.080,.045,.008],[.135,.138,.128,.112,.112,.122,.116,.088,.050,.010])),SCF,FX,FY-.012,RZ,FS,.05,5,1)
bm=bmesh.new(); 
for z in(1.418,1.436): 
    R1=[[bm.verts.new((FX+FS*(.117+.007*math.cos(b))*math.cos(a),FY-.012+FS*(.128+.007*math.cos(b))*math.sin(a),RZ+FS*(z+.007*math.sin(b)))) for b in[2*math.pi*j/6 for j in range(6)]] for a in[2*math.pi*i/40 for i in range(40)]]
    for i in range(40):
        for j in range(6): bm.faces.new((R1[i][j],R1[(i+1)%40][j],R1[(i+1)%40][(j+1)%6],R1[i][(j+1)%6]))
FAM.append(mk('agal',bm,HAR)); MODN+=FAM
MP['mod']=MP['mod']
def modern_at(t,pos,tg):
    now=t>28.75
    for o in OLD: o.hide_render=True
    for o in MODN: o.hide_render=not now
    for o in FAM: o.hide_render=t<31
    if t>=40: cam.location=(.32,-31.1,2.62); cam.rotation_euler=(Vector((-.1,-8,2.05))-Vector((.32,-31.1,2.62))).to_track_quat('-Z','Y').to_euler()
