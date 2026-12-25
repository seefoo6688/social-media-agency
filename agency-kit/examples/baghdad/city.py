import bpy,bmesh,math,random,json,os,sys,time
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as W2C
A=sys.argv[sys.argv.index('--')+1:]; frames=[int(x) for x in A[0].split(',')] if A[0]!='all' else None; pct=int(A[1]); part=A[2] if len(A)>2 else ''
random.seed(4); N=240
bpy.ops.wm.read_factory_settings(use_empty=True); S=bpy.context.scene; S.frame_start=1; S.frame_end=N; S.render.fps=30
def mat(n,c,r=.9,noise=0,sc=8):
    M=bpy.data.materials.new(n); M.use_nodes=True; T=M.node_tree; b=next(x for x in T.nodes if x.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r
    if noise:
        t=T.nodes.new('ShaderNodeTexNoise'); t.inputs['Scale'].default_value=sc; t.inputs['Detail'].default_value=6; m=T.nodes.new('ShaderNodeMapRange'); m.inputs['To Min'].default_value=1-noise; m.inputs['To Max'].default_value=1+noise
        h=T.nodes.new('ShaderNodeHueSaturation'); h.inputs['Color'].default_value=(*c,1); g=T.nodes.new('ShaderNodeTexCoord'); T.links.new(g.outputs['Object'],t.inputs['Vector']); T.links.new(t.outputs[0],m.inputs['Value']); T.links.new(m.outputs[0],h.inputs['Value']); T.links.new(h.outputs[0],b.inputs['Base Color'])
    return M
BR=mat('brick',(.52,.22,.085),.9,.30,5); BR2=mat('brick2',(.63,.31,.13),.9,.24,6); HO=mat('house',(.80,.50,.25),.92,.24,3); GR=mat('ground',(.74,.50,.27),.95,.12,1.2); IN=mat('inner',(.84,.63,.38),.95,.10,2); GN=mat('dome',(.02,.23,.17),.28); WA=mat('water',(.03,.20,.23),.12); PL=mat('palace',(.96,.82,.58),.75,.08,3)
def mk(n,bm,m,parent=None):
    me=bpy.data.meshes.new(n); bm.to_mesh(me); bm.free(); o=bpy.data.objects.new(n,me); S.collection.objects.link(o); me.materials.append(m); o.parent=parent; return o
G=[math.radians(a) for a in (45,-45,-135,135)]  # NE Khurasan, SE Basra, SW Kufa, NW Syria
def ring(bm,r,th,h,gap,seg=60):
    for q in range(4):
        a0=G[0]+q*math.pi/2+gap/r; a1=G[0]+(q+1)*math.pi/2-gap/r; P=[]
        for i in range(seg+1):
            a=a0+(a1-a0)*i/seg; c,s=math.cos(a),math.sin(a); P.append([bm.verts.new((c*x,s*x,z)) for x,z in((r-th/2,0),(r+th/2,0),(r+th/2,h),(r-th/2,h))])
        for i in range(seg):
            for j in range(4): bm.faces.new((P[i][j],P[i+1][j],P[i+1][(j+1)%4],P[i][(j+1)%4]))
        bm.faces.new(P[0]); bm.faces.new(P[-1][::-1])
def box(bm,x,y,z,sx,sy,sz,a=0):
    c,s=math.cos(a),math.sin(a); V=[bm.verts.new((x+dx*sx/2*c-dy*sy/2*s,y+dx*sx/2*s+dy*sy/2*c,z+dz*sz)) for dz in(0,1) for dx,dy in((-1,-1),(1,-1),(1,1),(-1,1))]
    for f in((3,2,1,0),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)): bm.faces.new([V[i] for i in f])
