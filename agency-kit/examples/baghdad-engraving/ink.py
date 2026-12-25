# the same story drawn as a living engraving: line weight carries the light. day = ink on paper, night = gold on indigo
import os,sys,time; T00=time.time()
src=open('world.py',encoding='utf-8').read(); exec(src[:src.index("S.render.resolution_x=1080")])
lin=lambda h:tuple(((int(h[i:i+2],16)/255+.055)/1.055)**2.4 if int(h[i:i+2],16)>10 else int(h[i:i+2],16)/255/12.92 for i in(0,2,4))+(1,)
PAPER,INK,NAVY,GOLD=lin('EBD9B4'),lin('2B1910'),lin('0A1533'),lin('F0C063')
NG=[]  # materials to drive: night, hatch strength
def line_family(T,c,dist,d,s0,wob=.0):
    lev=T.m('LOGARITHM',T.m('MAXIMUM',dist,.5),2.); fl=T.m('FLOOR',lev); fr=T.m('SUBTRACT',lev,fl); s=T.m('MULTIPLY',T.m('POWER',2.,fl),s0*2); u=T.m('DIVIDE',c,s)
    def fam(off,du): w=T.m('ABSOLUTE',T.m('SUBTRACT',T.m('FRACT',T.m('ADD',u,off)),.5)); return T.m('LESS_THAN',w,T.m('MULTIPLY',du,.5))
    a=fam(.5,T.m('MULTIPLY',d,T.m('MULTIPLY_ADD',fr,.5,.5))); b=fam(0.,T.m('MULTIPLY',d,T.m('MULTIPLY_ADD',fr,-.5,.5))); return T.m('MAXIMUM',a,b)
def inkmat(name,wash,wday=.5,flat=False,s0=.0052,bias=0.,wn=.0,wob=.010,patch=False,glow=0.,gold=1.):
    M=bpy.data.materials.new('ink_'+name); M.use_nodes=True; [M.node_tree.nodes.remove(x) for x in list(M.node_tree.nodes)]; T=NT(M.node_tree); NG.append(M)
    df=T.n('ShaderNodeBsdfDiffuse'); df.inputs[0].default_value=(.8,.8,.8,1); sr=T.n('ShaderNodeShaderToRGB'); T.link(df.outputs[0],sr.inputs[0]); bw=T.n('ShaderNodeRGBToBW'); T.link(sr.outputs[0],bw.inputs[0])
    ge=T.n('ShaderNodeNewGeometry'); p=T.n('ShaderNodeSeparateXYZ'); T.link(ge.outputs['Position'],p.inputs[0]); nn=T.n('ShaderNodeSeparateXYZ'); T.link(ge.outputs['True Normal'],nn.inputs[0]); cd=T.n('ShaderNodeCameraData'); dist=cd.outputs['View Distance']; night=T.val('night')
    X,Y,Z=p.outputs; nz=T.noise(ge.outputs['Position'],1.3,3.); rad=T.m('SQRT',T.m('ADD',T.m('MULTIPLY',X,X),T.m('MULTIPLY',Y,Y))); ang=T.m('ARCTAN2',Y,X); top=T.m('GREATER_THAN',T.m('ABSOLUTE',nn.outputs[2]),.75)
    wv=T.m('MULTIPLY',T.m('SUBTRACT',nz,.5),T.m('MULTIPLY',dist,wob)); c1=T.m('ADD',T.m('ADD',T.m('MULTIPLY',top,rad),T.m('MULTIPLY',T.m('SUBTRACT',1.,top),Z)),wv); c2=T.m('ADD',T.m('ADD',T.m('MULTIPLY',top,T.m('ADD',X,Y)),T.m('MULTIPLY',T.m('SUBTRACT',1.,top),T.m('ADD',T.m('MULTIPLY',ang,9.),T.m('MULTIPLY',Z,.8)))),wv)
    L=T.m('MULTIPLY',bw.outputs[0],T.val('expo',1.)); L=T.m('ADD',L,T.m('MULTIPLY',night,T.m('MULTIPLY',T.m('EXPONENT',T.m('MULTIPLY',Z,-4.)),glow))); tone=T.m('POWER',T.m('MINIMUM',L,1.),.75); dk=T.m('ADD',T.m('SUBTRACT',1.,tone),bias); day_d=T.m('MULTIPLY',T.sm(.10,1.05,dk),.92); ni_d=T.m('MULTIPLY',tone,.95)
    air=T.m('EXPONENT',T.m('MULTIPLY',dist,-1/150.)); d=T.m('MULTIPLY',T.m('ADD',T.m('MULTIPLY',day_d,T.m('SUBTRACT',1.,night)),T.m('MULTIPLY',ni_d,night)),air); d=T.m('MULTIPLY',d,T.m('MULTIPLY_ADD',nz,.7,.65))
    if patch: pt=T.sm(.44,.66,T.noise(T.xyz(T.m('MULTIPLY',X,.35),T.m('MULTIPLY',Y,.9),0.),1.,4.)); d=T.m('MULTIPLY',d,T.m('MAXIMUM',T.m('MAXIMUM',pt,T.sm(.40,.62,dk)),night))
    l1=line_family(T,c1,dist,d,s0); l2=line_family(T,c2,dist,T.m('MULTIPLY',T.m('SUBTRACT',d,.46,clamp=True),1.5),s0*1.15); ink=T.m('MAXIMUM',l1,l2)
    if flat: ink=T.m('MAXIMUM',ink,T.m('SUBTRACT',1.,night))
    wd=T.mix(T.m('MULTIPLY',wday,air),PAPER,wash); wd=T.mix(T.m('MULTIPLY',T.sm(.55,1.,dk),.30),wd,INK); day=T.mix(ink,wd,INK); nb=T.mix(T.m('MULTIPLY',tone,.07*gold+wn),NAVY,wash if wn else GOLD); ngt=T.mix(T.m('MULTIPLY',ink,gold),nb,GOLD if not wn else lin('6FD6C4')); col=T.mix(night,day,ngt)
    e=T.n('ShaderNodeEmission'); T.link(col,e.inputs[0]); o=T.n('ShaderNodeOutputMaterial'); T.link(e.outputs[0],o.inputs[0]); return M
