// Skeleton first, clothes second. Bones never change length; hands and feet are placed by target (inverse kinematics);
// the shoulder rises with the arm; the line of an arm disappears where the arm belongs to the body, so no "puppet seam".
const inside=(p,q)=>{let r=false;for(let i=0,j=q.length-1;i<q.length;j=i++){const a=q[i],b=q[j];if((a[1]>p[1])!==(b[1]>p[1])&&p[0]<(b[0]-a[0])*(p[1]-a[1])/(b[1]-a[1])+a[0])r=!r}return r};
const V={add:(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k],sub:(a,b)=>[a[0]-b[0],a[1]-b[1]],mid:(a,b,t=.5)=>[lerp(a[0],b[0],t),lerp(a[1],b[1],t)],dist:(a,b)=>Math.hypot(a[0]-b[0],a[1]-b[1]),n:(a,b)=>{const d=Math.hypot(b[0]-a[0],b[1]-a[1])||1;return[-(b[1]-a[1])/d,(b[0]-a[0])/d]},u:(a,b)=>{const d=Math.hypot(b[0]-a[0],b[1]-a[1])||1;return[(b[0]-a[0])/d,(b[1]-a[1])/d]}};
function ik(S,T,l1,l2,side,bend,minA=30){let d=V.dist(S,T)||1e-3;const mn=Math.sqrt(l1*l1+l2*l2-2*l1*l2*Math.cos(minA*D2R)),d2=clamp(d,mn,(l1+l2)*.995),a=Math.atan2(T[1]-S[1],T[0]-S[0]),W=[S[0]+Math.cos(a)*d2,S[1]+Math.sin(a)*d2],k=Math.acos(clamp((l1*l1+d2*d2-l2*l2)/(2*l1*d2),-1,1));
  const E=[1,-1].map(g=>[S[0]+l1*Math.cos(a+g*k),S[1]+l1*Math.sin(a+g*k)]);const sc=e=>e[1]*1+side*e[0]*.75;return{E:bend?E[bend>0?0:1]:sc(E[0])>sc(E[1])?E[0]:E[1],W,miss:Math.abs(d-d2)}}
const BODY={b:1,sh:1,belly:0,arm:1,leg:1,head:1};
// pose: {lean, n:{a,r | xy, hand, turn, front}, f:{...}, stance:[nx,fx], lift:[n,f], hip:[x,y], head:{yaw,pitch,roll,look,ex}}
function solve(who,pose){const B={...BODY,...(who.body||{})},b=B.b,nk=54,py=nk+232*b,L1=112*b*B.arm,L2=100*b*B.arm,T1=126*b*B.leg,T2=122*b*B.leg,LM=(T1+T2)*.9975,floor=py+8*b+LM+14,st=pose.stance||[-20,20],drop=Math.max(0,...[0,1].map(i=>{const dx=st[i]*b-(i?20:-20)*b,dy=LM-((pose.lift||[0,0])[i])*b;return dy-Math.sqrt(Math.max(0,LM*LM-dx*dx))})),hip=[(pose.hip||[0,0])[0],py+(pose.hip||[0,0])[1]+drop],le=(pose.lean||0)*D2R;
  const up=p=>{const x=p[0],y=p[1]-py,k=clamp(-y/(120*b)),a=le*k;return[hip[0]+x*Math.cos(a)-y*Math.sin(a),hip[1]+x*Math.sin(a)+y*Math.cos(a)]};
  const J={floor,hip,up,b,B,nk,py,neck:up([0,nk])};
  for(const[k,s]of[['n',-1],['f',1]]){const h=pose[k]||{a:s<0?97:who.cloak?93:85,r:.988},S0=[s*(s<0?53:42)*b*B.sh+3,nk+45*b];let S=up(S0),R;const ln=h.len||1;for(let i=0;i<5;i++){const T=h.at?h.at:h.xy?[h.xy[0]*b,nk+(h.xy[1]-nk)*b]:[S[0]+Math.cos(h.a*D2R)*h.r*(L1+L2)*ln,S[1]+Math.sin(h.a*D2R)*h.r*(L1+L2)*ln];R=ik(S,T,L1*ln,L2*ln,s,h.bend);if(i===4)break;const el=clamp((S[1]-R.E[1])/L1+.12,0,1);S=up([S0[0]-s*7*el*b,S0[1]-20*el*b])}
    J[k]={S,E:R.E,W:R.W,miss:R.miss,s,...{hand:'relax',turn:0},...h,front:h.front??(s<0)}}
  for(const[k,s,i]of[['ln',-1,0],['lf',1,1]]){const Hj=[hip[0]+s*20*b,hip[1]+8*b],fx=hip[0]*0+st[i]*b,fy=floor-14-((pose.lift||[0,0])[i])*b;const R=ik(Hj,[fx,fy],T1,T2,1,0,30);const q=[1,-1].map(g=>g);J[k]={H:Hj,K:R.E[0]>=lerp(Hj[0],R.W[0],.5)?R.E:[2*lerp(Hj[0],R.W[0],.5)-R.E[0],2*lerp(Hj[1],R.W[1],.5)-R.E[1]],A:R.W}}
  J.roll={ln:(pose.roll||[0,0])[0],lf:(pose.roll||[0,0])[1]};
  J.headAt=[J.neck[0]+Math.sin(le)*0,J.neck[1]-nk];return J}
