# what makes a drawing rich: small true things, many times
def arch(bm,x,y,z,w,h,a,n=7):  # a dark pointed opening on a wall facing direction a
    c,s=math.cos(a),math.sin(a); P=[(-w/2,0),(w/2,0),(w/2,h*.6)]+[(w/2*math.cos(k*math.pi/n),h*.6+h*.4*math.sin(k*math.pi/n)**.8) for k in range(1,n)]+[(-w/2,h*.6)]; bm.faces.new([bm.verts.new((x-s*u,y+c*u,z+v)) for u,v in P])
bo=bmesh.new(); cr=bmesh.new()
for r,z,nq,w_ in((10.27,.75,110,.075),(8.98,1.45,96,.10),(6.96,.7,84,.07)):
    for q in range(4):
        for i in range(nq): a=G[0]+q*math.pi/2+.08+(math.pi/2-.16)*(i+.5)/nq; box(cr,r*math.cos(a),r*math.sin(a),z,.07,w_,.10,a)
for q in range(4):
    for i in range(46): a=G[0]+q*math.pi/2+.10+(math.pi/2-.2)*(i+.5)/46; arch(bo,6.775*math.cos(a),6.775*math.sin(a),.03,.2,.46,a+math.pi)
    for i in range(1,28): a=G[0]+q*math.pi/2+(math.pi/2)*(i+.5)/28; arch(bo,10.315*math.cos(a),10.315*math.sin(a),.30,.05,.2,a)
    for i in range(1,14):
        for k in(-.28,0,.28): a=G[0]+q*math.pi/2+(math.pi/2)*(i+.5)/14+k*.075; arch(bo,9.135*math.cos(a),9.135*math.sin(a),.78,.07,.3,a)
rise(mk('cren',cr,BR2),17.4,19.4); 
hs=bmesh.new()
for r,k in((7.24,96),(7.56,100),(7.90,104),(8.22,108)):  # houses shoulder to shoulder, two roofs high
    for i in range(k):
        a=2*math.pi*(i+random.uniform(-.2,.2))/k; m_=min(abs((a-g+math.pi)%(2*math.pi)-math.pi) for g in G)*r
        if m_<.62: continue
        h=random.uniform(.28,.72); d_=random.uniform(.24,.31); w2=random.uniform(.27,.40); X,Y=r*math.cos(a),r*math.sin(a); box(hs,X,Y,0,d_,w2,h,a); box(hs,X,Y,h,d_*.55,w2*.5,random.choice((0.02,.12,.18)),a)
        for sg in(0,math.pi):
            for u in(-.25,.25): arch(bo,X+(d_/2+.004)*math.cos(a+sg)-u*w2*math.sin(a),Y+(d_/2+.004)*math.sin(a+sg)+u*w2*math.cos(a),h*.5,.045,.10,a+sg,4)
rise(mk('hs',hs,HO),18.0,20.4)
for i in range(4):
    a=i*math.pi/2; c,s=math.cos(a),math.sin(a); arch(bo,1.625*c,1.625*s,.02,.52,1.05,a)
    for u in(-.95,-.62,.62,.95): arch(bo,1.355*c-u*s,1.355*s+u*c,.12,.2,.55,a)
    for u in(-.6,-.3,0,.3,.6): arch(bo,.88*c-u*s,.88*s+u*c,1.08,.16,.34,a)
rise(mk('open',bo,DK),18.4,20.6)
ms=bmesh.new(); box(ms,-2.5,0,0,1.9,2.2,.55)  # the great mosque leaned on the palace: a court of columns
for i in range(9):
    for j in range(5): box(ms,-3.3+i*.2,-.9+j*.45,.55,.13,.36,.07)
rise(mk('mosq0',ms,PL),19.2,21)
pg=bmesh.new(); pl=bmesh.new()
def palm(x,y,h,k=1.):
    lx,ly=RG.uniform(-.1,.1,2); L=[[pg.verts.new((x+lx*q**2+.03*k*(1-.4*q)*math.cos(p),y+ly*q**2+.03*k*(1-.4*q)*math.sin(p),h*q)) for p in(0,2.1,4.2)] for q in(0,.5,1)]
    for a,b in zip(L,L[1:]):
        for j in range(3): pg.faces.new((a[j],a[(j+1)%3],b[(j+1)%3],b[j]))
    for j in range(14):
        p=2*math.pi*j/14+RG.uniform(-.2,.2); q_=RG.uniform(.34,.5)*k; up=RG.uniform(.03,.26); c,s=math.cos(p),math.sin(p); V=[]
        for f_,wd in((0,.015),(.35,.05),(.7,.045),(1,.004)): V.append([pl.verts.new((x+lx+c*q_*f_-s*wd*d,y+ly+s*q_*f_+c*wd*d,h+up*math.sin(f_*2.2)-.30*f_*f_*k)) for d in(-1,1)])
        for a,b in zip(V,V[1:]): pl.faces.new((a[0],a[1],b[1],b[0]))
for i in range(420):  # date groves follow the water, thinner the farther they are
    y=RG.uniform(-26,95); sd_=RG.choice([-1,1]); x=river(y)+sd_*(1.9+abs(RG.normal(0,2.3)))
    if math.hypot(x,y)<11.6: continue
    palm(x,y,RG.uniform(.7,1.25))
for i in range(46): a=RG.uniform(0,6.28); r=RG.uniform(11.8,19); palm(r*math.cos(a),r*math.sin(a),RG.uniform(.6,1.05)) if not(r*math.sin(a)<-13 and abs(r*math.cos(a))<4) else None
mk('pg',pg,TRK); mk('pl',pl,GRN)
bt=bmesh.new(); sl=bmesh.new()
for y in(-3.5,4,11.5,20,31,44):  # sails on the Tigris
    x=river(y)+RG.uniform(-.5,.5); R_=[[bt.verts.new((x+w_*math.cos(p)*k,y+1.0*math.sin(p)*k,z)) for p in[2*math.pi*i/14 for i in range(14)]] for k,z,w_ in((.55,.02,.26),(1,.20,.30))]
    for i in range(14): bt.faces.new((R_[0][i],R_[0][(i+1)%14],R_[1][(i+1)%14],R_[1][i]))
    cyl(bt,x,y,.02,1.5,6); sl.faces.new([sl.verts.new(v) for v in((x,y-.75,.38),(x+.10,y+.55,.32),(x+.16,y+.25,.95),(x,y+.02,1.5))])
mk('boats',bt,DK); mk('sails',sl,PL)