MP={'brick':inkmat('brick',lin('C4642F'),.62),'brick2':inkmat('brick2',lin('D08A4C'),.55),'house':inkmat('house',lin('E2B678'),.55),'palace':inkmat('palace',lin('F3E3BF'),.7),'dome':inkmat('dome',lin('1C7C78'),.92,bias=.02,wn=.45,s0=.0034,wob=.0015),'dark':inkmat('dark',INK,1.,bias=.9),'cloak':inkmat('cloak',lin('3A2418'),.9,bias=.35,s0=.0036,wob=.002),'robe':inkmat('robe',lin('E9DCC0'),.8,s0=.0030,wob=.0015,gold=.95),'scarf':inkmat('scarf',lin('C8552B'),.8,s0=.0026,wob=.001),'hair':inkmat('hair',INK,.95,bias=.6,s0=.0024,wob=.001,gold=.8),'skin':inkmat('skin',lin('8A5A3A'),.8),'palm':inkmat('palm',lin('4C6B3A'),.85,bias=.25),'trunk':inkmat('trunk',lin('7A5230'),.8,bias=.2),'people':inkmat('people',INK,.95,bias=.6),'ground':inkmat('ground',lin('E3C48D'),.42,s0=.0054,patch=True),'water':inkmat('water',lin('3E8C97'),.72,bias=.10,s0=.0060),'turban':inkmat('turban',lin('E8D3A4'),.8),'mod':inkmat('mod',lin('D9B07A'),.5,s0=.0046,glow=.30,wob=.003,gold=.55),'roofm':inkmat('roofm',lin('D9B07A'),.5,s0=.0050,wob=.003,gold=.5),'ash':inkmat('ash',INK,.85,bias=.6)}
exec(open('detail.py',encoding='utf-8').read()); exec(open('modern.py',encoding='utf-8').read())
for o in S.objects:
    if o.type in('MESH','META') and o.data.materials:
        for i,m_ in enumerate(o.data.materials):
            if m_ and m_.name in MP: o.data.materials[i]=MP[m_.name]