// ---- a piece of cloth on a bone: the outline fades where it joins its parent
function cloth(q,g,{join=null,parents=[],line=3.1,extra=null,fold=false}={}){
  const b=bbox(q),n=q.length;let vis=q.map(p=>{if(!join)return 1;const d=V.dist(p,join.p);if(d>join.r*1.25)return 1;const ins=parents.some(z=>inside(p,z));return ins?clamp((d-join.r*.86)/(join.r*.39)):1});
  for(let k=0;k<3;k++)vis=vis.map((v,i)=>(vis[(i-1+n)%n]+v*2+vis[(i+1)%n])/4);
  if(STYLE.map)g={...g,col:STYLE.map(g.col)};if(STYLE.flat){const col=g.col;c.fillStyle=col;path(q);cutShadow(1);c.fill();cutShadow(0);if(STYLE.cut&&!join){c.strokeStyle='rgba(255,250,236,.5)';c.lineWidth=1.7/K;c.stroke()}if(g.pat&&STYLE.pat){c.save();path(q);c.clip();c.globalAlpha=.5;g.pat(b,q);c.restore()}
    // a soft fold where the limb leaves the body, instead of an ink line
    c.save();path(q);c.clip();c.strokeStyle=shade(col,.66);c.globalAlpha=.5;c.lineWidth=5;c.lineCap='round';c.beginPath();for(let i=0;i<n;i++){const j=(i+1)%n;if(fold&&V.dist(q[i],join.p)>join.r*.55&&parents.some(z=>inside(q[i],z)&&inside(q[j],z))){c.moveTo(q[i][0],q[i][1]);c.lineTo(q[j][0],q[j][1])}}c.stroke();c.restore();return q}
  c.save();path(q);c.clip();
  if(g.gold)useTile(T_G,b,'source-over',1);else{c.fillStyle=g.col;c.fillRect(b.x,b.y,b.w,b.h)}
  if(g.pat){c.save();g.pat(b,q);c.restore()}
  {const s=seedN;seedN=g.seed||77;useTile(T_M,b,'multiply',lum(g.col)>.72?.2:.66);if(g.wear!==0)useTile(T_W,b,'source-over',g.wear??.4);seedN=s}
  if(extra)extra();
  c.save();c.globalCompositeOperation='multiply';c.globalAlpha=.38;c.strokeStyle=shade(g.col,.55);c.lineWidth=13/K;c.beginPath();for(let i=0;i<n;i++){const j=(i+1)%n;if(vis[i]>.6&&vis[j]>.6){c.moveTo(q[i][0],q[i][1]);c.lineTo(q[j][0],q[j][1])}}c.stroke();c.restore();
  c.restore();ink(q,{w:line,closed:true,smooth:false,vis,col:INK});return q}