def cyl(bm,x,y,r,h,n=12):
    L=[bm.verts.new((x+r*math.cos(2*math.pi*i/n),y+r*math.sin(2*math.pi*i/n),z)) for z in(0,h) for i in range(n)]
    for i in range(n): bm.faces.new((L[i],L[(i+1)%n],L[n+(i+1)%n],L[n+i]))
    bm.faces.new(L[n:])
def dome(bm,x,y,z,r,sy=1.0,n=28,m=10,pt=.18):
    R=[[bm.verts.new((x+r*math.cos(t)*math.cos(p),y+r*math.cos(t)*math.sin(p),z+r*sy*math.sin(t)*(1+pt*math.sin(t)**6))) for p in [2*math.pi*i/n for i in range(n)]] for t in [math.pi/2*j/m*.985 for j in range(m+1)]]
    for j in range(m):
        for i in range(n): f=bm.faces.new((R[j][i],R[j][(i+1)%n],R[j+1][(i+1)%n],R[j+1][i])); f.smooth=True
    f=bm.faces.new(R[m]); f.smooth=True
def rise(o,t0,d):
    o.scale=(1,1,.001); o.keyframe_insert('scale',frame=t0); o.scale=(1,1,1.06); o.keyframe_insert('scale',frame=t0+d); o.scale=(1,1,1); o.keyframe_insert('scale',frame=t0+d+7)
# flat ground
HZ=(.93,.66,.40)
next(x for x in GR.node_tree.nodes if x.type=='BSDF_PRINCIPLED').inputs['Specular IOR Level'].default_value=0; T=GR.node_tree; out=next(n for n in T.nodes if n.type=='OUTPUT_MATERIAL'); src=out.inputs[0].links[0].from_socket; em=T.nodes.new('ShaderNodeEmission'); em.inputs[0].default_value=(*HZ,1); em.inputs[1].default_value=.95; cd=T.nodes.new('ShaderNodeCameraData'); mr=T.nodes.new('ShaderNodeMapRange'); mr.interpolation_type='SMOOTHSTEP'; mr.inputs['From Min'].default_value=42; mr.inputs['From Max'].default_value=105; T.links.new(cd.outputs['View Distance'],mr.inputs['Value']); mx=T.nodes.new('ShaderNodeMixShader'); T.links.new(mr.outputs[0],mx.inputs[0]); T.links.new(src,mx.inputs[1]); T.links.new(em.outputs[0],mx.inputs[2]); T.links.new(mx.outputs[0],out.inputs[0])
bm=bmesh.new(); box(bm,0,0,-.3,900,900,.3); mk('g',bm,GR)
def disc(n,r0,r1,z,m,seg=160):
    bm=bmesh.new(); L=[[bm.verts.new((r*math.cos(2*math.pi*i/seg),r*math.sin(2*math.pi*i/seg),z)) for i in range(seg)] for r in (r0,r1)]
    for i in range(seg): bm.faces.new((L[0][i],L[1][i],L[1][(i+1)%seg],L[0][(i+1)%seg]))
    return mk(n,bm,m)
disc('moat',10.75,11.6,.012,WA); disc('court',.01,6.5,.012,IN)
for r in (6.9,8.85,10.15): disc('ln%d'%r,r-.035,r+.035,.016,BR)
# walls
bm=bmesh.new(); ring(bm,10.15,.3,.75,.62); 
for q in range(4):
    for i in range(1,28): a=G[0]+q*math.pi/2+(math.pi/2)*i/28; cyl(bm,10.28*math.cos(a),10.28*math.sin(a),.2,.92,10)
rise(mk('w1',bm,BR2),6,20)
bm=bmesh.new(); ring(bm,8.85,.55,1.45,.62)
for q in range(4):
    for i in range(1,14): a=G[0]+q*math.pi/2+(math.pi/2)*i/14; cyl(bm,9.08*math.cos(a),9.08*math.sin(a),.27,1.62,12)
    n=90
    for i in range(n): a=G[0]+q*math.pi/2+.075+(math.pi/2-.15)*(i+.5)/n; box(bm,9.02*math.cos(a),9.02*math.sin(a),1.45,.1,.085,.13,a)