# the sky is engraved too: thin level lines that thicken into clouds, a sun or moon with its rays
for x in list(W.node_tree.nodes): W.node_tree.nodes.remove(x)
T=NT(W.node_tree); tc=T.n('ShaderNodeTexCoord').outputs['Generated']; q=T.n('ShaderNodeSeparateXYZ'); T.link(tc,q.inputs[0]); X,Y,Z=q.outputs; night=T.val('night'); az=T.m('ARCTAN2',X,Y)
SX,SZ=T.val('sx',.17),T.val('sz',.115); dx=T.m('SUBTRACT',az,SX); dz=T.m('SUBTRACT',Z,SZ); rs=T.m('SQRT',T.m('ADD',T.m('MULTIPLY',dx,dx),T.m('MULTIPLY',dz,dz))); an=T.m('ARCTAN2',dz,dx)
cl=T.noise(T.xyz(T.m('MULTIPLY',az,1.8),T.m('MULTIPLY',Z,6.5),0.),1.7,2.); cd_=T.sm(.50,.74,cl); cd_=T.m('MULTIPLY',cd_,T.sm(.0,.06,Z)); warp=T.m('MULTIPLY',T.m('SUBTRACT',T.noise(T.xyz(T.m('MULTIPLY',az,3.),T.m('MULTIPLY',Z,8.),2.),1.4,3.),.5),.030)
def lines(c,f_,d): return T.m('LESS_THAN',T.m('ABSOLUTE',T.m('SUBTRACT',T.m('FRACT',T.m('MULTIPLY',c,f_)),.5)),T.m('MULTIPLY',d,.5))
lv=lines(T.m('ADD',Z,warp),250.,T.m('MULTIPLY',T.m('ADD',T.m('MULTIPLY',cd_,.46),T.m('MULTIPLY',T.sm(.22,.0,Z),.20)),T.m('MULTIPLY_ADD',T.sm(.17,.30,Z),-.80,1.))); ray=T.m('MULTIPLY',lines(an,20.,T.m('MULTIPLY',T.sm(.17,.05,rs),.30)),T.m('GREATER_THAN',rs,.046)); disc=T.m('LESS_THAN',rs,.036); rim_=T.m('LESS_THAN',T.m('ABSOLUTE',T.m('SUBTRACT',rs,.041)),.0010)
skyd=T.m('MAXIMUM',lv,T.m('MAXIMUM',ray,rim_)); base=T.mix(T.sm(.0,.5,Z),lin('F0DDB4'),lin('E6D5B2')); day=T.mix(T.m('MULTIPLY',skyd,.55),base,INK); day=T.mix(disc,day,lin('C8552B'))
vo=T.n('ShaderNodeTexVoronoi'); T.link(tc,vo.inputs['Vector']); vo.inputs['Scale'].default_value=60; sc=T.n('ShaderNodeSeparateColor'); T.link(vo.outputs['Color'],sc.inputs[0]); star=T.m('LESS_THAN',vo.outputs['Distance'],T.m('MULTIPLY',T.m('POWER',sc.outputs[0],7.),.085)); star=T.m('MULTIPLY',star,T.sm(.03,.12,Z))
crm=T.m('MULTIPLY',disc,T.m('GREATER_THAN',T.m('SQRT',T.m('ADD',T.m('POWER',T.m('SUBTRACT',dx,.014),2.),T.m('POWER',T.m('SUBTRACT',dz,.008),2.))),.0315)); mr=T.m('MULTIPLY',lines(rs,150.,T.m('MULTIPLY',T.sm(.20,.04,rs),.24)),T.m('GREATER_THAN',rs,.046))
nb=T.mix(T.sm(0.,.6,Z),lin('16244C'),lin('070E26')); nt=T.mix(T.m('MULTIPLY',T.m('MAXIMUM',T.m('MULTIPLY',lv,.55),mr),.42),nb,GOLD); nt=T.mix(T.m('MAXIMUM',star,crm),nt,lin('FFE6A8')); col=T.mix(night,day,nt); bg=T.n('ShaderNodeBackground'); T.link(col,bg.inputs[0])
lp=T.n('ShaderNodeLightPath'); am=T.n('ShaderNodeBackground'); am.inputs[0].default_value=(1,1,1,1); AMB_=am.inputs[1]; mxs=T.n('ShaderNodeMixShader'); T.link(lp.outputs['Is Camera Ray'],mxs.inputs[0]); T.link(am.outputs[0],mxs.inputs[1]); T.link(bg.outputs[0],mxs.inputs[2]); wo=T.n('ShaderNodeOutputWorld'); T.link(mxs.outputs[0],wo.inputs[0])
class _D(dict):
    pass