function lum(h){const v=parseInt(h.slice(1),16);return((v>>16)*.3+(v>>8&255)*.59+(v&255)*.11)/255}
function tube(A,Bp,w,{n=14,sag=0,cap0=1,cap1=0}={}){const N=V.n(A,Bp),U=V.u(A,Bp),l=[],r=[],lowL=N[1]>0;for(let i=0;i<=n;i++){const t=i/n,p=V.mid(A,Bp,t),k=w(t),g=sag*Math.pow(t,1.5);l.push([p[0]+N[0]*k,p[1]+N[1]*k+(lowL?g:0)]);r.push([p[0]-N[0]*k,p[1]-N[1]*k+(lowL?0:g)])}
  const cp=(P0,k,a0,a1,s)=>Array.from({length:7},(_,i)=>{const a=lerp(a0,a1,(i+1)/8);return[P0[0]+N[0]*k*Math.cos(a)+U[0]*k*Math.sin(a)*s,P0[1]+N[1]*k*Math.cos(a)+U[1]*k*Math.sin(a)*s]});
  return resample(l.concat(cap1?cp(Bp,w(1),0,Math.PI,cap1):[],r.reverse(),cap0?cp(A,w(0),Math.PI,0,-cap0):[]),90)}
const HANDS={open:[[-8,-9],[8,-12],[17,-23],[25,-29],[29,-24],[23,-10],[36,-15],[51,-18],[55,-13],[40,-7],[58,-7],[60,-1],[41,1],[56,6],[54,12],[38,9],[45,17],[41,22],[26,16],[8,12],[-8,9]],
  point:[[-8,-9],[8,-13],[17,-21],[27,-19],[26,-11],[36,-12],[59,-14],[64,-10],[59,-6],[37,-3],[38,4],[34,8],[33,13],[25,16],[8,13],[-8,9]],
  grip:[[-10,-9],[4,-13],[16,-16],[27,-11],[30,0],[27,12],[17,16],[4,13],[-10,9]],
  rest:[[-8,-10],[10,-13],[24,-14],[38,-13],[52,-8],[57,-2],[54,4],[40,9],[24,12],[8,12],[-8,9]],
  relax:[[-8,-9],[8,-12],[16,-19],[27,-20],[31,-15],[25,-9],[38,-9],[50,-4],[53,2],[48,7],[36,11],[20,13],[6,11],[-8,9]]};
function drawHand(kind,o={}){const sk=o.skin;paint(HANDS[kind],sk,{line:2.2,lcol:SKININK,wear:0,rim:.24,mott:.35,seg:6});const l=(...p)=>ink(p,{w:1.4,col:SKININK});
  if(kind==='grip'){l([12,-15],[20,-6],[15,2]);l([19,2],[29,3]);l([17,9],[27,9]);l([20,-5],[29,-4])}else if(kind==='point'){l([22,3],[36,3]);l([20,9],[33,9]);l([25,-9],[14,-3])}else if(kind==='open'){l([22,-9],[13,0]);l([40,-7],[29,-3]);l([41,1],[30,3]);l([38,9],[28,8])}else if(kind==='rest'){l([26,-6],[52,-3]);l([25,0],[53,2]);l([24,6],[44,7]);l([14,-10],[24,-4],[30,-8])}else{l([24,-8],[14,-1]);l([28,-2],[51,1]);l([27,4],[47,6])}}