rise(mk('w2',bm,BR),16,24)
bm=bmesh.new(); ring(bm,6.9,.22,.7,.5); rise(mk('w3',bm,BR2),30,20)
# houses by sector
for sct in range(16):
    bm=bmesh.new(); a0=sct*math.pi/8
    for r in (7.32,7.72,8.12,8.42):
        k=int(math.pi/8*r/.40)
        for i in range(k):
            a=a0+math.pi/8*(i+.5)/k
            if min(abs((a-g+math.pi)%(2*math.pi)-math.pi) for g in G)*r<.75 or random.random()<.05: continue
            h=random.uniform(.22,.58); box(bm,r*math.cos(a),r*math.sin(a),0,random.uniform(.24,.32),random.uniform(.24,.33),h,a)
            if random.random()<.25: box(bm,r*math.cos(a),r*math.sin(a),h,.12,.13,.13,a)
    rise(mk('h%d'%sct,bm,HO),38+sct*2,16)
# gates: gatehouse + roads
for qi,g in enumerate(G):
    bm=bmesh.new(); c,s=math.cos(g),math.sin(g)
    for side in(-1,1):
        ox,oy=-s*side*.42,c*side*.42; box(bm,8.45*c+ox,8.45*s+oy,0,3.4,.16,.62,g)
        for k in range(12): r=6.9+.28*k; box(bm,r*c+ox*1.02,r*s+oy*1.02,.62,.12,.18,.09,g)
    box(bm,10.15*c,10.15*s,0,.62,1.35,1.25,g); box(bm,8.85*c,8.85*s,0,1.0,1.7,1.95,g)
    for side in(-1,1): cyl(bm,9.4*c-s*side*.8,9.4*s+c*side*.8,.26,2.15,14); cyl(bm,10.5*c-s*side*.62,10.5*s+c*side*.62,.2,1.45,12)
    rise(mk('gate%d'%qi,bm,BR2),44+qi*5,20)
    bm=bmesh.new(); dome(bm,8.85*c,8.85*s,1.95,.52,1.0,24,8); rise(mk('gd%d'%qi,bm,GN),48+qi*5,24)
    bm=bmesh.new(); box(bm,10.47*c,10.47*s,.012,.06,.5,.8,g); box(bm,9.36*c,9.36*s,.02,.06,.62,1.15,g); M=bpy.data.materials.get('dark') or mat('dark',(.05,.025,.015)); rise(mk('door%d'%qi,bm,M),44+qi*5,20)
# palace and mosque
bm=bmesh.new(); box(bm,0,0,0,2.7,2.7,.95); box(bm,0,0,.95,1.75,1.75,.6)
for x in(-1,1):
    for y in(-1,1): cyl(bm,1.35*x,1.35*y,.24,1.2,14)
for i in range(4):
    a=i*math.pi/2; box(bm,1.36*math.cos(a),1.36*math.sin(a),0,.5,.95,1.3,a)