def upd2(t,night):
    global HORC
    p=CP(t); pos,tg=Vector(p[:3]),Vector(p[3:]); cam.location=pos; cam.rotation_euler=(tg-pos).to_track_quat('-Z','Y').to_euler()
    update_objs(t); modern_at(t,pos,tg); W.node_tree.nodes['night'].outputs[0].default_value=night; AMB_.default_value=.012 if night>.5 else .30
    for M in NG: M.node_tree.nodes['night'].outputs[0].default_value=night
    if night>.5: sun.energy=.055 if t<30 else .20; sun.color=(1,1,1); az,el=math.radians(-150 if t<30 else 118),math.radians(38 if t<30 else 24)
    else: sun.energy=3.6; sun.color=(1,1,1); az,el=math.radians(58),math.radians(33)
    d=Vector((math.sin(az)*math.cos(el),-math.cos(az)*math.cos(el)*.55,math.sin(el))); so.rotation_euler=d.to_track_quat('Z','Y').to_euler()
body=src[src.index("    for M in(FM,MB,LM,MM,MD,MT)"):src.index("S.render.resolution_x=1080")]
exec("def update_objs(t):\n    def _n(*a): pass\n"+body)
S.render.resolution_x=1080; S.render.resolution_y=1920; S.render.resolution_percentage=PCT
try: S.render.engine='BLENDER_EEVEE'
except TypeError: S.render.engine='BLENDER_EEVEE_NEXT'
S.eevee.taa_render_samples=int(os.environ.get('SPP','32')); S.view_settings.view_transform='Standard'; S.render.image_settings.file_format='PNG'; os.makedirs(OUT,exist_ok=True); OUT=os.path.abspath(OUT)
for n_ in FM.node_tree.nodes:
    if n_.type=='EMISSION':
        k_=n_.inputs[1].links[0].from_socket; F_=NT(FM.node_tree); F_.link(F_.m('MULTIPLY',k_,.40),n_.inputs[1])
# second plate: outlines come from where one thing ends and another begins
def plate(kind):
    M=bpy.data.materials.new(kind); M.use_nodes=True; [M.node_tree.nodes.remove(x) for x in list(M.node_tree.nodes)]; T=NT(M.node_tree); ge=T.n('ShaderNodeNewGeometry'); oi=T.n('ShaderNodeObjectInfo'); cd=T.n('ShaderNodeCameraData'); n_=T.n('ShaderNodeSeparateXYZ'); T.link(ge.outputs['Normal'],n_.inputs[0]); h=lambda x:T.m('MULTIPLY_ADD',x,.5,.5)
    e=T.n('ShaderNodeEmission'); T.link(T.xyz(h(n_.outputs[0]),h(T.m('MULTIPLY_ADD',n_.outputs[1],.6,T.m('MULTIPLY',n_.outputs[2],.4))),T.m('DIVIDE',2.,T.m('ADD',cd.outputs['View Distance'],2.))),e.inputs[0]); o=T.n('ShaderNodeOutputMaterial'); T.link(e.outputs[0],o.inputs[0]); return M
PLT=plate('edge'); print('BUILT',round(time.time()-T00,1),flush=True)
for spec in MODE.split(','):
    print('INKT',spec,round(time.time()-T00,1),flush=True); t,ng=spec.split('/'); t=float(t); upd2(t,float(ng)); S.render.filepath=os.path.join(OUT,spec.replace('/','_')+'.png'); bpy.ops.render.render(write_still=True)
    hid=[(o,o.hide_render) for o in(FIRE,EMB)]; 
    for o,_ in hid: o.hide_render=True
    S.view_layers[0].material_override=PLT; S.view_settings.view_transform='Raw'; a=S.eevee.taa_render_samples; S.eevee.taa_render_samples=1; S.render.resolution_percentage=PCT*2; S.render.image_settings.color_depth='16'; S.render.filepath=os.path.join(OUT,spec.replace('/','_')+'_e.png'); bpy.ops.render.render(write_still=True)
    S.view_layers[0].material_override=None; S.view_settings.view_transform='Standard'; S.eevee.taa_render_samples=a; S.render.resolution_percentage=PCT; S.render.image_settings.color_depth='8'
    for o,h in hid: o.hide_render=h
print('INK done')