function drawArm(k,J,who,parents,part){const U_=part!=='fore',F_=part!=='up';const a=J[k],b=J.b,g=who.sleeve||who.top,wide=who.wide??1,sk=(who.face||{}).skin||WHO.skin,w0=(who.w0||27)*b,w1=(who.w1||(wide?25:21))*b,w2=(who.w2||(wide?34:15))*b;
  const up=tube(a.S,a.E,t=>lerp(w0,w1,t),{cap1:1});
  const U=V.u(a.E,a.W),N=V.n(a.E,a.W),ang=Math.atan2(U[1],U[0])+a.turn*D2R,F=[Math.cos(ang),Math.sin(ang)];
  // thumb goes up, or forward when the hand hangs
  const m=[-F[1],F[0]],want=F[1]>.8?[1,-.2]:[.25,-1],fl=a.thumb||((m[0]*want[0]+m[1]*want[1])>0?-1:1);
  if(!who.short&&U_)cloth(up,g,{join:{p:a.S,r:112*b*.60},parents,fold:true});
  // skin from inside the sleeve to the hand
  const short=who.short;if(short&&U_){cloth(tube(V.mid(a.S,a.E,.62),a.E,t=>lerp(17,14,t)*b,{cap1:1}),{col:sk,wear:0,seed:5},{line:2.4});cloth(tube(a.S,V.mid(a.S,a.E,.70),t=>lerp(w0,w1*1.06,t)),g,{join:{p:a.S,r:112*b*.60},parents,fold:true})}if(short&&F_){cloth(tube(a.E,a.W,t=>lerp(14.5,9.5,t)*b),{col:sk,wear:0,seed:5},{line:2.4,join:{p:a.E,r:18*b},parents:[tube(a.S,a.E,()=>16*b,{cap1:1})]})}
  if(wide&&!short&&F_){const e=V.add(a.W,U,-2);paint(Array.from({length:14},(_,i)=>{const t=i/14*6.283;return[e[0]+N[0]*Math.cos(t)*w2*.96+U[0]*Math.sin(t)*9*b,e[1]+N[1]*Math.cos(t)*w2*.96+U[1]*Math.sin(t)*9*b]}),who.lining||'#c8412a',{line:2,wear:0})}
  const hs=(who.handS||1)*(b<.8?.86*b+.12:1);
  if(a.hold&&F_)a.hold(a,J);
  if(!short&&F_)cloth(tube(V.mid(a.E,a.W,.55),V.add(a.W,F,4),()=>10*b),{col:sk,wear:0,seed:5},{line:2});
  if(!short&&F_){const fq=tube(a.E,a.W,t=>lerp(w1,w2,wide?Math.pow(t,1.4):t),{sag:wide?20*b*Math.abs(U[0]):0});
    cloth(fq,g,{join:{p:a.E,r:w1*1.5},parents:[up],extra:()=>{const f=shade(g.col,.42),sg=N[1]>0?1:-1;for(let i=0;i<3;i++){const q=lerp(-.35,.7,i/2)*sg;ink([V.add(V.mid(a.E,a.W,.16),N,w1*q*.7),V.add(V.mid(a.E,a.W,.55),N,(w1+w2)/2*q),V.add(V.mid(a.E,a.W,.93),N,w2*q)],{w:2.1,col:f})}
      const ca=V.mid(a.S,a.W,.5),io=(ca[0]-a.E[0])*N[0]+(ca[1]-a.E[1])*N[1]>0?1:-1;for(const d of[0,.13])ink([V.add(V.mid(a.E,a.W,.02+d),N,io*w1*.95),V.add(V.mid(a.E,a.W,.10+d),N,io*w1*.35)],{w:2,col:f})}});
    // cuff
    const cu=(t0,t1,gd)=>{const p=t=>{const q=V.mid(a.E,a.W,t),k=lerp(w1,w2,wide?Math.pow(t,1.4):t),g2=wide?20*b*Math.abs(U[0])*Math.pow(t,1.5):0,lo=N[1]>0;return[[q[0]+N[0]*k,q[1]+N[1]*k+(lo?g2:0)],[q[0]-N[0]*k,q[1]-N[1]*k+(lo?0:g2)]]},A=p(t0),Bq=p(t1);paint([A[0],A[1],Bq[1],Bq[0]],gd||'#c99a3e',{gold:!gd,smooth:false,line:2,wear:gd?0:.4,pat:()=>{if(gd)return;for(let i=0;i<9;i++)ink([V.mid(A[0],A[1],i/9),V.mid(Bq[0],Bq[1],(i+.5)/9)],{w:1.6,col:'#4a2410',smooth:false,taper:0})}})};
    if(who.cuff==='gold')cu(.84,1.01);else if(who.cuff)cu(.88,1.01,who.cuff)}
  if(who.band&&!short&&U_){const A=t=>V.mid(a.S,a.E,t),Nn=V.n(a.S,a.E),wd=t=>lerp(w0,w1,t)*1.03,q=[.44,.72].map(t=>[V.add(A(t),Nn,wd(t)),V.add(A(t),Nn,-wd(t))]);paint([q[0][0],q[0][1],q[1][1],q[1][0]],'#c99a3e',{gold:true,smooth:false,line:2.3,pat:()=>{const z=lerp(w0,w1,.6)*1.02;for(const t of[.485,.675])ink([V.add(A(t),Nn,z),V.add(A(t),Nn,-z)],{w:1.8,col:'#2a140a',taper:0,smooth:false});for(let i=0;i<5;i++){const k=lerp(-.8,.8,i/4),d=.2;c.fillStyle='#2a140a';path([V.add(A(.51),Nn,z*k),V.add(A(.58),Nn,z*(k+d*.8)),V.add(A(.65),Nn,z*k),V.add(A(.58),Nn,z*(k-d*.8))]);c.fill();const o=V.add(A(.58),Nn,z*k);c.fillStyle='#e8b850';c.beginPath();c.arc(o[0],o[1],2.6*b,0,7);c.fill()}}})}
  // the hand sits over the cuff line, under nothing
  if(!F_)return;
  c.save();c.translate(a.W[0],a.W[1]);c.rotate(ang);c.scale(hs,hs*fl);const k0=K;K*=hs;drawHand(a.hand,{skin:sk});K=k0;c.restore();
}
function drawLeg(k,J,who,front){const l=J[k],b=J.b,rot=((J.roll||{})[k]||0)*D2R,g=who.legs||{col:(who.face||{}).skin||WHO.skin,wear:0,seed:5},bare=!who.legs,w=bare?[23,16,10]:[29,22,19];
  // foot
  const sh=who.shoe||'#1a120e';c.save();c.translate(l.A[0],l.A[1]);c.rotate(rot);const A=[0,0];paint([[A[0]-13*b,A[1]-14*b],[A[0]+11*b,A[1]-13*b],[A[0]+24*b,A[1]-2*b],[A[0]+46*b,A[1]+3*b],[A[0]+50*b,A[1]+11*b],[A[0]+18*b,A[1]+14*b],[A[0]-16*b,A[1]+14*b],[A[0]-18*b,A[1]+3*b]],sh,{line:2.3,wear:.15,mott:.3,seg:5});if(who.sole)ink([[A[0]-16*b,A[1]+12*b],[A[0]+50*b,A[1]+11*b]],{w:5,col:who.sole,taper:0,smooth:false});c.restore();
  const th=tube(l.H,l.K,t=>lerp(w[0],w[1],t)*b,{cap1:1});cloth(th,g,{line:2.8});cloth(tube(l.K,l.A,t=>lerp(w[1],w[2],t)*b*(bare?1+.35*Math.sin(t*2.6)*(1-t):1)),g,{line:2.8,join:{p:l.K,r:w[1]*1.5*b},parents:[th]})}