rise(mk('pal',bm,PL),66,24)
bm=bmesh.new(); dome(bm,0,0,1.55,.86,1.12,48,16,.22); rise(mk('pd',bm,GN),70,30)
bm=bmesh.new()
for sx,sy,x,y in((1.9,.18,2.45,-.86),(1.9,.18,2.45,.86),(.18,1.9,3.35,0),(.45,1.9,1.7,0)): box(bm,x,y,0,sx,sy,.55)
rise(mk('mosq',bm,PL),74,22)
# light
sun=bpy.data.lights.new('sun','SUN'); sun.energy=5.6; sun.angle=math.radians(1.6); sun.color=(1,.80,.56); so=bpy.data.objects.new('sun',sun); S.collection.objects.link(so); so.rotation_euler=(math.radians(56),0,math.radians(-52))
w=bpy.data.worlds.new('w'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); 
W=w.node_tree; lp=W.nodes.new('ShaderNodeLightPath'); mc=W.nodes.new('ShaderNodeMix'); mc.data_type='RGBA'; cs=[i for i in mc.inputs if i.type=='RGBA']; cs[0].default_value=(.42,.50,.66,1); cs[1].default_value=(*[c/.5*.95 for c in HZ],1); W.links.new(lp.outputs['Is Camera Ray'],mc.inputs[0]); W.links.new(next(o for o in mc.outputs if o.type=='RGBA'),bg.inputs[0]); bg.inputs[1].default_value=.5
# camera
c=bpy.data.cameras.new('c'); c.sensor_fit='HORIZONTAL'; c.lens=50; cam=bpy.data.objects.new('c',c); S.collection.objects.link(cam); S.camera=cam
def ease(x): x=min(1,max(0,x)); return x*x*x*(x*(6*x-15)+10)
def place(f):
    e=ease((f-14)/150); el=math.radians(90-(90-33)*e); az=math.radians(-90+58*e+8*max(0,(f-150)/90)); D=36+1.2*e-1.4*ease((f-150)/90); tz=1.0*e; 
    p=Vector((D*math.cos(el)*math.cos(az),D*math.cos(el)*math.sin(az),tz+D*math.sin(el))); cam.location=p
    fw=(Vector((0,0,tz))-p).normalized(); up=Vector((-math.cos(az),-math.sin(az),0))*math.sin(el)+Vector((0,0,1))*math.cos(el); r=fw.cross(up).normalized(); u=r.cross(fw)
    from mathutils import Matrix; cam.rotation_euler=Matrix((r,u,-fw)).transposed().to_euler()
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=pct
try: S.render.engine='BLENDER_EEVEE'
except TypeError: S.render.engine='BLENDER_EEVEE_NEXT'
E_=S.eevee; E_.taa_render_samples=int(os.environ.get('SPP','24'))
for k,v in(('use_raytracing',os.environ.get('RT','1')=='1'),('use_shadows',True)):
    if hasattr(E_,k): setattr(E_,k,v)
S.view_settings.view_transform='AgX'; S.view_settings.look=next((l for l in ('AgX - Punchy','AgX - Medium High Contrast') if l in [i.identifier for i in S.view_settings.bl_rna.properties['look'].enum_items]),'None')
S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=94
pts={'ne':(8.85*math.cos(G[0]),8.85*math.sin(G[0]),2.62),'se':(8.85*math.cos(G[1]),8.85*math.sin(G[1]),2.62),'sw':(8.85*math.cos(G[2]),8.85*math.sin(G[2]),2.62),'nw':(8.85*math.cos(G[3]),8.85*math.sin(G[3]),2.62),'dome':(0,0,2.9),'e':(10.15,0,0),'c0':(0,0,0)}
if part=='':
    J=[]
    for f in range(1,N+1):
        S.frame_set(f); place(f); bpy.context.view_layer.update(); J.append({k:[round(v.x*1080,1),round((1-v.y)*1920,1)] for k,v in((k,W2C(S,cam,Vector(p))) for k,p in pts.items())})
    json.dump(J,open('track.json','w')); print('KIT start circle',J[0]['c0'],J[0]['e'])
[setattr(x,'hide_render',True) for x in S.objects if x.type=='MESH' and x.name!='g'] if os.environ.get('G') else None
t=time.time(); L=frames or range(1,N+1); n=0
for f in L:
    out=os.path.join(os.getcwd(),os.environ.get('OUT','test'),f'{f:04d}.jpg')
    if os.path.exists(out) and not frames: continue
    S.frame_set(f); place(f); S.render.filepath=out; tt=time.time(); bpy.ops.render.render(write_still=True); n+=1; print('KIT f',f,round(time.time()-tt,2)) if n<4 else None
print('KIT',n,'frames',round(time.time()-t,1),'s')