function actor(who,pose={},only=null){const J=solve(who,pose),b=J.b,B=J.B,up=J.up,nk=J.nk,T=who.top,kind=who.kind||'robe',ff=[J.ln.A[0],J.lf.A[0]],mid=(ff[0]+ff[1])/2,spread=Math.abs(ff[1]-ff[0])/2;
  const hem=kind==='robe'?J.floor-(who.hem??26):kind==='tunic'?J.py+(who.hem??84)*b:J.py+(who.hem??22)*b,hw=kind==='robe'?(74*b+spread*.62):kind==='tunic'?84*b:66*b,hx=kind==='robe'?mid*.8:kind==='tunic'?J.hip[0]+mid*.3:J.hip[0];
  const sh=B.sh,by=B.belly*b;
  const TO=resample(cr([up([-19,nk-2]),up([-40*sh*(b*.7+.3),nk+13*b]),up([-66*b*sh,nk+25*b]),up([-73*b*sh,nk+50*b]),up([-67*b*sh-by*.4,nk+110*b]),up([-61*b*sh-by,nk+160*b]),up([-72*b-by*.7,nk+226*b]),[lerp(J.hip[0]-80*b,hx-hw,.62),lerp(J.py,hem,.55)],[hx-hw,hem-3],[hx-hw*.5,hem+8*b],[hx,hem+2*b],[hx+hw*.5,hem+8*b],[hx+hw,hem-3],[lerp(J.hip[0]+78*b,hx+hw,.62),lerp(J.py,hem,.55)],up([70*b+by,nk+226*b]),up([59*b*sh+by*1.4,nk+160*b]),up([66*b*sh+by*.8,nk+110*b]),up([66*b*sh,nk+50*b]),up([58*b*sh,nk+25*b]),up([38*sh*(b*.7+.3),nk+13*b]),up([19,nk-2])],true,8),130);
  STYLE.body=true;const ck=who.cloak,par=[TO],hd=pose.head||{},H=(part)=>{STYLE.body=false;c.save();c.translate(J.headAt[0],J.headAt[1]);c.translate(0,nk);c.rotate((hd.roll||0)*D2R);c.translate(0,-nk);if(B.head!==1){c.translate(0,nk);c.scale(B.head,B.head);c.translate(0,-nk)}const k=K;K*=B.head;if(part==='back'){if(who.halo)halo(104,-36);if((who.face||{}).hair==='long')drawHead(who.face,{...hd,neck:1,part:'back'})}else drawHead(who.face||{},{...hd,neck:0});K=k;c.restore();STYLE.body=true};H('back');
  if(ck)cloth(resample(cr([up([-24,nk-2]),up([-74*b*sh,nk+22*b]),up([-104*b*sh,nk+92*b]),[J.hip[0]-112*b,J.py],[hx-hw-14*b,hem-30],[hx-hw*.74,hem-16],[hx,hem-20],[hx+hw*.74,hem-16],[hx+hw+14*b,hem-30],[J.hip[0]+104*b,J.py],up([98*b*sh,nk+92*b]),up([70*b*sh,nk+22*b]),up([24,nk-2])],true,8),110),{...ck,col:ck.col});
  if(who.back)who.back(J);
  if(!J.f.front)drawArm('f',J,who,par);if(!J.n.front)drawArm('n',J,who,par);
  drawLeg('lf',J,who);drawLeg('ln',J,who);
  // main garment
  cloth(TO,T,{line:3.3,extra:()=>{const f=shade(T.col,.42);if(kind==='robe'||kind==='tunic'){const n=8;for(let i=0;i<n;i++){const k=lerp(-.82,.82,i/(n-1));ink([up([k*52*b,nk+(168+10*n1(i,4))*b]),[lerp(J.hip[0]+k*68*b,hx+k*hw,.45)+4*n1(i,7),lerp(J.py,hem,.42)],[hx+k*hw*.97,hem-6*b]],{w:2.5,col:f})}}
      else{for(const s of[-1,1])ink([up([s*50*b,nk+190*b]),up([s*30*b,nk+206*b]),up([s*56*b,nk+228*b])],{w:2,col:f})}
      for(const s of[-1,1]){ink([up([s*58*b*sh,nk+92*b]),up([s*42*b,nk+112*b]),up([s*34*b,nk+140*b])],{w:2.1,col:f});ink([up([s*60*b*sh,nk+104*b]),up([s*48*b,nk+132*b])],{w:1.8,col:f})}
      if(by>4)ink([up([-40*b,nk+196*b]),up([6,nk+214*b]),up([50*b,nk+196*b])],{w:2.2,col:f})}});
  if(who.trim){const h=30*b;const q=[[hx-hw*.99,hem-3-h],[hx-hw*.5,hem+8*b-h],[hx,hem+2*b-h],[hx+hw*.5,hem+8*b-h],[hx+hw*.985,hem-3-h],[hx+hw,hem-3],[hx+hw*.5,hem+8*b],[hx,hem+2*b],[hx-hw*.5,hem+8*b],[hx-hw,hem-3]];c.save();path(TO);c.clip();paint(q,'#c99a3e',{gold:true,line:2.2,pat:()=>knots('#3a1c0c',20*b,1.9)({x:hx-hw,y:hem-h,w:2*hw,h:h})});c.restore()}
  if(who.belt){const y=nk+168*b,p=(x,d)=>up([x*b+(x<0?-by:by*1.3)*Math.abs(x)/66,y+d*b]);paint([p(-66,-9),p(-30,0),p(4,3),p(36,0),p(64,-9),p(64,12),p(36,21),p(4,24),p(-30,21),p(-66,12)],who.belt,{line:2.3,wear:.2,mott:.4,pat:()=>ink([p(-64,2),p(4,13),p(62,2)],{w:1.7,col:shade(who.belt,.5)})})}
  {const sk=(who.face||{}).skin||WHO.skin,k=B.head;paint([up([-20*k,nk-40]),up([19*k,nk-38]),up([21*k,nk-4]),up([12,nk+16*b]),up([1,nk+22*b]),up([-10,nk+16*b]),up([-22*k,nk-4])],shade2(sk,.93),{line:0,wear:0,rim:0,mott:.35});ink([up([-19.5*k,nk-34]),up([-20*k,nk-14]),up([-23*k,nk-2])],{w:2.2,col:SKININK})}
  if(who.front)who.front(J,up,nk,b);
  if(ck){const g=ck;for(const s of[-1,1]){const X=[up([s*17,nk-2]),up([s*52*b*sh,nk+16*b]),up([s*84*b*sh,nk+40*b]),up([s*90*b*sh,nk+120*b]),[J.hip[0]+s*92*b,J.py],[hx+s*(hw+17*b),hem-34*b],[hx+s*(hw+15*b),hem+1],[hx+s*(hw+2),hem+9],[hx+s*hw*.52,hem+8]],IN=[[hx+s*hw*.52,hem+8],[J.hip[0]+s*42*b,J.py],up([s*36*b,nk+120*b]),up([s*27*b,nk+50*b]),up([s*17,nk-2])];const q=resample(cr(X,false,8).concat(cr(IN,false,8)),110);par.push(q);cloth(q,g,{line:3,extra:()=>{for(let i=0;i<3;i++)ink([up([s*(48+i*13)*b,nk+130*b]),[J.hip[0]+s*(56+i*13)*b,J.py+40*b],[hx+s*(hw*.62+i*13*b),hem-8]],{w:2.3,col:shade(g.col,.45)})}});
      const e=[up([s*17,nk-2]),up([s*27*b,nk+50*b]),up([s*36*b,nk+120*b]),[J.hip[0]+s*42*b,J.py],[hx+s*hw*.52,hem+7]],E=cr(e,false,12),W=12*b;paint(E.concat(E.map(p=>[p[0]+s*W,p[1]]).reverse()),'#c99a3e',{gold:true,smooth:false,line:1.9,pat:()=>{for(let i=2;i<E.length;i+=3)ink([E[i],[E[i][0]+s*W,E[i][1]+5]],{w:1.6,col:'#3a1c0c',smooth:false,taper:0})}})}}
  // head
  // collar goes round the neck, the head over it
  const face=a=>a.W[1]<nk+((who.face||{}).hat==='hijab'?125:60)*b&&a.W[1]>-130&&Math.abs(a.W[0])<96;const late=['n','f'].filter(k=>J[k].front&&(face(J[k])||(J[k].overHead)));for(const k of['n','f'])if(J[k].front)drawArm(k,J,who,par,late.includes(k)?'up':undefined);
  H();
  if(pose.item)ITEMS[pose.item](J);for(const k of late)drawArm(k,J,who,par,'fore');
  if(who.over)who.over(J);STYLE.body=false;return J}
// things people carry
const ITEMS={basket:(J)=>at(J.headAt[0]+4,J.headAt[1]-88*J.B.head,1,()=>{for(let j=0;j<4;j++){const k=4-j;for(let i=0;i<k;i++){const X=(i-k/2)*33,Y=-24-j*15;paint([[X,Y],[X,Y-14],[X+31,Y-14],[X+31,Y]],['#b8622e','#c9803c','#a9512a'][(i+j)%3],{smooth:false,line:1.9,mott:.5,wear:.2})}}
  paint([[-80,-32],[-64,4],[0,12],[64,4],[80,-32],[0,-22]],'#b98a4a',{line:2.6,pat:()=>{for(let i=-9;i<10;i++){ink([[i*9-9,-36],[i*9+9,14]],{w:1.8,col:'#6a4018',taper:0,smooth:false});ink([[i*9+9,-36],[i*9-9,14]],{w:1.8,col:'#6a4018',taper:0,smooth:false})}}})})};
// place by the feet; returns a function that turns a body point into page coordinates
function stage(who,x,y,s,pose,fl=1){const J=solve(who,pose),oy=y-J.floor*s;at(x,oy,s,()=>actor(who,pose),fl);return p=>[x+p[0]*s*fl,oy+p[1]*s]}
function toLocal(who,x,y,s,fl,P){const J=solve(who,{});return[(P[0]-x)/s*fl,(P[1]-(y-J.floor*s))/s]}
const polar=(who,p)=>{const J=solve(who,p),q={...p};for(const k of['n','f']){const a=J[k],L=212*J.b*J.B.arm*(a.len||1),h={hand:'relax',turn:0,len:1,...(p[k]||{})};delete h.xy;delete h.at;h.a=Math.atan2(a.W[1]-a.S[1],a.W[0]-a.S[0])/D2R;h.r=V.dist(a.S,a.W)/L;q[k]=h}return{stance:[-20,20],lift:[0,0],roll:[0,0],hip:[0,0],lean:0,...q,head:{yaw:32,pitch:0,roll:0,look:[0,0],...(p.head||{})}}};
// blend two poses the way a limb really moves: along an arc, never shortening
const mixPose=(who,A,B,t)=>{const a=polar(who,A),b=polar(who,B);for(const k of['n','f']){while(b[k].a-a[k].a>180)b[k].a-=360;while(b[k].a-a[k].a<-180)b[k].a+=360}const m=(p,q)=>p===undefined?q:q===undefined?p:typeof p==='number'?lerp(p,q,t):Array.isArray(p)?p.map((v,i)=>m(v,q[i])):typeof p==='object'?Object.fromEntries([...new Set([...Object.keys(p),...Object.keys(q)])].map(k=>[k,m(p[k],q[k])])):(t<.5?p:q);return m(a,b)};
function halo(r=92,y=-38){paint(Array.from({length:40},(_,i)=>[Math.cos(i/40*6.283)*r,y+Math.sin(i/40*6.283)*r]),'#c99a3e',{gold:true,line:3,seg:3});ink(Array.from({length:40},(_,i)=>[Math.cos(i/40*6.283)*(r-9),y+Math.sin(i/40*6.283)*(r-9)]),{w:1.8,col:'#5a2c10',closed:true,seg:3});
  for(let i=0;i<48;i++){const a=i/48*6.283;c.fillStyle='#5a2c10';c.beginPath();c.arc(Math.cos(a)*(r-4.5),y+Math.sin(a)*(r-4.5),1.5,0,7);c.fill()}}
